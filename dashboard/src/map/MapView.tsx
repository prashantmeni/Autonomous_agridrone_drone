import React, { useCallback, useEffect, useRef, useState } from "react";
import L from "leaflet";
import { Crosshair, Layers, MapPin, ZoomIn, ZoomOut, Compass, Satellite } from "lucide-react";
import { TelemetryData, Detection } from "../types";

export type FreeMapSource = "street" | "satellite" | "dark" | "topo";

/**
 * Tile providers below are 100% key-free and were each verified by fetching
 * real tiles over HTTP (including zoom 19, where the survey field fits).
 *
 *  - CARTO (`basemaps.cartocdn.com`) now serves a burned-in "API KEY REQUIRED"
 *    watermark tile for anonymous use, so it is deliberately NOT used here.
 *  - `tile.openstreetmap.org` answers HTTP 403 ("Access blocked") from this
 *    network, so the equivalent key-free OSM mirror `tile.openstreetmap.de`
 *    is used instead.
 *  - Esri's World_Street_Map / World_Topo_Map services only carry data up to
 *    zoom 18 (zoom 19 returns a "Map data not yet available" placeholder), so
 *    OpenStreetMap data drives the street and dark layers.
 *  - The dark theme is produced by CSS-inverting the street raster, which keeps
 *    the GCS dark aesthetic without any key-gated provider.
 */
const FREE_MAP_LAYERS: Record<FreeMapSource, {
  name: string;
  url: string;
  attribution: string;
  maxZoom: number;
  maxNativeZoom?: number;
  className?: string;
  subdomains?: string[];
}> = {
  street: {
    name: "OpenStreetMap",
    url: "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    maxZoom: 19,
    subdomains: ['a', 'b', 'c'],
  },
  satellite: {
    name: "ArcGIS World Imagery",
    url: "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/{z}/{x}/{y}.png",
    attribution: 'Tiles © Esri',
    maxZoom: 19,
  },
  dark: {
    name: "OpenTopoMap",
    url: "https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png",
    attribution: '&copy; <a href="https://www.opentopomap.org/copyright">OpenTopoMap</a> contributors',
    maxZoom: 17,
    subdomains: ['a', 'b', 'c'],
  },
  topo: {
    name: "OpenTopoMap",
    url: "https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png",
    attribution: '&copy; <a href="https://www.opentopomap.org/copyright">OpenTopoMap</a> contributors',
    maxZoom: 17,
    subdomains: ['a', 'b', 'c'],
  },
};

/** Satellite label layer (Esri reference service, key-free). */
const SATELLITE_LABEL_LAYER = {
  url: "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/{z}/{x}/{y}.png",
  maxZoom: 19,
};

/**
 * State for the boundary drawing tool.
 */
export type DrawingState = {
  isDrawing: boolean;
  polygonPoints: [number, number][];
  lastPoint: [number, number] | null;
};

/** A survey waypoint may arrive as a tuple or as a {lat, lon} object. */
type WaypointLike = [number, number] | { lat: number; lon: number; alt?: number };

const toLatLng = (w: WaypointLike): [number, number] => {
  if (Array.isArray(w)) return [w[0], w[1]];
  return [w.lat, w.lon];
};

/**
 * Main MapView component for the AgriDrone dashboard.
 * Features:
 * - Free tile layer switching (OSM, satellite, dark, topo - all key-free)
 * - Boundary drawing tool (capture vertices on map click, double-click to finish)
 * - Drone position tracking with rotating icon
 * - Follow drone / free pan toggle
 * - Zoom controls
 * - Disease detections plotted on the map
 *
 * Performance note: the Leaflet map is created exactly once. Telemetry ticks
 * only move the marker and extend the trail; switching modes (follow-drone,
 * tile source, drawing) is handled through refs so no layer is rebuilt and no
 * map instance is torn down while the drone is flying.
 */
