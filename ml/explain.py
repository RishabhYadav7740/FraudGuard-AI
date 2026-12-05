"""Compute signed, baseline-dependent SHAP contributions in risk score units."""
import numpy as np
import pandas as pd
import shap
from .feature_engineering import LABELS

class Explanation:
    def __init__(self, pipeline, background):
        self.transform = pipeline[:-1]
        self.names = list(pipeline['preprocess'].get_feature_names_out())
        model = pipeline['model']
        baseline = self.transform.transform(background)
        self.explainer = shap.Explainer(
            lambda values: model.predict_proba(values)[:, 1],
            shap.maskers.Independent(baseline, max_samples=24),
            algorithm='exact', feature_names=self.names,
        )

    def values(self, frame):
        return self.explainer(self.transform.transform(frame), silent=True).values

    def local(self, record):
        values = self.values(pd.DataFrame([record]))[0]
        contributions = {}
        for name, value in zip(self.names, values):
            key = 'type' if name.startswith('type_') else name
            contributions[key] = contributions.get(key, 0.0) + float(value)
        return [{'feature': LABELS[name], 'contribution': value}
                for name, value in sorted(contributions.items(), key=lambda row: -abs(row[1]))]

    def global_importance(self, frame):
        mean = np.abs(self.values(frame)).mean(axis=0)
        return [{'feature': LABELS.get(name, name.replace('type_', 'Type: ')), 'importance': float(value)}
                for name, value in sorted(zip(self.names, mean), key=lambda row: -row[1])]

