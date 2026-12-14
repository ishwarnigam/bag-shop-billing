#!/usr/bin/env python3
"""
Bag Shop Billing - shop server.

Run this on the POS computer. It
  * serves the billing website to every device on the shop Wi-Fi / network, and
  * keeps ONE shared data file (bagshop-data.json) so the computer and phones always see the same stock and bills.

Needs only Python 3 (nothing else to install).  Usage:  python server.py [port]
"""
import glob
import hmac
import json
import os
import re
import shutil
import socket
import sys
import threading
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(HERE, 'bagshop-data.json')
BACKUP_DIR = os.path.join(HERE, 'backups')
PIN_FILE = os.path.join(HERE, 'pin.txt')
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
MAX_BODY = 20 * 1024 * 1024
KEEP_BACKUPS = 60
LOCK = threading.Lock()
BACKUP_FOLDERS_FILE = os.path.join(HERE, 'backup-folders.txt')
BACKUP_LOG = os.path.join(HERE, 'backup-log.txt')
BACKUP_INTERVAL = int(os.environ.get('BAGSHOP_BACKUP_SECONDS', '30'))   # how soon after a change the copy is made
KEEP_EXTERNAL_DAYS = 400
STATE = {'dirty': True, 'last_ok': {}, 'last_err': {}}


def backup_folders():
    """Folders listed in backup-folders.txt (one per line, # = comment). Created with a how-to on first run."""
    if not os.path.exists(BACKUP_FOLDERS_FILE):
        with open(BACKUP_FOLDERS_FILE, 'w', encoding='utf-8') as f:
            f.write('# Automatic backup folders - one folder per line. Lines starting with # are ignored.\n'
                    '# Every change to your data is copied to each folder within about 30 seconds.\n'
                    '# Use a folder on ANOTHER drive (a pen drive / external disk) and/or a cloud-synced folder.\n'
                    '# Examples (remove the # in front and fix the letter/name):\n'
                    '#E:\\BagShopBackup\n'
                    '#D:\\BagShopBackup\n'
                    '#C:\\Users\\YourName\\OneDrive\\BagShopBackup\n'
                    '#C:\\Users\\YourName\\Google Drive\\BagShopBackup\n')
    out = []
    with open(BACKUP_FOLDERS_FILE, encoding='utf-8-sig') as f:
        for line in f:
            line = line.strip().strip('"')
            if line and not line.startswith('#'):
                out.append(line)
    return out


