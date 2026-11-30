"""App lifecycle: wires config, db, mavlink, telemetry loop, api."""
from __future__ import annotations

import asyncio
import logging
from functools import partial

from ..autonomy.mission_manager import MissionManager
from ..autonomy.modes import ModeController
from ..core.config import AppConfig
from ..core.state import FlightStateMachine
from ..db.store import Database
from ..mavlink.connection import MavlinkConnection
from ..mavlink.telemetry import TelemetryStore
from ..perception.avoidance import AvoidanceSupervisor
from ..safety.failsafe_supervisor import FailsafeSupervisor
from ..telemetry import publisher as pub
from ..telemetry.recorder import TelemetryRecorder

log = logging.getLogger("drone.lifecycle")

class DroneApp:
    def __init__(self, cfg: AppConfig):
        self.cfg = cfg
        self.db = Database(cfg.database.path)
        self.conn = MavlinkConnection(cfg.mavlink.connection, cfg.mavlink.baud,
            cfg.mavlink.heartbeat_timeout_s, cfg.mavlink.reconnect_delay_s,
            startup_timeout_s=cfg.mavlink.startup_timeout_s)
        self.tstore = TelemetryStore()
        self.recorder = TelemetryRecorder(cfg.telemetry.log_dir, cfg.telemetry.max_log_mb)
        self.fsm = FlightStateMachine()
        # One mission manager for the process lifetime. Constructing it per
        # request (as the API used to) threw away active_id/progress/phase the
        # moment the response was sent.
        self.missions = MissionManager(self)
        self.failsafe = FailsafeSupervisor(self)
        self.modes = ModeController(self)
        self.avoidance = AvoidanceSupervisor(self)
        self.hazards = None
        self._tasks: list[asyncio.Task] = []

    async def start(self):
        await asyncio.to_thread(self.conn.connect)
        await asyncio.to_thread(self.conn.wait_heartbeat, 8.0)
        from ..safety import watchdog_runner
        self._tasks = [
            asyncio.create_task(self.conn.maintain()),
            asyncio.create_task(self._telemetry_loop()),
            asyncio.create_task(self.missions.run()),
            asyncio.create_task(self.failsafe.run()),
            asyncio.create_task(self.avoidance.run()),
            asyncio.create_task(watchdog_runner.run(self)),
        ]
        if self.cfg.obstacle_avoidance.camera_hazard_detection:
            from ..perception.hazard_detection import HazardMonitor
            self.hazards = HazardMonitor(
                self, interval_s=self.cfg.obstacle_avoidance.camera_hazard_interval_s)
            self._tasks.append(asyncio.create_task(self.hazards.run()))
        if self.cfg.disease_detection.enabled:
            from ..perception.crop_monitor import CropAIMonitor
            monitor = CropAIMonitor(self)
            self._tasks.append(asyncio.create_task(monitor.run()))
            log.info("crop monitor started (interval=%.1fs model=%s)",
                     self.cfg.disease_detection.inference_interval_s,
                     self.cfg.disease_detection.model_path)
        log.info(f"DroneApp started env={self.cfg.environment} connected={self.conn.connected}")

    async def _telemetry_loop(self):
        rate = max(1.0, self.cfg.telemetry.rate_hz)
        while True:
            try:
                if self.conn.master is not None:
                    # blocking must be passed as a keyword: recv_match's first
                    # positional parameter is `type`, so passing a dict here
                    # asks for messages whose type is a dict, matches nothing,
                    # and leaves telemetry permanently empty.
                    msg = await asyncio.to_thread(
                        partial(self.conn.master.recv_match, blocking=False))
                    if msg is not None:
                        self.tstore.update_from_msg(msg)
                # Link truth lives on the connection (it resets on loss); the
                # store's flag latches on the first heartbeat and would keep
                # reporting connected=True through an outage, misleading
                # preflight, failsafe and the dashboard.
                self.tstore.snap.connected = self.conn.connected
                # The connection's own frame clock, not the snapshot's parse
                # time: the health check must be able to tell a live link from
                # a dead one even while no message is being parsed.
                self.tstore.snap.link_age_s = self.conn.link_age_s
                snap = self.tstore.snap.to_dict()
                snap["fsm_state"] = self.fsm.state.value
                self.recorder.record(snap)
                await pub.publisher.broadcast({"type": "telemetry", "data": snap})
            except Exception as e:
                log.error(f"telemetry loop: {e}")
            await asyncio.sleep(1.0 / rate)

    async def stop(self):
        for t in self._tasks: t.cancel()
        # The camera capture thread can now be parked waiting for a module to
        # be connected, so it needs an explicit stop on shutdown - otherwise
        # it would keep probing the bus after the app is asked to exit.
        try:
            from ..runtime import get_services
            svc = get_services(self)
            svc.camera.stop()
        except Exception as e:  # noqa: BLE001
            log.debug("camera stop skipped: %s", e)
