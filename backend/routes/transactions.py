from typing import Annotated
from fastapi import APIRouter, HTTPException, Query, Request
from sqlalchemy import func, select
from ..models import Prediction, Transaction
from ..schemas import Filters, TransactionResult
from ..services.transaction_service import row_dict, selection

router = APIRouter(tags=['transactions'])

@router.get('/transactions')
def listing(request: Request, filters: Annotated[Filters, Query()]):
    query = selection(filters)
    ordering = {'newest': Transaction.id.desc(), 'oldest': Transaction.id.asc(),
                'amount': Transaction.amount.desc(), 'risk': Prediction.score.desc()}
    with request.app.state.sessions() as session:
        total = session.scalar(select(func.count()).select_from(query.subquery()))
        rows = session.scalars(query.order_by(ordering[filters.sort], Transaction.id.desc()).offset(filters.offset).limit(filters.limit))
        return {'rows': [row_dict(row) for row in rows], 'total': total, 'offset': filters.offset, 'limit': filters.limit}

@router.get('/transactions/{id}', response_model=TransactionResult)
def details(id: int, request: Request):
    with request.app.state.sessions() as session:
        row = session.get(Transaction, id)
        if row is None:
            raise HTTPException(404, 'Transaction not found')
        return row_dict(row)

