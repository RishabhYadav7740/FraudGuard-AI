# PaySim model evaluation

Selected Random Forest. Model version 20261206-140245. Medium starts at 6.45375 and high starts at 74.8264 on the 0–100 scale.

The chronological validation set selected the model and cutoffs. Candidates rank by validation recall, fewer false positives, average precision, and then the number of distinct scores to two decimal places on the 0–100 scale. An intervention budget allows up to 1% of validation legitimate transactions to trigger alerts. The medium cutoff extends the combined review queue to at most 2% of validation legitimate transactions, subject to score ties. Only the high band opens an alert. The score is an uncalibrated model output.

Validation risk-band counts: {'low': 93575, 'medium': 1909, 'high': 52}. Fresh holdout risk-band counts: {'low': 95204, 'medium': 2153, 'high': 406}. Labeled frauds in those holdout bands: {'low': 0, 'medium': 2, 'high': 406}.

The fresh holdout contains 97,763 records and 408 labeled frauds. These later-hour rows come from a different decile of the original seeded row draws, and exact duplicates from the original sampled data were excluded.

algorithm,threshold,milliseconds_per_row,accuracy,precision,recall,f1,roc_auc,average_precision,specificity,false_positive_rate
Logistic Regression,0.8570555057857662,0.0007170105256462718,0.9883186890745987,0.22652757078986588,0.7450980392156863,0.3474285714285714,0.9811604185611381,0.5589714716321449,0.9893379898310307,0.010662010168969236
Decision Tree,0.9999260512128217,0.0006911377514631186,0.999887482994589,0.9974937343358395,0.9754901960784313,0.9863692688971499,0.999999647540183,0.9998909313650395,0.9999897283139028,1.0271686097272868e-05
Random Forest,0.748263984892006,0.0020006229349952558,0.9999795423626525,1.0,0.9950980392156863,0.9975429975429976,1.0,1.0,1.0,0.0
XGBoost,0.3866484761238098,0.0016647719483147243,0.9997954236265254,0.9575471698113207,0.9950980392156863,0.9759615384615384,0.9999908863961589,0.9978197489921535,0.9998151096502491,0.0001848903497509116


Selected test confusion matrix (rows actual, columns predicted): [[97355, 0], [2, 406]].
False negatives represent benchmark fraud cases the model missed. False positives represent legitimate transactions that would need review.

Each model received two candidate configurations evaluated in two expanding-window folds. The trials combine imbalance strategy and hyperparameter changes, so their differences cannot isolate the effect of weighting.

SHAP uses a small training background and explains the positive-class score. Correlated features may share attribution. Synthetic labels, the simulator's single-month horizon and class-conditional behavior limit generalization.
