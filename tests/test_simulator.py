import asyncio
import csv

from backend.models import Emitter, PRIType, RadarType, Scenario
from backend.simulator import Simulator


def test_stagger_hopping_and_csv(tmp_path):
    async def run():
        emitter = Emitter(
            track_id=7, name="Test", radar_type=RadarType.HOPPING,
            hopping_frequencies_mhz=[1000, 1200], pulses_per_dwell=2,
            pri_type=PRIType.STAGGER, stagger_pattern_us=[100, 150],
        )
        sim = Simulator(tmp_path)
        await sim.start(Scenario(name="test", emitters=[emitter]), speed=100, seed=3)
        await asyncio.sleep(.08)
        await sim.stop()
        assert sim.generated > 10
        rows = list(csv.DictReader(sim.csv_path.open(encoding="utf-8-sig")))
        assert {float(x["PRI_us"]) for x in rows} == {100, 150}
        assert {float(x["Freq_MHz"]) for x in rows} == {1000, 1200}
        assert all(int(x["TrackID"]) == 7 for x in rows)
    asyncio.run(run())


def test_scenario_rejects_duplicate_track_ids():
    try:
        Scenario(name="bad", emitters=[Emitter(track_id=1, name="a"), Emitter(track_id=1, name="b")])
    except ValueError as exc:
        assert "TrackID" in str(exc)
    else:
        raise AssertionError("duplicate TrackID accepted")


def test_status_is_websocket_json_serializable(tmp_path):
    import json

    async def run():
        sim = Simulator(tmp_path)
        await sim.start(Scenario(name="ws", emitters=[Emitter(track_id=9, name="ws")]))
        json.dumps(sim.status())
        await sim.stop()
    asyncio.run(run())
