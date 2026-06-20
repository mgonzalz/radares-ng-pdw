from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum, IntEnum
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class RadarType(str, Enum):
    FIXED = "Fixed"
    DIVERSITY = "Diversity"
    HOPPING = "Hopping"
    STAGGER = "Stagger"
    LPI_FMCW = "LPI/FMCW"


class PRIType(IntEnum):
    FIXED = 0
    JITTER = 1
    STAGGER = 2
    DWELL_SWITCH = 3


class Emitter(BaseModel):
    track_id: int = Field(ge=1, le=65535)
    name: str = Field(min_length=1, max_length=80)
    color: str = Field(default="#35d0ba", pattern=r"^#[0-9a-fA-F]{6}$")
    radar_type: RadarType = RadarType.FIXED
    frequency_mhz: float = Field(default=3000, ge=300, le=40000)
    bandwidth_mhz: float = Field(default=5, ge=0, le=200)
    hopping_frequencies_mhz: list[float] = Field(default_factory=list)
    pulses_per_dwell: int = Field(default=8, ge=1, le=10000)
    pri_type: PRIType = PRIType.FIXED
    pri_us: float = Field(default=1000, ge=10, le=200000)
    pri_min_us: float = Field(default=900, ge=10, le=200000)
    pri_max_us: float = Field(default=1100, ge=10, le=200000)
    stagger_pattern_us: list[float] = Field(default_factory=list)
    pw_mode: Literal["fixed", "range", "set"] = "fixed"
    pw_us: float = Field(default=1, ge=0.03, le=200)
    pw_min_us: float = Field(default=0.5, ge=0.03, le=200)
    pw_max_us: float = Field(default=2, ge=0.03, le=200)
    pw_options_us: list[float] = Field(default_factory=list)
    ipm_type: str = Field(default="NONE", max_length=32)
    slope_mhz_per_us: float = Field(default=0, ge=-200, le=200)
    chip_rate_mcps: float = Field(default=0, ge=0, le=100)
    phase_codes_rad: list[float] = Field(default_factory=list)
    coherence: bool = True
    scan_period_s: float = Field(default=4, ge=0.1, le=60)
    beamwidth_deg: float = Field(default=6, ge=0.5, le=30)
    aoa_deg: float = Field(default=0, ge=-180, le=180)
    base_amplitude_dbm: float = Field(default=-35, ge=-90, le=10)
    channel_id: int = Field(default=1, ge=1, le=65535)
    aesa: bool = False

    @model_validator(mode="after")
    def validate_patterns(self):
        if self.pri_min_us > self.pri_max_us:
            raise ValueError("PRI mínimo no puede superar PRI máximo")
        if self.pw_min_us > self.pw_max_us:
            raise ValueError("PW mínimo no puede superar PW máximo")
        for value in self.hopping_frequencies_mhz:
            if not 300 <= value <= 40000:
                raise ValueError("Frecuencia hopping fuera del rango NG-PDW")
        for value in self.stagger_pattern_us:
            if not 10 <= value <= 200000:
                raise ValueError("PRI stagger fuera del rango NG-PDW")
        for value in self.pw_options_us:
            if not 0.03 <= value <= 200:
                raise ValueError("PW de diversidad fuera del rango NG-PDW")
        return self


class Scenario(BaseModel):
    id: str | None = None
    name: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=1000)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    emitters: list[Emitter] = Field(default_factory=list, max_length=64)

    @model_validator(mode="after")
    def unique_tracks(self):
        ids = [emitter.track_id for emitter in self.emitters]
        if len(ids) != len(set(ids)):
            raise ValueError("Cada TrackID debe ser único en el escenario")
        return self


class StartRequest(BaseModel):
    scenario: Scenario
    speed: float = Field(default=1, ge=0.1, le=100)
    seed: int | None = None

