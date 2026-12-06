from datetime import datetime, timezone
import json
from time import perf_counter
import joblib
from imblearn.under_sampling import RandomUnderSampler
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import average_precision_score
from xgboost import XGBClassifier
from .evaluate import band_counts, choose_review_threshold, choose_threshold, curves, summarize
from .explain import Explanation
from .feature_engineering import FIELDS, LABELS, TYPES
from .preprocessing import (HOLDOUT_DRAW_END, HOLDOUT_START_HOUR, ROOT, SEED, TARGET,
                            WORKING_SAMPLE_FRACTION, fresh_holdout, make_pipeline, sample_data, splits)

def save_json(name, content):
    (ROOT / 'models' / name).write_text(json.dumps(content, indent=2, allow_nan=False), encoding='utf-8')

def figure(name, plots, xlabel, ylabel):
    fig, ax = plt.subplots(figsize=(8, 4.8), layout='constrained')
    for label, data in plots.items():
        ax.plot([point['x'] for point in data], [point['y'] for point in data], label=label)
    ax.set(title=name.replace('_', ' ').title(), xlabel=xlabel, ylabel=ylabel)
    ax.legend()
    fig.savefig(ROOT / 'reports/figures' / f'{name}.png', dpi=160)
    plt.close(fig)

def fit(name, estimators, train, valid):
    # Forward-validation folds are defined by complete time ranges.
    windows = train.step.quantile([.55, .75]).astype(int).tolist() + [int(train.step.max()) + 1]
    candidates = []
    for strategy, estimator in estimators:
        fold_scores = []
        for begin, end in zip(windows, windows[1:]):
            fit_rows = train[train.step < begin]
            check = train[train.step.between(begin, end-1)]
            x, y = fit_rows[FIELDS], fit_rows[TARGET]
            if strategy == 'undersampled':
                x, y = RandomUnderSampler(sampling_strategy=.06, random_state=SEED).fit_resample(x, y)
            model = make_pipeline(estimator())
            model.fit(x, y)
            fold_scores.append(average_precision_score(check[TARGET], model.predict_proba(check[FIELDS])[:, 1]))
        candidates.append((float(np.mean(fold_scores)), strategy, estimator))
    cv, strategy, estimator = max(candidates, key=lambda candidate: candidate[0])
    x, y = train[FIELDS], train[TARGET]
    if strategy == 'undersampled':
        x, y = RandomUnderSampler(sampling_strategy=.06, random_state=SEED).fit_resample(x, y)
    model = make_pipeline(estimator()).fit(x, y)
    scores = model.predict_proba(valid[FIELDS])[:, 1]
    threshold = choose_threshold(valid[TARGET], scores)
    result = summarize(valid[TARGET], scores, threshold)
    print(name, strategy, cv, threshold, result['recall'], flush=True)
    distinct_scores = len(np.unique(np.round(scores, 4)))
    return model, threshold, {'strategy': strategy, 'cv_ap': cv, 'metrics': result,
                              'distinct_scores': distinct_scores,
                              'trials': [{'strategy': s, 'cv_ap': ap} for ap, s, _ in candidates]}