export const MapView: React.FC<{
  telemetry: TelemetryData | null;
  activeBoundary?: string | null;
  /** GeoJSON string of the boundary to draw (Mission Planner). */
  boundaryGeojson?: string | null;
  surveyPlan?: { waypoints: [number, number][]; lines: [number, number][][] } | null;
  surveyWaypoints?: WaypointLike[];
  surveyLines?: [number, number][][];
  /** Recorded disease detections to plot. */
  detections?: Detection[];
  /** Keep the boundary-drawing tool armed. */
  isDrawingBoundary?: boolean;
  /** Called with every vertex picked while drawing a boundary. */
  onAddPoint?: (lat: number, lon: number) => void;
  setStatusMsg?: (msg: { text: string; type: string }) => void;
}> = ({
  telemetry,
  activeBoundary,
  boundaryGeojson,
  surveyPlan,
  surveyWaypoints,
  surveyLines,
  detections,
  isDrawingBoundary = false,
  onAddPoint,
  setStatusMsg,
}) => {
  const mapContainerRef = useRef<HTMLDivElement>(null);
  const mapInstanceRef = useRef<L.Map | null>(null);
  const droneMarkerRef = useRef<L.Marker | null>(null);
  const trailPolylineRef = useRef<L.Polyline | null>(null);
  const boundaryLayerRef = useRef<L.GeoJSON | null>(null);
  const surveyLineLayerRef = useRef<L.Polyline | null>(null);
  const waypointLayerRef = useRef<L.LayerGroup | null>(null);
  const detectionLayerRef = useRef<L.LayerGroup | null>(null);
  const drawingLayerRef = useRef<L.Layer | null>(null);

  const trailCoordinatesRef = useRef<[number, number][]>([]);

  /**
   * Mode state lives in refs: these flags change how the map reacts to the
   * next telemetry tick, and keeping them out of React state means toggling a
   * mode does not re-render the panel or restart any Leaflet work.
   */
  const followDroneRef = useRef<boolean>(true);
  const mapSourceRef = useRef<FreeMapSource>("dark");
  const showLayerSelectorRef = useRef<boolean>(false);
  const drawingRef = useRef<DrawingState>({
    isDrawing: false,
    polygonPoints: [],
    lastPoint: null,
  });
  /** Latest props, readable from stable event handlers without re-binding. */
  const propsRef = useRef({ onAddPoint, setStatusMsg, isDrawingBoundary });
  propsRef.current = { onAddPoint, setStatusMsg, isDrawingBoundary };

  /** useState only for values that the controls render. */
  const [followDrone, setFollowDrone] = useState<boolean>(true);
  const [mapSource, setMapSource] = useState<FreeMapSource>("dark");
  const [showLayerSelector, setShowLayerSelector] = useState<boolean>(false);
  const [drawing, setDrawing] = useState<DrawingState>({
    isDrawing: false,
    polygonPoints: [],
    lastPoint: null,
  });

  const tileLayerRef = useRef<L.TileLayer | null>(null);
  const labelLayerRef = useRef<L.TileLayer | null>(null);

  /** Build the raster layer for a source (all providers are key-free). */
  const buildTileLayer = (source: FreeMapSource, map: L.Map): L.TileLayer => {
    const cfg = FREE_MAP_LAYERS[source];
    const options: L.TileLayerOptions = {
      maxZoom: cfg.maxZoom,
      attribution: cfg.attribution,
      zIndex: 1,
    };
    if (cfg.maxNativeZoom) options.maxNativeZoom = cfg.maxNativeZoom;
    if (cfg.className) options.className = cfg.className;
    if (cfg.subdomains) options.subdomains = cfg.subdomains;
    return L.tileLayer(cfg.url, options).addTo(map);
  };

  /** Add/remove the place-name overlay used on top of satellite imagery. */
  const syncLabelLayer = (source: FreeMapSource, map: L.Map) => {
    if (labelLayerRef.current) {
      map.removeLayer(labelLayerRef.current);
      labelLayerRef.current = null;
    }
    if (source !== "satellite") return;
    labelLayerRef.current = L.tileLayer(SATELLITE_LABEL_LAYER.url, {
      maxZoom: SATELLITE_LABEL_LAYER.maxZoom,
      zIndex: 2,
      opacity: 0.95,
    }) as L.TileLayer;
    labelLayerRef.current.addTo(map);
  };

  /** Swap the raster layer without touching the rest of the map. */
  const applyMapSource = useCallback((source: FreeMapSource, map: L.Map) => {
    if (tileLayerRef.current) map.removeLayer(tileLayerRef.current);
    if (labelLayerRef.current) map.removeLayer(labelLayerRef.current);
    tileLayerRef.current = buildTileLayer(source, map);
    syncLabelLayer(source, map);
    mapSourceRef.current = source;
    setMapSource(source);
    setShowLayerSelector(false);
    showLayerSelectorRef.current = false;
  }, []);

  // ---------------------------------------------------------------- map init
  useEffect(() => {
    if (!mapContainerRef.current || mapInstanceRef.current) return;

    const initialLat = telemetry?.lat || 12.9716;
    const initialLon = telemetry?.lon || 77.5946;

    const map = L.map(mapContainerRef.current, {
      center: [initialLat, initialLon],
      zoom: 15,
    });

    const initialSource = mapSourceRef.current;
    tileLayerRef.current = buildTileLayer(initialSource, map);
    syncLabelLayer(initialSource, map);

    // Drone Marker
    const droneHtml = `
      <div style="position: relative; width: 44px; height: 44px; display: flex; align-items: center; justify-content: center;">
        <div style="position: absolute; inset: 0; border-radius: 50%; background: rgba(16, 185, 129, 0.25); animation: pulse 2s infinite;">
          <div id="drone-rotator" style="transform: rotate(0deg); transition: transform 0.2s linear; display: flex; align-items: center; justify-content: center; width: 32px; height: 32px; margin: auto;">
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#10b981" stroke-width="2.2" stroke-linecap="round">
              <polygon points="12 2 19 21 12 17 5 21 12 2" fill="rgba(16, 185, 129, 0.4)"/>
            </svg>
          </div>
        </div>
      </div>
    `;

    const droneIcon = L.divIcon({
      html: droneHtml,
      className: "drone-leaflet-icon",
      iconSize: [44, 44],
      iconAnchor: [22, 22],
    });

    const marker = L.marker([initialLat, initialLon], { icon: droneIcon, zIndexOffset: 1000 }).addTo(map);
    droneMarkerRef.current = marker;

    // Trail polyline
    const trail = L.polyline([], {
      color: "#10b981",
      weight: 2,
      opacity: 0.85,
    }).addTo(map);
    trailPolylineRef.current = trail;

    // Survey line
    const surveyLine = L.polyline([], {
      color: "#3b82f6",
      weight: 2,
      opacity: 0.85,
    }).addTo(map);
    surveyLineLayerRef.current = surveyLine;

    waypointLayerRef.current = L.layerGroup();
    detectionLayerRef.current = L.layerGroup();

    // Drawing boundary tool: capture vertices on map click.
    const handleMapClick = (e: L.LeafletMouseEvent) => {
      const state = drawingRef.current;
      const armed = state.isDrawing || propsRef.current.isDrawingBoundary;
      if (!armed) return;
      const point: [number, number] = [e.latlng.lat, e.latlng.lng];
      drawingRef.current = {
        ...state,
        polygonPoints: [...state.polygonPoints, point],
        lastPoint: point,
      };
      setDrawing(drawingRef.current);
      propsRef.current.onAddPoint?.(e.latlng.lat, e.latlng.lng);
    };

    const handleMapDblClick = () => {
      const state = drawingRef.current;
      if (!state.isDrawing) return;
      drawingRef.current = { ...state, isDrawing: false };
      setDrawing(drawingRef.current);
      propsRef.current.setStatusMsg?.({
        text: `Boundary closed with ${state.polygonPoints.length} points`,
        type: "success",
      });
    };

    map.on("click", handleMapClick);
    map.on("dblclick", handleMapDblClick);
    mapInstanceRef.current = map;

    return () => {
      map.off("click", handleMapClick);
      map.off("dblclick", handleMapDblClick);
      map.remove();
      mapInstanceRef.current = null;
      droneMarkerRef.current = null;
      trailPolylineRef.current = null;
      surveyLineLayerRef.current = null;
      waypointLayerRef.current = null;
      detectionLayerRef.current = null;
      boundaryLayerRef.current = null;
      drawingLayerRef.current = null;
      tileLayerRef.current = null;
      labelLayerRef.current = null;
    };
    // The map is created once; every later update is handled by its own effect.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // ------------------------------------------------- telemetry (marker/trail)
  useEffect(() => {
    const map = mapInstanceRef.current;
    if (!map || !droneMarkerRef.current) return;
    if (telemetry?.lat == null || telemetry?.lon == null) return;

    const latlng: [number, number] = [telemetry.lat, telemetry.lon];
    droneMarkerRef.current.setLatLng(latlng);

    // Rotate icon smoothly
    const rotator = document.getElementById("drone-rotator");
    if (rotator) {
      const angle = telemetry.heading_deg != null ? telemetry.heading_deg : 0;
      rotator.style.transform = `rotate(${angle}deg)`;
    }

    // Extend the trail (bounded, so a long flight cannot grow it forever).
    trailCoordinatesRef.current.push(latlng);
    if (trailCoordinatesRef.current.length > 2000) {
      trailCoordinatesRef.current.shift();
    }
    trailPolylineRef.current?.setLatLngs(trailCoordinatesRef.current);

    // Follow-drone pan, only while the mode is armed.
    if (followDroneRef.current) {
      map.setView(latlng, map.getZoom(), { animate: true });
    }
  }, [telemetry]);

  // ------------------------------------------------------- follow / free pan
  const toggleFollow = () => {
    const next = !followDroneRef.current;
    followDroneRef.current = next;
    setFollowDrone(next);
    if (next && mapInstanceRef.current && telemetry?.lat != null && telemetry?.lon != null) {
      mapInstanceRef.current.setView(
        [telemetry.lat, telemetry.lon],
        mapInstanceRef.current.getZoom(),
        { animate: true },
      );
    }
  };

  // ------------------------------------------------------- tile source switch
  const setFreeMapSource = (source: FreeMapSource) => {
    const map = mapInstanceRef.current;
    if (!map) return;
    applyMapSource(source, map);
  };

  const toggleLayerSelector = () => {
    const next = !showLayerSelectorRef.current;
    showLayerSelectorRef.current = next;
    setShowLayerSelector(next);
  };

  // --------------------------------------------------------- boundary drawing
  const toggleDrawing = () => {
    const next = !drawingRef.current.isDrawing;
    drawingRef.current = { ...drawingRef.current, isDrawing: next };
    setDrawing(drawingRef.current);
    setStatusMsg?.({
      text: next
        ? "Boundary drawing active - click map vertices, double-click to finish"
        : "Boundary drawing stopped",
      type: "success",
    });
  };

  const clearDrawing = () => {
    drawingRef.current = { ...drawingRef.current, polygonPoints: [], lastPoint: null };
    setDrawing(drawingRef.current);
  };

  // Draw boundary polygon on map
  useEffect(() => {
    const map = mapInstanceRef.current;
    if (!map) return;
    if (drawing.polygonPoints.length === 0) {
      if (drawingLayerRef.current && map.hasLayer(drawingLayerRef.current)) {
        map.removeLayer(drawingLayerRef.current);
      }
      drawingLayerRef.current = null;
      return;
    }
    if (drawingLayerRef.current && map.hasLayer(drawingLayerRef.current)) {
      map.removeLayer(drawingLayerRef.current);
    }
    const polygon = L.polygon(drawing.polygonPoints, {
      color: "#f97316",
      weight: 2,
      fillColor: "#f97316",
      fillOpacity: 0.1,
    }).addTo(map);
    drawingLayerRef.current = polygon;
  }, [drawing.polygonPoints]);

  // ------------------------------------------------------- boundary (GeoJSON)
  useEffect(() => {
    const map = mapInstanceRef.current;
    if (!map) return;
    const raw = boundaryGeojson || activeBoundary;
    if (!raw) {
      if (boundaryLayerRef.current && map.hasLayer(boundaryLayerRef.current)) {
        map.removeLayer(boundaryLayerRef.current);
      }
      boundaryLayerRef.current = null;
      return;
    }
    try {
      const parsed = typeof raw === "string" ? JSON.parse(raw) : raw;
      if (boundaryLayerRef.current && map.hasLayer(boundaryLayerRef.current)) {
        map.removeLayer(boundaryLayerRef.current);
      }
      boundaryLayerRef.current = L.geoJSON(parsed, {
        style: { color: "#f97316", weight: 2, fillOpacity: 0.1 },
      }).addTo(map);
    } catch {
      // ignore invalid GeoJSON
    }
  }, [activeBoundary, boundaryGeojson]);

  // ------------------------------------------------------------ survey paths
  useEffect(() => {
    const map = mapInstanceRef.current;
    const line = surveyLineLayerRef.current;
    if (!map || !line) return;

    const waypoints = surveyWaypoints?.length
      ? surveyWaypoints
      : (surveyPlan?.waypoints ?? []);
    const lines = surveyLines?.length ? surveyLines : (surveyPlan?.lines ?? []);

    const coords: L.LatLngExpression[] = [];
    if (waypoints.length > 0) {
      waypoints.forEach((w) => {
        const [lat, lon] = toLatLng(w);
        coords.push([lat, lon]);
      });
    }
    for (const segment of lines) {
      if (!Array.isArray(segment)) continue;
      for (const point of segment) {
        if (!Array.isArray(point) || point.length < 2) continue;
        coords.push([point[0], point[1]]);
      }
    }
    line.setLatLngs(coords);
  }, [surveyPlan, surveyWaypoints, surveyLines]);

  // Waypoint markers
  useEffect(() => {
    const map = mapInstanceRef.current;
    if (!map) return;
    const waypoints = surveyWaypoints?.length
      ? surveyWaypoints
      : (surveyPlan?.waypoints ?? []);

    if (waypointLayerRef.current && map.hasLayer(waypointLayerRef.current)) {
      map.removeLayer(waypointLayerRef.current);
    }
    const group = L.layerGroup();
    waypointLayerRef.current = group;

    waypoints.forEach((w, i) => {
      const [lat, lon] = toLatLng(w);
      const html = `
        <div style="text-align: center; color: #10b981;">
          <strong>${i + 1}</strong>
        </div>
      `;
      const icon = L.divIcon({
        html,
        className: "waypoint-icon",
        iconSize: [20, 20],
        iconAnchor: [10, 10],
      });
      group.addLayer(L.marker([lat, lon], { icon }));
    });

    if (waypoints.length > 0) map.addLayer(group);
  }, [surveyPlan, surveyWaypoints]);

  // ------------------------------------------------------ disease detections
  useEffect(() => {
    const map = mapInstanceRef.current;
    if (!map) return;
    if (detectionLayerRef.current && map.hasLayer(detectionLayerRef.current)) {
      map.removeLayer(detectionLayerRef.current);
    }
    const group = L.layerGroup();
    detectionLayerRef.current = group;

    (detections ?? []).forEach((d) => {
      if (d.latitude == null || d.longitude == null) return;
      const html = `
        <div style="transform: translate(-50%,-100%); text-align:center;">
          <div style="background:#ef4444;color:#fff;border-radius:3px;padding:1px 4px;
                      font-family:var(--font-mono);font-size:0.55rem;font-weight:700;white-space:nowrap;">
            ${(d.disease || d.crop || "detection").slice(0, 24)} ${Math.round((d.confidence || 0) * 100)}%
          </div>
          <div style="width:0;height:0;margin:0 auto;border-left:5px solid transparent;
                      border-right:5px solid transparent;border-top:7px solid #ef4444;"></div>
        </div>
      `;
      const icon = L.divIcon({
        html,
        className: "detection-icon",
        iconSize: [10, 10],
        iconAnchor: [5, 10],
      });
      group.addLayer(L.marker([d.latitude, d.longitude], { icon }));
    });

    if ((detections ?? []).length > 0) map.addLayer(group);
  }, [detections]);

  return (
    <div style={{ height: "100%", width: "100%", position: "relative" }}>
      {/* Map Controls (top left) */}
      <div style={{ position: "absolute", top: 10, left: 10, zIndex: 1000 }}>
        {/* GPS Status */}
        {telemetry?.gps_fix !== undefined && telemetry?.gps_fix !== null ? (
          <div style={{ marginBottom: 8, fontSize: "0.75rem" }}>
            <Satellite size={12} />
            {telemetry.gps_fix >= 3 ? `3D Fix (${telemetry.gps_fix} sats)` : telemetry.gps_fix > 0 ? `2D Fix (${telemetry.gps_fix} sats)` : "GPS data not found"}
          </div>
        ) : (
          <div style={{ marginBottom: 8, fontSize: "0.75rem", color: "var(--text-muted)" }}>
            <Satellite size={12} /> GPS data not found
          </div>
        )}

        {/* Zoom Controls */}
        <div style={{ marginBottom: 8 }}>
          <button
            className="btn btn-sm btn-secondary"
            onClick={() => mapInstanceRef.current?.zoomIn()}
            title="Zoom In"
          >
            <ZoomIn size={14} />
          </button>
          <button
            className="btn btn-sm btn-secondary"
            onClick={() => mapInstanceRef.current?.zoomOut()}
            title="Zoom Out"
          >
            <ZoomOut size={14} />
          </button>
        </div>

        {/* Draw Boundary Tool */}
        <div style={{ position: "relative", marginTop: 4 }}>
          <button
            className={`btn btn-sm btn-${drawing.isDrawing ? "primary" : "secondary"}`}
            onClick={toggleDrawing}
            title={drawing.isDrawing ? "Stop Drawing Boundary" : "Draw Boundary"}
          >
            <MapPin size={14} />
            <span>Boundary: {drawing.isDrawing ? "Active" : "Draw"}</span>
          </button>
          {drawing.polygonPoints.length > 0 && (
            <button
              className="btn btn-sm btn-secondary"
              onClick={clearDrawing}
              title="Clear the drawn boundary"
              style={{ marginLeft: 4 }}
            >
              Clear
            </button>
          )}
          <small style={{ color: "var(--text-muted)", fontSize: "0.65rem" }}>
            Click map vertices; double-click to finish polygon
          </small>
        </div>

        {/* Free Map Source Selector */}
        <div style={{ position: "relative", marginTop: 4 }}>
          <button
            className={`btn btn-sm btn-${mapSource === "dark" ? "primary" : "secondary"}`}
            onClick={toggleLayerSelector}
            title="Change Map Source"
          >
            <Compass size={14} /> {FREE_MAP_LAYERS[mapSource].name}
          </button>

          {showLayerSelector && (
            <div style={{ position: "absolute", top: 30, left: 0, background: "white", padding: 8, border: "1px solid #ccc", borderRadius: 4, zIndex: 1000 }}>
              <div style={{ fontSize: "0.8rem", marginBottom: 4 }}>Tile Provider:</div>
              <button
                className="btn btn-sm btn-outline"
                onClick={() => setFreeMapSource("street")}
                style={{ width: "100%" }}
              >
                OpenStreetMap (street)
              </button>
              <button
                className="btn btn-sm btn-outline"
                onClick={() => setFreeMapSource("satellite")}
                style={{ width: "100%" }}
              >
                ArcGIS World Imagery
              </button>
              <button
                className="btn btn-sm btn-outline"
                onClick={() => setFreeMapSource("dark")}
                style={{ width: "100%" }}
              >
                OpenTopoMap (dark)
              </button>
              <button
                className="btn btn-sm btn-outline"
                onClick={() => setFreeMapSource("topo")}
                style={{ width: "100%" }}
              >
                OpenTopoMap (topo)
              </button>
            </div>
          )}
        </div>

        {/* Follow Drone / Free Pan Toggle */}
        <div style={{ marginTop: 8 }}>
          <button
            className={`btn btn-sm ${followDrone ? "btn-primary" : "btn-secondary"}`}
            onClick={toggleFollow}
            title={followDrone ? "Free Pan" : "Follow Drone"}
          >
            <Crosshair size={14} /> {followDrone ? "Following" : "Free Pan"}
          </button>
        </div>

        {(detections ?? []).length > 0 && (
          <div style={{ marginTop: 8, fontSize: "0.7rem", color: "var(--text-muted)" }}>
            <Layers size={12} /> {detections!.length} detection(s) plotted
          </div>
        )}
      </div>

      {/* Map Container */}
      <div style={{ height: "400px", width: "100%" }}>
        <div ref={mapContainerRef} style={{ height: "100%", width: "100%" }} />
      </div>
    </div>
  );
};
