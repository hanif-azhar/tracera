from __future__ import annotations

from backend.services.data_quality import score_data_quality


def _good_stage(**overrides):
    base = {
        "stage_name": "A1_raw_materials", "material_name": "X", "amount": 10,
        "unit": "kg", "emission_factor": 1.0, "ef_source": "Ecoinvent 3.9",
        "data_type": "measured",
    }
    base.update(overrides)
    return base


def test_perfect_score():
    stages = [_good_stage(), _good_stage()]
    result = score_data_quality(stages)
    assert result["score"] == 100
    assert result["grade"] == "A"
    assert result["issues"] == []


def test_missing_ef_penalty():
    stages = [_good_stage(emission_factor=0)]
    result = score_data_quality(stages)
    assert result["score"] == 80  # -20
    assert any("emission factor" in i for i in result["issues"])


def test_no_source_penalty():
    stages = [_good_stage(ef_source=None)]
    result = score_data_quality(stages)
    assert result["score"] == 90  # -10
    assert any("source" in i for i in result["issues"])


def test_negative_amount_penalty():
    stages = [_good_stage(amount=-5)]
    result = score_data_quality(stages)
    assert result["score"] == 85  # -15
    assert any("negative" in i for i in result["issues"])


def test_estimated_data_penalty():
    stages = [_good_stage(data_type="estimated")]
    result = score_data_quality(stages)
    assert result["score"] == 95  # -5


def test_grade_assignment():
    # A >= 90, B >= 75, C >= 60, D < 60
    assert score_data_quality([_good_stage()])["grade"] == "A"
    assert score_data_quality([_good_stage(ef_source=None, data_type="estimated")])["grade"] == "B"
    # Two issues stacking into C range.
    c_stage = _good_stage(emission_factor=0, ef_source=None, data_type="estimated")
    assert score_data_quality([c_stage])["grade"] == "C"


def test_empty_inventory():
    result = score_data_quality([])
    assert result["score"] == 0
    assert result["grade"] == "D"


def test_score_never_negative():
    bad = _good_stage(emission_factor=0, ef_source=None, amount=-1, data_type="estimated")
    result = score_data_quality([bad, bad, bad])
    assert result["score"] >= 0
