"""Download the original PaySim archive and preserve its CSV verbatim."""
import hashlib
from pathlib import Path
import shutil
from urllib.request import urlretrieve
from zipfile import ZipFile

URL = 'https://api.kaggle.com/v1/datasets/download/ealaxi/paysim1'
ROOT = Path(__file__).resolve().parents[1]
archive = ROOT / '.cache/paysim.zip'
destination = ROOT / 'data/raw/fraud.csv'
archive.parent.mkdir(exist_ok=True)
destination.parent.mkdir(parents=True, exist_ok=True)
if not archive.exists():
    partial = archive.with_suffix('.part')
    urlretrieve(URL, partial)
    partial.replace(archive)
with ZipFile(archive) as bundle:
    [member] = [entry for entry in bundle.namelist() if entry.endswith('_log.csv')]
    partial = destination.with_suffix('.part')
    with bundle.open(member) as source, partial.open('wb') as output:
        shutil.copyfileobj(source, output)
    partial.replace(destination)
with destination.open('rb') as file:
    print(member, destination.stat().st_size, hashlib.file_digest(file, 'sha256').hexdigest())

