"""Raw takes -> assets/voice/<room>_<line>.mp3 plus times.json. Every line gets the same loudness; the voice thins as the ship does."""
import json, os, subprocess, glob, sys
H = os.path.dirname(os.path.abspath(__file__)); V = sys.argv[1] if len(sys.argv) > 1 else 'bf_emma'; O = H + '/../assets/voice'; os.makedirs(O, exist_ok=True); T = {}
TEMPO = dict(hall=1.07, street=1.07, orchard=1.04)       # she talks fast until the numbers go
for f in sorted(glob.glob(f'{H}/work/raw/{V}/*.json')):
    n = os.path.basename(f)[:-5]; j = json.load(open(f)); k = TEMPO.get(n.split('_')[0], 1); T[n] = [[round(a / k, 2), round(b / k, 2), p] for a, b, p in j['times']]
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f[:-5] + '.wav', '-af', f'highpass=f=70,atempo={k},loudnorm=I=-18:TP=-2:LRA=9,aresample=44100', '-ac', '1', '-b:a', '80k', f'{O}/{n}.mp3'], check=True)
json.dump(T, open(O + '/times.json', 'w'), separators=(',', ':')); print(len(T), 'lines', round(sum(t[-1][1] for t in T.values()) / 60, 1), 'min')
