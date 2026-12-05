import os
from dotenv import load_dotenv
from ml.preprocessing import ROOT

load_dotenv(ROOT / '.env')
DATABASE_URL = os.getenv('DATABASE_URL', f'sqlite:///{(ROOT / "database/fraudguard.sqlite").as_posix()}')
ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:5173,http://127.0.0.1:5173').split(',')

