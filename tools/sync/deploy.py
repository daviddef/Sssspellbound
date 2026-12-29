"""Set up or update the store for Match my devices: one D1 database and one Worker, both named sssspellbound-sync.
   Needs CF_ACCOUNT, and CF_TOKEN unless a proxy signs the requests. `invite WORD` allows one more family, `uninvite WORD` takes it back."""
import hashlib, json, os, sys, urllib.request, uuid
N = 'sssspellbound-sync'; A = 'https://api.cloudflare.com/client/v4/accounts/' + os.environ['CF_ACCOUNT']; D = os.path.dirname(os.path.abspath(__file__))
def call(path, method='GET', data=None, kind='application/json'):
    if data is not None and not isinstance(data, bytes): data = json.dumps(data).encode()
    q = urllib.request.Request(A + path, data, {'content-type': kind, 'authorization': 'Bearer ' + os.environ.get('CF_TOKEN', 'proxy')}, method=method)
    try: r = json.load(urllib.request.urlopen(q))
    except urllib.error.HTTPError as e: sys.exit(f'{method} {path}: {e.code} {e.read().decode()[:400]}')
    return r['result']
db = next((d['uuid'] for d in call('/d1/database?name=' + N) if d['name'] == N), None)
sql = lambda s, *p: call(f'/d1/database/{db}/query', 'POST', {'sql': s, 'params': list(p)})
h = lambda w: hashlib.sha256(w.encode()).hexdigest()
if sys.argv[1:2] == ['invite']: sql('INSERT OR IGNORE INTO invites VALUES (?)', h(sys.argv[2])); sys.exit('invited')
if sys.argv[1:2] == ['uninvite']: sql('DELETE FROM invites WHERE hash=?', h(sys.argv[2])); sys.exit('taken back')
if not db: db = call('/d1/database', 'POST', {'name': N, 'primary_location_hint': 'oc'})['uuid']
for s in open(D + '/schema.sql').read().split(';'):
    if s.strip(): sql(s)
b = uuid.uuid4().hex; meta = {'main_module': 'worker.js', 'compatibility_date': '2026-12-01', 'bindings': [{'type': 'd1', 'name': 'DB', 'id': db}], 'observability': {'enabled': False}}
part = lambda n, f, t, x: f'--{b}\r\nContent-Disposition: form-data; name="{n}"{f}\r\nContent-Type: {t}\r\n\r\n{x}\r\n'
call('/workers/scripts/' + N, 'PUT', (part('metadata', '', 'application/json', json.dumps(meta)) + part('worker.js', '; filename="worker.js"', 'application/javascript+module', open(D + '/worker.js').read()) + f'--{b}--\r\n').encode(), 'multipart/form-data; boundary=' + b)
call(f'/workers/scripts/{N}/subdomain', 'POST', {'enabled': True, 'previews_enabled': False})
print('ready', db)
