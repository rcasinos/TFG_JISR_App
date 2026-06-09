import pytest

from app.ml_engine.predictor import MockPredictor

predictor = MockPredictor()


@pytest.mark.asyncio
async def test_base_score_normal_conditions():
    result = await predictor.predict_success(
        clima="despejado", riesgo=0.3, dwelling=30, sensor="dron"
    )
    assert result == pytest.approx(0.60)


@pytest.mark.asyncio
async def test_tormenta_penalizes_score():
    result = await predictor.predict_success(
        clima="tormenta", riesgo=0.3, dwelling=30, sensor="dron"
    )
    assert result == pytest.approx(0.30)


@pytest.mark.asyncio
async def test_high_dwelling_time_rewards_score():
    result = await predictor.predict_success(
        clima="despejado", riesgo=0.3, dwelling=60, sensor="dron"
    )
    assert result == pytest.approx(0.70)


@pytest.mark.asyncio
async def test_high_antiaereo_risk_penalizes_score():
    result = await predictor.predict_success(
        clima="despejado", riesgo=0.8, dwelling=30, sensor="dron"
    )
    assert result == pytest.approx(0.40)


@pytest.mark.asyncio
async def test_worst_case_clamped_to_minimum():
    result = await predictor.predict_success(
        clima="tormenta", riesgo=0.9, dwelling=10, sensor="dron"
    )
    assert result == pytest.approx(0.10)


@pytest.mark.asyncio
async def test_result_always_within_bounds():
    for clima in ["despejado", "tormenta", "nublado"]:
        for riesgo in [0.0, 0.5, 1.0]:
            result = await predictor.predict_success(
                clima=clima, riesgo=riesgo, dwelling=45, sensor="satelite"
            )
            assert 0.0 <= result <= 1.0
