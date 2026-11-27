export interface TelemetryData {
  connected: boolean;
  armed: boolean;
  mode: string;
  lat: number | null;
  lon: number | null;
  alt_m: number;
  relative_alt_m: number;
  ground_speed_mps: number;
  heading_deg: number;
  battery_voltage_v: number;
  battery_current_a?: number;
  battery_remaining_pct: number;
  gps_fix: number;
  satellites: number;
  hdop: number;
  roll_deg: number;
  pitch_deg: number;
  yaw_deg?: number;
  accel_x?: number;
  accel_y?: number;
  accel_z?: number;
  alt_baro_m?: number;
  fsm_state?: string;
  rc_connected?: boolean;
  rc_age_s?: number;
  rc_rssi?: number;
  rc_channels?: number;
  updated_at?: number;
}

export interface PreflightReport {
  ready: boolean;
  checks?: Record<string, string>;
  issues: string[];
  /** Checks that are not PASS on the critical set, keyed by name. */
  blocking?: Record<string, string>;
  [key: string]: any;
}

export interface HealthReport {
  environment: string;
  fsm: string;
  status: string;
  checks: Record<string, string>;
  /** Companion-computer (Raspberry Pi) measurements behind the pi_* checks. */
  pi?: {
    cpu_pct: number;
    ram_pct: number;
    disk_free_pct: number;
    temp_c: number;
    /** Under-voltage right now: the 5 V rail cannot supply the Pi's peak current. */
    undervoltage?: boolean | null;
    /** Under-voltage happened at some point since this boot. */
    undervoltage_since_boot?: boolean | null;
    /** The clock has been throttled at some point since this boot. */
    throttled_since_boot?: boolean | null;
  };
}

export interface CameraStatus {
  status: string;
  available: boolean;
  /** True while the capture thread is polling for a camera to appear. */
  retrying?: boolean;
  reconnects?: number;
  width: number;
  height: number;
  fps: number;
  frame_age_s: number | null;
  recording: boolean;
  recording_path: string | null;
  recording_s: number;
  frames_written: number;
}

export interface GimbalStatus {
  pan_deg: number;
  tilt_deg: number;
  pan_min: number;
  pan_max: number;
  tilt_min: number;
  tilt_max: number;
  control: string;
  available: boolean;
  last_error: string | null;
}

export interface ChargingStatus {
  docked: boolean;
  charging: boolean;
  auto_charge_on_landing: boolean;
  source: string;
  voltage_v: number | null;
  battery_pct: number | null;
  voltage_trend_mv: number | null;
  samples: number;
  pad_id: string;
}

export interface ObstacleStatus {
  enabled: boolean;
  available: boolean;
  sensor_status: string;
  state: string;
  distances_m: Record<string, number | null>;
  min_distance_m: number | null;
  thresholds_m: { warning: number; critical: number; emergency: number };
}

export interface PrecisionLandingStatus {
  active: boolean;
  phase: string;
  marker_found: boolean;
  offset_x: number | null;
  offset_y: number | null;
  confidence: number;
  decision: string | null;
  altitude_m: number | null;
  fallback: string | null;
  message: string;
}

export interface BehaviourRules {
  survey_altitude_m: number;
  cruise_speed_mps: number;
  overlap_pct: number;
  rth_altitude_m: number;
  rth_battery_reserve_pct: number;
  obstacle_brake_distance_m: number;
  auto_charge_on_landing: boolean;
  auto_nadir_lock: boolean;
  geofence_enabled: boolean;
  landing_pad_id: string;
}

export interface MissionWaypoint {
  lat: number;
  lon: number;
  alt: number;
  command?: number;
  hold_s?: number;
}

export interface Mission {
  id: string;
  name: string;
  waypoints?: MissionWaypoint[];
  takeoff?: { altitude_m: number };
}

/** Live mission supervision state reported by the companion computer. */
export interface MissionStatus {
  phase:
    | "IDLE"
    | "VALIDATING"
    | "UPLOADING"
    | "EXECUTING"
    | "PAUSED"
    | "ABORTING"
    | "COMPLETE"
    | "FAILED";
  mission_id: string | null;
  name: string | null;
  total: number;
  done: number;
  current_seq: number;
  error: string | null;
  started_at: number | null;
  finished_at: number | null;
  active: boolean;
  elapsed_s: number | null;
}

/** Farm flight modes offered by the companion computer. */
export interface ModesStatus {
  current: string;
  armed: boolean;
  survey_altitude_m: number;
  cruise_speed_mps: number;
  rth_altitude_m: number;
  rth_battery_reserve_pct: number;
  obstacle_brake_distance_m: number;
  available: string[];
}

export interface ModeResult {
  status: string;
  mode: string;
  px4_mode?: string;
  altitude_m?: number;
  error?: string;
  applied?: { [key: string]: unknown }[];
}

/** MAVLink link diagnostic snapshot. */
export interface MavlinkDiag {
  device: string | null;
  connection_string: string;
  baud: number;
  known_bauds: number[];
  connected: boolean;
  link_age_s: number | null;
  last_heartbeat_age_s: number | null;
  autopilot: number | null;
  autopilot_name: string;
  probe_blocked_until: number;
  px4_status_count: number;
  recent_px4_status: string[];
  error_count: number;
  active_errors: FlightError[];
}

/** A parsed flight-controller error with remediation guidance. */
export interface FlightError {
  code: string;
  message: string;
  severity: "INFO" | "WARN" | "ERROR" | "CRITICAL";
  source: string;
  firmware: number | null;
  fixable: boolean;
  remediation: string[];
  first_seen: number;
  last_seen: number;
  count: number;
  age_s: number;
}

