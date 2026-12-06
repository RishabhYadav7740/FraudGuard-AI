from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler
from .feature_engineering import FIELDS, engineer

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
TARGET = 'isFraud'

# Use fixed hour boundaries across releases so increased coverage is comparable.
VALIDATION_START_HOUR = 323
HOLDOUT_START_HOUR = 377
WORKING_SAMPLE_FRACTION = .20
HOLDOUT_DRAW_END = .50
NUMERIC = engineer(pd.DataFrame({field: [1] for field in FIELDS})).columns.drop('type').tolist()

def make_pipeline(estimator):
    numeric = Pipeline([('missing', SimpleImputer(strategy='median')), ('scale', StandardScaler())])
    categorical = Pipeline([('missing', SimpleImputer(strategy='most_frequent')),
                            ('encode', OneHotEncoder(handle_unknown='ignore', sparse_output=False))])
    preprocess = ColumnTransformer([('numeric', numeric, NUMERIC), ('category', categorical, ['type'])],
                                   verbose_feature_names_out=False)
    return Pipeline([('engineer', FunctionTransformer(engineer)), ('preprocess', preprocess), ('model', estimator)])

def sample_data():
    rng = np.random.default_rng(SEED)
    batches = []
    total = fraud = 0
    for chunk in pd.read_csv(ROOT / 'data/raw/fraud.csv', chunksize=200_000):
        total += len(chunk)
        fraud += int(chunk[TARGET].sum())
        batches.append(chunk.loc[rng.random(len(chunk)) < WORKING_SAMPLE_FRACTION])
    sample = pd.concat(batches, ignore_index=True).drop_duplicates().sort_values('step', kind='stable')
    sample.to_csv(ROOT / 'data/processed/sample.csv', index=False)
    return sample, {'raw_rows': total, 'raw_fraud': fraud, 'rows': len(sample),
                    'fraud': int(sample[TARGET].sum()), 'working_sample_fraction': WORKING_SAMPLE_FRACTION}

def splits(sample):
    return (sample[sample.step < VALIDATION_START_HOUR],
            sample[sample.step.between(VALIDATION_START_HOUR, HOLDOUT_START_HOUR - 1)],
            sample[sample.step >= HOLDOUT_START_HOUR])



def fresh_holdout(first_hour):
    """Use a previously unused 30% of source draws in the later time window."""
    rng = np.random.default_rng(SEED)
    batches = []
    for chunk in pd.read_csv(ROOT / 'data/raw/fraud.csv', chunksize=200_000):
        draws = rng.random(len(chunk))
        batches.append(chunk.loc[(draws >= WORKING_SAMPLE_FRACTION) & (draws < HOLDOUT_DRAW_END) & (chunk.step >= first_hour)])
    return pd.concat(batches, ignore_index=True).drop_duplicates().sort_values('step', kind='stable')
