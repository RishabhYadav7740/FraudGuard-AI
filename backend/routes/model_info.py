from pathlib import Path
from fastapi import APIRouter, Request
from fastapi.responses import FileResponse
from ml.preprocessing import ROOT

router = APIRouter(tags=['model'])

@router.get('/model/metrics')
def metrics(request: Request):
    return request.app.state.predictor.metrics

@router.get('/model/features')
def features(request: Request):
    return {key: value for key, value in request.app.state.predictor.features.items() if key != 'background'}

@router.get('/samples/transactions.csv')
def sample_csv():
    return FileResponse(ROOT / 'data/samples/sample_transactions.csv', filename='sample_transactions.csv')

