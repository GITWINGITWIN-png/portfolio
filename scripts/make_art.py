"""Draw the site's pictures: the hero spectrogram (PNG) and one small drawing per project (SVG).

Why a script: the pictures are part of the design, so they should be reproducible and easy to change.
Every random choice uses a fixed seed, so running this again gives the same files.

- The spectrogram is computed for real: a short-time Fourier transform (Hann window of 256 samples,
  75% overlap) of a synthetic signal made of two crossing chirps and a steady tone. It is the same
  STFT taught in the transform course the site's owner assists.
- The project drawings are illustrations of each project's idea, not plotted results. The page says so.

Run:  python3 scripts/make_art.py      (needs numpy only; writes into site/art/)
"""
import math
import random
import struct
import zlib
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "site" / "art"

# Spectral colour scale shared with the page (style.css): navy -> cobalt -> teal -> yellow -> red.
SCALE = ["#0b1433", "#3b4fd8", "#4fc1c6", "#f7e463", "#e8452c"]


# ---------------------------------------------------------------- spectrogram
def hex_rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=float)


def colour_map(x):
    """Map values in [0, 1] onto SCALE by linear interpolation between neighbouring stops."""
    stops = np.array([hex_rgb(c) for c in SCALE])
    pos = np.clip(x, 0, 1) * (len(stops) - 1)
    i = np.minimum(pos.astype(int), len(stops) - 2)
    t = (pos - i)[..., None]
    return (stops[i] * (1 - t) + stops[i + 1] * t).astype(np.uint8)


def write_png(path, rgb):
    """Write an RGB uint8 array as a PNG with only zlib (no imaging library needed)."""
    h, w, _ = rgb.shape
    raw = b"".join(b"\x00" + rgb[y].tobytes() for y in range(h))  # filter type 0 on each row

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    path.write_bytes(png)


def spectrogram():
    fs, dur = 8000, 6.0
    t = np.arange(int(fs * dur)) / fs
    rng = np.random.default_rng(7)

    def chirp(f0, f1):
        # Linear chirp: the phase is the integral of a frequency that moves from f0 to f1.
        return np.sin(2 * np.pi * (f0 * t + (f1 - f0) * t ** 2 / (2 * dur)))

    x = (1.0 * chirp(200, 3600)            # rising sweep
         + 0.35 * chirp(3400, 500)         # weaker falling sweep, crosses the first
         + 0.5 * np.sin(2 * np.pi * 1000 * t) * (t > 1.5)   # steady tone that starts at 1.5 s
         + 0.004 * rng.standard_normal(t.size))

    n, hop = 256, 64                        # 75% overlap
    win = np.hanning(n)
    frames = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * win
    power = np.abs(np.fft.rfft(frames, axis=1)) ** 2           # shape: (time, frequency)
    db = 10 * np.log10(power + 1e-12)
    db = (db - (db.max() - 70)) / 70                           # keep the top 70 dB, scale to 0..1
    db = np.clip(db, 0, 1) ** 1.6                              # gamma: dark floor, bright ridges
    img = colour_map(db.T[::-1])                               # low frequencies at the bottom
    write_png(OUT / "spectrogram.png", img)
    return img.shape


# ---------------------------------------------------------------- project drawings
INK, LIGHT, ACC = "var(--i)", "var(--l)", "var(--a)"


def svg(body):
    """One-ink drawing; the <style> swaps colours in dark mode, which works even inside <img>."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200">
<style>
svg{{--i:#3b4fd8;--l:#c9cff6;--a:#e8452c}}
@media (prefers-color-scheme:dark){{svg{{--i:#8c9bff;--l:#2b3a7a;--a:#ff7a5c}}}}
</style>
<defs><marker id="h" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" style="fill:var(--a)"/></marker>
<marker id="g" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" style="fill:var(--i)"/></marker></defs>
{body}
</svg>
"""


