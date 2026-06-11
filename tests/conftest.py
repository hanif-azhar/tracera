from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


@pytest.fixture()
def sample_stages():
    """A small cradle-to-grave inventory spanning A1/A2/A3/A4/B/C."""
    return [
        {"stage_name": "A1_raw_materials", "material_name": "Limestone", "amount": 1350,
         "unit": "kg", "emission_factor": 0.006, "allocation_factor": 1.0, "ef_source": "Ecoinvent 3.9"},
        {"stage_name": "A2_transport", "material_name": "Truck", "amount": 50,
         "unit": "tonne_km", "emission_factor": 0.062, "allocation_factor": 1.0, "ef_source": "DEFRA 2024"},
        {"stage_name": "A3_manufacturing", "material_name": "Coal", "amount": 120,
         "unit": "kg", "emission_factor": 2.424, "allocation_factor": 1.0, "ef_source": "IPCC 2006"},
        {"stage_name": "A4_transport_to_site", "material_name": "Truck", "amount": 30,
         "unit": "tonne_km", "emission_factor": 0.062, "allocation_factor": 1.0, "ef_source": "DEFRA 2024"},
        {"stage_name": "B_use", "material_name": "Use phase", "amount": 0,
         "unit": "kg", "emission_factor": 0.0, "allocation_factor": 1.0, "ef_source": "n/a"},
        {"stage_name": "C_end_of_life", "material_name": "Landfill", "amount": 10,
         "unit": "kg", "emission_factor": 1.2, "allocation_factor": 1.0, "ef_source": "DEFRA 2024"},
    ]


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """FastAPI TestClient backed by a throwaway SQLite database."""
    db_file = tmp_path / "test.db"
    monkeypatch.setenv("TRACERA_DATABASE_URL", f"sqlite:///{db_file}")

    # Import after the env var is set so the engine binds to the temp DB.
    for mod in list(sys.modules):
        if mod.startswith("backend"):
            del sys.modules[mod]

    from fastapi.testclient import TestClient

    from backend.main import app

    with TestClient(app) as c:
        yield c
