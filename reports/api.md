# Local API contract

Swagger at /docs publishes machine-readable field and query constraints.

| Request | Success response |
|---|---|
| GET /health | Readiness and model version |
| POST /predict | Stored prediction with transaction ID and SHAP contributions |
| POST /predict/batch | Multipart CSV, atomic batch, rows and flagged count |
| GET /transactions | Filtered rows, count, offset and limit |
| GET /transactions/{id} | Stored prediction, original input and explanation |
| GET /analytics | Volume, risk, amount, daily series and recent alerts |
| GET /alerts | Alert rows and total |
| PATCH /alerts/{id} | Updated alert and persisted status |
| GET /model/metrics | Held-out evaluation and plots |
| GET /model/features | Scoring schema and example inputs |
| POST /simulate | One persisted score from the held-out sample pool |

Unsupported input returns 422, missing IDs return 404, and CSV sizes above 2 MiB return 413. Browser access defaults to local Vite origins. Each simulation request explicitly generates one transaction.


The model features response also exposes the active model version, tier cutoffs, and curated synthetic examples by risk band. Scores remain in the normalized 0–1 range in API responses. High predictions create alerts. Existing records retain their original model version and score.
