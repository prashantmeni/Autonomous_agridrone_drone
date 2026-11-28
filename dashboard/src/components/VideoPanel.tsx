import React, { useEffect, useMemo, useRef, useState } from "react";
import {
  Video,
  VideoOff,
  Circle,
  Camera,
  Crosshair,
  Zap,
  ChevronLeft,
  ChevronRight,
  ChevronUp,
  ChevronDown,
  Scan,
  Locate,
  Maximize2,
  Minimize2,
} from "lucide-react";
import { TelemetryData, CameraStatus, GimbalStatus, PrecisionLandingStatus, DiseaseAnalysis, DiseaseTile, AffectedArea } from "../types";
import { api } from "../services/api";

interface VideoPanelProps {
  telemetry: TelemetryData;
  precision: PrecisionLandingStatus | null;
  charging: boolean;
  docked: boolean;
  onMarkDisease: (disease: string, confidence: number) => void;
  notify: (text: string, type?: "success" | "warning" | "error") => void;
  embedded?: boolean;
}

const fmtTimer = (secs: number) => {
  const m = Math.floor(secs / 60);
  const s = Math.floor(secs % 60);
  return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
};

/** Model labels look like "Corn_(maize)___Northern_Leaf_Blight". */
const shortLabel = (name?: string | null) =>
  (name || "")
    .replace(/\(.*?\)/g, "")
    .replace(/_+/g, " ")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, 22);

const isHealthyName = (name?: string | null) =>
  !!name && name.toLowerCase().includes("healthy");

const REASON_SHORT: Record<string, string> = {
  IMAGE_TOO_DARK: "TOO DARK",
  IMAGE_TOO_BRIGHT: "TOO BRIGHT",
  IMAGE_TOO_BLURRY: "TOO BLURRY",
  IMAGE_TOO_SMALL: "TOO SMALL",
  IMAGE_NO_DETAIL: "NO DETAIL",
  IMAGE_INVALID: "INVALID FRAME",
  IMAGE_NO_LABELS: "NO LABELS",
  IMAGE_QUALITY_UNAVAILABLE: "QUALITY N/A",
};

const reasonShort = (code?: string | null) =>
  (code && REASON_SHORT[code]) || shortLabel(code || "NO READING");

/** diseased / unclear / healthy — drives the colour of a tile. */
const tileState = (t: DiseaseTile): "diseased" | "unclear" | "healthy" => {
  if (!t.reliable) return "unclear";
  if (t.healthy || isHealthyName(t.class_name)) return "healthy";
  return "diseased";
};

/** A box drawn on the live feed, in camera pixels. */
interface LabelledBox {
  key: string;
  x: number;
  y: number;
  w: number;
  h: number;
  label: string;
  /** True when the classifier's score passed the reporting threshold. */
  reliable: boolean;
  /** Translucent fill tinting the lesion itself. */
  fill: string;
}

/** Fill tint per lesion colour category. */
const REGION_FILL: Record<string, string> = {
  yellow: "rgba(250, 204, 21, 0.20)",
  brown: "rgba(180, 83, 9, 0.28)",
  black: "rgba(239, 68, 68, 0.22)",
  mixed: "rgba(34, 197, 94, 0.20)",
};

/** Height of a caption line (px) - used to decide if it fits above a box. */
const LABEL_H = 15;

/** Rough pixel width of a caption: the tags are monospace. */
const labelPixelWidth = (text: string) => text.length * 5.9 + 12;