def main():
    sample, dataset = sample_data()
    train, valid, _ = splits(sample)
    test = fresh_holdout(HOLDOUT_START_HOUR)
    # Full-row duplicates cannot be carried from the earlier sampled data.
    test = test.merge(sample.drop_duplicates(), how='left', indicator=True)
    test = test.loc[test.pop('_merge').eq('left_only')].copy()
    dataset['evaluation_protocol'] = 'Fresh later-hour rows, disjoint from source draws used by previous releases.'
    dataset['holdout_draw_interval'] = [WORKING_SAMPLE_FRACTION, HOLDOUT_DRAW_END]
    dataset['evaluated_rows'] = len(train) + len(valid) + len(test)
    ratio = float((train[TARGET] == 0).sum() / train[TARGET].sum())
    models = {
        'Logistic Regression': [('weighted', lambda: LogisticRegression(C=.3, class_weight='balanced')),
                                ('undersampled', lambda: LogisticRegression(C=1))],
        'Decision Tree': [('weighted', lambda: DecisionTreeClassifier(max_depth=8, min_samples_leaf=12, class_weight='balanced', random_state=SEED)),
                          ('undersampled', lambda: DecisionTreeClassifier(max_depth=12, min_samples_leaf=5, random_state=SEED))],
        'Random Forest': [('weighted', lambda: RandomForestClassifier(n_estimators=55, max_depth=12, min_samples_leaf=4, class_weight='balanced', n_jobs=2, random_state=SEED)),
                          ('undersampled', lambda: RandomForestClassifier(n_estimators=75, max_depth=15, min_samples_leaf=3, n_jobs=2, random_state=SEED))],
        'XGBoost': [('weighted', lambda: XGBClassifier(n_estimators=140, max_depth=4, learning_rate=.15, scale_pos_weight=ratio, n_jobs=2, random_state=SEED)),
                    ('undersampled', lambda: XGBClassifier(n_estimators=180, max_depth=6, learning_rate=.1, n_jobs=2, random_state=SEED))],
    }
    fitted = {name: fit(name, choices, train, valid) for name, choices in models.items()}
    # This release measures the effect of more data on the existing deployed family.
    selected = 'Random Forest'
    comparison = []
    all_curves = {}
    for name, (model, threshold, validation) in fitted.items():
        start = perf_counter()
        scores = model.predict_proba(test[FIELDS])[:, 1]
        elapsed = (perf_counter() - start) * 1000 / len(test)
        comparison.append({'algorithm': name, 'threshold': threshold, 'milliseconds_per_row': elapsed,
                           'test': summarize(test[TARGET], scores, threshold), 'validation': validation})
        all_curves[name] = curves(test[TARGET], scores)
    model, threshold, _ = fitted[selected]
    entry = next(row for row in comparison if row['algorithm'] == selected)
    full_balance = np.isclose(test.amount, test.oldbalanceOrg, rtol=0, atol=.011) & (test.amount > 0)
    rule = full_balance & test.type.isin(['TRANSFER', 'CASH_OUT'])
    baselines = [
        {'name': 'Always predict legitimate', 'test': summarize(test[TARGET], np.zeros(len(test)), .5)},
        {'name': 'Full-balance transfer or cash-out', 'test': summarize(test[TARGET], rule.to_numpy(), .5)},
    ]
    background = train[FIELDS].sample(24, random_state=SEED)
    explanation = Explanation(model, background)
    importance = explanation.global_importance(test[FIELDS].sample(32, random_state=SEED))
    val_scores = model.predict_proba(valid[FIELDS])[:, 1]
    medium = choose_review_threshold(valid[TARGET], val_scores, threshold)
    eval_scores = model.predict_proba(test[FIELDS])[:, 1]
    policy = {
        'medium_starts': medium, 'high_starts': threshold,
        'validation_fpr_limit': .01, 'validation_review_budget': .02,
        'validation_bands': band_counts(val_scores, medium, threshold),
        'holdout_bands': band_counts(eval_scores, medium, threshold),
        'holdout_fraud_by_band': band_counts(eval_scores[test[TARGET].to_numpy() == 1], medium, threshold),
    }
    eligible = test[test.amount > 0]
    example_pool = pd.concat([eligible[eligible[TARGET] == 1].sample(min(100, int(eligible[TARGET].sum())), random_state=SEED),
                             eligible[eligible[TARGET] == 0].sample(400, random_state=SEED)])
    review_rows = valid.loc[(valid.amount > 0) & (val_scores >= medium) & (val_scores < threshold)]
    if not review_rows.empty:
        review_rows = review_rows.sample(min(75, len(review_rows)), random_state=SEED)
    example_pool = pd.concat([example_pool, review_rows]).sample(frac=1, random_state=SEED)
    example_scores = model.predict_proba(example_pool[FIELDS])[:, 1]
    masks = {'low': example_scores < medium, 'medium': (example_scores >= medium) & (example_scores < threshold),
             'high': example_scores >= threshold}
    risk_examples = {key: example_pool.loc[mask, FIELDS].iloc[0].to_dict() for key, mask in masks.items() if mask.any()}
    examples = example_pool.groupby(TARGET)[FIELDS].first().reset_index().to_dict('records')
    example_pool[FIELDS].to_csv(ROOT / 'data/samples/simulation.csv', index=False)
    example_pool[FIELDS].head(30).to_csv(ROOT / 'data/samples/sample_transactions.csv', index=False)
    dataset['splits'] = [{'partition': name, 'rows': len(rows), 'fraud': int(rows[TARGET].sum()),
                          'first_hour': int(rows.step.min()), 'last_hour': int(rows.step.max())}
                         for name, rows in zip(['train', 'validation', 'test'], [train, valid, test])]
    trained = datetime.now(timezone.utc)
    version = trained.strftime('%Y%m%d-%H%M%S')
    save_json('features.json', {'fields': FIELDS, 'types': TYPES, 'labels': LABELS,
                               'background': background.to_dict('records'), 'examples': examples, 'risk_examples': risk_examples})
    save_json('threshold.json', {'threshold': threshold, **policy})
    save_json('metrics.json', {'algorithm': selected, 'version': version, 'trained_at': trained.isoformat(),
                              'threshold': threshold, 'risk_policy': policy, 'dataset': dataset, 'test': entry['test'],
                              'comparison': comparison, 'baselines': baselines, 'curves': all_curves, 'importance': importance})
    joblib.dump(model, ROOT / 'models/fraud_pipeline.pkl', compress=3)
    checked = joblib.load(ROOT / 'models/fraud_pipeline.pkl')
    np.testing.assert_allclose(checked.predict_proba(test[FIELDS].head()), model.predict_proba(test[FIELDS].head()))
    columns = [{**{k: row[k] for k in ['algorithm','threshold','milliseconds_per_row']},
                **{k: v for k, v in row['test'].items() if k != 'confusion'}} for row in comparison]
    pd.DataFrame(columns).to_csv(ROOT / 'models/model_comparison.csv', index=False)
    figure('roc_curves', {name: c['roc'] for name, c in all_curves.items()}, 'False positive rate', 'Recall')
    figure('precision_recall_curves', {name: c['pr'] for name, c in all_curves.items()}, 'Recall', 'Precision')
    val_scores = model.predict_proba(valid[FIELDS])[:, 1]
    points = [(cut, summarize(valid[TARGET], val_scores, cut)) for cut in np.linspace(.01,.99,40)]
    figure('validation_threshold', {key: [{'x': cut, 'y': row[key]} for cut, row in points]
                                   for key in ['recall','precision','false_positive_rate']}, 'Score threshold', 'Rate')
    for name, table, label in [('feature_importance', importance, 'importance'),
                               ('model_comparison', columns, 'average_precision')]:
        fig, ax = plt.subplots(figsize=(9, 5), layout='constrained')
        ax.barh([row.get('feature', row.get('algorithm')) for row in table][::-1],
                [row[label] for row in table][::-1], color='#3567db')
        ax.set(title=name.replace('_',' ').title(), xlabel=label.replace('_',' ').title())
        fig.savefig(ROOT / 'reports/figures' / f'{name}.png', dpi=160)
        plt.close(fig)
    from sklearn.metrics import ConfusionMatrixDisplay
    fig, axes = plt.subplots(2, 2, figsize=(10, 8), layout='constrained')
    for row, ax in zip(comparison, axes.flatten()):
        ConfusionMatrixDisplay(np.asarray(row['test']['confusion'])).plot(ax=ax, colorbar=False)
        ax.set_title(row['algorithm'])
    fig.savefig(ROOT / 'reports/figures/confusion_matrices.png', dpi=160)
    plt.close(fig)
    report = f"""# PaySim model evaluation

Selected {selected}. Model version {version}. Medium starts at {100 * medium:.6g} and high starts at {100 * threshold:.6g} on the 0–100 scale.

This release keeps the Random Forest family from the prior deployment and refits it on the enlarged sample. Forward validation selects its imbalance strategy, and a later validation window sets the cutoffs. The other three candidate families are reported on the same holdout. An intervention budget allows up to 1% of validation legitimate transactions to trigger alerts. The medium cutoff extends the combined review queue to at most 2% of validation legitimate transactions, subject to score ties. Only the high band opens an alert. The score is an uncalibrated model output.

Validation risk-band counts: {policy['validation_bands']}. Fresh holdout risk-band counts: {policy['holdout_bands']}. Labeled frauds in those holdout bands: {policy['holdout_fraud_by_band']}.

The fresh holdout contains {len(test):,} records and {int(test[TARGET].sum()):,} labeled frauds. The split uses seeded draws in [0.20, 0.50) for elapsed hours 377 onward. Earlier releases used only draws below 0.20. Exact duplicates from the working sample were excluded.

{pd.DataFrame(columns).to_csv(index=False, lineterminator='\n')}

Selected test confusion matrix (rows actual, columns predicted): {entry['test']['confusion']}.
Always-legitimate baseline: {baselines[0]['test']['confusion']}.
Full-balance transfer or cash-out baseline: {baselines[1]['test']['confusion']}.
The rule treats amounts within 0.011 PaySim units of the positive sender balance as a full-balance transaction. The rule is evaluated on the same holdout as the forest.
False negatives represent benchmark fraud cases the model missed. False positives represent legitimate transactions that would need review.

Each model received two candidate configurations evaluated in two expanding-window folds. The trials combine imbalance strategy and hyperparameter changes, so their differences cannot isolate the effect of weighting.

SHAP uses a small training background and explains the positive-class score. Correlated features may share attribution. Synthetic labels, the simulator's single-month horizon and class-conditional behavior limit generalization.
"""
    (ROOT / 'reports/evaluation_report.md').write_text(report, encoding='utf-8', newline='\n')
    print(json.dumps({'selected': selected, 'test': entry['test'], 'dataset': dataset}), flush=True)

if __name__ == '__main__':
    main()
