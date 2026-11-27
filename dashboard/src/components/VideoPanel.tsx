import React, { useEffect, useRef, useState } from "react";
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
  const diseaseBoxes = liveScan?.disease_boxes ?? [];
  const affectedAreas = liveScan?.affected_areas ?? [];
  const frameW = liveScan?.image_quality?.metrics?.width || cam?.width || 0;
  const frameH = liveScan?.image_quality?.metrics?.height || cam?.height || 0;
  const scale =
    frameW > 0 && frameH > 0 && view.w > 0 && view.h > 0
      ? Math.min(view.w / frameW, view.h / frameH)
      : 0;
  const offX = (view.w - frameW * scale) / 2;
  const offY = (view.h - frameH * scale) / 2;

  const diseasedTiles = tiles.filter((t) => tileState(t) === "diseased");
  const unclearTiles = tiles.filter((t) => tileState(t) === "unclear");
  const healthyTiles = tiles.filter((t) => tileState(t) === "healthy");
  const affectedPct =
    frameW > 0 && frameH > 0
      ? Math.min(
          100,
          Math.round(
            (diseasedTiles.reduce((sum, t) => sum + t.w * t.h, 0) /
              (frameW * frameH)) *
              100,
          ),
        )
      : 0;

  const bestDiseased = [...diseasedTiles].sort((a, b) => b.confidence - a.confidence)[0];
  const scanOk = liveScan?.status === "OK";
  const scanHealthy =
    scanOk && (liveScan?.healthy || isHealthyName(liveScan?.disease));
  
  // Overall status: if ANY diseased tile exists, the crop is affected
  const hasDiseasedTiles = diseasedTiles.length > 0;
  const scanTone = !liveScan
    ? "warn"
    : hasDiseasedTiles
      ? "bad"
      : scanHealthy
        ? "ok"
        : "warn";
  
  const scanChipText = scanning && !liveScan
    ? "SCANNING"
    : !liveScan
      ? "CROP SCAN"
      : hasDiseasedTiles
        ? `AFFECTED ${affectedPct}%`
        : scanHealthy
          ? "CROP HEALTHY"
          : reasonShort(liveScan.error_code || liveScan.status);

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

      {/* Live affected-area overlay: tile boxes mapped through object-fit */}
      {autoScan && live && scale > 0 && (tiles.length > 0 || diseaseBoxes.length > 0 || affectedAreas.length > 0) && (
        <div className="tile-overlay" aria-hidden="true">
          {tiles.map((t, i) => {
            const state = tileState(t);
            return (
              <div
                key={`${t.x}:${t.y}:${i}`}
                className={`tile-box ${state}`}
                style={{
                  left: offX + t.x * scale,
                  top: offY + t.y * scale,
                  width: Math.max(1, t.w * scale),
                  height: Math.max(1, t.h * scale),
                }}
              >
                {state !== "healthy" && t.confidence >= 0.5 && (
                  <span className="tile-tag">
                    {shortLabel(t.class_name)} {Math.round(t.confidence * 100)}%
                  </span>
                )}
              </div>
            );
          })}

          {/* Labelled bounding boxes around diseased tiles (class + score),
              matching the reference detection images. */}
          {diseaseBoxes.map((b, i) => (
            <div
              key={`db-${b.x}:${b.y}:${i}`}
              className={`disease-box ${b.reliable ? "confirmed" : "candidate"}`}
              style={{
                left: offX + b.x * scale,
                top: offY + b.y * scale,
                width: Math.max(1, b.w * scale),
                height: Math.max(1, b.h * scale),
              }}
            >
              <span className="disease-tag">{b.label}</span>
            </div>
          ))}

          {/* Pixel-level affected-area regions (color-segmented within diseased tiles) */}
          {affectedAreas.map((r, i) => {
            const colorMap: Record<string, string> = {
              yellow: "#facc15",
              brown: "#a16207",
              black: "#ef4444",
              mixed: "#22c55e",
            };
            const borderColor = r.reliable === false ? "#ef4444" : colorMap[r.color] || "#22c55e";
            return (
              <div
                key={`aa-${i}`}
                className="affected-box"
                style={{
                  left: offX + r.x * scale,
                  top: offY + r.y * scale,
                  width: Math.max(1, r.w * scale),
                  height: Math.max(1, r.h * scale),
                  border: `2px solid ${borderColor}`,
                  boxShadow: `0 0 8px ${borderColor}`,
                  background: "rgba(0,0,0,0.35)",
                }}
                title={r.label || `${r.color} · ${Math.round(r.confidence * 100)}%`}
              >
                {r.label && <span className="disease-tag">{r.label}</span>}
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
              <div className="scan-hud-stats">
                <span className="bad">{affectedPct}% affected</span>
                <span>{diseasedTiles.length} diseased</span>
                <span className="warn">{unclearTiles.length} unclear</span>
                <span className="ok">{healthyTiles.length} healthy</span>
              </div>
              {bestDiseased && (
                <div className="scan-hud-best">
                  Top: {shortLabel(bestDiseased.class_name)} ·{" "}
                  {Math.round(bestDiseased.confidence * 100)}%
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