/** Drone errors response. */
export interface DroneErrors {
  errors: FlightError[];
  firmware: number | null;
  firmware_name: string;
}

/** In-flight failsafe assessment. */
export interface FailsafeReport {
  airborne: boolean;
  armed: boolean;
  battery_pct: number;
  connected: boolean;
  gps_fix: number;
  ekf_ok: boolean;
  ekf_issues: string[];
  advice: string[];
}

export interface FailsafeStatus {
  report: FailsafeReport | null;
  battery_pct: number;
  armed: boolean;
  thresholds: { rtl_battery_percent: number; land_battery_percent: number };
}

/** Forward-camera hazard result (reporting only, never a control input). */
export interface HazardInfo {
  hazard: boolean;
  clear?: boolean;
  kind?: string | null;
  confidence?: number;
  box?: number[] | null;
  motion?: number;
  reason?: string;
}

export interface Boundary {
  id: string;
  name: string;
  area_m2: number;
  perimeter_m?: number;
  geojson: any;
}

export interface Detection {
  id: number;
  crop: string;
  disease: string;
  confidence: number;
  latitude: number;
  longitude: number;
  timestamp: number;
  image?: string;
  image_url?: string;
}

export interface LogEntry {
  ts: number;
  level: "INFO" | "WARNING" | "ERROR" | "CRITICAL";
  component: string;
  event: string;
  data?: any;
}

export interface DiseaseTile {
  class_name: string;
  confidence: number;
  reliable: boolean;
  healthy?: boolean;
  reason?: string | null;
  x: number;
  y: number;
  w: number;
  h: number;
}

export interface AffectedArea {
  x: number;
  y: number;
  w: number;
  h: number;
  confidence: number;
  color: "yellow" | "brown" | "black" | "mixed";
  /** Class the classifier assigned to the tile this region came from. */
  class_name?: string | null;
  /** Classifier score for the tile (0..1). */
  score?: number | null;
  /** Caption to draw on the box, e.g. "Coffee leaf blight Score 0.871". */
  label?: string | null;
  /** True when the classifier's score passed the reporting threshold. */
  reliable?: boolean;
}

/** A labelled bounding box around a diseased tile, as drawn on the frame. */
export interface DiseaseBox {
  x: number;
  y: number;
  w: number;
  h: number;
  class_name: string;
  score: number;
  label: string;
  reliable: boolean;
  color: "yellow" | "mixed";
}

export interface DiseaseAnalysis {
  status: string;
  crop?: string | null;
  disease?: string | null;
  confidence?: number;
  marked?: boolean;
  note?: string;
  detail?: string;
  // Tiled scan (live overlay)
  tiles?: DiseaseTile[];
  tile_count?: number;
  healthy?: boolean;
  class_name?: string;
  // Production pipeline additions
  success?: boolean;
  error_code?: string;
  message?: string;
  suggestion?: string;
  confidence_level?: "HIGH" | "MEDIUM" | "LOW" | "NONE";
  reliable?: boolean;
  label?: string;
  /** Closest class the model chose, set when the verdict is "Unknown" because
   *  the score fell below the threshold. Raw model label, e.g.
   *  "Tomato___Late blight". */
  top_label?: string | null;
  source?: "camera" | "upload";
  mark_skipped_reason?: string;
  image_quality?: {
    valid: boolean;
    skipped?: boolean;
    error_code?: string;
    metrics?: {
      brightness?: number;
      contrast_std?: number;
      blur_score?: number;
      width?: number;
      height?: number;
    };
  };
  model?: { name?: string | null; version?: string | null };
  timing?: {
    preprocess_ms?: number;
    inference_ms?: number;
    postprocess_ms?: number;
    total_ms?: number;
  };
  /** Pixel-level affected regions within diseased tiles (leaf-level marking). */
  affected_areas?: AffectedArea[];
  /** Labelled bounding boxes around diseased tiles (class + score). */
  disease_boxes?: DiseaseBox[];
  /** True when /api/disease/overlay can return a mask PNG for this frame. */
  affected_overlay_available?: boolean;
  /** Absolute path of the stored capture on the SD card (if auto-stored). */
  image_stored?: string | null;
}

export interface DiseaseModelStatus {
  status: string;
  enabled?: boolean;
  model_path?: string | null;
  model_name?: string | null;
  format?: string | null;
  runtime?: string | null;
  name?: string | null;
  path?: string;
  input?: string;
  input_size?: number[];
  input_width?: number;
  input_height?: number;
  layout?: string;
  output?: string;
  labels?: number;
  label_list?: string[];
  num_classes?: number | null;
  model_version?: string | null;
  size_bytes?: number;
  modified_at?: number;
  producer?: string;
  detail?: string;
  load_error?: string | null;
  supported_formats?: string[];
  uploaded?: { name: string; bytes: number; kind?: string };
  confidence_thresholds?: { high: number; medium: number; reliable_min: number; store_min: number };
  image_quality_thresholds?: {
    min_brightness: number;
    max_brightness: number;
    min_blur_score: number;
    min_width: number;
    min_height: number;
    min_contrast_std: number;
    require_labels: boolean;
    skip_check: boolean;
  };
  available_models?: Array<{
    name: string;
    size_bytes: number;
    modified_at: number;
    format: string;
    has_labels: boolean;
  }>;
  validation?: {
    valid?: boolean;
    code?: string;
    num_classes?: number;
    labels_match?: boolean | null;
    errors?: string[];
    warnings?: string[];
    test_inference?: string;
    replaced?: boolean;
  };
}
