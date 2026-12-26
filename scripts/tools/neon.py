"""Send a brief to Gemini and save the JSON it writes: neon.py brief.md out.json [takes]. The key is added by the network."""
import json, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
MODEL = 'gemini-4-neon'
def ask(text, tries=3):
    body = json.dumps({'contents': [{'role': 'user', 'parts': [{'text': text}]}]}).encode()
    for n in range(tries):
        try:
            q = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent', body, {'Content-Type': 'application/json'})
            d = json.load(urllib.request.urlopen(q, timeout=500)); s = ''.join(p.get('text', '') for p in d['candidates'][0]['content']['parts'] if not p.get('thought'))
            return json.loads(re.search(r'\{.*\}', s, re.S).group(0), strict=False)
        except Exception as e: print('retry', n, repr(e)[:200], file=sys.stderr); err = e
    raise err
if __name__ == '__main__':
    brief, out, takes = open(sys.argv[1]).read(), sys.argv[2], int((sys.argv + [1])[3])
    with ThreadPoolExecutor(takes) as ex:
        for i, d in enumerate(ex.map(ask, [brief] * takes)): json.dump(d, open(out if takes == 1 else out.replace('.json', f'-{i + 1}.json'), 'w'), ensure_ascii=False, indent=1)
