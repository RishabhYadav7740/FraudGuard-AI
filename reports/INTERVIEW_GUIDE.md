# FraudGuard AI interview guide

## 30 seconds

I built a full-stack transaction-risk application. I compared four classifiers on PaySim using chronological validation and held out later hours for final scoring. The FastAPI service loads the fitted pipeline, returns a risk score and SHAP explanation, and stores flagged predictions for review. A React dashboard lets users score individual or batch transactions, inspect history, and replay synthetic activity.

## Two minutes

The project starts with the PaySim synthetic mobile money benchmark. I selected it because its amounts, types and opening balances support an understandable scoring form. To fit the laptop I drew a reproducible, label-independent 10% sample and partitioned by complete hours. The pipeline removes closing balances, account identifiers and the simulator's existing flag, then derives amount-to-balance and cyclical time features. I compared logistic regression, one decision tree, random forest and XGBoost with both weighted and training-only undersampled candidates.

I selected a weighted decision tree using validation recall at a false-positive rate capped at 1%, with average precision as a tie-breaker. The final holdout had 391 labeled frauds and the model flagged 383, with zero false positives in that interval. I would treat that as a benchmark result because simulator patterns make the classes unusually separable. FastAPI validates each transaction and uses the same pipeline shipped by training. A single database commit writes the transaction, prediction and any alert. React displays stored operational data and SHAP contributions that show which features raised or lowered a score.

## Technical discussion

Training fits the feature function, imputation, one-hot encoding, scaling and estimator as one pipeline. Expanding windows compare candidate configurations within the training period, then validation fixes the cutoff. The Joblib artifact is reopened and checked against the fitted estimator. The API loads it once per worker. A SHAP baseline made from training records anchors local contributions in score units. SQLAlchemy connects to SQLite locally and can use PostgreSQL through Psycopg. Transaction history and alerts query stored database rows, and the dashboard aggregates those records. The browser advances the simulation one API call at a time.

## Interview questions

1. **Why PaySim?** The opening balances, amount and type fit a usable transaction form and the elapsed hour supports chronological evaluation.
2. **Why call the data synthetic?** PaySim generates records from aggregated operational patterns and injects labeled behaviors.
3. **How large is the input?** The source has 6,362,620 rows and the working sample retained 635,359.
4. **How did you sample?** Independent 10% Bernoulli draws from a fixed generator seed while streaming chunks in source order.
5. **Why a time split?** Later simulator hours provide a closer approximation of scoring future examples.
6. **What were the exact partitions?** Training hours 1–322, validation 323–376 and holdout 377–741.
7. **What is leakage?** It occurs when an input or procedure exposes information unavailable at intended inference.
8. **Which features were excluded?** Current labels, the simulator flag, account IDs and after-transaction balances.
9. **Which inputs are supplied?** Elapsed simulation hour, transaction type, amount and the two opening balances.
10. **Why engineer a ratio?** It represents the amount in the context of the sender's available balance.
11. **How did you handle a zero opening balance?** The engineering denominator floors the opening balance at one.
12. **Why use sine and cosine?** They encode the continuous wrap from the last hour to the first hour of the day.
13. **Why logistic regression?** It gives a simple linear baseline with inexpensive scoring.
14. **Why use a decision tree?** A tree can learn threshold interactions and rehearse a small interpretable model.
15. **Why random forest?** Bagging trees can reduce instability and capture nonlinear effects.
16. **Why XGBoost?** Boosting models nonlinear interactions and supports positive-class weighting.
17. **How did you handle imbalance?** Compare weighted configurations and undersampling confined to each fit window.
18. **Why undersampling over vanilla SMOTE for the trial?** It keeps real combinations of transaction type and balances intact.
19. **Can the trials isolate resampling effects?** Hyperparameters also changed, so the trials compare configurations as a whole.
20. **How was the cutoff set?** Maximize validation recall subject to a 1% false-positive rate limit.
21. **Why average precision?** It emphasizes precision and recall under class imbalance and summarizes ranking.
22. **What was the holdout result?** 383 caught frauds, 8 missed frauds, zero false positives and 96,538 true negatives.
23. **How would you validate in production?** Use multi-period confirmed labels, realistic operational costs, calibration checks and ongoing drift monitoring.
24. **Why call the output a score?** Training weights and a benchmark with varying base rates make probability interpretation inappropriate without calibration.
25. **What does SHAP show?** A baseline-dependent additive contribution from each modeled input to the score.
26. **Does SHAP prove causation?** It describes model behavior under the chosen background, and dependent features can share credit.
27. **How are artifacts served?** FastAPI loads Joblib and metadata during lifespan initialization.
28. **How does the UI request scores?** Axios posts validated JSON or multipart CSV to FastAPI and React renders returned rows.
29. **How are transactions connected to alerts?** A transaction has one prediction and a prediction can have one alert.
30. **What gives atomicity?** The service adds all objects and commits the database transaction once after validation and scoring.
31. **Where does the dashboard get its counts?** It requests filtered summaries computed from persisted transactions and predictions.
32. **What is the difference between SQLite and PostgreSQL here?** SQLite stores the local demo in a single file. PostgreSQL is available for configured shared deployments through SQLAlchemy.
33. **How does the simulator stop?** The browser clears its next timer. A request already sent can finish and is surfaced in the UI.
34. **How was the API checked?** Pytest exercises validation, scoring, persistence across restart, alerts and all main routes using a real model and temporary database.

## Resume bullets

- Built a FastAPI and React transaction-risk application with single and CSV scoring, SHAP explanations, SQLAlchemy persistence and an eight-page analyst workspace.
- Compared four classifiers across 635,359 sampled PaySim transactions using expanding-window tuning and chronological validation. The selected tree caught 383 of 391 benchmark fraud cases in the holdout.
- Implemented validation, atomic prediction and alert persistence, investigation status updates and replay of held-out transactions through the scoring API.

