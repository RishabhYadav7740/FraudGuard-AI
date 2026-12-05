from fastapi.testclient import TestClient
import pandas as pd
from backend.main import create_app
from ml.preprocessing import ROOT

def test_integrated_api(tmp_path):
    app=create_app(f'sqlite:///{(tmp_path / "api.sqlite").as_posix()}')
    pool=pd.read_csv(ROOT/'data/samples/simulation.csv')
    with TestClient(app) as client:
        assert client.get('/health').json()['status']=='ok'
        assert client.get('/model/metrics').status_code==200
        assert client.get('/model/features').status_code==200
        assert client.get('/samples/transactions.csv').status_code==200
        assert client.post('/predict',json={}).status_code==422
        scores=app.state.predictor.score(pool.to_dict('records'))
        example=pool.iloc[int(scores.argmax())].to_dict()
        assert client.post('/predict',json={**example,'amount':-1}).status_code==422
        result=client.post('/predict',json=example)
        assert result.status_code==201, result.text
        row=result.json()
        assert row['explanation'] and row['flagged']
        assert client.get(f'/transactions/{row["id"]}').json()['id']==row['id']
        assert client.get('/transactions/99999').status_code==404
        assert client.get('/transactions',params={'risk':'high','limit':1}).json()['total']==1
        assert client.get('/analytics').json()['flagged']==1
        alerts=client.get('/alerts').json()['rows']
        assert len(alerts)==1
        path=f'/alerts/{alerts[0]["alert_id"]}'
        assert client.patch(path,json={'status':'invalid'}).status_code==422
        assert client.patch(path,json={'status':'under review'}).json()['status']=='under review'
        assert client.post('/predict/batch',files={'file':('bad.csv',b'wrong\n1')}).status_code==422
        assert client.post('/predict/batch',files={'file':('large.csv',b'x'*2097153)}).status_code==413
        assert client.post('/predict/batch',files={'file':('ok.csv',pool.head(2).to_csv(index=False))}).json()['total']==2
        result=client.post('/simulate')
        assert result.status_code==201 and result.json()['source']=='simulation'
        assert client.get('/analytics').json()['total']==4
    with TestClient(app) as restarted:
        assert restarted.get('/analytics').json()['total']==4
        assert restarted.get('/alerts',params={'status':'under review'}).json()['total']==1