def log_backup(text):
    line = '%s  %s' % (date.today().isoformat() + ' ' + __import__('time').strftime('%H:%M:%S'), text)
    print('  ' + line)
    try:
        with open(BACKUP_LOG, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
        if os.path.getsize(BACKUP_LOG) > 500000:           # keep the log small
            with open(BACKUP_LOG, encoding='utf-8') as f:
                tail = f.readlines()[-1000:]
            with open(BACKUP_LOG, 'w', encoding='utf-8') as f:
                f.writelines(tail)
    except OSError:
        pass


def write_verified(path, raw):
    """Write the file safely and read it back to be sure it is complete and readable."""
    tmp = path + '.tmp'
    with open(tmp, 'wb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    with open(tmp, 'rb') as f:
        json.loads(f.read().decode('utf-8'))
    os.replace(tmp, path)


def run_external_backup():
    if not os.path.exists(DATA_FILE):
        return
    with LOCK:
        with open(DATA_FILE, 'rb') as f:
            raw = f.read()
        ver = json.loads(raw.decode('utf-8')).get('version', 0)
    today = date.today().isoformat()
    for folder in backup_folders():
        try:
            os.makedirs(folder, exist_ok=True)
            write_verified(os.path.join(folder, 'bagshop-latest.json'), raw)
            write_verified(os.path.join(folder, 'bagshop-%s.json' % today), raw)     # one dated copy per day (last state of the day)
            old = sorted(glob.glob(os.path.join(folder, 'bagshop-20??-??-??.json')))
            for p in old[:-KEEP_EXTERNAL_DAYS]:
                try:
                    os.remove(p)
                except OSError:
                    pass
            if folder in STATE['last_err']:
                log_backup('Backup folder is working again: %s' % folder)
            STATE['last_ok'][folder] = ver
            STATE['last_err'].pop(folder, None)
        except Exception as e:
            if STATE['last_err'].get(folder) != str(e):          # only log a problem once, not every 30 seconds
                log_backup('WARNING: could not back up to %s (%s). Is the drive plugged in?' % (folder, e))
            STATE['last_err'][folder] = str(e)
            STATE['dirty'] = True                                # try again later


def backup_worker():
    while True:
        __import__('time').sleep(BACKUP_INTERVAL)
        try:
            if STATE['dirty']:
                STATE['dirty'] = False
                run_external_backup()
        except Exception as e:
            log_backup('WARNING: backup problem: %s' % e)
            STATE['dirty'] = True


def app_file():
    """The newest bag-shop-billing-<N>th-iteration.html next to this script."""
    files = glob.glob(os.path.join(HERE, 'bag-shop-billing-*-iteration.html'))

    def num(p):
        m = re.search(r'-(\d+)(?:st|nd|rd|th)-iteration', os.path.basename(p))
        return int(m.group(1)) if m else 0
    return max(files, key=num) if files else None


def read_pin():
    if not os.path.exists(PIN_FILE):
        with open(PIN_FILE, 'w') as f:
            f.write('1234')
        print('\n  A PIN file was created with the starting PIN 1234.')
        print('  Please change it: open pin.txt in Notepad, type a new PIN, save.\n')
    with open(PIN_FILE) as f:
        return f.read().strip()


def load_store():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, encoding='utf-8') as f:
            return json.load(f)
    return {'version': 0, 'db': None}


def prune_backups():
    files = sorted(glob.glob(os.path.join(BACKUP_DIR, 'bagshop-data-*.json')))
    for old in files[:-KEEP_BACKUPS]:
        try:
            os.remove(old)
        except OSError:
            pass


def save_store(store):
    os.makedirs(BACKUP_DIR, exist_ok=True)
    if os.path.exists(DATA_FILE):          # first change of each day: keep a copy of yesterday's data
        b = os.path.join(BACKUP_DIR, 'bagshop-data-%s.json' % date.today().isoformat())
        if not os.path.exists(b):
            shutil.copy2(DATA_FILE, b)
            prune_backups()
    tmp = DATA_FILE + '.tmp'               # write to a temporary file first, so a power cut cannot corrupt the data
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(store, f, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, DATA_FILE)


class Handler(BaseHTTPRequestHandler):
    server_version = 'BagShop/1.0'

    def log_message(self, fmt, *args):
        pass

    def _send(self, code, body=b'', ctype='application/json'):
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def _authed(self):
        pin = read_pin()
        if not pin:
            return True
        given = self.headers.get('X-Pin', '')
        return hmac.compare_digest(given.encode('utf-8'), pin.encode('utf-8'))

    def do_GET(self):
        try:
            path = self.path.split('?')[0]
            if path in ('/', '/index.html'):
                f = app_file()
                if not f:
                    return self._send(404, b'The bag-shop-billing html file must be in the same folder as server.py', 'text/plain')
                with open(f, 'rb') as fh:
                    return self._send(200, fh.read(), 'text/html; charset=utf-8')
            if path in ('/api/data', '/api/version'):
                if not self._authed():
                    return self._send(401, {'error': 'pin'})
                with LOCK:
                    s = load_store()
                if path == '/api/version':
                    return self._send(200, {'version': s['version']})
                return self._send(200, s)
            if path == '/favicon.ico':
                return self._send(204)
            self._send(404, b'Not found', 'text/plain')
        except Exception as e:
            self._send(500, {'error': str(e)})

    def do_PUT(self):
        try:
            if self.path.split('?')[0] != '/api/data':
                return self._send(404, b'Not found', 'text/plain')
            if not self._authed():
                return self._send(401, {'error': 'pin'})
            try:
                n = int(self.headers.get('Content-Length', '0'))
            except ValueError:
                n = 0
            if n <= 0 or n > MAX_BODY:
                return self._send(400, {'error': 'bad size'})
            raw = self.rfile.read(n)
            try:
                db = json.loads(raw.decode('utf-8'))
            except Exception:
                return self._send(400, {'error': 'bad json'})
            if not isinstance(db, dict) or not isinstance(db.get('cats'), list) or not isinstance(db.get('sales'), list):
                return self._send(400, {'error': 'bad data'})
            try:
                base = int(self.headers.get('X-Base-Version', '-1'))
            except ValueError:
                base = -1
            with LOCK:
                s = load_store()
                if base != s['version']:             # someone else saved in the meantime
                    return self._send(409, s)
                s = {'version': s['version'] + 1, 'db': db}
                save_store(s)
                STATE['dirty'] = True
            self._send(200, {'version': s['version']})
        except Exception as e:
            self._send(500, {'error': str(e)})


def lan_ips():
    ips = []
    for target in ('8.8.8.8', '10.255.255.255', '192.168.1.1'):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect((target, 1))
            ip = s.getsockname()[0]
            s.close()
            if ip and not ip.startswith('127.') and ip not in ips:
                ips.append(ip)
        except Exception:
            pass
    try:
        for ip in socket.gethostbyname_ex(socket.gethostname())[2]:
            if not ip.startswith('127.') and ip not in ips:
                ips.append(ip)
    except Exception:
        pass
    return ips


def main():
    print('\n  BAG SHOP BILLING SERVER')
    print('  -----------------------')
    f = app_file()
    if not f:
        print('  ERROR: could not find bag-shop-billing-...-iteration.html next to server.py')
        return
    try:
        load_store()
    except Exception as e:
        print('  ERROR: the data file bagshop-data.json could not be read (%s).' % e)
        print('  Please do not delete it. Copy it somewhere safe and ask for help; a daily copy is in the backups folder.')
        return
    read_pin()
    try:
        srv = ThreadingHTTPServer(('0.0.0.0', PORT), Handler)
    except OSError as e:
        print('  ERROR: could not start on port %d (%s).' % (PORT, e))
        print('  Is the server already running in another window?')
        return
    print('  Using app file :', os.path.basename(f))
    print('  Data file      : bagshop-data.json  (daily copies go to the "backups" folder)')
    folders = backup_folders()
    if folders:
        print('  Auto backup to :')
        for fo in folders:
            print('      ' + fo)
    else:
        print('  Auto backup to : NOTHING YET - your data exists only on this computer!')
        print('                   Open backup-folders.txt in Notepad and add a pen drive / cloud folder.')
    print()
    threading.Thread(target=backup_worker, daemon=True).start()
    print('  On THIS computer open :  http://localhost:%d' % PORT)
    ips = lan_ips()
    if ips:
        for ip in ips:
            print('  On your PHONE open    :  http://%s:%d   (phone must be on the shop Wi-Fi)' % (ip, PORT))
    else:
        print('  On your phone: connect it to the shop Wi-Fi and use this computer\'s IP address, port %d' % PORT)
    print()
    print('  Keep this window open while the shop is working. Close it to stop the server.')
    print()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print('\n  Server stopped.')
    finally:
        try:
            run_external_backup()          # last copy when the server is closed normally
        except Exception:
            pass


if __name__ == '__main__':
    main()
