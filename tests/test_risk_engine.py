from services.risk_engine import calculate_inherent, calculate_residual, risk_rating


def test_inherent_and_residual():
    score, rating = calculate_inherent(4, 4)
    assert score == 16
    assert rating == "Critical"
    score, rating = calculate_residual(2, 2)
    assert score == 4
    assert rating == "Medium"


def test_matrix_bounds():
    assert risk_rating(1, 1) == "Low"
    assert risk_rating(5, 5) == "Critical"
    assert risk_rating(10, 10) == "Critical"
