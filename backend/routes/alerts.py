from fastapi import APIRouter, HTTPException, Query, Request
from sqlalchemy import func, select
from ..models import Alert
from ..schemas import AlertUpdate, Status
from ..services.transaction_service import alert_dict

router = APIRouter(tags=['alerts'])

@router.get('/alerts')
def listing(request: Request, status: Status | None = None, offset: int = Query(0, ge=0), limit: int = Query(25, ge=1, le=250)):
    query = select(Alert)
    if status:
        query = query.where(Alert.status == status)
    with request.app.state.sessions() as session:
        total = session.scalar(select(func.count()).select_from(query.subquery()))
        rows = session.scalars(query.order_by(Alert.id.desc()).offset(offset).limit(limit))
        return {'rows': [alert_dict(row) for row in rows], 'total': total}

@router.patch('/alerts/{id}')
def update(id: int, value: AlertUpdate, request: Request):
    with request.app.state.sessions() as session:
        alert = session.get(Alert, id)
        if alert is None:
            raise HTTPException(404, 'Alert not found')
        alert.status = value.status
        session.commit()
        return alert_dict(alert)

