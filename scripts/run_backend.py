"""Use a single Windows process while loading the local virtualenv packages."""
from pathlib import Path
import site
import sys

root = Path(__file__).resolve().parents[1]
site.addsitedir(str(root / '.venv/Lib/site-packages'))
sys.path.insert(0, str(root))
import uvicorn

uvicorn.run('backend.main:app', host='127.0.0.1', port=int(sys.argv[1]))

