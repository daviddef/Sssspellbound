"""Write the list of files that sw.js keeps on the device. Run it last, after any other change.
usage: python tools/offline.py          (add --check to only report whether the list is up to date)"""
import hashlib, json, os, re, sys
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
names = [f for f in os.listdir(root) if f.endswith(('.js', '.css', '.html', '.webmanifest')) and f != 'sw.js']
for d in ('fonts', 'icons'): names += [f'{d}/{f}' for f in os.listdir(os.path.join(root, d))]
pairs = [(f, os.path.join(root, f)) for f in names]
# Recordings and pictures are served from app storage. Hash the repository copies, which stay in git.
for d in ('img', 'voice'):
    src = os.path.join(root, d)
    for dirpath, _, files in os.walk(src):
        rel = os.path.relpath(dirpath, src)
        for f in files:
            name = f if rel == '.' else f'{rel}/{f}'.replace('\\', '/')
            pairs.append((f'__cursor/assets/{d}/{name}', os.path.join(dirpath, f)))
files = {name: hashlib.sha256(open(path, 'rb').read()).hexdigest()[:8] for name, path in sorted(pairs)}
path = os.path.join(root, 'sw.js'); old = open(path).read(); new = re.sub(r'const FILES=\{.*?\};', lambda m: 'const FILES=' + json.dumps(files, separators=(',', ':')) + ';', old, count=1)
if '--check' in sys.argv: sys.exit(0 if new == old else 'sw.js is out of date: run python tools/offline.py')
open(path, 'w').write(new); print(len(files), 'files')
