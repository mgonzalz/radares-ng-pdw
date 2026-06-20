from __future__ import annotations

import asyncio
import csv
import heapq
import math
import random
import time
from collections import deque
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .models import Emitter, PRIType, RadarType, Scenario


CSV_FIELDS = [
    "TOA_ns", "TrackID", "EmitterName", "PW_us", "Freq_MHz", "BW_inst_MHz",
    "PA_dBm", "SNR_dB", "AOA_deg", "ChannelID", "ValidFlag", "Slope_MHzPerUs",
    "IPM_Type", "ChipRate_Mcps", "PhaseCodes_rad", "CoherenceFlag", "ClippingFlag",
    "DroppedPulseFlag", "TimestampGPS_ns", "SystemMode", "PRI_us", "PRI_Min_us",
    "PRI_Max_us", "PRI_TypeCode", "PRI_Count", "DwellPulses_Min", "DwellPulses_Max",
    "PW_Min_Pattern_ns", "PW_Max_Pattern_ns", "PulseShapes_Count", "AntScanTime_s",
    "AntScanRate_Hz", "Beamwidth_deg", "AESA_Flag", "PulseCounter", "DwellCounter",
]


@dataclass(order=True)
class Clock:
    next_toa_ns: int
    index: int
    pulse_count: int = field(default=0, compare=False)
    dwell_count: int = field(default=0, compare=False)


