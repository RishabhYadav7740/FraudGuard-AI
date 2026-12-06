import numpy as np
import pandas as pd
from ml.feature_engineering import engineer, FIELDS
from ml.preprocessing import splits

def test_engineering_uses_opening_information():
    row = dict(zip(FIELDS, [24, 'TRANSFER', 50, 0, 200]))
    raw = pd.DataFrame([dict(row, isFraud=1, isFlaggedFraud=1, newbalanceOrig=12)])
    derived = engineer(raw)
    assert derived.iloc[0].amount_to_balance == 50
    assert derived.iloc[0].remaining_balance == -50
    assert not {'isFraud','isFlaggedFraud','newbalanceOrig','step'} & set(derived)
    np.testing.assert_allclose(derived.hour_cos, [1])

def test_temporal_hours_do_not_overlap():
    sample = pd.DataFrame({'step':range(1,744)})
    train, validation, test = splits(sample)
    assert train.step.max() == 322
    assert validation.step.min() == 323 and validation.step.max() == 376
    assert test.step.min() == 377
