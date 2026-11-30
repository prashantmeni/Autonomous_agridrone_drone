from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class TakeoffReq(BaseModel): altitude_m: float = 15.0
class MissionCreate(BaseModel):
    name: str
    waypoints: list[dict[str, Any]] = []
    takeoff: dict[str, Any] = {}
    survey: dict[str, Any] = {}
    return_to_home: bool = True
    landing: dict[str, Any] = {}
class BoundaryCreate(BaseModel):
    name: str
    geojson: dict[str, Any]
class SurveyReq(BaseModel):
    boundary_geojson: dict[str, Any]
    altitude_m: float = Field(default=20.0, gt=0.0, le=500.0)
    speed_mps: float = Field(default=5.0, gt=0.0, le=100.0)
    # Side overlap as a FRACTION (0.7 = 70%), not a percentage. The planner
    # computes its footprint as `fov_width * (1 - overlap)`, so a percentage
    # value makes the footprint negative and the planner would emit an
    # unbounded waypoint grid (10k+ points for a half-hectare plot) instead of
    # a flyable survey. Reject the mistake loudly rather than plan it.
    overlap: float = Field(default=0.7, ge=0.0, le=0.95)
