"""Start and stop only FraudGuard services on Windows."""
import argparse
from contextlib import contextmanager
import json
import msvcrt
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
from urllib.request import urlopen
import webbrowser

import psutil

ROOT = Path(__file__).resolve().parents[1]
LOGS = ROOT / 'logs'
CACHE = ROOT / '.cache'
STATE = LOGS / 'services.json'

@contextmanager
def exclusive():
    LOGS.mkdir(exist_ok=True)
    with (LOGS/'services.lock').open('ab') as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            yield
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)

def available_port(preferred):
    for port in range(preferred, preferred + 41):
        with socket.socket() as listener:
            try:
                listener.bind(('127.0.0.1', port))
            except OSError:
                continue
            return port
    raise RuntimeError(f'No loopback port available near {preferred}')

def process_for(entry):
    try:
        process = psutil.Process(entry['pid'])
        stamp = entry.get('created')
        if stamp is None:
            stamp = (int(entry['ticks']) - 621355968000000000) / 1e7
        if abs(process.create_time() - stamp) < .02:
            return process
    except psutil.NoSuchProcess:
        return None
    return None

def read_state():
    if STATE.exists():
        return json.loads(STATE.read_text(encoding='utf-8-sig'))
    return None

def stop(saved):
    if not saved:
        return
    owned = [process for entry in saved['children'] if (process := process_for(entry))]
    for process in reversed(owned):
        try:
            process.terminate()
        except psutil.NoSuchProcess:
            continue
    _, waiting = psutil.wait_procs(owned, timeout=10)
    if waiting:
        raise RuntimeError('A recorded project service is still stopping. Retry STOP_PROJECT.bat.')
    STATE.unlink(missing_ok=True)

def ready(process, url):
    for _ in range(120):
        if process.poll() is not None:
            raise RuntimeError(f'Service exited. Check its logs for {url}')
        try:
            with urlopen(url, timeout=2) as result:
                if result.status == 200:
                    return
        except OSError:
            time.sleep(.5)
    raise RuntimeError(f'Service did not become ready at {url}')

def start(saved, launch_browser):
    if saved and len(saved['children']) == 2 and all(process_for(entry) for entry in saved['children']):
        with urlopen(saved['backend']+'/health', timeout=2):
            if launch_browser:
                webbrowser.open(saved['frontend']+'/dashboard')
        print('Dashboard', saved['frontend']+'/dashboard')
        print('API documentation', saved['backend']+'/docs')
        return
    if saved:
        stop(saved)
    node = CACHE/'node.exe'
    if not node.exists():
        found = shutil.which('node')
        if not found:
            raise RuntimeError('Node.js 24 is required. Run scripts/setup.ps1 after installing Node.js.')
        node = Path(found)
    web = ROOT/'frontend'
    webpack = web/'node_modules/webpack/bin/webpack.js'
    if not webpack.exists() or not (ROOT/'models/fraud_pipeline.pkl').exists():
        raise RuntimeError('Project dependencies or model are missing. Run scripts/setup.ps1.')
    temp = CACHE/'tmp'
    temp.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, TEMP=str(temp), TMP=str(temp), MPLCONFIGDIR=str(CACHE/'matplotlib'),
               NUMBA_CACHE_DIR=str(CACHE/'numba'))
    api_port, web_port = available_port(8000), available_port(5173)
    backend, frontend = f'http://127.0.0.1:{api_port}', f'http://127.0.0.1:{web_port}'
    env['VITE_API_URL'] = backend
    env['FRAUDGUARD_FRONTEND_PORT'] = str(web_port)
    env['CORS_ORIGINS'] = ','.join(filter(None,[frontend,f'http://localhost:{web_port}',env.get('CORS_ORIGINS')]))
    result = {'frontend':frontend,'backend':backend,'children':[]}

    def launch(name, arguments, cwd):
        with (LOGS/f'{name}.log').open('wb') as out, (LOGS/f'{name}-error.log').open('wb') as err:
            child = subprocess.Popen(arguments, cwd=cwd, env=env, stdout=out, stderr=err,
                                     stdin=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
        result['children'].append({'pid':child.pid,'created':psutil.Process(child.pid).create_time()})
        partial = STATE.with_suffix('.tmp')
        partial.write_text(json.dumps(result,indent=2),encoding='utf-8')
        partial.replace(STATE)
        return child

    try:
        api = launch('backend',[sys._base_executable,str(ROOT/'scripts/run_backend.py'),str(api_port)],ROOT)
        ready(api,backend+'/health')
        app = launch('frontend',[str(node),str(webpack),'serve','--mode','development'],web)
        ready(app,frontend)
    except BaseException:
        stop(result)
        raise
    print('Dashboard',frontend+'/dashboard')
    print('API documentation',backend+'/docs')
    if launch_browser:
        webbrowser.open(frontend+'/dashboard')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action',choices=['start','stop'])
    parser.add_argument('--no-browser',action='store_true')
    args = parser.parse_args()
    with exclusive():
        saved = read_state()
        if args.action == 'stop':
            stop(saved)
        else:
            start(saved,not args.no_browser)

