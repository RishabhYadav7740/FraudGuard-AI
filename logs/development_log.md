# Development log

See [phase status](../PROJECT_STATUS.md) for the ordered development record.

- Environment setup: python -m venv .venv and python -m pip install -r requirements.txt.
- Dataset: python scripts/download_dataset.py. Kaggle download completed and original CSV verified.
- Model: python -m ml.train. Training output in training.log. The four candidate families and final metrics are saved under models.
- Notebooks: python scripts/notebooks.py. All five executed. The Jupyter Windows event-loop warning was non-fatal.
- Backend: python -m pytest --basetemp .cache/pytest. Five tests passed. FastAPI TestClient reported a dependency deprecation warning.
- Live HTTP: Newman collection run. Fourteen requests and 28 assertions passed in postman.log.
- Windows frontend: Webpack production build completed with bundle-size warnings. Vite's native Rollup binary was blocked by policy. Normal Windows startup uses the project-local Webpack fallback.
- Browser: Shell-launched Edge and Chrome exited on the restricted desktop. File Explorer launched the project via START_PROJECT.bat. Chrome displayed database-backed analytics. Native Playwright ran in desktop Chrome. The transaction type filter gained an explicit accessible name and the Webpack build now emits a favicon to eliminate a console 404. After a successful one-click stop and restart, the browser suite passed all eight pages with no console errors. Nine screenshots were captured.
- PostgreSQL, Docker and remote deployment remain unverified on this laptop.


