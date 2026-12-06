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
    review = by_band['medium'][:4]
    examples = by_band['low'][:14 - len(review)] + review
    flagged = by_band['high']
    for position, record in enumerate(flagged[:4], start=1):
        examples.insert(4 * position - 1, record)

    now = datetime.now(timezone.utc)
    offsets = (120, 115, 96, 91, 87, 72, 69, 64, 49, 47, 44, 40, 24, 22, 21, 18, 5, 2)
    timestamps = [now - timedelta(hours=offset) for offset in offsets[:len(examples)]]
    values = [TransactionInput.model_validate(record) for record in examples]
    analyze(session, predictor, values, 'simulation', timestamps=timestamps)