export const VideoPanel: React.FC<VideoPanelProps> = ({
  telemetry,
  precision,
  charging,
  docked,
  onMarkDisease,
  notify,
  embedded = false,
}) => {
  const [cam, setCam] = useState<CameraStatus | null>(null);
  const [gimbal, setGimbal] = useState<GimbalStatus | null>(null);
  const [analysis, setAnalysis] = useState<DiseaseAnalysis | null>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [streamKey, setStreamKey] = useState(0);
  const [isFs, setIsFs] = useState(false);
  const [liveScan, setLiveScan] = useState<DiseaseAnalysis | null>(null);
  const [autoScan, setAutoScan] = useState(true);
  const [scanning, setScanning] = useState(false);
  const [capturing, setCapturing] = useState(false);
  const [view, setView] = useState({ w: 0, h: 0 });
  const scanBusy = useRef(false);
  const imgRef = useRef<HTMLImageElement>(null);
  const shellRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const onChange = () => setIsFs(document.fullscreenElement === shellRef.current);
    document.addEventListener("fullscreenchange", onChange);
    return () => document.removeEventListener("fullscreenchange", onChange);
  }, []);

  // Track the rendered size of the feed so overlay boxes can be mapped through
  // the same letterboxing object-fit: contain applies.
  useEffect(() => {
    const el = imgRef.current;
    if (!el) return;
    const sync = () => setView({ w: el.clientWidth, h: el.clientHeight });
    sync();
    const ro = new ResizeObserver(sync);
    ro.observe(el);
    window.addEventListener("resize", sync);
    return () => {
      ro.disconnect();
      window.removeEventListener("resize", sync);
    };
  }, []);

  const toggleFs = () => {
    if (document.fullscreenElement === shellRef.current) {
      document.exitFullscreen().catch(() => {});
    } else {
      shellRef.current?.requestFullscreen().catch(() => {});
    }
  };

  useEffect(() => {
    let alive = true;
    const tick = async () => {
      try {
        const c = await api.getCameraStatus();
        if (alive) setCam(c);
      } catch {
        if (alive) setCam(null);
      }
      try {
        const g = await api.getGimbal();
        if (alive) setGimbal(g);
      } catch {
        /* keep last */
      }
    };
    tick();
    const id = setInterval(tick, 3000);
    return () => {
      alive = false;
      clearInterval(id);
    };
  }, []);

  /**
   * Photo capture and video recording are one action: the operator takes a
   * photo, and the recorder starts with it. Recording is never started on its
   * own - it is bound to the photo capture.
   */
  const takePhotoAndRecord = async () => {
    setCapturing(true);
    try {
      // 1. Capture the photo.
      const res = await fetch(api.snapshotUrl());
      if (!res.ok) throw new Error("snapshot unavailable");
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `photo_${Date.now()}.jpg`;
      a.click();
      URL.revokeObjectURL(url);
      notify("Photo captured", "success");

      // 2. Start the recording that goes with it (never toggle it off here).
      const rec = await api.toggleRecord("start");
      if (rec.recording) {
        notify(`Recording started${rec.path ? ` → ${rec.path}` : ""}`, "success");
      }
      setCam(await api.getCameraStatus().catch(() => cam));
    } catch (e: any) {
      notify(`Capture failed: ${e.message}`, "error");
    } finally {
      setCapturing(false);
    }
  };

  const stopRecording = async () => {
    try {
      await api.toggleRecord("stop");
      notify("Recording stopped", "warning");
      setCam(await api.getCameraStatus().catch(() => cam));
    } catch (e: any) {
      notify(`Recorder: ${e.message}`, "error");
    }
  };

  const snapshot = async () => {
    try {
      const res = await fetch(api.snapshotUrl());
      if (!res.ok) throw new Error("snapshot unavailable");
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `snapshot_${Date.now()}.jpg`;
      a.click();
      URL.revokeObjectURL(url);
      notify("Snapshot saved", "success");
    } catch (e: any) {
      notify(`Snapshot failed: ${e.message}`, "error");
    }
  };

  const nudgeGimbal = async (dPan: number, dTilt: number) => {
    const pan = (gimbal?.pan_deg ?? 0) + dPan;
    const tilt = Math.max(-90, Math.min(0, (gimbal?.tilt_deg ?? -90) + dTilt));
    try {
      const next = await api.setGimbal(pan, tilt);
      setGimbal(next);
      if (!next.available) {
        notify("Servo not reachable — check Pixhawk gimbal/mount output", "warning");
      }
    } catch (e: any) {
      notify(`Gimbal: ${e.message}`, "error");
    }
  };

  const runAnalysis = async () => {
    setAnalyzing(true);
    try {
      const res = await api.analyzeDisease(false);
      setAnalysis(res);
      if (res.status === "OK") notify(`Detected: ${res.disease} (${((res.confidence || 0) * 100).toFixed(0)}%)`, "success");
      else notify(res.note || res.status, "warning");
    } catch (e: any) {
      setAnalysis({ status: "ERROR", note: e.message });
      notify(`Analysis failed: ${e.message}`, "error");
    } finally {
      setAnalyzing(false);
    }
  };

  const live = cam?.available ?? false;
  const recording = cam?.recording ?? false;
  const precisionActive = precision?.active ?? false;

  // Continuous crop scan: re-analyze the live frame so the affected zones and
  // their status stay current. One request in flight at a time, and the last
  // good result is kept if a scan fails transiently.
  useEffect(() => {
    if (!autoScan || !live) return;
    let alive = true;
    const run = async () => {
      if (scanBusy.current) return;
      scanBusy.current = true;
      setScanning(true);
      try {
        const res = await api.analyzeDisease(false);
        if (alive) setLiveScan(res);
      } catch {
        /* keep the previous overlay rather than blanking the screen */
      } finally {
        scanBusy.current = false;
        if (alive) setScanning(false);
      }
    };
    run();
    const id = setInterval(run, 4000);
    return () => {
      alive = false;
      clearInterval(id);
    };
  }, [autoScan, live]);

  const tiles = liveScan?.tiles ?? [];
  const frameW = liveScan?.image_quality?.metrics?.width || cam?.width || 0;
  const frameH = liveScan?.image_quality?.metrics?.height || cam?.height || 0;
  const scale =
    frameW > 0 && frameH > 0 && view.w > 0 && view.h > 0
      ? Math.min(view.w / frameW, view.h / frameH)
      : 0;
  const offX = (view.w - frameW * scale) / 2;
  const offY = (view.h - frameH * scale) / 2;

  // Labelled boxes for the overlay.
  //
  // A classifier tile is 224x224 pixels, so drawing the tile rectangle as
  // the "bounding box" puts a huge box over a quarter of the frame instead
  // of around the lesion. So a tile that produced a pixel-level region is
  // drawn as one tight box per region; only a tile with no region at all
  // falls back to the tile rectangle.
  const labelled = useMemo(() => {
    const out: LabelledBox[] = [];
    const boxes = liveScan?.disease_boxes ?? [];
    const regions = liveScan?.affected_areas ?? [];
    const claimed = new Set<number>();
    // Which scan tile produced a finding, so the grid can highlight exactly
    // the tiles the boxes belong to.
    const tileMarks = new Map<string, "diseased" | "unclear">();

    boxes.forEach((b, bi) => {
      const inside = regions.filter((r, ri) => {
        const cx = r.x + r.w / 2;
        const cy = r.y + r.h / 2;
        return (
          cx >= b.x && cx < b.x + b.w && cy >= b.y && cy < b.y + b.h
        );
      });
      const tileKey = `${b.x}:${b.y}`;
      const mark = b.reliable ? "diseased" : "unclear";
      inside.forEach((r, ri) => {
        claimed.add(ri);
        out.push({
          key: `r${bi}-${ri}`,
          x: r.x,
          y: r.y,
          w: r.w,
          h: r.h,
          label: r.label || b.label,
          reliable: b.reliable && r.reliable !== false,
          fill: REGION_FILL[r.color] || REGION_FILL.mixed,
        });
        if (tileMarks.get(tileKey) !== "diseased") tileMarks.set(tileKey, mark);
      });
      if (!inside.length) {
        // Unlocalised finding: the classifier saw something but could not
        // point at it. That only earns a box when it was confident - a weak
        // guess would put a huge rectangle over a quarter of the frame.
        if (b.reliable) {
          out.push({
            key: `t${bi}`,
            x: b.x,
            y: b.y,
            w: b.w,
            h: b.h,
            label: b.label,
            reliable: b.reliable,
            fill: REGION_FILL.yellow,
          });
          tileMarks.set(tileKey, "diseased");
        } else {
          tileMarks.set(tileKey, "unclear");
        }
      }
    });

    // A region that fell outside every reported tile still deserves a box.
    regions.forEach((r, ri) => {
      if (claimed.has(ri)) return;
      out.push({
        key: `x${ri}`,
        x: r.x,
        y: r.y,
        w: r.w,
        h: r.h,
        label: r.label || "Affected region",
        reliable: r.reliable !== false,
        fill: REGION_FILL[r.color] || REGION_FILL.mixed,
      });
    });

    return { boxes: out.slice(0, 16), tileMarks };
  }, [liveScan]);

  const labelledBoxes = labelled.boxes;
  const tileMarks = labelled.tileMarks;

  const healthyTiles = tiles.filter((t) => tileState(t) === "healthy");

  // The HUD counts what is actually drawn on the feed, so the numbers and
  // the boxes can never disagree.
  const confirmedBoxes = labelledBoxes.filter((b) => b.reliable).length;
  const candidateBoxes = labelledBoxes.length - confirmedBoxes;
  const affectedPct =
    frameW > 0 && frameH > 0 && labelledBoxes.length > 0
      ? Math.min(
          100,
          Math.round(
            (labelledBoxes.reduce((sum, b) => sum + b.w * b.h, 0) /
              (frameW * frameH)) *
              100,
          ),
        )
      : 0;

  const topBox = labelledBoxes.find((b) => b.reliable) || labelledBoxes[0];
  const scanOk = liveScan?.status === "OK";
  const scanHealthy =
    scanOk && (liveScan?.healthy || isHealthyName(liveScan?.disease));

  // The status follows what is actually drawn on the feed, so the chip, the
  // HUD and the boxes can never contradict each other.
  const hasFindings = labelledBoxes.length > 0;
  const hasConfirmed = confirmedBoxes > 0;
  const scanTone = !liveScan
    ? "warn"
    : hasFindings
      ? hasConfirmed
        ? "bad"
        : "warn"
      : scanHealthy
        ? "ok"
        : "warn";

  const scanChipText = scanning && !liveScan
    ? "SCANNING"
    : !liveScan
      ? "CROP SCAN"
      : hasFindings
        ? `AFFECTED ${affectedPct}%`
        : scanHealthy
          ? "CROP HEALTHY"
          : "NO AFFECTED AREA";

  return (
    <div ref={shellRef} className={`video-shell ${embedded ? "embedded" : ""}`}>
      {/* Stream */}
      <img
        ref={imgRef}
        key={streamKey}
        className="video-feed"
        src={`${api.streamUrl()}?t=${streamKey}`}
        alt="Live camera feed"
        onError={() => setStreamKey((k) => k + 1)}
      />

      {/* Live affected-area overlay: tight labelled boxes mapped through object-fit */}
      {autoScan && live && scale > 0 && (tiles.length > 0 || labelledBoxes.length > 0) && (
        <div className="tile-overlay" aria-hidden="true">
          {/* Subtle tile grid: highlights only the tiles a box belongs to. */}
          {tiles.map((t, i) => {
            const mark = tileMarks.get(`${t.x}:${t.y}`);
            return (
              <div
                key={`${t.x}:${t.y}:${i}`}
                className={`tile-box ${mark ?? "neutral"}`}
                style={{
                  left: offX + t.x * scale,
                  top: offY + t.y * scale,
                  width: Math.max(1, t.w * scale),
                  height: Math.max(1, t.h * scale),
                }}
              />
            );
          })}

          {/* Labelled bounding boxes, tight around each affected region
              (reference style): yellow = confirmed, red = candidate. */}
          {labelledBoxes.map((b) => {
            const left = offX + b.x * scale;
            const top = offY + b.y * scale;
            const width = Math.max(2, b.w * scale);
            const height = Math.max(2, b.h * scale);
            // The caption sits above the box when there is room, otherwise
            // just inside its top edge - never outside the frame.
            const inside = top < LABEL_H;
            // Keep the caption inside the feed: nudge it left when the box
            // sits near the right edge.
            const tagLeft = Math.min(0, view.w - 3 - labelPixelWidth(b.label) - left);
            return (
              <div
                key={b.key}
                className={`disease-box ${b.reliable ? "confirmed" : "candidate"}${inside ? " tag-inside" : ""}`}
                style={{
                  left,
                  top,
                  width,
                  height,
                  background: b.fill,
                }}
              >
                <span className="disease-tag" style={{ left: tagLeft }}>
                  {b.label}
                </span>
              </div>
            );
          })}
        </div>
      )}

      {/* Top overlay strip */}
      <div className="video-top">
        <div className="chip-row">
          <span className={`chip ${live ? "chip-live" : "chip-off"}`}>
            <span className="pulse-dot" />
            {live ? `LIVE ${cam?.width}×${cam?.height}` : cam?.status === "NOT_STARTED" ? "CAMERA IDLE" : "NO SIGNAL"}
          </span>
          {live && (
            <span className={`chip chip-${scanTone}`} title="Continuous crop disease scan">
              <Scan size={10} className={scanning ? "scan-spin" : undefined} />
              {scanChipText}
            </span>
          )}
          {recording && (
            <span className="chip chip-rec">
              <Circle size={8} fill="#ef4444" /> REC {fmtTimer(cam?.recording_s || 0)}
            </span>
          )}
          <span className="chip">
            GIMBAL {gimbal ? `${gimbal.pan_deg}° / ${gimbal.tilt_deg}°` : "—"}
          </span>
          {!gimbal?.available && gimbal && <span className="chip chip-warn">SERVO OFFLINE</span>}
        </div>

        <div className="chip-row">
          <button
            className={`chip-btn ${autoScan ? "chip-btn-on" : ""}`}
            onClick={() => setAutoScan((v) => !v)}
            title="Toggle the continuous affected-area scan overlay"
          >
            <Scan size={12} />
            Auto
          </button>
          <button className="chip-btn" onClick={runAnalysis} disabled={analyzing} title="Run crop disease analysis on current frame">
            <Scan size={12} />
            {analyzing ? "Analyzing…" : "Analyze"}
          </button>
          <button
            className="chip-btn"
            onClick={takePhotoAndRecord}
            disabled={capturing}
            title="Capture a photo and record the video with it"
          >
            <Camera size={12} />
            {capturing ? "Capturing…" : "Photo + Record"}
          </button>
          {recording && (
            <button className="chip-btn" onClick={stopRecording} title="Stop the video recording">
              <Circle size={9} fill="#ef4444" />
              Stop
            </button>
          )}
          <button className="chip-btn" onClick={snapshot} title="Save a snapshot">
            <Camera size={12} />
          </button>
          <button className="chip-btn" onClick={toggleFs} title={isFs ? "Exit fullscreen" : "Fullscreen"}>
            {isFs ? <Minimize2 size={12} /> : <Maximize2 size={12} />}
          </button>
        </div>
      </div>

      {/* Telemetry footer */}
      {!embedded && (
        <div className="video-bottom">
          <div className="video-telemetry">
            <span><label>ALT</label>{telemetry.relative_alt_m.toFixed(1)} m</span>
            <span><label>SPD</label>{telemetry.ground_speed_mps.toFixed(1)} m/s</span>
            <span><label>HDG</label>{Math.round(telemetry.heading_deg)}°</span>
            <span><label>POS</label>
              {telemetry.lat != null ? `${telemetry.lat.toFixed(5)}, ${telemetry.lon?.toFixed(5)}` : "—"}
            </span>
          </div>
        </div>
      )}

      {/* Pan-tilt pad */}
      {!embedded && (
        <div className="pan-tilt">
          <div className="pan-tilt-title">PAN-TILT</div>
          <div className="pan-tilt-grid">
            <button onClick={() => nudgeGimbal(-15, 0)} title="Pan left"><ChevronLeft size={16} /></button>
            <button onClick={() => nudgeGimbal(0, 15)} title="Tilt up"><ChevronUp size={16} /></button>
            <button onClick={() => nudgeGimbal(0, -15)} title="Tilt down"><ChevronDown size={16} /></button>
            <button onClick={() => nudgeGimbal(15, 0)} title="Pan right"><ChevronRight size={16} /></button>
          </div>
          <button
            className="pan-tilt-center"
            onClick={() => {
              api
                .setGimbal(0, -90)
                .then(setGimbal)
                .catch(() => {});
            }}
            title="Nadir (straight down)"
          >
            <Locate size={11} /> NADIR
          </button>
        </div>
      )}

      {/* Precision landing overlay */}
      {precisionActive && (
        <div className="precision-overlay">
          <div className={`reticle ${precision?.marker_found ? "locked" : ""}`}>
            <Crosshair size={42} />
          </div>
          <div className="precision-label">
            {precision?.phase} · {precision?.marker_found ? `LOCK ${((precision?.offset_x || 0) * 100).toFixed(0)}%` : "SEARCHING PAD"}
            {precision?.fallback ? ` · fallback ${precision.fallback}` : ""}
          </div>
        </div>
      )}

      {/* Charging overlay */}
      {charging && (
        <div className="charging-overlay">
          <Zap size={16} fill="currentColor" />
          WIRELESS CHARGING — docked on landing pad
        </div>
      )}

      {/* Live affected-area status */}
      {autoScan && live && liveScan && (
        <div className={`scan-hud ${scanTone}`}>
          <div className="scan-hud-head">
            <span className={`scan-dot ${scanning ? "busy" : ""}`} />
            <b>LIVE CROP SCAN</b>
            <span className="scan-hud-sub">
              {tiles.length > 0
                ? `${tiles.length} zones`
                : reasonShort(liveScan.error_code || liveScan.status)}
            </span>
          </div>
          {tiles.length > 0 && (
            <>
              {hasFindings ? (
                <>
                  <div className="scan-hud-stats">
                    <span className="bad">{affectedPct}% affected</span>
                    <span>{confirmedBoxes} diseased</span>
                    <span className="warn">{candidateBoxes} unclear</span>
                    <span className="ok">{healthyTiles.length} healthy</span>
                  </div>
                  {topBox && (
                    <div className="scan-hud-best">Top: {topBox.label}</div>
                  )}
                </>
              ) : (
                <div className="scan-hud-best">
                  No affected area found — {tiles.length} zone
                  {tiles.length === 1 ? "" : "s"} scanned
                </div>
              )}
              <div className="scan-legend">
                <span><i className="sw diseased" />Affected</span>
                <span><i className="sw unclear" />Suspected</span>
                <span><i className="sw healthy" />Healthy</span>
              </div>
            </>
          )}
        </div>
      )}

      {/* Disease analysis result */}
      {analysis && (
        <div className={`analysis-card ${analysis.status === "OK" ? "ok" : "muted"}`}>
          <div className="analysis-head">
            <Scan size={12} />
            <span>CROP AI</span>
            <button onClick={() => setAnalysis(null)} title="Dismiss">×</button>
          </div>
          {analysis.status === "OK" ? (
            <>
              <div className="analysis-disease">{analysis.disease}</div>
              <div className="analysis-meta">
                {analysis.crop} · {((analysis.confidence || 0) * 100).toFixed(0)}% confidence
              </div>
              <button
                className="btn btn-sm btn-primary"
                onClick={() => onMarkDisease(analysis.disease || "Anomaly", analysis.confidence || 0.5)}
              >
                Mark zone on map
              </button>
            </>
          ) : (
            <div className="analysis-meta">{analysis.note || analysis.status}</div>
          )}
        </div>
      )}

      {/* Offline slate */}
      {!live && cam !== null && (
        <div className="video-slate">
          <VideoOff size={30} />
          <b>
            {cam?.status === "NOT_STARTED"
              ? "Camera idle"
              : cam?.retrying
                ? "Waiting for camera…"
                : "No camera signal"}
          </b>
          <span>
            {cam?.retrying
              ? "Scanning for a module — the feed starts automatically once one is connected"
              : "Connect a USB/Pi camera to enable live video and recording"}
          </span>
        </div>
      )}
    </div>
  );
};
