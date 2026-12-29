"""Pack the real recordings of single sounds and part-words into voice/sounds.mp3 and list them in voice.js.
usage: python tools/sounds.py FOLDER     one clip per file, trimmed, named by its sound: sh.wav, shoo.wav ... (wav, mp3 or m4a)
Never use a computer voice here: children copy these exactly. Someone has to listen to every clip first."""
import json, os, re, subprocess, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 24000
NAMES = 'sh ch th dh s z f v r l m n ng k j w h kw shoo shee ash choo chee atch thor thee arth dhee dha eedh'.split()
folder = sys.argv[1]; found = {}
for f in sorted(os.listdir(folder)):
    n, e = os.path.splitext(f)
    if e.lower() in ('.wav', '.mp3', '.m4a'):
        if n not in NAMES: print('not a name the game knows:', f); continue
        raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', os.path.join(folder, f), '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], capture_output=True, check=True).stdout
        found[n] = np.frombuffer(raw, np.float32)
if not found: sys.exit('no clips found')
clips = [np.zeros(int(.4 * SR), np.float32)]; idx = {}
for n in NAMES:
    if n in found: idx[n] = [round(sum(map(len, clips)) / SR, 3), round(len(found[n]) / SR, 3)]; clips += [found[n], np.zeros(int(.3 * SR), np.float32)]
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '96k', f'{ROOT}/voice/sounds.mp3'], input=np.concatenate(clips).tobytes(), check=True)
p = f'{ROOT}/voice.js'; s = open(p).read(); head, body = s.split('const VOICE=', 1); d = json.loads(body.strip().rstrip(';')); d['snd'] = idx
open(p, 'w').write(head + 'const VOICE=' + json.dumps(d, separators=(',', ':')) + ';\n')
print(len(idx), 'sounds. Missing:', ' '.join(n for n in NAMES if n not in idx) or 'none')
