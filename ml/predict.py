import json
import joblib
import pandas as pd
from .explain import Explanation
from .preprocessing import ROOT

class Predictor:
    def __init__(self, directory=ROOT / 'models'):
        self.pipeline = joblib.load(directory / 'fraud_pipeline.pkl')
        self.metrics = json.loads((directory / 'metrics.json').read_text())
        self.features = json.loads((directory / 'features.json').read_text())
        self.threshold = self.metrics['threshold']
        self.version = self.metrics['version']
        self.explainer = Explanation(self.pipeline, pd.DataFrame(self.features['background']))

    def score(self, records):
        return self.pipeline.predict_proba(pd.DataFrame(records))[:, 1]

    def risk(self, score):
        return 'high' if score >= self.threshold else 'medium' if score >= self.threshold / 2 else 'low'

