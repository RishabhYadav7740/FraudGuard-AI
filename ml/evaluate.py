import numpy as np
from sklearn import metrics

def summarize(y, scores, threshold):
    labels = scores >= threshold
    tn, fp, fn, tp = metrics.confusion_matrix(y, labels, labels=[0, 1]).ravel()
    return {
        'accuracy': metrics.accuracy_score(y, labels),
        'precision': metrics.precision_score(y, labels, zero_division=0),
        'recall': metrics.recall_score(y, labels, zero_division=0),
        'f1': metrics.f1_score(y, labels, zero_division=0),
        'roc_auc': min(1.0, metrics.roc_auc_score(y, scores)),
        'average_precision': min(1.0, metrics.average_precision_score(y, scores)),
        'specificity': tn / (tn + fp),
        'false_positive_rate': fp / (tn + fp),
        'confusion': [[int(tn), int(fp)], [int(fn), int(tp)]],
    }

def choose_threshold(y, scores):
    fpr, tpr, thresholds = metrics.roc_curve(y, scores, drop_intermediate=False)
    allowed = np.flatnonzero((fpr <= .01) & np.isfinite(thresholds))
    if not len(allowed):
        return 1.0
    winner = max(allowed, key=lambda i: (tpr[i], -fpr[i], thresholds[i]))
    return float(thresholds[winner])

def curves(y, scores):
    fpr, tpr, _ = metrics.roc_curve(y, scores)
    precision, recall, _ = metrics.precision_recall_curve(y, scores)
    def points(x, y):
        indices = np.unique(np.linspace(0, len(x) - 1, min(400, len(x)), dtype=int))
        return [{'x': float(x[i]), 'y': float(y[i])} for i in indices]
    return {'roc': points(fpr, tpr), 'pr': points(recall, precision)}



def choose_review_threshold(y, scores, alert_threshold, workload_limit=.02):
    """Choose the highest-coverage cutoff within the validation review budget."""
    fpr, _, thresholds = metrics.roc_curve(y, scores, drop_intermediate=False)
    candidates = np.flatnonzero((fpr <= workload_limit) & (thresholds < alert_threshold))
    if not len(candidates):
        return float(np.nextafter(alert_threshold, 0.0))
    chosen = max(candidates, key=lambda i: (fpr[i], -thresholds[i]))
    return float(thresholds[chosen])


def band_counts(scores, medium_starts, high_starts):
    high = int(np.sum(scores >= high_starts))
    low = int(np.sum(scores < medium_starts))
    return {'low': low, 'medium': len(scores) - low - high, 'high': high}
