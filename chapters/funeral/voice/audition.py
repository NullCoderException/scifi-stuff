"""Say the same lines in several candidate voices, to choose the ship's."""
import os, time, torch, soundfile as sf, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); M = HERE + '/models'; OUT = HERE + '/work/audition/'
LINES = {'arrive': "Good morning, Hollis. You're the only arrival today, so I've put you on the board. There's a lamp on the bench beneath it and matches in the tin. Light it, please. And mind the step at the gate. It was laid a thumb too high and I've been apologising for eleven hundred years.",
         'late': "This is a small room. There's a broom. I'm sorry. I'd have shown a guest somewhere with a chair."}
from kokoro import KModel, KPipeline
km = KModel(repo_id='hexgrad/Kokoro-82M', config=M + '/kokoro/config.json', model=M + '/kokoro/kokoro-v1_0.pth').eval()
kp = KPipeline(lang_code='b', repo_id='hexgrad/Kokoro-82M', model=km)
for v in ('bf_emma', 'bf_isabella', 'bf_alice', 'bf_lily', 'bm_george', 'bm_fable', 'bm_lewis', 'bm_daniel'):
    for k, t in LINES.items():
        a = np.concatenate([r.audio.numpy() for r in kp(t, voice=f'{M}/kokoro/voices/{v}.pt', speed=.92)]); sf.write(f'{OUT}k_{v}_{k}.wav', a, 24000)
    print(v, len(a) / 24000)
from pathlib import Path
from chatterbox.tts import ChatterboxTTS
cb = ChatterboxTTS.from_local(Path(M + '/chatterbox'), 'mps')
for v in (None, 'bf_emma', 'bm_george', 'bm_fable'):
    for k, t in LINES.items():
        t0 = time.time(); torch.manual_seed(4); w = cb.generate(t, audio_prompt_path=v and f'{OUT}k_{v}_arrive.wav', exaggeration=.45, cfg_weight=.35, temperature=.7); sf.write(f'{OUT}c_{v}_{k}.wav', w.squeeze().cpu().numpy(), cb.sr); print('cb', v, k, w.shape[-1] / cb.sr, 's in', round(time.time() - t0, 1))
