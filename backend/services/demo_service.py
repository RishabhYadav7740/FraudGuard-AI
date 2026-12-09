"""Populate a fresh, disposable hosted database with scored PaySim examples."""
from datetime import datetime, timedelta, timezone

from sqlalchemy import select, text

from ..models import Transaction
from ..schemas import TransactionInput
from .fraud_service import analyze


def seed_demo(session, predictor, pool):
    # The SQLite write lock makes the check and insert atomic on this instance.
    session.execute(text('BEGIN IMMEDIATE'))
    existing = session.scalar(select(Transaction.id).where(Transaction.source == 'simulation').limit(1))
    if existing is not None:
        return

    scores = predictor.score(pool)
    by_band = {'low': [], 'medium': [], 'high': []}
    for record, score in zip(pool, scores, strict=True):
        by_band[predictor.risk(score)].append(record)
    review = by_band['medium'][:12]
    flagged = by_band['high'][:6]
    examples = by_band['low'][:120 - len(review) - len(flagged)]
    for position, record in enumerate(review, start=1):
        examples.insert(9 * position - 1, record)
    for position, record in enumerate(flagged, start=1):
        examples.insert(20 * position - 1, record)

    now = datetime.now(timezone.utc)
    timestamps = [
        now - timedelta(hours=144 - 142 * index / 119)
        for index in range(len(examples))
    ]
    values = [TransactionInput.model_validate(record) for record in examples]
    analyze(session, predictor, values, 'simulation', timestamps=timestamps)
