import asyncio
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from app.main import app, lifespan
from app.services.decision_engine import DataState, classify
from app.services.simulator import Simulator


def test_nan_is_invalid():
    measurement = classify("heart_rate", float("nan"))

    assert measurement.state is DataState.INVALID
    assert measurement.value is None


def test_returning_robot_stops_at_camp():
    simulator = Simulator()
    simulator.state.qrx16_progress = 0.2
    simulator.qrx16_command("return_to_camp")

    simulator.step()
    assert simulator.state.qrx16_status == "returning"

    simulator.step()
    assert simulator.state.qrx16_progress == 0
    assert simulator.state.qrx16_status == "at_camp"


def test_failed_lifespan_cancels_simulation():
    async def exercise_lifespan():
        started = asyncio.Event()
        stopped = asyncio.Event()

        async def simulation(interval):
            started.set()
            try:
                await asyncio.Future()
            finally:
                stopped.set()

        settings = SimpleNamespace(simulation_autostart=True, simulation_tick_seconds=1)
        with (
            patch("app.main.init_db"),
            patch("app.main.get_settings", return_value=settings),
            patch("app.main.simulation_loop", side_effect=simulation),
            pytest.raises(RuntimeError, match="shutdown"),
        ):
            async with lifespan(app):
                await asyncio.wait_for(started.wait(), timeout=1)
                raise RuntimeError("shutdown")

        assert stopped.is_set()

    asyncio.run(exercise_lifespan())
