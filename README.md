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

PaySim supplies 6,362,620 labeled synthetic transactions. Training uses a deterministic 10% sample with 635,359 rows and 803 label-positive cases. Full elapsed hours define chronological partitions. Opening balances, transaction amount and type, and cyclical time are available at scoring. Account IDs, closing balances and the simulator’s built-in alert are dropped.

Logistic regression, a decision tree, random forest and XGBoost were compared using expanding-window folds, class weighting or training-only undersampling. The weighted Random Forest and Decision Tree tied on validation recall, false alarms and average precision. The forest won the final tie-break with 641 distinct validation scores at hundredth-point resolution, compared with four for the single tree.

On 97,763 previously unused later-hour rows, the forest flagged **406 of 408** labeled fraud cases and **zero** legitimate cases. Holdout alert recall was **99.51%**, precision was **100%**, and F1 was **99.75%**. The two remaining frauds fell in the medium review band. PaySim is synthetic, and real payment performance remains unevaluated.

| Score on the 0–100 scale | Action |
| --- | --- |
| Below approximately 6.454 | Low risk. Routine monitoring. |
| Approximately 6.454 up to 74.826 | Medium risk. Optional manual review. |
| At least approximately 74.826 | High risk. The system creates an alert. |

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

Five notebooks executed. Five local Pytest tests passed. The live Postman collection ran 14 requests with 28 passing assertions. Native Playwright verified eight pages, single and CSV scoring, downloads, transaction filtering, alert updates, simulation stop, mobile navigation and browser console output.

[Desktop analytics](reports/screenshots/dashboard.png) · [Mobile analytics](reports/screenshots/dashboard-mobile.png) · [Prediction and explanation](reports/screenshots/predict.png) · [Model evaluation](reports/screenshots/model.png)

## Vercel demo

[Open the live demo](https://fraudguard-ai-alpha.vercel.app/dashboard)

Import the repository root as a FastAPI project. Root vercel.json builds the React frontend into public/ and serves the Python API at /api on the same origin. /api/health reports the deployed model version. The versioned model and two small attributed PaySim samples enable scoring without retrieving the training dataset during a deploy.

The public demo accepts synthetic examples only. Each new demo instance scores a starter set of synthetic PaySim transactions so analytics and the live feed have data immediately. Its default database is disposable SQLite in the function's temporary filesystem. Instances can restart or scale independently, so demo records and alert changes may reset. A separate PostgreSQL database can be configured with DATABASE_URL as a Vercel server-only environment variable.
