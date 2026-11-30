"""FastAPI app: health, drone, missions, boundaries, survey, detections. Dangerous endpoints gated."""
from __future__ import annotations

import logging
import time
import uuid
from pathlib import Path

from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, StreamingResponse

from .schemas import BoundaryCreate, MissionCreate, SurveyReq, TakeoffReq

log = logging.getLogger("drone.api.server")

# Label files may ride along with a model as `<model>.onnx.txt` and are stripped
# to the model name when checking that a model already exists.
LABEL_SUFFIXES = (".txt", ".json", ".labels")

# Upload ceiling, matching the standalone AI module's limit.
MAX_UPLOAD_BYTES = 512 * 1024 * 1024

# Last annotated disease frame, kept so /api/disease/overlay can serve the
# marked-up image (labelled bounding boxes) that matches the last analysis
# instead of re-scanning the live frame and inventing boxes for it.
_OVERLAY_CACHE: dict = {"png": None, "at": 0.0, "label": None}


def _strip_label_suffix(name: str) -> str:
    """`model.onnx.txt` -> `model.onnx` (labels attach to the model by name)."""
    for suf in LABEL_SUFFIXES:
        if name.lower().endswith(suf):
            return name[: -len(suf)]
    return name


def _crop_ai_undecodable(image_path):
    """Standard response when an uploaded file is not a decodable image."""
    return {
        "success": False,
        "status": "IMAGE_INVALID",
        "error_code": "IMAGE_INVALID",
        "message": "Uploaded file could not be decoded as an image.",
        "suggestion": "Upload a JPEG or PNG captured from the camera.",
        "crop": None, "disease": None, "confidence": 0.0,
        "confidence_level": "NONE", "reliable": False,
        "image_quality": {"valid": False, "metrics": {}},
        "model": {"name": None, "version": None},
        "timing": {"preprocess_ms": 0, "inference_ms": 0,
                   "postprocess_ms": 0, "total_ms": 0},
        "image_path": image_path,
    }


def _persist_disease_config(drone_app, model_path: str) -> None:
    """Write the adopted model path back to the active config file."""
    import os
    import re

    path = os.environ.get("DRONE_CONFIG_PATH", "").strip()
    if not path:
        return
    try:
        p = Path(path)
        if not p.is_file():
            return
        text = p.read_text(encoding="utf-8")
        block = re.search(r"(?m)^disease_detection:\s*\n(?:\s+.*\n)*", text)
        if not block:
            return
        body = block.group(0)
        new_body = body
        if re.search(r"(?m)^\s*model_path:", body):
            new_body = re.sub(r"(?m)^(\s*model_path:).*$", rf'\1 "{model_path}"', body)
        else:
            new_body = body.rstrip("\n") + f'\n  model_path: "{model_path}"\n'
        if re.search(r"(?m)^\s*enabled:", new_body):
            new_body = re.sub(r"(?m)^(\s*enabled:).*$", r"\1 true", new_body)
        else:
            new_body = new_body.rstrip("\n") + "\n  enabled: true\n"
        p.write_text(text.replace(body, new_body), encoding="utf-8")
        log.info("persisted disease model path to %s", p)
    except Exception as e:
        log.warning("could not persist disease config: %s", e)