class Simulator:
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.running = False
        self.scenario: Scenario | None = None
        self.speed = 1.0
        self.started_at: datetime | None = None
        self.started_monotonic = 0.0
        self.sim_toa_ns = 0
        self.generated = 0
        self.dropped = 0
        self.latest: deque[dict[str, Any]] = deque(maxlen=5000)
        self.subscribers: set[asyncio.Queue] = set()
        self.task: asyncio.Task | None = None
        self.csv_path: Path | None = None
        self._file = None
        self._writer = None
        self._rng = random.Random()
        self._heap: list[Clock] = []

    async def start(self, scenario: Scenario, speed: float = 1, seed: int | None = None):
        if self.running:
            raise RuntimeError("Ya hay una simulación en curso")
        if not scenario.emitters:
            raise ValueError("El escenario necesita al menos un emisor")
        self.scenario = deepcopy(scenario)
        self.speed = speed
        self.started_at = datetime.now(timezone.utc)
        self.started_monotonic = time.monotonic()
        self.sim_toa_ns = self.generated = self.dropped = 0
        self.latest.clear()
        self._rng.seed(seed)
        self._heap = [Clock(0, i) for i in range(len(self.scenario.emitters))]
        heapq.heapify(self._heap)
        stamp = self.started_at.strftime("%Y%m%dT%H%M%SZ")
        safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in scenario.name)[:50]
        self.csv_path = self.output_dir / f"ng_pdw_{safe}_{stamp}.csv"
        self._file = self.csv_path.open("w", newline="", encoding="utf-8-sig")
        self._writer = csv.DictWriter(self._file, fieldnames=CSV_FIELDS, extrasaction="ignore")
        self._writer.writeheader()
        self.running = True
        self.task = asyncio.create_task(self._run())

    async def stop(self):
        self.running = False
        if self.task:
            await self.task
        if self._file:
            self._file.flush()
            self._file.close()
            self._file = self._writer = None

    def subscribe(self) -> asyncio.Queue:
        q = asyncio.Queue(maxsize=20)
        self.subscribers.add(q)
        return q

    def unsubscribe(self, q: asyncio.Queue):
        self.subscribers.discard(q)

    def status(self):
        return {
            "running": self.running, "scenario": self.scenario.name if self.scenario else None,
            # WebSocket.send_json does not run FastAPI's datetime encoder.
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "generated": self.generated, "dropped": self.dropped,
            "loss_rate": self.dropped / max(1, self.generated + self.dropped),
            "csv_file": self.csv_path.name if self.csv_path else None,
            "emitters": len(self.scenario.emitters) if self.scenario else 0,
        }

    async def _run(self):
        batch: list[dict[str, Any]] = []
        last_broadcast = time.monotonic()
        try:
            while self.running:
                target_ns = int((time.monotonic() - self.started_monotonic) * self.speed * 1e9)
                processed = 0
                while self._heap and self._heap[0].next_toa_ns <= target_ns and processed < 2000:
                    clock = heapq.heappop(self._heap)
                    emitter = self.scenario.emitters[clock.index]
                    toa = clock.next_toa_ns
                    pri_us = self._next_pri(emitter, clock)
                    clock.next_toa_ns += max(1, round(pri_us * 1000))
                    clock.pulse_count += 1
                    if clock.pulse_count % emitter.pulses_per_dwell == 0:
                        clock.dwell_count += 1
                    heapq.heappush(self._heap, clock)
                    self.sim_toa_ns = max(self.sim_toa_ns, toa)
                    processed += 1
                    if self._rng.random() < 0.02:
                        self.dropped += 1
                        continue
                    pdw = self._make_pdw(emitter, clock, toa, pri_us)
                    self._writer.writerow(pdw)
                    self.generated += 1
                    self.latest.append(pdw)
                    batch.append(pdw)
                now = time.monotonic()
                if batch and (now - last_broadcast >= 0.08 or len(batch) >= 250):
                    payload = {"type": "pdw_batch", "pdws": batch[-500:], "status": self.status()}
                    for queue in tuple(self.subscribers):
                        if queue.full():
                            try: queue.get_nowait()
                            except asyncio.QueueEmpty: pass
                        queue.put_nowait(payload)
                    batch = []
                    last_broadcast = now
                if self.generated % 250 == 0 and self._file:
                    self._file.flush()
                await asyncio.sleep(0.005 if processed else 0.02)
        finally:
            if batch:
                for queue in tuple(self.subscribers):
                    if not queue.full(): queue.put_nowait({"type": "pdw_batch", "pdws": batch, "status": self.status()})

    def _next_pri(self, emitter: Emitter, clock: Clock) -> float:
        if emitter.pri_type == PRIType.JITTER:
            return self._rng.uniform(emitter.pri_min_us, emitter.pri_max_us)
        if emitter.pri_type == PRIType.STAGGER and emitter.stagger_pattern_us:
            return emitter.stagger_pattern_us[clock.pulse_count % len(emitter.stagger_pattern_us)]
        return emitter.pri_us

    def _frequency(self, emitter: Emitter, clock: Clock) -> float:
        if emitter.radar_type == RadarType.HOPPING and emitter.hopping_frequencies_mhz:
            # pulse_count is incremented before materialising the PDW; compensate so
            # every configured dwell contains exactly pulses_per_dwell samples.
            dwell = max(0, clock.pulse_count - 1) // emitter.pulses_per_dwell
            return emitter.hopping_frequencies_mhz[dwell % len(emitter.hopping_frequencies_mhz)]
        if emitter.radar_type == RadarType.DIVERSITY:
            return emitter.frequency_mhz + self._rng.uniform(-emitter.bandwidth_mhz / 2, emitter.bandwidth_mhz / 2)
        if emitter.radar_type == RadarType.LPI_FMCW:
            phase = (clock.next_toa_ns / 1e9) % max(emitter.scan_period_s, .1)
            return emitter.frequency_mhz + (phase / emitter.scan_period_s - .5) * emitter.bandwidth_mhz
        return emitter.frequency_mhz

    def _pw(self, emitter: Emitter, clock: Clock) -> float:
        if emitter.pw_mode == "range": return self._rng.uniform(emitter.pw_min_us, emitter.pw_max_us)
        if emitter.pw_mode == "set" and emitter.pw_options_us:
            return emitter.pw_options_us[clock.pulse_count % len(emitter.pw_options_us)]
        return emitter.pw_us

    def _make_pdw(self, e: Emitter, clock: Clock, toa: int, pri_us: float) -> dict[str, Any]:
        scan_phase = (toa / 1e9 / e.scan_period_s * 360) % 360
        delta = (scan_phase - e.aoa_deg + 180) % 360 - 180
        sigma = e.beamwidth_deg / 2.355
        attenuation = min(60, 4.343 * (delta ** 2) / (2 * sigma ** 2))
        pa = max(-90, e.base_amplitude_dbm - attenuation + self._rng.gauss(0, .35))
        pw = self._pw(e, clock)
        pri_values = e.stagger_pattern_us if e.pri_type == PRIType.STAGGER and e.stagger_pattern_us else [e.pri_min_us, e.pri_max_us] if e.pri_type == PRIType.JITTER else [e.pri_us]
        pw_values = e.pw_options_us if e.pw_mode == "set" and e.pw_options_us else [e.pw_min_us, e.pw_max_us] if e.pw_mode == "range" else [e.pw_us]
        gps = int(self.started_at.timestamp() * 1e9) + toa
        return {
            "TOA_ns": toa, "TrackID": e.track_id, "EmitterName": e.name, "PW_us": round(pw, 4),
            "Freq_MHz": round(self._frequency(e, clock), 4), "BW_inst_MHz": e.bandwidth_mhz,
            "PA_dBm": round(pa, 2), "SNR_dB": round(max(0, min(40, pa + 90 + self._rng.gauss(0, 1))), 2),
            "AOA_deg": e.aoa_deg, "ChannelID": e.channel_id, "ValidFlag": 1,
            "Slope_MHzPerUs": e.slope_mhz_per_us, "IPM_Type": e.ipm_type,
            "ChipRate_Mcps": e.chip_rate_mcps, "PhaseCodes_rad": "|".join(map(str, e.phase_codes_rad)),
            "CoherenceFlag": int(e.coherence), "ClippingFlag": int(pa >= 9.5), "DroppedPulseFlag": 0,
            "TimestampGPS_ns": gps, "SystemMode": e.radar_type.value, "PRI_us": round(pri_us, 4),
            "PRI_Min_us": min(pri_values), "PRI_Max_us": max(pri_values), "PRI_TypeCode": int(e.pri_type),
            "PRI_Count": len(set(pri_values)), "DwellPulses_Min": e.pulses_per_dwell,
            "DwellPulses_Max": e.pulses_per_dwell, "PW_Min_Pattern_ns": min(pw_values) * 1000,
            "PW_Max_Pattern_ns": max(pw_values) * 1000, "PulseShapes_Count": len(set(pw_values)),
            "AntScanTime_s": e.scan_period_s, "AntScanRate_Hz": round(1 / e.scan_period_s, 5),
            "Beamwidth_deg": e.beamwidth_deg, "AESA_Flag": int(e.aesa),
            "PulseCounter": clock.pulse_count, "DwellCounter": clock.dwell_count,
        }
