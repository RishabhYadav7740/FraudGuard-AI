from threading import Lock
from ..models import Alert, Prediction, Transaction

explanation_lock = Lock()

def analyze(session, predictor, values, source):
    inputs = [value.model_dump() for value in values]
    scores = predictor.score(inputs)
    rows = []
    for record, value in zip(inputs, scores):
        score = float(value)
        risk = predictor.risk(score)
        with explanation_lock:
            explanation = predictor.explainer.local(record)
        transaction = Transaction(amount=record['amount'], type=record['type'], source=source, inputs=record)
        transaction.prediction = Prediction(score=score, flagged=risk == 'high', risk=risk,
                                            model_version=predictor.version, explanation=explanation)
        if risk == 'high':
            transaction.prediction.alert = Alert()
        rows.append(transaction)
    session.add_all(rows)
    session.commit()
    return rows

