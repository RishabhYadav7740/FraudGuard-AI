# FraudGuard AI project status

Project root is D:\FraudGuard-AI. The Windows Desktop redirects through OneDrive, so the user asked to place all project files on D:.

| Phase | Result and evidence |
|---|---|
| 1. Windows inventory | Python 3.14, Git, VS Code and a bundled Node 24 detected. 7.3 GiB RAM and roughly 336 GiB free on D: at setup. Docker and PostgreSQL commands unavailable. |
| 2. Project setup | User created the D: directory after Windows denied root-level creation. Initialized Git, created isolated .venv and installed dependencies. npm and a portable Node executable are cached locally. |
| 3. Dataset | Compared four datasets. Downloaded the CC BY-SA 4.0 PaySim archive through the publisher's Kaggle distribution. Extracted and hashed the original CSV. See data/DATASET.md. |
| 4. EDA | Executed 01_eda.ipynb and generated the working sample's distribution and correlation plots. |
| 5. Preprocessing | Added shared pre-transaction features and whole-hour partitions, with imbalance handling inside training windows. |
| 6. Training | Ran python -m ml.train. Compared two configurations per algorithm for logistic regression, decision tree, random forest and XGBoost. |
| 7. Evaluation | Refitted the Random Forest on 886,657 rows and evaluated on 292,611 fresh later-hour rows. The Random Forest flagged 1,202 of 1,211 labeled frauds and 0 legitimate transactions on the holdout. Accuracy was 99.9969242441% (292,602/292,611), precision was 100% (1,202/1,202), recall was 99.2568125516% (1,202/1,211), and F1 was 99.6270203067% (2,404/2,413). |
| 8. Artifacts | Generated Joblib, threshold, metrics, feature contract, model comparison and evaluation report. Independently reloaded the pipeline and compared scores. |
| 9. Explainability | Implemented global and per-transaction SHAP attributions. Executed 05_explainable_ai.ipynb. |
| 10. API | FastAPI routes and Swagger implemented. |
| 11. Database | SQLite verified. PostgreSQL ORM and Compose configuration included. |
| 12. API checks | Five Pytest tests passed. Newman ran 14 live requests and 28 assertions with zero failures. |
| 13. React frontend | Implemented React, Axios, Recharts and Lucide. Vite's Rollup native extension was blocked on this laptop. Verified a Webpack production build and serve through the local fallback. |
| 14. Pages | Implemented overview, analytics, prediction, CSV batch, history, alerts, model results and simulated live monitoring. |
| 15. Integration | Verified the trained model feeds stored results, alert state and analytics in the running local app. |
| 16. Batch and simulation | Live collection verified CSV scoring and the simulation API. |
| 17. System tests | Executed all five notebooks, five Pytest tests and the live collection. Desktop Chrome displayed the dashboard and analytics. Native Playwright passed eight pages, both scoring flows, downloads, filters, alert updates, simulation stop, mobile navigation and console checks. Nine screenshots saved. |
| 18. Windows fixes | Pinned pandas 2.3.3 and SQLAlchemy 2.0.51 for compatible native components. Replaced Vite locally with Webpack and removed the launcher dependency on restricted Windows CIM. |
| 19. Packaging | Added Docker, Compose, Render, Vercel and CI config. Container and hosted checks remain pending because Docker is unavailable and deployment was outside scope. |
| 20. Windows launch | START_PROJECT.bat verified in File Explorer. It opened local Chrome. STOP_PROJECT.bat stopped both services and the dashboard reopened after restart. Shutdown validates process IDs and creation times. |
| 21. Documentation | README, dataset notes, architecture and interview guide included. |
| 22. Final runtime | Browser dashboard at http://127.0.0.1:5173/dashboard. Uvicorn used 8001 after detecting 8000 already in use. |

Run logs and figures are inside the project. Data, large artifacts, environment, node_modules, secrets and SQLite state are excluded from Git. The results apply to the PaySim simulator.
