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


def test_public_demo_seeds_history_once(tmp_path):
    url = f"sqlite:///{(tmp_path / 'hosted-demo.sqlite').as_posix()}"
    app = create_app(database_url=url, url_prefix='/api', seed_public_demo=True)
    with TestClient(app) as client:
        analytics = client.get('/api/analytics').json()
        assert all(row['amount'] > 0 for row in app.state.simulation)
        assert analytics['total'] == 120
        assert analytics['risks'] == {'low': 102, 'medium': 12, 'high': 6}
        assert analytics['flagged'] == analytics['pending'] == 6
        assert len(analytics['daily']) >= 5

        history = client.get('/api/transactions', params={'source': 'simulation'}).json()
        assert history['total'] == 120
        assert all(row['source'] == 'simulation' and row['explanation'] for row in history['rows'])
        assert client.get('/api/transactions', params={'source': 'manual'}).json()['total'] == 0

        simulation = client.post('/api/simulate')
        assert simulation.status_code == 201
        assert simulation.json()['source'] == 'simulation'
        assert client.get('/api/analytics').json()['total'] == 121

    with TestClient(app) as client:
        assert client.get('/api/analytics').json()['total'] == 121


def test_public_examples_exercise_distinct_review_actions(tmp_path):
    app = create_app(f"sqlite:///{(tmp_path / 'risk-examples.sqlite').as_posix()}", url_prefix='/api')
    with TestClient(app) as client:
        schema = client.get('/api/model/features').json()
        assert schema['risk_policy']['medium_starts'] < schema['risk_policy']['high_starts']
        for band, example in schema['risk_examples'].items():
            res = client.post('/api/predict', json=example)
            assert res.status_code == 201
            row = res.json()
            assert row['risk'] == band and row['flagged'] == (band == 'high')
            assert row['model_version'] == schema['model_version']
        assert client.get('/api/analytics').json()['risks'] == {'low': 1, 'medium': 1, 'high': 1}
        assert client.get('/api/alerts').json()['total'] == 1
