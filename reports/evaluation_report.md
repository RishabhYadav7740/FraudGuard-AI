# PaySim model evaluation

Selected Decision Tree. Model version 20261205-162438. Score threshold 0.999926.

The chronological validation set selected the model and cutoff. The cutoff maximizes recall with a validation false-positive rate of at most 1%. The cap is an operating choice for this portfolio demo. Scores are uncalibrated and are displayed as model risk scores.

The holdout contains 96,929 records and 391 labeled frauds.

algorithm,threshold,milliseconds_per_row,accuracy,precision,recall,f1,roc_auc,average_precision,specificity,false_positive_rate
Logistic Regression,0.8570555057857662,0.0005877425744592866,0.9877023388253258,0.20486366985998525,0.710997442455243,0.3180778032036613,0.9797477414907155,0.4699189434357588,0.9888230541341233,0.011176945865876649
Decision Tree,0.9999260512128217,0.000584346274035659,0.9999174653612438,1.0,0.979539641943734,0.9896640826873385,1.0,1.0,1.0,0.0
Random Forest,0.748263984892006,0.0015891570117102293,1.0,1.0,1.0,1.0,1.0,1.0,1.0,0.0
XGBoost,0.3866484761238098,0.0013009512116423164,0.9997008119345088,0.9414634146341463,0.9872122762148338,0.9637952559300874,0.9998846246305405,0.9934876050388839,0.9997513932337525,0.00024860676624748805


Selected test confusion matrix (rows actual, columns predicted): [[96538, 0], [8, 383]].
False negatives represent benchmark fraud cases the model missed. False positives represent legitimate transactions that would need review.

Each model received two candidate configurations evaluated in two expanding-window folds. The trials combine imbalance strategy and hyperparameter changes, so their differences cannot isolate the effect of weighting.

SHAP uses a small training background and explains the positive-class score. Correlated features may share attribution. Synthetic labels, the simulator's single-month horizon and class-conditional behavior limit generalization.
