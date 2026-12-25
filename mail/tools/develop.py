"""Exposure and film for the renders, and depth as a small picture.

    python mail/tools/develop.py in_dir out_dir STATE...
"""
import sys, os, json
import numpy as np
from PIL import Image

def read_exr(path):
    import OpenImageIO as oiio
    f = oiio.ImageInput.open(path); L, n, i = [], [], 0
    while f.seek_subimage(i, 0): s = f.spec(); L.append(np.asarray(f.read_image(i, 0, 0, s.nchannels, 'float')).reshape(s.height, s.width, s.nchannels)); n += list(s.channelnames); i += 1
    f.close(); a = np.concatenate(L, -1)
    pick = lambda *e: a[..., next(i for q in e for i, x in enumerate(n) if x.endswith(q))]
    return np.stack([pick('Combined.R', '.R'), pick('Combined.G', '.G'), pick('Combined.B', '.B')], -1), pick('Depth.Z', 'Depth.V', '.Z')

def film(x):
    """ACES fit, in sRGB."""
    A = np.array([[.59719, .35458, .04823], [.07600, .90834, .01566], [.02840, .13383, .83777]]); B = np.array([[1.60475, -.53108, -.07367], [-.10208, 1.10813, -.00605], [-.00327, -.07276, 1.07602]])
    x = x @ A.T.astype('f'); x = (x * (x + .0245786) - .000090537) / (x * (.983729 * x + .4329510) + .238081); x = np.clip(x @ B.T.astype('f'), 0, 1); return np.where(x < .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055)

# The eye half adjusts to the colour of the light. These undo half of it.
# The grown tree throws green on everything round it, more than an eye would notice, so those two get less.
ADAPT = {'dov': (.76, 1.02, 1.72), 'dov3': (.82, .93, 1.55), 'dov4': (.82, .93, 1.55), 'ines': (.96, 1.0, 1.05)}
def develop(path, gain=None, target=.14):
    c, z = read_exr(path); c = np.nan_to_num(c) * np.array(ADAPT.get(os.path.basename(path)[:-4], ADAPT['dov' if 'dov' in os.path.basename(path) else 'ines']), 'f'); lum = c @ np.array([.2126, .7152, .0722], 'f'); g = gain or target / np.exp(np.log(lum[lum > 1e-6]).mean()); c = c * g
    # hold the lit patch back a little, the way an eye would
    l = np.maximum(c.max(-1, keepdims=True), 1e-6); c = c * np.where(l > .8, (.8 + 1.6 * np.log1p((l - .8) / 1.6)) / l, 1); return film(c), z, g

def fill_window(z):
    """The hole of the window gets the depth of the wall round it. The room is hung on a mesh, and a mesh tears at an edge that sharp."""
    h, w = z.shape; lo, la = np.meshgrid(np.radians(-105 + 210 * (np.arange(w) + .5) / w), np.radians(66 - 140 * (np.arange(h) + .5) / h))
    y = np.cos(lo) * np.cos(la); t = np.where(y > .05, 4.05 / np.maximum(y, .05), 1e3); x, up = t * np.sin(lo) * np.cos(la), 1.42 + t * np.sin(la)   # 4.05 m from the eye to the front wall
    return np.where(np.hypot(x - .48, up - 2.0) < .47, np.minimum(t, 9), z)

if __name__ == '__main__':
    src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
    for s in sys.argv[3:]:
        im, z, g = develop(os.path.join(src, s + '.exr')); z = fill_window(z); I = Image.fromarray((im * 255 + .5).astype('uint8')); I.save(os.path.join(out, s + '.webp'), quality=88, method=6)
        w, h = I.size; I.resize((2700, 1800), Image.LANCZOS).save(os.path.join(out, s + '-small.webp'), quality=84, method=6)
        d = Image.fromarray(np.minimum(z, 9).astype('f')).resize((525, 350), Image.NEAREST); q = np.clip((1 / np.asarray(d) - .1) / 2.4, 0, 1); Image.fromarray((q * 255 + .5).astype('uint8')).save(os.path.join(out, s + '-depth.png')); print(s, 'gain', round(float(g), 2), w, h)
