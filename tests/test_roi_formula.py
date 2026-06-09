import pytest


def micro_roi(beneficio_moe: float, prob_exito_ia: float, inversion_mop: float) -> float:
    return (((beneficio_moe * prob_exito_ia) - inversion_mop) / inversion_mop) * 100


def test_roi_positive_when_benefit_exceeds_investment():
    result = micro_roi(beneficio_moe=100.0, prob_exito_ia=0.8, inversion_mop=50.0)
    assert result > 0


def test_roi_negative_when_investment_exceeds_expected_benefit():
    result = micro_roi(beneficio_moe=30.0, prob_exito_ia=0.3, inversion_mop=50.0)
    assert result < 0


def test_roi_zero_when_benefit_equals_investment():
    result = micro_roi(beneficio_moe=50.0, prob_exito_ia=1.0, inversion_mop=50.0)
    assert result == pytest.approx(0.0)


def test_roi_formula_exact_value():
    # (((80 * 0.5) - 40) / 40) * 100 = 0.0
    result = micro_roi(beneficio_moe=80.0, prob_exito_ia=0.5, inversion_mop=40.0)
    assert result == pytest.approx(0.0)

    # (((100 * 0.9) - 40) / 40) * 100 = 125.0
    result = micro_roi(beneficio_moe=100.0, prob_exito_ia=0.9, inversion_mop=40.0)
    assert result == pytest.approx(125.0)