def r(x, y, w, h, fill, rx=3, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" style="fill:{fill}" {extra}/>'


def line(pts, colour, width=2, extra=""):
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    return f'<path d="{d}" style="fill:none;stroke:{colour};stroke-width:{width};stroke-linejoin:round;stroke-linecap:round" {extra}/>'


def scheduling():
    """A week planner: seven day columns, events as blocks, today outlined."""
    rnd = random.Random(1)
    out, cw, top, rows, rh = [], 40, 20, 8, 20
    for d in range(7):
        x = 20 + d * cw
        out.append(r(x + 2, top, cw - 4, rows * rh, LIGHT, 4, 'opacity=".45"'))
        y = 0
        while y < rows:
            span = rnd.choice([1, 1, 2, 3])
            if rnd.random() < 0.5 and y + span <= rows:
                fill = ACC if (d == 2 and y < 3) else INK
                out.append(r(x + 5, top + y * rh + 3, cw - 10, span * rh - 6, fill, 3))
            y += span
    out.append(f'<rect x="{20 + 2 * cw + 1}" y="{top - 4}" width="{cw - 2}" height="{rows * rh + 8}" rx="6" '
               f'style="fill:none;stroke:{ACC};stroke-width:2"/>')
    return svg("".join(out))


def meeting():
    """A recording cut into 30-second windows, coloured by speaker, above minutes grouped by topic."""
    rnd = random.Random(2)
    out, speakers = [], [INK, ACC, INK, LIGHT, ACC, INK]
    for i, x in enumerate(range(14, 306, 4)):
        seg = speakers[(x - 14) * len(speakers) // 292]
        amp = 6 + 34 * abs(math.sin(i * 0.37)) * rnd.random()
        out.append(r(x, 60 - amp, 2.4, 2 * amp, seg, 1))
    for x in range(14, 310, 49):                                 # window boundaries
        out.append(line([(x, 12), (x, 108)], INK, 1, 'stroke-dasharray="2 3" opacity=".6"'))
    for k, w in enumerate([120, 230, 190, 150, 210]):            # minutes: topic heading + lines
        y = 128 + k * 14
        out.append(r(14, y, 10 if k in (0, 3) else 0, 8, ACC, 2))
        out.append(r(30 if k in (0, 3) else 14, y, w, 8, LIGHT if k not in (0, 3) else INK, 2))
    return svg("".join(out))


def nugraph():
    """Three clusters of novels joined by related-to edges; one novel and its links highlighted."""
    rnd = random.Random(3)
    centres = [(78, 72), (236, 66), (166, 148)]
    nodes = [(cx + rnd.gauss(0, 22), cy + rnd.gauss(0, 15)) for cx, cy in centres for _ in range(15)]
    nodes = [(min(max(x, 12), 308), min(max(y, 12), 188)) for x, y in nodes]
    out, hi = [], 5
    for i, (x, y) in enumerate(nodes):
        near = sorted(range(len(nodes)), key=lambda j: (nodes[j][0] - x) ** 2 + (nodes[j][1] - y) ** 2)[1:4]
        for j in near:
            col, w = (ACC, 2) if hi in (i, j) else (LIGHT, 1.2)
            out.append(line([(x, y), nodes[j]], col, w))
    for a, b in [(2, 20), (17, 30), (8, 33)]:                    # cross-cluster links
        out.append(line([nodes[a], nodes[b]], LIGHT, 1.2))
    for i, (x, y) in enumerate(nodes):
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{7 if i == hi else 4}" style="fill:{ACC if i == hi else INK}"/>')
    return svg("".join(out))


def bpmn():
    """Four swimlanes (the four user roles) with a borrow-return flow and one decision gateway."""
    out, lanes, lh = [], 4, 42
    for k in range(lanes):
        y = 16 + k * lh
        out.append(r(12, y, 296, lh - 4, LIGHT, 4, f'opacity="{.55 if k % 2 == 0 else .3}"'))
        out.append(r(12, y, 8, lh - 4, INK, 2))
    cy = lambda k: 16 + k * lh + (lh - 4) / 2
    out.append(f'<circle cx="40" cy="{cy(0)}" r="8" style="fill:none;stroke:{INK};stroke-width:2"/>')
    boxes = [(64, 0), (112, 1), (204, 2), (252, 3)]
    for x, k in boxes:
        out.append(r(x, cy(k) - 11, 40, 22, INK, 5))
    gx, gy = 172, cy(1)                                         # gateway: inspection passed?
    out.append(f'<path d="M{gx} {gy - 13}L{gx + 13} {gy}L{gx} {gy + 13}L{gx - 13} {gy}z" style="fill:{ACC}"/>')
    pts = [(48, cy(0)), (64, cy(0))]
    out.append(line(pts, INK, 1.6, 'marker-end="url(#g)"'))
    out.append(line([(104, cy(0)), (132, cy(0)), (132, cy(1) - 11)], INK, 1.6, 'marker-end="url(#g)"'))
    out.append(line([(152, cy(1)), (159, cy(1))], INK, 1.6, 'marker-end="url(#g)"'))
    out.append(line([(172, gy + 13), (172, cy(2)), (204, cy(2))], ACC, 1.6, 'marker-end="url(#h)"'))
    out.append(line([(185, gy), (272, gy), (272, cy(3) - 11)], INK, 1.6, 'marker-end="url(#g)"'))
    out.append(line([(244, cy(2)), (252, cy(2)), (262, cy(3) - 11)], INK, 1.2, 'opacity=".5"'))
    out.append(f'<circle cx="300" cy="{cy(3)}" r="6" style="fill:{INK}"/>')
    out.append(line([(292, cy(3)), (294, cy(3))], INK, 1.6))
    return svg("".join(out))


def eldercare():
    """32 reporting periods: the first 4 were in the original ETL, the other 28 were added."""
    rnd = random.Random(4)
    out, n, x0, w = [], 32, 16, 288 / 32
    h = 60
    for i in range(n):
        h = max(30, min(150, h + rnd.gauss(2.2, 9)))
        out.append(r(x0 + i * w + 1, 176 - h, w - 2.5, h, INK if i < 4 else LIGHT, 1.5))
    out.append(line([(x0, 186), (x0 + 4 * w - 2, 186)], INK, 3))
    out.append(line([(x0 + 4 * w + 2, 186), (x0 + 32 * w - 2, 186)], ACC, 3))
    out.append(line([(x0 + 2 * w, 20), (x0 + 30 * w, 20)], ACC, 2, 'marker-end="url(#h)"'))
    return svg("".join(out))


def investment():
    """Walk-forward validation: each fold trains on the past, leaves a purge gap, then tests on what follows."""
    rnd = random.Random(5)
    out, y = [], 100.0
    pts = []
    for i in range(61):
        y += rnd.gauss(-0.55, 3.2)
        pts.append((16 + i * 4.8, y))
    out.append(line(pts, INK, 2.2))
    for k in range(5):
        yy = 120 + k * 14
        train_end = 90 + k * 40
        out.append(r(16, yy, train_end - 16, 8, LIGHT, 2))
        out.append(r(train_end + 6, yy, 34, 8, ACC, 2))          # 6 px gap = purged samples
    return svg("".join(out))


def polymarket():
    """A trading network where one ring of accounts passes the same position around: wash trading."""
    rnd = random.Random(6)
    nodes = [(160 + 125 * math.cos(a) + rnd.gauss(0, 8), 100 + 72 * math.sin(a) + rnd.gauss(0, 6))
             for a in [i * 2 * math.pi / 14 for i in range(14)]]
    out = []
    for _ in range(22):
        a, b = rnd.sample(range(14), 2)
        out.append(line([nodes[a], nodes[b]], LIGHT, 1.2))
    ring = [(150, 72), (196, 112), (128, 128)]
    for i in range(3):
        (x1, y1), (x2, y2) = ring[i], ring[(i + 1) % 3]
        dx, dy = x2 - x1, y2 - y1
        d = math.hypot(dx, dy)
        out.append(line([(x1 + dx * 9 / d, y1 + dy * 9 / d), (x2 - dx * 11 / d, y2 - dy * 11 / d)], ACC, 2.4, 'marker-end="url(#h)"'))
    for x, y in nodes:
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" style="fill:{INK}"/>')
    for x, y in ring:
        out.append(f'<circle cx="{x}" cy="{y}" r="7" style="fill:{ACC}"/>')
    return svg("".join(out))


def twosea():
    """72 years of monthly sea level from two archives of one gauge: they agree until 2005, then part."""
    rnd = random.Random(7)
    a, b, lvl = [], [], 0.0
    split = 16 + 288 * (2005 - 1951) / 72
    for i in range(0, 289, 2):
        x = 16 + i
        lvl += rnd.gauss(0, 1.6)
        lvl *= 0.94
        base = 128 - i * 0.16 + 14 * math.sin(i * 0.45) + 1.6 * lvl
        a.append((x, base))
        b.append((x, base - (max(0, x - split) * 0.6) - (rnd.gauss(0, 1.5) if x > split else 0)))
    out = [line([(split, 14), (split, 186)], INK, 1, 'stroke-dasharray="3 3" opacity=".6"'),
           line(b, ACC, 2), line(a, INK, 2)]
    return svg("".join(out))


def psd():
    """A noisy periodogram (light) under the smoother Welch estimate (ink), two spectral peaks."""
    rnd = random.Random(8)
    peaks = [(0.28, 70, 0.025), (0.62, 45, 0.02)]
    def true(f):
        return 150 - sum(h * math.exp(-((f - c) / w) ** 2) for c, h, w in peaks)
    raw = [(16 + f * 288, true(f) - 18 * rnd.expovariate(1) + 10) for f in [i / 220 for i in range(221)]]
    welch = [(16 + f * 288, true(f) - 6) for f in [i / 220 for i in range(221)]]
    out = [line(raw, LIGHT, 1.2), line(welch, INK, 2.6),
           f'<circle cx="{16 + 0.28 * 288:.1f}" cy="{true(0.28) - 6:.1f}" r="5" style="fill:{ACC}"/>',
           line([(16, 186), (304, 186)], INK, 1, 'opacity=".5"')]
    return svg("".join(out))


def openmp():
    """Speedup against threads (1 to 32): ideal line, a large matrix that scales, and n = 100 falling below 1."""
    x = lambda p: 24 + (p - 1) / 31 * 276
    y = lambda s: 176 - s / 16 * 156
    ideal = [(x(p), y(min(p, 16.6))) for p in (1, 16.6)]
    big = [(x(p), y(p / (1 + 0.04 * (p - 1)))) for p in range(1, 33)]
    small = [(x(p), y(1 / (1 + 0.32 * (p - 1)))) for p in range(1, 33)]
    out = [line([(24, 176), (300, 176)], INK, 1, 'opacity=".5"'), line([(24, 20), (24, 176)], INK, 1, 'opacity=".5"'),
           line([(x(1), y(1)), (x(32), y(1))], INK, 1, 'stroke-dasharray="3 3" opacity=".5"'),
           line(ideal, LIGHT, 2, 'stroke-dasharray="6 4"'), line(big, INK, 2.6), line(small, ACC, 2.6),
           f'<circle cx="{x(32):.1f}" cy="{y(1 / (1 + 0.32 * 31)):.1f}" r="4.5" style="fill:{ACC}"/>']
    return svg("".join(out))


DRAWINGS = {"scheduling": scheduling, "meeting": meeting, "nugraph": nugraph, "bpmn": bpmn,
            "eldercare": eldercare, "investment": investment, "polymarket": polymarket,
            "twosea": twosea, "psd": psd, "openmp": openmp}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    print("spectrogram", spectrogram())
    for name, draw in DRAWINGS.items():
        (OUT / f"{name}.svg").write_text(draw())
    print("wrote", len(DRAWINGS), "drawings to", OUT)
