"""Vercel entry point for the public, synthetic-data demo."""
import os

from backend.main import create_app

# Each serverless instance gets its own disposable database unless Postgres is set.
database_url = os.getenv('DATABASE_URL') or 'sqlite:////tmp/fraudguard-demo.sqlite'
if database_url.startswith(('postgresql://', 'postgres://')):
    database_url = 'postgresql+psycopg://' + database_url.split('://', 1)[1]

app = create_app(database_url, url_prefix='/api')
