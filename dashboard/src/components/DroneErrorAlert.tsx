import React, { useEffect, useState } from "react";
import {
  AlertTriangle,
  Info,
  ShieldAlert,
  X,
  Zap,
  RefreshCw,
  Settings,
  Satellite,
  Battery,
  MapPin,
} from "lucide-react";
import { api } from "../services/api";
import { FlightError } from "../types";

const SEVERITY_ICON: Record<string, React.ReactNode> = {
  CRITICAL: <ShieldAlert size={18} strokeWidth={2.5} />,
  ERROR: <AlertTriangle size={18} strokeWidth={2.5} />,
  WARN: <Zap size={18} strokeWidth={2.5} />,
  INFO: <Info size={18} strokeWidth={2.5} />,
};

const SEVERITY_CLASS: Record<string, string> = {
  CRITICAL: "bg-red-500/90 text-white",
  ERROR: "bg-red-600/90 text-white",
  WARN: "bg-amber-500/90 text-white",
  INFO: "bg-blue-500/90 text-white",
};

const ICON_BY_CODE: Record<string, React.ReactNode> = {
  PREARM_GPS_BAD_FIX: <Satellite size={16} />,
  PREARM_COMPASS: <Settings size={16} />,
  PREARM_EKF_YAW: <Settings size={16} />,
  PREARM_AHRS_ALIGN: <Settings size={16} />,
  PREARM_BARO_UNHEALTHY: <Settings size={16} />,
  PREARM_GCS_FAILSAFE: <Zap size={16} />,
  PREARM_FENCE_POSITION: <MapPin size={16} />,
  PREARM_SAFETY_SWITCH: <Settings size={16} />,
  BATTERY_FAILSAFE: <Battery size={16} />,
  BATTERY_LOW: <Battery size={16} />,
  RC_FAILSAFE: <Settings size={16} />,
  MODE_FAILSAFE: <Settings size={16} />,
  EKF_ERROR: <Settings size={16} />,
  HIGH_VIBRATION: <Settings size={16} />,
  STATUSTEXT_UNKNOWN: <AlertTriangle size={16} />,
};

interface DroneErrorAlertProps {
  autoDismiss?: boolean;
}

export const DroneErrorAlert: React.FC<DroneErrorAlertProps> = ({
  autoDismiss = false,
}) => {
  const [errors, setErrors] = useState<FlightError[]>([]);
  const [firmwareName, setFirmwareName] = useState<string>("");
  const [loading, setLoading] = useState(false);
  const [dismissed, setDismissed] = useState<Set<string>>(new Set());

  useEffect(() => {
    let alive = true;
    const tick = async () => {
      try {
        setLoading(true);
        const res = await api.getDroneErrors();
        if (alive) {
          setErrors(res.errors);
          setFirmwareName(res.firmware_name || "Unknown");
        }
      } catch {
        /* offline — keep previous */
      } finally {
        if (alive) setLoading(false);
      }
    };
    tick();
    const id = setInterval(tick, 3000);
    return () => {
      alive = false;
      clearInterval(id);
    };
  }, []);

  const activeErrors = errors.filter((e) => !dismissed.has(e.code));

  const dismiss = (code: string) => {
    setDismissed((prev) => new Set([...prev, code]));
  };

  const dismissAll = () => {
    setDismissed(
      new Set([...dismissed, ...activeErrors.map((e) => e.code)]),
    );
  };

  const severityRank: Record<string, number> = {
    CRITICAL: 3,
    ERROR: 2,
    WARN: 1,
    INFO: 0,
  };

  const sorted = [...activeErrors].sort(
    (a, b) => (severityRank[b.severity] || 0) - (severityRank[a.severity] || 0),
  );

  if (sorted.length === 0) return null;

  const top = sorted[0];
  const hasCritical = sorted.some((e) => e.severity === "CRITICAL");
  const hasError = sorted.some((e) => e.severity === "ERROR");

  return (
    <div
      className={`fixed top-4 left-4 right-4 z-50 pointer-events-auto ${
        hasCritical
          ? "animate-pulse"
          : ""
      }`}
    >
      <div
        className={`${
          SEVERITY_CLASS[top.severity] || SEVERITY_CLASS.WARN
        } rounded-xl px-4 py-3 shadow-2xl border border-white/10 backdrop-blur-sm flex flex-col sm:flex-row sm:items-start sm:justify-between gap-3`}
      >
        <div className="flex items-start gap-3 sm:items-center">
          <div
            className={`w-8 h-8 rounded-full flex items-center justify-center ${
              hasCritical ? "bg-red-500/20" : "bg-white/10"
            } border border-white/20`}
          >
            {ICON_BY_CODE[top.code] || SEVERITY_ICON[top.severity]}
          </div>
          <div className="flex flex-col min-w-0 sm:min-w-0">
            <div className="flex items-center gap-2">
              <span
                className={`text-xs font-bold tracking-wide uppercase ${
                  SEVERITY_CLASS[top.severity] || SEVERITY_CLASS.WARN
                }`}
              >
                {top.severity}
              </span>
              {top.firmware !== null && (
                <span className="text-xs text-white/70 ml-1">
                  [{top.source || firmwareName}]
                </span>
              )}
            </div>
            <h3 className="text-sm font-semibold text-white leading-tight">
              {top.code.replace(/_/g, " ")}
            </h3>
            <p className="text-xs text-white/90 mt-0.5">
              {top.message}
            </p>
          </div>
        </div>

        <div className="flex sm:flex-col sm:items-start gap-2 w-full sm:w-auto">
          <button
            onClick={() => dismiss(top.code)}
            className="text-xs text-white/80 hover:text-white underline decoration-white/30 hover:decoration-white transition-colors px-2 py-1"
          >
            <X size={14} /> Dismiss
          </button>
          {sorted.length > 1 && (
            <button
              onClick={dismissAll}
              className="text-xs text-white/80 hover:text-white underline decoration-white/30 hover:decoration-white transition-colors px-2 py-1"
            >
              Dismiss all ({sorted.length})
            </button>
          )}
        </div>
      </div>

      {/* Expansion panel with remediation for the top error */}
      <div
        className={`mt-3 rounded-xl bg-black/40 border border-white/10 px-4 py-3 ${
          hasCritical ? "border-red-500/30" : ""
        }`}
      >
        <div className="flex items-start gap-2 mb-2">
          <ShieldAlert size={16} strokeWidth={2} className="text-amber-400 flex-shrink-0 mt-0.5" />
          <span className="text-sm font-semibold text-white">
            How to resolve
          </span>
        </div>
        <ul className="list-disc list-inside text-xs text-white/80 space-y-1">
          {top.remediation.map((step, i) => (
            <li key={i}>{step}</li>
          ))}
        </ul>
        <p className="text-xs text-white/60 mt-2">
          {sorted.length > 1
            ? `Plus ${sorted.length - 1} more error(s). Dismiss to see the next.`
            : ""}
        </p>
      </div>
    </div>
  );
};
