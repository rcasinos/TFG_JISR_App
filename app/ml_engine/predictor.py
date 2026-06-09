from abc import ABC, abstractmethod


class BasePredictor(ABC):
    @abstractmethod
    async def predict_success(
        self,
        clima: str,
        riesgo: float,
        dwelling: int,
        sensor: str,
    ) -> float:
        """Return probability of mission success in range [0.0, 1.0]."""


class MockPredictor(BasePredictor):
    """
    Deterministic heuristic predictor — stands in for the real ML model.

    Scoring rules (additive, clamped to [0.1, 0.9]):
      - Base probability:               0.60
      - clima == 'tormenta':           -0.30  (poor visibility, high risk)
      - dwelling_time >= 60 min:       +0.10  (enough time to confirm target)
      - riesgo_antiaereo > 0.5:        -0.20  (asset loss likely)

    # TODO — Replace MockPredictor with SklearnPredictor when the training
    # dataset (gold.ml_training_dataset) has enough rows (~200+ missions).
    #
    # Steps to swap in the real model:
    #   1. Train: python scripts/train_model.py  → saves model/predictor.pkl
    #   2. Create SklearnPredictor(BasePredictor) that loads the .pkl on __init__
    #      using joblib.load("model/predictor.pkl")
    #   3. In predict_success, build the feature vector and call model.predict_proba()
    #   4. In main.py, replace MockPredictor() with SklearnPredictor()
    #   No other file needs to change thanks to BasePredictor interface.
    """

    async def predict_success(
        self,
        clima: str,
        riesgo: float,
        dwelling: int,
        sensor: str,
    ) -> float:
        score = 0.60

        if clima == "tormenta":
            score -= 0.30

        if dwelling >= 60:
            score += 0.10

        if riesgo > 0.5:
            score -= 0.20

        return round(max(0.1, min(0.9, score)), 4)
