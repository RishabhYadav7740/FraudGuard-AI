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



def test_review_policy_and_examples_match_model():
    predictor = Predictor()
    policy = predictor.metrics['risk_policy']
    assert 0 < policy['medium_starts'] < policy['high_starts'] <= 1
    assert policy['validation_bands']['medium'] > 0
    examples = predictor.features['risk_examples']
    assert set(examples) == {'low', 'medium', 'high'}
    actual = predictor.score(list(examples.values()))
    assert all(predictor.risk(score) == expected for expected, score in zip(examples, actual, strict=True))
    for band, record in examples.items():
        contributions = predictor.explainer.local(record)
        assert all(np.isfinite(row['contribution']) for row in contributions)
