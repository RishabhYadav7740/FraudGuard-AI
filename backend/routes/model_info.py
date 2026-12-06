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
    predictor = request.app.state.predictor
    public_features = {key: value for key, value in predictor.features.items() if key != 'background'}
    return {**public_features, 'risk_policy': predictor.metrics.get('risk_policy'), 'model_version': predictor.version}

@router.get('/samples/transactions.csv')
def sample_csv():
    return FileResponse(ROOT / 'data/samples/sample_transactions.csv', filename='sample_transactions.csv')
