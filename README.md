# FraudGuard AI

FraudGuard AI is a local portfolio project for scoring synthetic mobile money transactions, explaining model decisions and following up on alerts. It combines a reproducible PaySim benchmark with an eight-page React workspace, a FastAPI service and persistent transaction history.

## Quick start on Windows

On this laptop the environment and trained model are already installed. Double-click **START_PROJECT.bat**. For a fresh checkout, install Python 3.14, Node.js 24 and PowerShell 7, then run scripts/setup.ps1 once. The dashboard opens once the services are ready. Use **STOP_PROJECT.bat** to stop the project. Default ports are 5173 and 8000. Startup picks an available alternative and reports its URLs.

The laptop's Windows application control blocks Vite's native Rollup module. Startup therefore uses a Webpack fallback. Vite stays configured for the standard build on other systems. SQLite is the local database. Set DATABASE_URL to a SQLAlchemy PostgreSQL URL for a configured PostgreSQL instance.

| Surface | Default |
| --- | --- |
| Dashboard | http://127.0.0.1:5173/dashboard |
| API | http://127.0.0.1:8000 |
| OpenAPI UI | http://127.0.0.1:8000/docs |

## Workflow and results

The source CSV contains 6,362,620 synthetic records. A seeded, label-independent 20% working sample retained 1,272,311 rows. The model fits on 886,657 rows (hours 1–322) and tunes cutoffs on 190,962 rows (hours 323–376). The holdout has 292,611 previously unused rows from hours 377–743, selected with the 0.20–0.50 interval of the same seeded draws.

Opening balances, amount, transaction type and cyclical time are available at scoring. The pipeline drops account IDs, closing balances and the simulator’s built-in flag.

The larger-data release refits the previously deployed Random Forest. Logistic regression, a decision tree and XGBoost were refit and evaluated on the same test set. Training folds compare class weighting and undersampling. The validation interval fixes both cutoffs before the test.

The Random Forest flagged 1,202 of 1,211 labeled frauds and 0 legitimate transactions on the holdout. Accuracy was 99.9969242441% (292,602/292,611), precision was 100% (1,202/1,202), recall was 99.2568125516% (1,202/1,211), and F1 was 99.6270203067% (2,404/2,413). The full-balance rule caught 1,175 and raised 0 false alerts on the same holdout. PaySim's simulated attack patterns make this a strong baseline. Real payment performance remains unevaluated.

| Score on the 0–100 scale | Action |
| --- | --- |
| Below approximately 6.5692726 | Low risk. Routine monitoring. |
| Approximately 6.5692726 up to 77.420578 | Medium risk. Optional manual review. |
| At least approximately 77.420578 | High risk. The system creates an alert. |

The unrounded cutoffs drive decisions. Scores are uncalibrated ranking signals. The single prediction page includes labeled PaySim examples for all three risk bands, and the published demo starts with examples from each band.

See [dataset provenance](data/DATASET.md), [evaluation report](reports/evaluation_report.md), [the complete architecture and ER diagrams](reports/architecture.md) and [API contract](reports/api.md).

## Workspaces

Overview, analytics, single prediction, CSV batch, transactions, alerts, model performance and simulated live monitoring. Respond to alerts by changing their investigation status. Operational charts derive from stored predictions. Scores are uncalibrated model risk scores and flags indicate cases for review.

## Repository guide

| Path | Contents |
| --- | --- |
| data | Source provenance, local CSV, reproducible sample and simulation rows |
| notebooks | EDA, preprocessing, training, test evaluation and SHAP |
| ml, models | Feature definition, training and generated artifacts |
| backend, database | Routes, score service, transaction persistence and initialization |
| frontend | React, React Router, Axios, Lucide and Recharts |
| scripts, tests | Launchers, notebook execution, test and verification workflows |
| reports, logs | Figures, screenshots, reports and test outcomes |
| .github/workflows | CI for data-independent tests and standard Vite build |

## Reproduce

```powershell
pwsh -File scripts/setup.ps1
.\.venv\Scripts\python.exe -m ml.train
.\.venv\Scripts\python.exe scripts/notebooks.py
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe scripts/browser_check.py
```

Run the browser checks with the project running and Google Chrome installed. The checks create demo transactions. See [screenshots](reports/screenshots/) and [development status](PROJECT_STATUS.md).

## Deployment configuration

Build model and simulation artifacts prior to a backend container build. With Docker installed and a local POSTGRES_PASSWORD set in .env, run `docker compose up --build`. On Render, set DATABASE_URL and CORS_ORIGINS and use locally built artifacts when preparing the container. The Git repo excludes those artifacts and the dataset. The frontend can build in Vercel from the frontend directory with VITE_API_URL set to the API origin. The configurations are for a demonstration with loopback or appropriately restricted network access.

The system lacks real-world model validation, authentication and authorization for shared multi-user deployment. Current analytics aggregate filtered records in application memory. Future work could test drift on multi-period data, measure real-world alert costs, and add SQL grouping, authentication and audit trails before wider deployment.



## Final verification

For the expanded benchmark release, all five notebooks executed and eight local Pytest tests passed. In the initial release, the live Postman collection ran 14 requests with 28 passing assertions and native Playwright covered all eight pages.

Original demo screenshots · [Desktop analytics](reports/screenshots/dashboard.png) · [Mobile analytics](reports/screenshots/dashboard-mobile.png) · [Prediction and explanation](reports/screenshots/predict.png) · [Model evaluation](reports/screenshots/model.png)

## Vercel demo

[Open the live demo](https://fraudguard-ai-alpha.vercel.app/dashboard)

Import the repository root as a FastAPI project. Root vercel.json builds the React frontend into public/ and serves the Python API at /api on the same origin. /api/health reports the deployed model version. The versioned model and two small attributed PaySim samples enable scoring without retrieving the training dataset during a deploy.

The public demo accepts synthetic examples only. Each new demo instance scores a starter set of 120 synthetic PaySim transactions so analytics and the live feed have data immediately. Its default database is disposable SQLite in the function's temporary filesystem. Instances can restart or scale independently, so demo records and alert changes may reset. A separate PostgreSQL database can be configured with DATABASE_URL as a Vercel server-only environment variable.