def create_app(drone_app) -> FastAPI:
    app = FastAPI(title="AgriDrone API", version="0.1.0")

    app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

    async def guard(x_token: str | None = Header(default=None)):
        import os
        secret = os.environ.get("API_SECRET_KEY", "")
        if secret and x_token != secret:
            # allow open in dev when no secret configured? require if set
            if secret and secret != "change-me-generate-strong-secret":
                raise HTTPException(403, "forbidden")
        return True

    @app.get("/api/health")
    async def health():
        from ..mavlink.health import evaluate
        from ..telemetry.metrics import pi_stats
        snap = drone_app.tstore.snap
        stats = pi_stats()
        # The dashboard renders the companion computer's CPU, temperature and
        # disk from this response, so the numbers themselves have to travel
        # with the PASS/FAIL checks - a check without the value behind it
        # shows up as "Companion stats unavailable".
        return {"environment": drone_app.cfg.environment, "fsm": drone_app.fsm.state.value,
                "pi": stats,
                **evaluate(snap, drone_app.cfg.safety, stats,
                           drone_app.cfg.mavlink.heartbeat_timeout_s)}

    @app.get("/api/drone/status")
    async def status():
        s = drone_app.tstore.snap.to_dict(); s["fsm_state"] = drone_app.fsm.state.value
        return s
    @app.get("/api/drone/telemetry")
    async def telem(): return drone_app.tstore.snap.to_dict()

    @app.get("/api/drone/preflight")
    async def preflight():
        from ..safety.flight_safety import preflight_check
        return preflight_check(drone_app)
    @app.get("/api/safety/failsafe")
    async def failsafe_status():
        """Current failsafe assessment from the supervisor loop."""
        return {
            "report": drone_app.failsafe.last_report,
            "battery_pct": getattr(drone_app.tstore.snap, "battery_remaining_pct", -1),
            "armed": bool(getattr(drone_app.tstore.snap, "armed", False)),
            "thresholds": {
                "rtl_battery_percent": drone_app.cfg.safety.rtl_battery_percent,
                "land_battery_percent": drone_app.cfg.safety.land_battery_percent,
            },
        }

    @app.get("/api/drone/param")
    async def get_param(name: str):
        import asyncio

        from ..mavlink import parameters as P
        val = await asyncio.to_thread(P.read_param, drone_app.conn, name)
        if val is None: raise HTTPException(404, f"parameter {name} not found")
        return {"name": name, "value": val}

    @app.post("/api/drone/arm")
    async def arm(_=Depends(guard)):
        import asyncio
        import logging
        import time

        from ..mavlink import commands as C
        from ..safety.flight_safety import preflight_check
        log = logging.getLogger("drone.api.arm")
        snap = drone_app.tstore.snap
        pf = preflight_check(drone_app)
        fails = [f"{k}: {v}" for k, v in pf["checks"].items() if v in ("FAIL", "CRITICAL")]
        ok, why = await asyncio.to_thread(C.arm, drone_app.conn)
        if not ok:
            parts = [f"arm failed: {why}", f"mode={snap.mode}", f"fsm={drone_app.fsm.state.value}"]
            if fails:
                parts.append("preflight fail: " + ", ".join(fails))
            if snap.sensor_issues:
                parts.append("unhealthy sensors: " + ", ".join(snap.sensor_issues))
            px4 = C._recent_px4_text(drone_app.conn, time.time() - 10)
            if px4:
                parts.append(f"px4 says: {px4}")
            detail = " | ".join(parts)
            log.error(f"ARM DENIED — {detail}")
            raise HTTPException(400, detail)
        log.info(f"ARM ACCEPTED — mode={snap.mode}")
        return {"armed": True}

    @app.post("/api/drone/disarm")
    async def disarm(_=Depends(guard)):
        import asyncio
        import logging

        from ..core.state import FlightState
        from ..mavlink import commands as C
        log = logging.getLogger("drone.api.arm")
        ok, why = await asyncio.to_thread(C.disarm, drone_app.conn)
        if not ok:
            log.error(f"DISARM DENIED — {why}")
            raise HTTPException(400, f"disarm failed: {why}")
        drone_app.fsm.force(FlightState.DISARMED, "disarmed via API")
        return {"armed": False}

    @app.post("/api/drone/takeoff")
    async def takeoff(r: TakeoffReq, _=Depends(guard)):
        from ..autonomy.flight_manager import FlightManager
        try: return await FlightManager(drone_app).takeoff(r.altitude_m)
        except Exception as e: raise HTTPException(400, str(e))

    @app.post("/api/drone/rtl")
    async def rtl(_=Depends(guard)):
        from ..autonomy.flight_manager import FlightManager
        return await FlightManager(drone_app).rtl()
    @app.post("/api/drone/land")
    async def land(_=Depends(guard)):
        from ..autonomy.flight_manager import FlightManager
        return await FlightManager(drone_app).land()

    # ------------------------------------------------------------- precision landing
    @app.post("/api/drone/precision-landing")
    async def precision_land(_=Depends(guard)):
        from ..runtime import get_services
        svc = get_services(drone_app)
        svc.start()
        try:
            return await svc.precision.start(drone_app, svc.camera)
        except RuntimeError as e:
            raise HTTPException(409, str(e))
        except Exception as e:
            raise HTTPException(400, str(e))

    @app.get("/api/drone/precision-landing")
    async def precision_land_status():
        from ..runtime import get_services
        return get_services(drone_app).precision.get()

    # ------------------------------------------------------------- mavlink diag
    @app.get("/api/drone/mavlink-diag")
    async def mavlink_diag():
        """MAVLink link diagnostics: baud rate, link age, recent FC status text."""
        return drone_app.conn.diagnostics()

    @app.get("/api/drone/errors")
    async def drone_errors():
        """Current flight-controller errors with remediation guidance.

        Returns errors parsed from STATUSTEXT / prearm messages for both
        ArduPilot and PX4, each with a "how to fix" list.
        """
        return {"errors": drone_app.conn.errors.snapshot(),
                "firmware": drone_app.conn.autopilot,
                "firmware_name": drone_app.conn._autopilot_name()}

    # ------------------------------------------------------------------- gimbal
    @app.get("/api/drone/gimbal")
    async def get_gimbal():
        from ..runtime import get_services
        return get_services(drone_app).gimbal.status()

    @app.post("/api/drone/gimbal")
    async def set_gimbal(payload: dict, _=Depends(guard)):
        from ..runtime import get_services
        svc = get_services(drone_app)
        pan = payload.get("pan_deg", payload.get("pan"))
        tilt = payload.get("tilt_deg", payload.get("tilt"))
        if pan is None and tilt is None:
            raise HTTPException(422, "pan_deg or tilt_deg required")
        return svc.gimbal.set(pan, tilt, drone_app.conn)

    # ----------------------------------------------------------------- charging
    @app.get("/api/drone/charging")
    async def charging_status():
        from ..runtime import get_services
        return get_services(drone_app).charging.status(drone_app)

    # ---------------------------------------------------------------- obstacles
    @app.get("/api/drone/obstacles")
    async def obstacles_status():
        from ..runtime import get_services
        return get_services(drone_app).proximity.status(drone_app.tstore.snap)

    # ------------------------------------------------------------------- camera
    @app.get("/api/camera/status")
    async def camera_status():
        from ..runtime import get_services
        svc = get_services(drone_app)
        return svc.camera.status()

    @app.get("/api/camera/snapshot")
    async def camera_snapshot():
        import asyncio

        from ..runtime import get_services
        svc = get_services(drone_app)
        svc.start()
        # snapshot() waits for the capture thread and can block for seconds
        # when the sensor stalls. Running it in a worker thread keeps one
        # stuck camera from freezing every other endpoint (and the MJPEG
        # stream) on the event loop.
        jpeg = await asyncio.to_thread(svc.camera.snapshot)
        if not jpeg:
            raise HTTPException(503, "CAMERA_UNAVAILABLE")
        return Response(content=jpeg, media_type="image/jpeg")

    @app.get("/api/camera/stream")
    async def camera_stream():
        from ..runtime import get_services
        svc = get_services(drone_app)
        svc.start()

        def gen():
            boundary = b"--frame\r\nContent-Type: image/jpeg\r\n\r\n"
            for jpeg in svc.camera.mjpeg():
                yield boundary + jpeg + b"\r\n"

        return StreamingResponse(
            gen(),
            media_type="multipart/x-mixed-replace; boundary=frame",
            headers={"Cache-Control": "no-store, no-cache, must-revalidate", "Pragma": "no-cache"},
        )

    @app.post("/api/camera/record")
    async def camera_record(payload: dict, _=Depends(guard)):
        from ..runtime import get_services
        svc = get_services(drone_app)
        svc.start()
        action = (payload or {}).get("action", "toggle")
        st = svc.camera.status()
        if action == "start" or (action == "toggle" and not st["recording"]):
            return svc.camera.start_recording()
        if action == "stop" or action == "toggle":
            return svc.camera.stop_recording()
        raise HTTPException(422, "action must be start|stop|toggle")

    # ------------------------------------------------------------- flight mode
    @app.post("/api/drone/mode")
    async def set_mode(payload: dict, _=Depends(guard)):
        import asyncio

        from ..mavlink import commands as C
        mode = (payload or {}).get("mode", "").upper()
        if not mode:
            raise HTTPException(422, "mode required")
        ok = await asyncio.to_thread(C.set_mode, drone_app.conn, mode)
        if not ok:
            raise HTTPException(400, f"could not set mode {mode} (link down or unknown mode)")
        drone_app.db.log_event("INFO", "api", "MODE_SET", {"mode": mode})
        return {"mode": mode}

    # --------------------------------------------------- farm flight modes
    @app.get("/api/modes")
    async def list_modes(): return drone_app.modes.status()
    @app.post("/api/modes/{mode}")
    async def enter_mode(mode: str, payload: dict | None = None, _=Depends(guard)):
        """Enter a farm flight mode (SURVEY, MONITOR, MAPPING, RTL).

        These wrap the raw PX4 mode change with the sequencing the mode needs:
        RTL altitude is pushed to the flight controller first and the vehicle is
        taken to its working altitude.
        """
        payload = payload or {}
        try:
            result = await drone_app.modes.enter(mode, payload.get("altitude_m"))
        except ValueError as e:
            raise HTTPException(404, str(e))
        except Exception as e:
            raise HTTPException(500, str(e))
        if result.get("status") == "rejected":
            raise HTTPException(409, result.get("error", "mode rejected"))
        if result.get("status") == "failed":
            raise HTTPException(502, result.get("error", "flight controller refused"))
        drone_app.db.log_event("INFO", "api", "MODE_ENTER", result)
        return result

    # ---------------------------------------------------------------- behaviour
    @app.get("/api/behaviour")
    async def get_behaviour():
        from ..core.behaviour import load_behaviour
        return load_behaviour().model_dump()

    @app.post("/api/behaviour")
    async def set_behaviour(payload: dict, _=Depends(guard)):
        from ..core.behaviour import BehaviourRules, save_behaviour
        try:
            rules = BehaviourRules(**(payload or {}))
        except Exception as e:
            raise HTTPException(422, str(e))
        save_behaviour(rules)
        drone_app.db.log_event("INFO", "api", "BEHAVIOUR_UPDATED", rules.model_dump())
        return rules.model_dump()

    # ------------------------------------------------------- disease analysis
    # Inference lives in the standalone ai_disease_detection module. This
    # adapter keeps the endpoint contract the dashboard already renders while
    # all detection logic stays in one place.
    @app.get("/api/disease/model")
    async def disease_model_status():
        from ..perception import crop_ai
        cfg = drone_app.cfg.disease_detection
        return crop_ai.model_status(cfg.model_path, cfg.enabled,
                                    cfg.confidence_threshold)

    @app.get("/api/crop-ai/model")
    async def crop_ai_model_status():
        """Model metadata plus the AI module's quality thresholds."""
        from ..perception import crop_ai
        cfg = drone_app.cfg.disease_detection
        status = crop_ai.model_status(cfg.model_path, cfg.enabled,
                                      cfg.confidence_threshold)
        status["confidence_thresholds"] = {
            "high": cfg.confidence_high,
            "medium": cfg.confidence_medium,
            "reliable_min": cfg.reliable_min_confidence,
            "store_min": cfg.confidence_threshold,
        }
        thresholds = crop_ai.quality_thresholds()
        if thresholds:
            status["image_quality_thresholds"] = thresholds
        status["module_available"] = crop_ai.available()
        if not crop_ai.available():
            status["module_error"] = crop_ai.unavailable_reason()
        return status

    @app.post("/api/disease/model")
    async def disease_model_upload(file: UploadFile = File(...), _=Depends(guard)):
        """Accept a model file; validation is the AI module's job."""
        from ..perception import crop_ai

        name = Path((file.filename or "").strip()).name
        if not name:
            raise HTTPException(400, "no filename provided")
        ext = Path(name).suffix.lower()

        if ext in (".pt", ".pth"):
            raise HTTPException(400, "PyTorch models need torch (~200MB+). "
                                      "Convert to ONNX instead.")
        if ext in (".h5", ".keras"):
            raise HTTPException(400, "Keras models need tensorflow (~600MB+). "
                                      "Convert to ONNX instead.")
        is_label = ext in (".txt", ".json", ".labels")
        if not is_label and ext != ".onnx":
            raise HTTPException(400, f"{ext or 'no extension'} is not supported. "
                                      "Use .onnx (or a label file: .txt, .json).")

        target_dir = crop_ai.model_dir()
        target_dir.mkdir(parents=True, exist_ok=True)
        dest = target_dir / name

        # Labels must accompany a model that already exists.
        if is_label:
            expected = Path(crop_ai._strip_label_suffix(name)).name
            if not (target_dir / expected).is_file():
                raise HTTPException(400, f"No model named {expected} in "
                                          f"{target_dir.name}/ yet. Upload the "
                                          "model file first, then its labels.")

        written = 0
        try:
            with dest.open("wb") as fh:
                while True:
                    chunk = await file.read(1024 * 1024)
                    if not chunk:
                        break
                    written += len(chunk)
                    if written > crop_ai.MAX_UPLOAD_BYTES:
                        fh.close()
                        dest.unlink(missing_ok=True)
                        raise HTTPException(413, "model exceeds the size limit")
                    fh.write(chunk)
        except HTTPException:
            raise
        except Exception as e:
            dest.unlink(missing_ok=True)
            raise HTTPException(500, f"upload failed: {e}")
        finally:
            await file.close()

        if written == 0:
            dest.unlink(missing_ok=True)
            raise HTTPException(400, "uploaded file was empty")

        cfg = drone_app.cfg.disease_detection

        if is_label:
            status = crop_ai.model_status(cfg.model_path, cfg.enabled,
                                          cfg.confidence_threshold)
            status["uploaded"] = {"name": name, "bytes": written,
                                  "kind": "labels"}
            return status

        # Adopt only if it loads; otherwise keep whatever is already active.
        previous = str(cfg.model_path)
        candidate = crop_ai.model_status(dest, True, cfg.confidence_threshold)
        if candidate.get("status") != "OK":
            dest.unlink(missing_ok=True)
            raise HTTPException(400, {
                "error_code": "MODEL_INVALID",
                "message": "Model rejected; the previously active model is unchanged.",
                "errors": [candidate.get("detail", "could not load")],
                "active_model": Path(previous).name if previous else None,
            })

        cfg.model_path = str(dest)
        cfg.enabled = True
        _persist_disease_config(drone_app, str(dest))

        status = crop_ai.model_status(cfg.model_path, cfg.enabled,
                                      cfg.confidence_threshold)
        status["uploaded"] = {"name": name, "bytes": written, "kind": "model"}
        status["validation"] = {"valid": True}
        return status

    @app.post("/api/disease/analyze")
    async def disease_analyze(file: UploadFile | None = File(default=None),
                              mark: str | None = Form(default=None),
                              tiled: str | None = Form(default=None),
                              _=Depends(guard)):
        """Classify a frame from the camera, or an uploaded still image.

        When a reliable diseased verdict is returned, the captured frame is
        stored to disk (SD card capture_dir) and the path is persisted with the
        detection record so the dashboard can serve it later. Affected areas
        within diseased tiles are color-segmented for the leaf-level overlay.
        """
        import asyncio
        import time
        from datetime import datetime
        from pathlib import Path

        import cv2

        from ..perception import crop_ai
        from ..perception.disease_marking import (
            build_tile_boxes,
            draw_labelled_overlay,
            filter_disease_boxes,
            segment_affected_areas,
        )
        from ..runtime import get_services

        cfg = drone_app.cfg.disease_detection
        want_mark = False
        if mark is not None:
            want_mark = str(mark).strip().lower() in ("1", "true", "yes", "on")

        source = "camera"
        image_path = None
        if file is not None and file.filename:
            source = "upload"
            image_path = str(file.filename)

        want_tiled = None
        if tiled is not None:
            want_tiled = str(tiled).strip().lower() in ("1", "true", "yes", "on")
        elif source == "camera":
            want_tiled = True

        try:
            if source == "upload":
                from ai_disease_detection.ai_disease import preprocessing as ap

                data = await file.read()
                await file.close()
                frame = ap.decode_image(data)
                if frame is None:
                    return _crop_ai_undecodable(image_path)
            else:
                svc = get_services(drone_app)
                svc.start()
                frame = svc.camera.frame()
                if frame is None:
                    raise HTTPException(503, "CAMERA_UNAVAILABLE")
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(500, f"could not read frame: {e}")

        try:
            result, analysed_frame = await asyncio.to_thread(
                crop_ai.analyze_coalesced,
                frame, cfg.model_path, cfg.confidence_threshold,
                source=source, image_path=image_path,
                high_threshold=cfg.confidence_high,
                medium_threshold=cfg.confidence_medium,
                tiled=want_tiled,
            )
        except Exception as e:
            raise HTTPException(503, str(e))

        result["source"] = source
        # Diagnostics: how many requests were folded into an existing scan.
        result["scan_coalesced_count"] = crop_ai.analysis_coalesced_count()

        # --- Affected-area marking ------------------------------------------
        # The classifier reports *that* a tile is diseased; the marking layer
        # turns that into the reference-style labelled bounding boxes: a
        # yellow box for a confirmed finding, a red one for a weak candidate,
        # each captioned with the class and the score it was given.
        #
        # The marking is cosmetic, so a failure here must never take the
        # whole analysis down with it - it degrades to "no boxes".
        try:
            tiles = result.get("tiles") or []
            threshold = float(cfg.confidence_threshold or 0.0)
            disease_boxes = build_tile_boxes(tiles, confidence_threshold=threshold)
            # Only mark tiles that actually sit on a crop surface. The
            # classifier reports "leaf rust" on a white wall as readily as on
            # a real leaf; without this the dashboard would draw a huge box
            # over the background instead of over a lesion.
            disease_boxes = filter_disease_boxes(analysed_frame, disease_boxes)
            result["disease_boxes"] = disease_boxes

            regions: list = []
            if disease_boxes:
                # Colour-segment inside every marked tile to find the actual
                # lesions; each region inherits its tile's class and score.
                regions = segment_affected_areas(analysed_frame, disease_boxes)
            result["affected_areas"] = regions
            result["affected_overlay_available"] = bool(disease_boxes)

            # Annotated frame: labelled boxes burned in, exactly like the
            # stored capture the operator downloads.
            annotated = draw_labelled_overlay(
                analysed_frame,
                regions=regions,
                boxes=disease_boxes,
                default_label=None,
            )
        except Exception as e:  # noqa: BLE001
            log.warning("affected-area marking failed: %s", e)
            disease_boxes = []
            regions = []
            annotated = analysed_frame
            result["disease_boxes"] = []
            result["affected_areas"] = []
            result["affected_overlay_available"] = False

        # Cache the marked-up frame for /api/disease/overlay.
        try:
            ok, buf = cv2.imencode(".png", annotated)
            if ok:
                _OVERLAY_CACHE["png"] = buf.tobytes()
                _OVERLAY_CACHE["at"] = time.time()
                _OVERLAY_CACHE["label"] = result.get("top_label")
        except Exception as e:  # noqa: BLE001
            log.debug("could not cache disease overlay: %s", e)

        # --- Persist diseased captures to disk ------------------------------
        stored_path = None
        if (cfg.auto_store_diseased and result.get("reliable")
                and not result.get("healthy")
                and result.get("confidence", 0.0) >= cfg.confidence_threshold
                and source == "camera"):
            try:
                cap_dir = Path(cfg.capture_dir) if cfg.capture_dir else \
                    Path("data") / "disease_captures"
                cap_dir.mkdir(parents=True, exist_ok=True)
                fname = f"disease_{datetime.now():%Y%m%d_%H%M%S}_{int(result.get('confidence',0)*100)}.jpg"
                fpath = cap_dir / fname
                # Store the *marked* frame so the saved picture carries the
                # labelled affected areas.
                ok, buf = cv2.imencode(".jpg", annotated,
                                       [int(cv2.IMWRITE_JPEG_QUALITY), 85])
                if ok:
                    fpath.write_bytes(buf.tobytes())
                    stored_path = str(fpath)
                    log.info("disease capture stored: %s", fpath)
            except Exception as e:  # noqa: BLE001 - storage failure must not fail inference
                log.warning("could not store disease capture: %s", e)

        if result.get("reliable") and want_mark and \
                result.get("confidence", 0.0) >= cfg.confidence_threshold:
            snap = drone_app.tstore.snap
            drone_app.db.add_detection(
                result.get("crop") or "unknown",
                result.get("disease") or "unclassified",
                float(result.get("confidence", 0.0)),
                snap.lat or 0.0, snap.lon or 0.0,
                image=stored_path or "",
            )
            result["marked"] = True
        result["image_stored"] = stored_path
        return result

    @app.get("/api/detections/{det_id}/image")
    async def detection_image(det_id: int):
        """Serve a stored diseased-capture image by detection row id."""
        row = drone_app.db.con.execute(
            "SELECT image FROM detections WHERE id=?", (det_id,)).fetchone()
        if not row or not row[0]:
            raise HTTPException(404, "no stored image for this detection")
        from pathlib import Path
        p = Path(row[0])
        if not p.is_file():
            raise HTTPException(404, "stored image file is missing")
        import mimetypes
        media_type = mimetypes.guess_type(str(p))[0] or "image/jpeg"
        from fastapi.responses import FileResponse
        return FileResponse(str(p), media_type=media_type)

    @app.get("/api/disease/overlay")
    async def disease_overlay():
        """Return the marked-up disease frame as a PNG.

        The image carries the labelled bounding boxes (class + score) burned
        in, exactly like the stored capture, so it matches the reference
        detection pictures.
        """
        from fastapi.responses import Response

        png = _OVERLAY_CACHE.get("png")
        if png:
            return Response(content=png, media_type="image/png",
                            headers={"Cache-Control": "no-store"})

        # Nothing analysed yet: fall back to a whole-frame colour scan so the
        # operator still gets a hint, labelled with whatever class we know.
        import cv2

        from ..perception.disease_marking import (
            draw_labelled_overlay,
            segment_affected_areas,
        )
        from ..runtime import get_services

        svc = get_services(drone_app)
        svc.start()
        frame = svc.camera.frame()
        if frame is None:
            raise HTTPException(503, "CAMERA_UNAVAILABLE")

        h, w = frame.shape[:2]
        tile_w = max(64, w // 4)
        tile_h = max(64, h // 4)
        boxes = []
        for y in range(0, h, tile_h):
            for x in range(0, w, tile_w):
                boxes.append((x, y, min(tile_w, w - x), min(tile_h, h - y)))
        regions = segment_affected_areas(frame, boxes,
                                         min_region_px=100, max_regions=20)
        out = draw_labelled_overlay(frame, regions=regions,
                                    default_label="Affected region")
        ok, buf = cv2.imencode(".png", out)
        if not ok:
            raise HTTPException(500, "could not encode overlay")
        _OVERLAY_CACHE["png"] = buf.tobytes()
        _OVERLAY_CACHE["at"] = time.time()
        return Response(content=buf.tobytes(), media_type="image/png",
                        headers={"Cache-Control": "no-store"})


    @app.get("/api/missions")
    async def mlist(): return drone_app.db.list_missions()
    # Must be registered before /api/missions/{mid}: FastAPI matches in
    # declaration order, so the wildcard route would otherwise swallow
    # "active" as a mission id and answer 404.
    @app.get("/api/missions/active")
    async def mactive(): return drone_app.missions.status()
    @app.post("/api/missions")
    async def mcreate(m: MissionCreate):
        mid = str(uuid.uuid4())
        drone_app.db.save_mission(mid, m.name, m.model_dump())
        return {"id": mid}
    @app.get("/api/missions/{mid}")
    async def mget(mid: str):
        b = drone_app.db.get_mission(mid)
        if not b: raise HTTPException(404, "not found")
        return b
    @app.post("/api/missions/{mid}/start")
    async def mstart(mid: str, _=Depends(guard)):
        b = drone_app.db.get_mission(mid)
        if not b: raise HTTPException(404, "not found")
        try:
            result = await drone_app.missions.start(mid, b)
        except ValueError as e:
            raise HTTPException(409, str(e))
        except Exception as e:
            raise HTTPException(400, str(e))
        if result.get("status") == "failed":
            raise HTTPException(409, result.get("error", "mission failed to start"))
        return result
    @app.post("/api/missions/{mid}/pause")
    async def mpause(mid: str, _=Depends(guard)):
        return await drone_app.missions.pause()
    @app.post("/api/missions/{mid}/resume")
    async def mresume(mid: str, _=Depends(guard)):
        return await drone_app.missions.resume()
    @app.post("/api/missions/{mid}/abort")
    async def mabort(mid: str, _=Depends(guard)):
        return await drone_app.missions.abort(f"abort {mid}")

    @app.post("/api/boundaries")
    async def bcreate(b: BoundaryCreate):
        from ..mapping.survey_planner import BoundaryMapper, validate_geojson
        ok, errs = validate_geojson(b.geojson)
        if not ok: raise HTTPException(400, str(errs))
        stats = BoundaryMapper.stats(b.geojson)
        bid = str(uuid.uuid4())
        drone_app.db.save_boundary(bid, b.name, b.geojson, stats["area_m2"])
        return {"id": bid, **stats}
    @app.post("/api/boundaries/import-kml")
    async def bimport(payload: dict):
        from ..mapping.kml import kml_to_geojson
        from ..mapping.survey_planner import BoundaryMapper
        try: gj = kml_to_geojson(payload.get("kml", ""))
        except Exception as e: raise HTTPException(400, str(e))
        stats = BoundaryMapper.stats(gj)
        bid = str(uuid.uuid4())
        drone_app.db.save_boundary(bid, payload.get("name", "kml"), gj, stats["area_m2"])
        drone_app.db.log_event("INFO", "api", "BOUNDARY_IMPORT_KML", {"id": bid})
        return {"id": bid, "geojson": gj, **stats}
    @app.post("/api/survey/generate")
    async def survey(r: SurveyReq):
        from ..autonomy.geofence import Geofence
        from ..mapping.survey_planner import SurveyPlanner
        try:
            p = SurveyPlanner(r.altitude_m, r.speed_mps, r.overlap)
        except ValueError as e:
            # An unusable flight plan is the caller's mistake, not a server fault.
            raise HTTPException(400, str(e))
        try:
            out = p.generate(r.boundary_geojson)
        except ValueError as e:
            raise HTTPException(400, str(e))
        try:
            poly = [(pt[1], pt[0]) for pt in r.boundary_geojson["coordinates"][0]]
            g = Geofence(poly)
            out["waypoints"] = [w for w in out["waypoints"] if g.contains(w["lat"], w["lon"])]
        except Exception: pass
        return out

    @app.get("/api/detections")
    async def dets():
        rows = drone_app.db.con.execute("SELECT id,crop,disease,conf,lat,lon,ts,image FROM detections ORDER BY ts DESC LIMIT 100").fetchall()
        return [{"id": r[0], "crop": r[1], "disease": r[2], "confidence": r[3], "latitude": r[4], "longitude": r[5], "timestamp": r[6], "image": r[7] or None} for r in rows]
    @app.post("/api/detections/mark")
    async def dmark(payload: dict, _=Depends(guard)):
        """Record a manually confirmed detection (dashboard 'plot disease zone')."""
        crop = str(payload.get("crop") or "unknown")
        disease = str(payload.get("disease") or "unclassified")
        try:
            conf = float(payload.get("confidence", 0.0))
        except (TypeError, ValueError):
            raise HTTPException(400, "confidence must be a number")
        lat = float(payload.get("latitude") or 0.0)
        lon = float(payload.get("longitude") or 0.0)
        drone_app.db.add_detection(crop, disease, conf, lat, lon)
        return {"status": "marked", "crop": crop, "disease": disease, "confidence": conf}

    @app.get("/api/logs")
    async def logs(level: str = "INFO", limit: int = 100):
        rows = drone_app.db.con.execute("SELECT ts,level,component,event,data FROM events ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [{"ts": r[0], "level": r[1], "component": r[2], "event": r[3]} for r in rows]

    from .websocket import router as ws_router
    app.include_router(ws_router)

    # Serve the built dashboard when present, so the UI is reachable on the
    # same origin as the API (no dev server, no tunnel, no CORS).
    _mount_dashboard(app, drone_app)
    return app


def _dashboard_dir(drone_app) -> Path | None:
    """Locate the built dashboard: DASHBOARD_DIR env, else ./dashboard/dist."""
    import os
    candidates = []
    env = os.environ.get("DASHBOARD_DIR", "").strip()
    if env:
        candidates.append(Path(env))
    candidates.append(Path("dashboard") / "dist")
    candidates.append(Path(__file__).resolve().parents[3] / "dashboard" / "dist")
    for d in candidates:
        if (d / "index.html").is_file():
            return d
    return None


def _mount_dashboard(app: FastAPI, drone_app) -> None:
    from fastapi.responses import FileResponse
    from fastapi.staticfiles import StaticFiles

    root = _dashboard_dir(drone_app)
    if root is None:
        log.warning("dashboard build not found; API-only mode (GET / returns 404)")
        return
    assets = root / "assets"
    if assets.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets)), name="assets")

    @app.get("/", include_in_schema=False)
    async def dashboard_index():
        return FileResponse(str(root / "index.html"))

    @app.get("/{path:path}", include_in_schema=False)
    async def dashboard_spa(path: str):
        """Client-side routing: hand back index.html for unknown non-API paths."""
        if path.startswith(("api/", "ws/")):
            raise HTTPException(404, "not found")
        candidate = (root / path).resolve()
        try:
            candidate.relative_to(root.resolve())
        except ValueError:
            raise HTTPException(404, "not found")
        if candidate.is_file():
            return FileResponse(str(candidate))
        return FileResponse(str(root / "index.html"))
