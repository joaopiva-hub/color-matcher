"""Conversao de cores e correspondencia modelo x cores instaladas (CIEDE2000)."""
import math
from itertools import permutations

def hex_to_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def rgb_to_lab(rgb):
    def lin(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in rgb)
    x = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047
    y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
    z = (0.0193339 * r + 0.1191920 * g + 0.9503041 * b) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 216 / 24389 else (24389 / 27 * t + 16) / 116
    fx, fy, fz = f(x), f(y), f(z)
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))

def delta_e2000(l1, l2):
    L1, a1, b1 = l1
    L2, a2, b2 = l2
    C1, C2 = math.hypot(a1, b1), math.hypot(a2, b2)
    Cm = (C1 + C2) / 2
    G = 0.5 * (1 - math.sqrt(Cm ** 7 / (Cm ** 7 + 25 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360
    h2p = math.degrees(math.atan2(b2, a2p)) % 360
    dLp, dCp = L2 - L1, C2p - C1p
    if C1p * C2p == 0:
        dhp = 0
    else:
        dhp = h2p - h1p
        dhp -= 360 if dhp > 180 else (-360 if dhp < -180 else 0)
    dHp = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dhp / 2))
    Lpm, Cpm = (L1 + L2) / 2, (C1p + C2p) / 2
    if C1p * C2p == 0:
        hpm = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hpm = (h1p + h2p) / 2
    else:
        hpm = (h1p + h2p + 360) / 2 if h1p + h2p < 360 else (h1p + h2p - 360) / 2
    T = (1 - 0.17 * math.cos(math.radians(hpm - 30)) + 0.24 * math.cos(math.radians(2 * hpm))
         + 0.32 * math.cos(math.radians(3 * hpm + 6)) - 0.20 * math.cos(math.radians(4 * hpm - 63)))
    dTheta = 30 * math.exp(-(((hpm - 275) / 25) ** 2))
    Rc = 2 * math.sqrt(Cpm ** 7 / (Cpm ** 7 + 25 ** 7))
    Sl = 1 + 0.015 * (Lpm - 50) ** 2 / math.sqrt(20 + (Lpm - 50) ** 2)
    Sc, Sh = 1 + 0.045 * Cpm, 1 + 0.015 * Cpm * T
    Rt = -math.sin(math.radians(2 * dTheta)) * Rc
    return math.sqrt((dLp / Sl) ** 2 + (dCp / Sc) ** 2 + (dHp / Sh) ** 2 + Rt * (dCp / Sc) * (dHp / Sh))

def delta(hex_a, hex_b):
    return delta_e2000(rgb_to_lab(hex_to_rgb(hex_a)), rgb_to_lab(hex_to_rgb(hex_b)))

def match_profile(filaments, printer_colors):
    """filaments: [{'type','color','used_g'}]; printer_colors: ate 4 hex.
    Atribui cada cor do modelo a um slot DISTINTO da impressora (como um filamento
    por extrusor) minimizando o erro ponderado pelo peso usado.
    Retorna dict(score 0-100, mean_de, worst_de, mapping) ou None se couber."""
    # funde cores identicas do modelo (mesmo hex) somando o peso
    merged = {}
    for f in filaments:
        c = f['color'].upper()
        merged[c] = merged.get(c, 0) + float(f.get('used_g') or 0)
    cols = list(merged.items())
    if not cols or len(cols) > len(printer_colors):
        return None
    total = sum(w for _, w in cols) or 1.0
    best = None
    for perm in permutations(range(len(printer_colors)), len(cols)):
        des = [delta(c, printer_colors[p]) for (c, _), p in zip(cols, perm)]
        mean = sum(d * w for d, (_, w) in zip(des, cols)) / total
        worst = max(des)
        key = mean + 0.3 * worst  # penaliza uma peca muito errada
        if best is None or key < best[0]:
            best = (key, mean, worst, perm, des)
    _, mean, worst, perm, des = best
    score = max(0.0, 100.0 - 1.6 * (mean + 0.3 * worst))
    mapping = [{'model': c, 'printer': printer_colors[p], 'grams': round(w, 1), 'de': round(d, 1)}
               for (c, w), p, d in zip(cols, perm, des)]
    return {'score': round(score, 1), 'mean_de': round(mean, 1), 'worst_de': round(worst, 1), 'mapping': mapping}
