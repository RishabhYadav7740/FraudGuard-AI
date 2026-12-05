import pandas as pd
import numpy as np
from ml.predict import Predictor
from ml.preprocessing import ROOT

def test_model_round_trip_unseen_category_and_saved_results():
    predictor = Predictor()
    sample = pd.read_csv(ROOT / 'data/samples/sample_transactions.csv').head(2).to_dict('records')
    scores = predictor.score(sample)
    np.testing.assert_allclose(scores,predictor.score(sample))
    sample[0]['type'] = 'NEW_CATEGORY'
    assert 0 <= predictor.score(sample)[0] <= 1
    del sample[0]['oldbalanceDest']
    assert np.isfinite(predictor.score(sample)).all()
    confusion = predictor.metrics['test']['confusion']
    assert sum(map(sum,confusion)) == predictor.metrics['dataset']['splits'][-1]['rows']
    assert 0 < predictor.threshold <= 1

