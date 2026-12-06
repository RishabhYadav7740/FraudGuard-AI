"""Vercel entry point for the public, synthetic-data demo."""
import os

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.main import create_app
from ml.preprocessing import ROOT

# Each serverless instance gets its own disposable database unless Postgres is set.
configured_database = os.getenv('DATABASE_URL')
database_url = configured_database or 'sqlite:////tmp/fraudguard-demo.sqlite'
if database_url.startswith(('postgresql://', 'postgres://')):
    database_url = 'postgresql+psycopg://' + database_url.split('://', 1)[1]

app = create_app(database_url, url_prefix='/api', seed_public_demo=not configured_database)
public = ROOT / 'public'

app.mount('/assets', StaticFiles(directory=public / 'assets', check_dir=False), name='assets')


@app.get('/favicon.svg', include_in_schema=False)
def favicon():
    return FileResponse(public / 'favicon.svg')


def index():
    return FileResponse(public / 'index.html', headers={'Cache-Control': 'no-cache'})


for route in ('/', '/dashboard', '/predict', '/batch', '/transactions', '/alerts', '/model', '/live'):
    app.add_api_route(route, index, methods=['GET'], include_in_schema=False)
