"""Record every line of src/story.json. `speak.py [voice] [room ...]` -> work/raw/<voice>/<room>_<id>.wav + .json (sentence times).
A line is recorded again only when its words change, or when it is named: RETAKE=hall_walk0,street_gate speak.py Several takes of each phrase; a speech recogniser reads them back and the most faithful take wins."""
import json, os, re, sys, time, torch, numpy as np, soundfile as sf
from difflib import SequenceMatcher
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__)); M = HERE + '/models'; V = sys.argv[1] if len(sys.argv) > 1 else 'bf_emma'; ONLY = sys.argv[2:]; AGAIN = os.environ.get('RETAKE', '').split(','); OUT = f'{HERE}/work/raw/{V}'; os.makedirs(OUT, exist_ok=True)
S = json.load(open(HERE + '/../src/story.json')); REF = f'{HERE}/work/audition/k_{V}_arrive.wav'
# how much feeling is left, room by room
MOOD = dict(hall=(.62, .50, .75), street=(.62, .50, .75), orchard=(.58, .48, .74), cistern=(.28, .45, .60), stacks=(.42, .42, .68), bridge=(.50, .42, .70), cupboard=(.50, .42, .70))
GAP = dict(hall=.28, street=.28, orchard=.32, cistern=.55, stacks=.45, bridge=.40, cupboard=.40)      # breath between phrases, in seconds
SAY = {'Dyer\'s Row': "Dyer's Roe", 'Oduya': 'Oh-doo-yah', 'Abiodun Teale': 'Abby O\'Doon Teel', 'Idris Vane': 'Idriss Vane', '1049 to 1054': 'ten forty-nine to ten fifty-four', '1098': 'ten ninety-eight', '1080': 'ten eighty', '874': 'eight seventy-four', '990': 'nine ninety', '412': 'four twelve', '2,140': 'two thousand, one hundred and forty', 'Mr ': 'Mister ', 'Mrs ': 'Missus ', 'Okafors': 'Oh-kah-fors', 'Okafor ': 'Oh-kah-for '}
def spoken(t):
    for a, b in SAY.items(): t = t.replace(a, b)
    return t.replace('"', '')
def phrases(t):
    s = re.findall(r'[^.?!]+[.?!]+"?\s*', t); out = []
    for x in s:
        if out and len(out[-1]) + len(x) < 120: out[-1] += x
        else: out.append(x)
    return [x.strip() for x in out]
from chatterbox.tts import ChatterboxTTS
from transformers import pipeline
cb = ChatterboxTTS.from_local(Path(M + '/chatterbox'), 'mps'); asr = pipeline('automatic-speech-recognition', model='openai/whisper-base.en', device='mps')
W = dict(zip('zero one two three four five six seven eight nine ten eleven twelve'.split(), map(str, range(13)))); W.update((w, '') for w in 'thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand and'.split())
norm = lambda s: re.sub(r'[^a-z ]', '', re.sub(r'\d+', '', ' '.join(w for w in s.lower().replace('-', ' ').split() if w not in W))).split()
def trim(a, sr):
    e = np.convolve(np.abs(a), np.ones(480) / 480, 'same'); on = np.where(e > .008)[0]
    if not len(on): return a
    return a[max(0, on[0] - int(.03 * sr)):min(len(a), on[-1] + int(.12 * sr))]
def line(room, key, text):
    f = f'{OUT}/{room}_{key}'
    if not text or (AGAIN[0] and f'{room}_{key}' not in AGAIN) or (not AGAIN[0] and os.path.exists(f + '.json') and json.load(open(f + '.json'))['text'] == text): return
    ex, cfg, temp = MOOD[room]; parts, times, at, worst = [], [], 0, 1
    for p in phrases(text):
        best = None; sp = spoken(p); n = max(1, len(sp.split()))
        for take in range(9 if AGAIN[0] else 5):
            torch.manual_seed((900 if AGAIN[0] else 100) + take * 7 + len(p)); w = trim(cb.generate(sp, audio_prompt_path=REF, exaggeration=ex, cfg_weight=cfg, temperature=temp).squeeze().cpu().numpy(), cb.sr)
            heard = asr(dict(raw=np.interp(np.arange(0, len(w), cb.sr / 16000), np.arange(len(w)), w).astype(np.float32), sampling_rate=16000))['text']; q = max(SequenceMatcher(None, norm(x), norm(heard)).ratio() for x in (sp, p)); rate = len(w) / cb.sr / n; q -= .3 * (np.abs(w).max() > .98) + .5 * max(0, rate - .62) + .5 * max(0, .20 - rate)
            if best is None or q > best[0]: best = (q, w, heard)
            if best[0] > ((.96, .92, .90, .88, 0) if not AGAIN[0] else (.99,) * 9)[take]: break
        q, w, heard = best; worst = min(worst, q); gap = int(cb.sr * GAP[room]); times.append([round(at / cb.sr, 2), round((at + len(w)) / cb.sr, 2), p]); parts += [w, np.zeros(gap, np.float32)]; at += len(w) + gap
        if q < .85: print('   ?', round(q, 2), p, '|', heard, flush=True)
    a = np.concatenate(parts[:-1]); sf.write(f + '.wav', a, cb.sr); json.dump(dict(text=text, times=times, score=round(worst, 3)), open(f + '.json', 'w')); print(f'{room}_{key}', round(len(a) / cb.sr, 1), 's', round(worst, 2), flush=True)
for r in S['rooms']:
    if ONLY and r['key'] not in ONLY: continue
    k = r['key']; line(k, 'arrive', r['arrive']); [line(k, f'walk{i}', w['text']) for i, w in enumerate(r['walks'])]; [line(k, l['id'], l['text']) for l in r['looks']]; line(k, 'before', r['switch']['before']); line(k, 'after', r['switch']['after'])
print('all done')
