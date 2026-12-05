from fastapi import APIRouter, Request
from ..schemas import TransactionResult
from ..services.fraud_service import analyze
from ..services.simulation_service import sample
from ..services.transaction_service import row_dict

router = APIRouter(tags=['simulation'])

@router.post('/simulate', response_model=TransactionResult, status_code=201)
def simulate(request: Request):
    with request.app.state.sessions() as session:
        value = sample(request.app.state.simulation)
        return row_dict(analyze(session, request.app.state.predictor, [value], 'simulation')[0])

