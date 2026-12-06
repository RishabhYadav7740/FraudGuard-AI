from datetime import datetime, timedelta, timezone
from sqlalchemy import false, select
from sqlalchemy.orm import joinedload
from ..models import Prediction, Transaction

def iso(timestamp):
    return timestamp.replace(tzinfo=timezone.utc).isoformat() if timestamp.tzinfo is None else timestamp.isoformat()

def row_dict(row):
    prediction = row.prediction
    return {'id': row.id, 'prediction_id': prediction.id, 'timestamp': iso(row.timestamp),
            'amount': row.amount, 'type': row.type, 'score': prediction.score, 'flagged': prediction.flagged,
            'risk': prediction.risk, 'source': row.source, 'model_version': prediction.model_version,
            'inputs': row.inputs, 'explanation': prediction.explanation}

def alert_dict(alert):
    return {**row_dict(alert.prediction.transaction), 'alert_id': alert.id, 'status': alert.status,
            'message': alert.message, 'created': iso(alert.created), 'updated': iso(alert.updated)}

def selection(filters):
    query = select(Transaction).join(Transaction.prediction).options(joinedload(Transaction.prediction).joinedload(Prediction.alert))
    if filters.start:
        query = query.where(Transaction.timestamp >= datetime.combine(filters.start, datetime.min.time(), timezone.utc))
    if filters.end:
        query = query.where(Transaction.timestamp < datetime.combine(filters.end + timedelta(days=1), datetime.min.time(), timezone.utc))
    if filters.type:
        query = query.where(Transaction.type == filters.type)
    if filters.risk:
        query = query.where(Prediction.risk == filters.risk)
    if filters.source:
        query = query.where(Transaction.source == filters.source)
    if filters.search:
        term = filters.search.strip()
        if term.isascii() and term.isdecimal() and int(term) <= 2_147_483_647:
            query = query.where(Transaction.id == int(term))
        elif term:
            query = query.where(Transaction.type.contains(term.upper(), autoescape=True))
    return query
