import React, { useEffect, useState } from "react";
import { api } from "../services/api";
import { Detection, TelemetryData } from "../types";
import { Image, MapPin, RefreshCw, Download, Search, Eye, Image as ImageIcon, Folder } from "lucide-react";

const prettyLabel = (name?: string | null) =>
  (name || "")
    .replace(/\(.*?\)/g, "")
    .replace(/___+/g, " ")
    .replace(/\s+/g, " ")
    .trim();

interface DiseaseGalleryProps {
  telemetry: TelemetryData;
}

const IMAGE_EXT = /\.(jpg|jpeg|png|webp)$/i;

export const DiseaseGallery: React.FC<DiseaseGalleryProps> = ({ telemetry }) => {
  const [detections, setDetections] = useState<Detection[]>([]);
  const [loading, setLoading] = useState(false);
  const [search, setSearch] = useState("");
  const [selected, setSelected] = useState<Detection | null>(null);

  const fetch = async () => {
    setLoading(true);
    try {
      const rows = await api.getDetections();
      // Attach a serving URL for detections that have a stored image path.
      const enriched = rows.map((d) => ({
        ...d,
        image_url: d.image ? `/api/detections/${d.id}/image` : undefined,
      }));
      setDetections(enriched);
    } catch {
      /* offline — keep previous */
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetch();
    const id = setInterval(fetch, 15000);
    return () => clearInterval(id);
  }, []);

  const filtered = detections.filter(d => {
    const q = search.toLowerCase();
    return d.disease.toLowerCase().includes(q) ||
           d.crop.toLowerCase().includes(q);
  }).filter(d => !!d.image && IMAGE_EXT.test(d.image));

  const openImage = (det: Detection) => {
    setSelected(det);
  };

  const closeImage = () => setSelected(null);

  const downloadImage = (det: Detection) => {
    if (!det.image) return;
    const url = det.image_url || api.getDetectionImage(det.id);
    const a = document.createElement("a");
    a.href = url;
    a.download = `disease_${det.crop}_${det.disease}.jpg`;
    a.click();
  };

  return (
    <div className="page-scroll">
      <div className="page-head">
        <div>
          <h2>
            <ImageIcon size={22} color="#10b981" />
            Disease Capture Gallery
          </h2>
          <p>Diseased frames auto-captured to the SD card when the model reports a
             reliable verdict. Tap a thumbnail to review the affected area.</p>
        </div>
        <div className="page-actions">
          <input
            type="text"
            placeholder="Search disease / crop…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="form-control"
            style={{ width: 260 }}
          />
          <button className="btn btn-secondary btn-sm" onClick={fetch} disabled={loading}>
            <RefreshCw size={13} className={loading ? "spin" : ""} /> Refresh
          </button>
        </div>
      </div>

      <div className="gallery-grid">
        {filtered.length === 0 ? (
          <div className="empty-state">
            <Folder size={48} style={{ color: "var(--text-dim)", marginBottom: 10 }} />
            <p>No diseased captures yet.</p>
            <p className="muted-text" style={{ fontSize: 0.85 }}>
              Captures appear here automatically when the camera detects a
              diseased leaf and the model verdict is reliable.
            </p>
          </div>
        ) : (
          filtered.map((det) => {
            const imgUrl = det.image_url || det.image || "";
            const isLocal = imgUrl.startsWith("/") || imgUrl.startsWith("data");
            return (
              <div
                key={det.timestamp}
                className="gallery-card"
                onClick={() => openImage(det)}
              >
                <img
                  src={imgUrl}
                  alt={`${det.disease} — ${det.crop}`}
                  className="gallery-thumb"
                  onError={(e) => {
                    (e.target as HTMLImageElement).src = "";
                  }}
                />
                <div className="gallery-info">
                  <div className="gallery-disease" style={{ color: "#f87171", fontWeight: 700 }}>
                    {prettyLabel(det.disease)}
                  </div>
                  <div className="gallery-crop" style={{ fontSize: 0.8, color: "var(--text-muted)" }}>
                    {prettyLabel(det.crop)}
                  </div>
                  <div className="gallery-meta" style={{ display: "flex", gap: 8, fontSize: 0.72, color: "var(--text-dim)", marginTop: 4 }}>
                    <span>{Math.round(det.confidence * 100)}%</span>
                    <span>
                      {new Date(det.timestamp * (det.timestamp < 1e12 ? 1 : 1000)).toLocaleString()}
                    </span>
                    <span>{det.latitude.toFixed(4)}, {det.longitude.toFixed(4)}</span>
                  </div>
                </div>
                <div style={{ position: "absolute", top: 6, right: 6 }}>
                  <Eye size={14} style={{ color: "white", background: "rgba(0,0,0,0.5)", padding: 2, borderRadius: 4 }} />
                </div>
              </div>
            );
          })
        )}
      </div>

      {/* Image detail modal */}
      {selected && (
        <div className="modal-backdrop" onClick={closeImage}>
          <div className="modal-card" style={{ maxWidth: 720, maxHeight: "85vh", display: "flex", flexDirection: "column" }} onClick={(e) => e.stopPropagation()}>
            <div className="modal-header" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", paddingBottom: 12 }}>
              <div>
                <h3 style={{ fontSize: 1.1, fontWeight: 700 }}>{prettyLabel(selected.disease)}</h3>
                <p style={{ fontSize: 0.82, color: "var(--text-muted)" }}>
                  {prettyLabel(selected.crop)} · {Math.round(selected.confidence * 100)}% confidence
                </p>
              </div>
              <button onClick={closeImage} style={{ background: "transparent", border: "none", color: "var(--text-muted)", cursor: "pointer" }}>
                <span style={{ fontSize: 24, lineHeight: 1 }}>✕</span>
              </button>
            </div>

            <div style={{ flex: 1, overflow: "auto", display: "flex", justifyContent: "center", alignItems: "center", padding: "12px 0", background: "#000", borderRadius: "var(--radius-md)" }}>
              <img
                src={selected.image_url || selected.image || ""}
                alt={selected.disease}
                style={{ maxWidth: "100%", maxHeight: "60vh", objectFit: "contain" }}
                onError={(e) => {
                  (e.target as HTMLImageElement).style.display = "none";
                }}
              />
            </div>

            <div className="modal-actions" style={{ padding: "12px 16px", display: "flex", gap: 10, borderTop: "1px solid var(--border-color)" }}>
              <button className="btn btn-secondary btn-sm" onClick={closeImage}>
                Close
              </button>
              <button
                className="btn btn-sm btn-primary"
                onClick={() => downloadImage(selected)}
              >
                <Download size={14} /> Download image
              </button>
              {selected.latitude != null && selected.longitude != null && (
                <button
                  className="btn btn-sm btn-secondary"
                  title="Plot this zone on the map"
                >
                  <MapPin size={14} /> Plot on map
                </button>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
