from threading import Lock
from ..models import Alert, Prediction, Transaction

explanation_lock = Lock()

def analyze(session, predictor, values, source, *, timestamps=None):
    inputs = [value.model_dump() for value in values]
    scores = predictor.score(inputs)
    rows = []
    times = [None] * len(inputs) if timestamps is None else timestamps
    for record, value, timestamp in zip(inputs, scores, times, strict=True):
        score = float(value)
        risk = predictor.risk(score)
        with explanation_lock:
            explanation = predictor.explainer.local(record)
        transaction = Transaction(amount=record['amount'], type=record['type'], source=source, inputs=record, timestamp=timestamp)
        transaction.prediction = Prediction(score=score, flagged=risk == 'high', risk=risk,
                                            model_version=predictor.version, explanation=explanation, timestamp=timestamp)
        if risk == 'high':
            transaction.prediction.alert = Alert(created=timestamp, updated=timestamp)
        rows.append(transaction)
    session.add_all(rows)
    session.commit()
    return rows
