"""Compute signed, baseline-dependent SHAP contributions in risk score units."""
import numpy as np
import pandas as pd
import shap
from sklearn.ensemble import RandomForestClassifier
from .feature_engineering import LABELS

class Explanation:
    def __init__(self, pipeline, background):
        self.transform = pipeline[:-1]
        self.names = list(pipeline['preprocess'].get_feature_names_out())
        model = pipeline['model']
        baseline = self.transform.transform(background)
        self.is_forest = isinstance(model, RandomForestClassifier)
        if self.is_forest:
            self.explainer = shap.TreeExplainer(
                model, data=np.asarray(baseline), feature_perturbation='interventional',
                model_output='probability', feature_names=self.names,
            )
        else:
            self.explainer = shap.Explainer(
                lambda values: model.predict_proba(values)[:, 1],
                shap.maskers.Independent(baseline, max_samples=24),
                algorithm='exact', feature_names=self.names,
            )

    def values(self, frame):
        inputs = self.transform.transform(frame)
        if self.is_forest:
            return self.explainer(inputs, check_additivity=False).values[..., 1]
        return self.explainer(inputs, silent=True).values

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
