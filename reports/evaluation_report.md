# PaySim model evaluation

Selected Random Forest. Model version 20261206-151440. Medium starts at 6.56927 and high starts at 77.4206 on the 0–100 scale.

This release keeps the Random Forest family from the prior deployment and refits it on the enlarged sample. Forward validation selects its imbalance strategy, and a later validation window sets the cutoffs. The other three candidate families are reported on the same holdout. An intervention budget allows up to 1% of validation legitimate transactions to trigger alerts. The medium cutoff extends the combined review queue to at most 2% of validation legitimate transactions, subject to score ties. Only the high band opens an alert. The score is an uncalibrated model output.

Validation risk-band counts: {'low': 187036, 'medium': 3816, 'high': 110}. Fresh holdout risk-band counts: {'low': 285063, 'medium': 6346, 'high': 1202}. Labeled frauds in those holdout bands: {'low': 0, 'medium': 9, 'high': 1202}.

The fresh holdout contains 292,611 records and 1,211 labeled frauds. The split uses seeded draws in [0.20, 0.50) for elapsed hours 377 onward. Earlier releases used only draws below 0.20. Exact duplicates from the working sample were excluded.

algorithm,threshold,milliseconds_per_row,accuracy,precision,recall,f1,roc_auc,average_precision,specificity,false_positive_rate
Logistic Regression,0.831184340653695,0.0006803353257420324,0.9855917925163442,0.18704436575713393,0.7415359207266722,0.2987358616101131,0.9786454752732756,0.5356833374484689,0.9866060398078242,0.013393960192175704
Decision Tree,0.9991890889036006,0.0006565576823532752,0.9999897474804433,0.9975288303130149,1.0,0.9987628865979381,0.999999674115166,0.9998960042452721,0.9999897048730267,1.029512697323267e-05
Random Forest,0.7742057812538147,0.0017802047769976779,0.99996924244133,1.0,0.9925681255161024,0.9962702030667219,1.0,1.0,1.0,0.0
XGBoost,0.963045060634613,0.0020048555933146646,0.9998667172457631,0.9787581699346405,0.9892650701899257,0.9839835728952772,0.9999898238918358,0.9972548848342213,0.999910775566232,8.922443376801647e-05


Selected test confusion matrix (rows actual, columns predicted): [[291400, 0], [9, 1202]].
Always-legitimate baseline: [[291400, 0], [1211, 0]].
Full-balance transfer or cash-out baseline: [[291400, 0], [36, 1175]].
The rule treats amounts within 0.011 PaySim units of the positive sender balance as a full-balance transaction. The rule is evaluated on the same holdout as the forest.
False negatives represent benchmark fraud cases the model missed. False positives represent legitimate transactions that would need review.

Each model received two candidate configurations evaluated in two expanding-window folds. The trials combine imbalance strategy and hyperparameter changes, so their differences cannot isolate the effect of weighting.

SHAP uses a small training background and explains the positive-class score. Correlated features may share attribution. Synthetic labels, the simulator's single-month horizon and class-conditional behavior limit generalization.
