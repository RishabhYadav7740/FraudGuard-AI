from collections import Counter, defaultdict
from typing import Annotated
from fastapi import APIRouter, Query, Request
from ..models import Transaction
from ..schemas import Filters
from ..services.transaction_service import alert_dict, iso, row_dict, selection

router = APIRouter(tags=['analytics'])

@router.get('/analytics')
def analytics(request: Request, filters: Annotated[Filters, Query()]):
    with request.app.state.sessions() as session:
        rows = list(session.scalars(selection(filters).order_by(Transaction.id.desc())))
        flagged = [row for row in rows if row.prediction.flagged]
        alerts = [row.prediction.alert for row in flagged if row.prediction.alert]
        daily = defaultdict(lambda: {'total': 0, 'flagged': 0})
        bands = Counter({'Under 1K':0, '1K–10K':0, '10K–100K':0, '100K and above':0})
        for row in rows:
            day = daily[iso(row.timestamp)[:10]]
            day['total'] += 1
            day['flagged'] += row.prediction.flagged
            bands['Under 1K' if row.amount < 1000 else '1K–10K' if row.amount < 10000 else '10K–100K' if row.amount < 100000 else '100K and above'] += 1
        total = len(rows)
        return {'total': total, 'legitimate': total-len(flagged), 'flagged': len(flagged),
                'flagged_rate': len(flagged)/total if total else 0,
                'value': sum(row.amount for row in rows), 'flagged_value': sum(row.amount for row in flagged),
                'pending': sum(alert.status == 'pending' for alert in alerts),
                'average_score': sum(row.prediction.score for row in rows)/total if total else 0,
                'daily': [{'day': day, **daily[day]} for day in sorted(daily)],
                'risks': dict(Counter(row.prediction.risk for row in rows)),
                'flagged_types': dict(Counter(row.type for row in flagged)), 'bands': dict(bands),
                'high_risk': [row_dict(row) for row in flagged[:8]],
                'alerts': [alert_dict(alert) for alert in alerts[:8]]}

