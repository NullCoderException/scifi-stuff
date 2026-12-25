"""A nebula that people have raked. Gas stirred by a divergence-free flow, hollowed by the star in the
middle, drawn into long rows, then lit from inside.

    python tools/nebula.py out_dir

Writes nebula-data.json: gzip of N*N*N*2 bytes, density then starlight.
"""
import sys, os, time
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter
from PIL import Image
from pack import pack
OUT = sys.argv[1] if len(sys.argv) > 1 else 'assets'; N = 144; rs = np.random.RandomState(3); t0 = time.time()
k = np.fft.fftfreq(N) * N; kx, ky, kz = np.meshgrid(k, k, k[:N // 2 + 1], indexing='ij'); K = np.sqrt(kx ** 2 + ky ** 2 + kz ** 2); K[0, 0, 0] = 1
def field(beta, lo=1.5, hi=60):
    f = np.fft.rfftn(rs.randn(N, N, N), axes=(0, 1, 2)) * K ** (-beta / 2) * (K > lo) * np.exp(-(K / hi) ** 2); a = np.fft.irfftn(f, s=(N, N, N), axes=(0, 1, 2)); return (a / a.std()).astype(np.float32)
A = [field(5.2, 1, 14) for _ in range(3)]; d = lambda a, ax: (np.roll(a, -1, ax) - np.roll(a, 1, ax)) * .5
v = np.stack([d(A[2], 1) - d(A[1], 2), d(A[0], 2) - d(A[2], 0), d(A[1], 0) - d(A[0], 1)]); v *= 1 / np.sqrt((v ** 2).sum(0).mean())
c = np.linspace(-1, 1, N, dtype=np.float32); I = np.stack(np.meshgrid(*[np.arange(N, dtype=np.float32)] * 3, indexing='ij')); P = I.copy()
for s in range(13): P -= 1.25 * np.stack([map_coordinates(q, P, order=1, mode='wrap') for q in v])       # where each bit of gas came from
grain = field(3.5, 2, 64); fine = field(3.0, 6, 72); stir = lambda a: map_coordinates(a, P, order=1, mode='wrap'); g, f = stir(grain), stir(fine); W = (P - I) / N * 2
x, y, z = [c.reshape([-1 if i == j else 1 for j in range(3)]) + W[i] * .06 for i in range(3)]; X, Y, Z = np.meshgrid(c, c, c, indexing='ij'); r = np.sqrt(X ** 2 + (Y * 1.9) ** 2 + Z ** 2); rr = np.sqrt(x ** 2 + z ** 2)
# rows run out from the star on a slow spiral, tilted sheets, with clean paths between
row = np.arctan2(z, x) * 7 / (2 * np.pi) + 2.6 * np.log(rr + .16) - y * 1.5; q = np.abs((row % 1) - .5) * 2; rake = np.clip((1 - q - .20) / .22, 0, 1); rake = rake * rake * (3 - 2 * rake); teeth = .5 + .5 * np.cos(row * 2 * np.pi * 4)
wild = np.clip((g * .55 + f * .24 + .32), 0, 3) ** 1.25; edge = np.clip((1.0 - r - .10 * g) / .42, 0, 1); edge = edge * edge * (3 - 2 * edge); hollow = np.clip((r - .13 - .045 * g) / .12, 0, 1); tended = np.clip((.94 - r) / .22, 0, 1)
D = edge * hollow * ((1 - tended) * wild + tended * (.22 + .9 * wild) * rake * (.25 + 1.2 * teeth)) + .05 * edge * hollow * rake; D = np.clip(D, 0, 3.2); print('stirred', round(time.time() - t0), 's', D.mean(), flush=True)
# starlight: march out from the middle along every direction
nt, npz, nr = 256, 128, 110; th = (np.arange(nt) + .5) / nt * 2 * np.pi; ph = np.arccos(1 - 2 * (np.arange(npz) + .5) / npz); R = (np.arange(nr) + .5) / nr * 1.75; T, H, Q = np.meshgrid(th, ph, R, indexing='ij'); w = [(np.sin(H) * np.cos(T) * Q + 1) * (N - 1) / 2, (np.cos(H) * Q + 1) * (N - 1) / 2, (np.sin(H) * np.sin(T) * Q + 1) * (N - 1) / 2]
S = np.exp(-np.cumsum(map_coordinates(D, w, order=1, cval=0), 2) * (1.75 / nr) * 6.5); r0 = np.sqrt(X ** 2 + Y ** 2 + Z ** 2) + 1e-6
lit = map_coordinates(S, [(np.arctan2(Z, X) % (2 * np.pi)) / (2 * np.pi) * nt - .5, (1 - Y / r0) / 2 * npz - .5, r0 / 1.75 * nr - .5], order=1, mode='nearest'); lit = .72 * lit + .28 * gaussian_filter(lit, 5)
b = np.stack([np.sqrt(np.clip(D / 3.2, 0, 1)), np.sqrt(np.clip(lit, 0, 1))], -1); b = (b * 255 + rs.rand(*b.shape) * .8).astype(np.uint8).transpose(2, 1, 0, 3)      # texture order: x fastest
pack(os.path.join(OUT, 'nebula-data.json'), b.tobytes()); print('nebula-data.json', os.path.getsize(os.path.join(OUT, 'nebula-data.json')) // 1024, 'KB', round(time.time() - t0), 's')
im = (np.array([.95, .22, .30]) * (D * lit).sum(1)[..., None] + np.array([.2, .6, .7]) * (D * lit ** 3).sum(1)[..., None]); Image.fromarray(np.clip(im / np.percentile(im, 99.5) * 255, 0, 255).astype(np.uint8)).resize((800, 800)).save('/tmp/w/neb.jpg')
