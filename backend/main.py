from contextlib import asynccontextmanager
import logging
import pandas as pd
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from ml.predict import Predictor
from ml.preprocessing import ROOT
from .config import DATABASE_URL, ORIGINS
from .database import session_factory
from .models import Base
from .services.demo_service import seed_demo
from .services.simulation_service import prepare_pool
from .routes import alerts, analytics, model_info, prediction, simulation, transactions

def create_app(database_url=DATABASE_URL, *, url_prefix="", seed_public_demo=False):
    @asynccontextmanager
    async def lifespan(app):
        app.state.predictor = Predictor()
        records = pd.read_csv(ROOT / 'data/samples/simulation.csv').to_dict('records')
        app.state.simulation = prepare_pool(records)
        engine, app.state.sessions = session_factory(database_url)
        try:
            Base.metadata.create_all(engine)
            if seed_public_demo:
                with app.state.sessions() as session:
                    seed_demo(session, app.state.predictor, app.state.simulation)
            logging.getLogger('uvicorn.error').info('Loaded model %s', app.state.predictor.version)
            yield
        finally:
            engine.dispose()

    app = FastAPI(
        title='FraudGuard AI', version='1.0.0', lifespan=lifespan,
        docs_url=f'{url_prefix}/docs', redoc_url=f'{url_prefix}/redoc',
        openapi_url=f'{url_prefix}/openapi.json',
    )
    app.add_middleware(CORSMiddleware, allow_origins=ORIGINS, allow_methods=['GET','POST','PATCH'], allow_headers=['Content-Type'])
    for module in (prediction, transactions, analytics, alerts, model_info, simulation):
        app.include_router(module.router, prefix=url_prefix)

    @app.get(f'{url_prefix}/health')
    def health():
        return {'status': 'ok', 'version': app.state.predictor.version}

    return app

app = create_app()
