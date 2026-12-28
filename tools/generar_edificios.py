"""Modela los dos edificios de Better Animals: la carnicería y el taller de curtido.

Uso (Blender 4 o posterior, o el módulo bpy):
    blender -b -P generar_edificios.py -- --mod BetterAnimalsMod [--solo Butchery]

Cada edificio es un FBX con cuatro nodos en la raíz: build01 (cimientos), build02
(estructura de madera), mesh (terminado) y points (puntos de trabajo y de humo).
El frente mira a -Y, que en el juego es la fila inferior de los mapas de casillas.
Las texturas se pintan aquí mismo; la oclusión ambiental se calcula con Cycles.
"""

import argparse
import math
import os
import random
import sys

import bpy
import numpy as np

ATLAS = 2048
# Zona de la textura: x, y, ancho, alto (píxeles) y píxeles por metro.
# Con 0 píxeles por metro, la cara ocupa la zona entera.
REGION = {
    "brick": (0, 0, 1024, 1024, 200),
    "tiles": (1024, 0, 1024, 512, 170),
    "slate": (1024, 512, 1024, 512, 170),
    "timber": (0, 1024, 1024, 256, 220),
    "shingle": (1024, 1024, 1024, 384, 190),
    "stone": (0, 1280, 1024, 384, 170),
    "plaster": (1024, 1408, 512, 256, 150),
    "planks": (1536, 1408, 512, 256, 170),
    "door": (0, 1664, 192, 384, 0),
    "door_lit": (192, 1664, 192, 384, 0),
    "window": (384, 1664, 256, 384, 0),
    "bars": (640, 1664, 320, 256, 0),
    "shutter": (960, 1664, 128, 384, 0),
    "window_lit": (1088, 1664, 192, 384, 0),
    "barrel": (1280, 1664, 256, 256, 0),
    "crate": (1536, 1664, 256, 256, 0),
    "awning": (1792, 1664, 256, 256, 0),
    "clay": (1280, 1920, 256, 128, 170),
    "iron": (1536, 1920, 128, 128, 170),
    "hide": (1664, 1920, 128, 128, 0),
    "lamp": (1792, 1920, 64, 128, 0),
    "lid": (1856, 1920, 128, 128, 0),
}
ROW = 0.30  # alto de una hilera de tejas, en metros


# ============================================================================
# Texturas
# ============================================================================

def smooth_noise(h, w, cell, seed):
    """Ruido suave que se repite en los bordes, entre -1 y 1."""
    rng = np.random.default_rng(seed)
    ny, nx = max(int(h / cell[1]), 1), max(int(w / cell[0]), 1)
    grid = rng.uniform(-1, 1, (ny, nx))
    y, x = np.arange(h) * ny / h, np.arange(w) * nx / w
    y0, x0 = y.astype(int), x.astype(int)
    fy, fx = y - y0, x - x0
    fy, fx = (fy * fy * (3 - 2 * fy))[:, None], (fx * fx * (3 - 2 * fx))[None]
    g = lambda a, b: grid[(y0 + a) % ny][:, (x0 + b) % nx]
    return (g(0, 0) * (1 - fx) + g(0, 1) * fx) * (1 - fy) + (g(1, 0) * (1 - fx) + g(1, 1) * fx) * fy


def fbm(h, w, cell, seed):
    return sum(smooth_noise(h, w, (cell[0] / 2 ** i, cell[1] / 2 ** i), seed + i) * 0.5 ** i for i in range(4)) / 1.6


def shade(color, value):
    return np.clip(np.asarray(color, float) * np.asarray(value)[..., None], 0, 1)


def masonry(h, w, rows, width, gap, color, spread, mortar, seed, jitter=0.0):
    """Ladrillo o piedra en hiladas, con junta hundida y un color por pieza."""
    rng = np.random.default_rng(seed)
    out = shade(mortar, 1 + 0.18 * fbm(h, w, (24, 24), seed + 9))[: h, : w].copy()
    grain = 1 + 0.16 * fbm(h, w, (20, 14), seed + 3) + 0.05 * rng.standard_normal((h, w))
    high = h / rows
    for r in range(rows):
        n = max(round(w / width), 1)
        edges = (np.arange(n + 1) + (0.5 if r % 2 else 0.0)) * w / n
        edges[:-1] += rng.uniform(-jitter, jitter, n) * w / n
        edges[-1] = edges[0] + w
        for i in range(n):
            x0, x1 = edges[i] + gap / 2, edges[i + 1] - gap / 2
            y0, y1 = r * high + gap / 2, (r + 1) * high - gap / 2
            xs, ys = np.arange(int(round(x0)), int(round(x1))), np.arange(int(round(y0)), int(round(y1)))
            dx = np.minimum(xs - x0, x1 - 1 - xs)[None]
            dy = np.minimum(ys - y0, y1 - 1 - ys)[:, None]
            edge = np.clip(np.minimum(dx, dy) / (gap * 0.9), 0, 1)
            light = 0.80 + 0.20 * edge + np.where(ys - y0 < gap, 0.10, 0)[:, None]
            tone = np.asarray(color) * (1 + rng.uniform(-spread, spread)) * (1 + rng.uniform(-0.02, 0.02, 3))
            index = np.ix_(ys % h, xs % w)
            out[index] = shade(tone, light * grain[index])
    return out


def roofing(h, w, row, width, color, spread, seed, rounded):
    """Hileras de tejas. La parte baja de cada una proyecta sombra en la siguiente."""
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w, 3))
    grain = 1 + 0.22 * fbm(h, w, (10, 40), seed + 2) + 0.05 * rng.standard_normal((h, w))
    for r in range(int(math.ceil(h / row))):
        y0, y1 = int(r * row), min(int((r + 1) * row), h)
        n = round(w / width)
        edges = np.arange(n + 1) * w / n + rng.uniform(-0.18, 0.18, n + 1) * w / n
        edges[-1] = w + edges[0]
        down = np.linspace(0, 1, y1 - y0)[:, None]
        for i in range(n):
            xs = np.arange(int(edges[i]), int(edges[i + 1]))
            t = np.abs(np.linspace(-1, 1, len(xs)))[None]
            light = 0.72 + 0.34 * down
            light = light * np.where(t > 0.90, 0.62, 1.0)
            if rounded:
                light = np.where(down > 1.0 - 0.30 * t ** 3, 0.50, light)
            light = np.where(down > 0.94, light * 0.70, light)
            tone = np.asarray(color) * (1 + rng.uniform(-spread, spread)) * (1 + rng.uniform(-0.02, 0.02, 3))
            index = np.ix_(np.arange(y0, y1), xs % w)
            out[index] = shade(tone, light * grain[index])
    return out


def wood(h, w, color, seed, along="x", boards=0):
    """Madera con veta. Con boards > 0 se divide en tablas."""
    if along == "y":
        return wood(w, h, color, seed, "x", boards).transpose(1, 0, 2)
    rng = np.random.default_rng(seed)
    grain = 1 + 0.30 * fbm(h, w, (w / 3, 7), seed) + 0.16 * fbm(h, w, (w / 2, 3), seed + 5) + 0.04 * rng.standard_normal((h, w))
    out = shade(color, grain)
    for b in range(boards):
        y0, y1 = int(b * h / boards), int((b + 1) * h / boards)
        out[y0:y1] *= 1 + rng.uniform(-0.16, 0.16)
        out[y0:y0 + 2] *= 0.42
        out[y1 - 1:y1] *= 0.62
    return np.clip(out, 0, 1)


OAK, PLANK = (0.285, 0.205, 0.145), (0.40, 0.29, 0.195)


def frame(img, x0, y0, x1, y1, thick, color, seed):
    """Marco de madera con canto claro arriba y sombra hacia dentro."""
    for a, b, c, d, along in ((x0, y0, x1, y0 + thick, "x"), (x0, y1 - thick, x1, y1, "x"),
                              (x0, y0, x0 + thick, y1, "y"), (x1 - thick, y0, x1, y1, "y")):
        img[b:d, a:c] = wood(d - b, c - a, color, seed + a + b, along)
        img[b:min(b + 2, d), a:c] *= 1.25
        img[max(d - 2, b):d, a:c] *= 0.6


def glazing(h, w, cols, rows, lit, seed):
    """Ventana de cristales pequeños, a oscuras o con luz dentro."""
    y = np.linspace(0, 1, h)[:, None]
    if lit:
        glow = 0.80 + 0.22 * fbm(h, w, (w / 2, h / 3), seed) - 0.18 * np.abs(y - 0.55)
        img = shade((1.0, 0.80, 0.47), glow)
    else:
        img = shade((0.125, 0.150, 0.170), 0.9 + 0.5 * fbm(h, w, (w / 2, h / 3), seed) + 0.4 * (1 - y) ** 2)
    edge, bar = max(w // 11, 8), max(w // 36, 4)
    for c in range(1, cols):
        x = edge + c * (w - 2 * edge) // cols
        img[:, x - bar // 2 - 1: x + bar // 2 + 2] *= 0.45
        img[:, x - bar // 2: x + bar // 2 + 1] = shade(OAK, np.full((h, 2 * (bar // 2) + 1), 1.05))
    for r in range(1, rows):
        z = edge + r * (h - 2 * edge) // rows
        img[z - bar // 2 - 1: z + bar // 2 + 3] *= 0.45
        img[z - bar // 2: z + bar // 2 + 1] = shade(OAK, np.full((2 * (bar // 2) + 1, w), 1.15))
    frame(img, 0, 0, w, h, edge, np.array(OAK) * 1.1, seed)
    return img


def door(h, w, lit, seed):
    img = wood(h, w, np.array(OAK) * 1.12, seed, "y", 0)
    e = w // 9
    if lit:
        img[e: int(h * .62), e: w - e] = glazing(int(h * .62) - e, w - 2 * e, 2, 3, True, seed)
        panels = [(int(h * .67), h - e)]
    else:
        panels = [(e, int(h * .30)), (int(h * .36), int(h * .62)), (int(h * .68), h - e)]
    for a, b in panels:
        img[a:b, e: w - e] *= 0.62
        img[a + 6: b - 6, e + 6: w - e - 6] = wood(b - a - 12, w - 2 * e - 12, np.array(OAK) * 1.25, seed + a, "y")
        img[b - 9: b - 6, e + 6: w - e - 6] *= 1.3
    y, x = np.mgrid[:h, :w]
    img[(x - w * .87) ** 2 + (y - h * .60) ** 2 < 30] = (0.62, 0.50, 0.25)
    frame(img, 0, 0, w, h, 5, np.array(OAK) * .8, seed)
    return img


def make_atlas():
    atlas = np.zeros((ATLAS, ATLAS, 3))

    def put(name, img):
        x, y, w, h, _ = REGION[name]
        atlas[y:y + h, x:x + w] = np.clip(img, 0, 1)

    size = lambda n: (REGION[n][3], REGION[n][2])
    put("brick", masonry(*size("brick"), 44, 60, 4, (0.60, 0.285, 0.185), 0.17, (0.56, 0.49, 0.41), 1, 0.05))
    put("tiles", roofing(*size("tiles"), ROW * 170, 38, (0.445, 0.215, 0.165), 0.24, 2, False))
    put("slate", roofing(*size("slate"), ROW * 170, 40, (0.375, 0.370, 0.355), 0.20, 3, True))
    put("shingle", masonry(*size("shingle"), 24, 40, 3, (0.345, 0.245, 0.170), 0.17, (0.15, 0.11, 0.08), 4, 0.16))
    put("stone", masonry(*size("stone"), 11, 74, 5, (0.475, 0.465, 0.435), 0.17, (0.27, 0.26, 0.235), 5, 0.22))
    put("timber", wood(*size("timber"), OAK, 6))
    h, w = size("plaster")
    put("plaster", shade((0.80, 0.765, 0.68), 1 + 0.09 * fbm(h, w, (120, 90), 7) + 0.05 * fbm(h, w, (14, 14), 8)))
    put("planks", wood(*size("planks"), PLANK, 9, "x", 8))
    put("door", door(*size("door"), False, 10))
    put("door_lit", door(*size("door_lit"), True, 11))
    put("window", glazing(*size("window"), 2, 3, False, 12))
    put("bars", glazing(*size("bars"), 6, 4, False, 13))
    put("window_lit", glazing(*size("window_lit"), 2, 3, True, 14))

    h, w = size("shutter")
    img = wood(h, w, PLANK, 15, "y", 4)
    for z in (int(h * .16), int(h * .84)):
        img[z - 17: z + 20] *= 0.6
        img[z - 17: z + 17] = wood(34, w, np.array(PLANK) * 1.1, 16)
    y, x = np.mgrid[:h, :w]
    off = (y - h * .5) / (h * .56) + (x - w * .5) / (w * .95)
    img[np.abs(off) < 0.125] *= 0.6
    img[np.abs(off) < 0.10] = wood(h, w, np.array(PLANK) * 1.1, 17, "y")[np.abs(off) < 0.10]
    put("shutter", img)

    h, w = size("barrel")
    img = wood(h, w, PLANK, 18, "y", 14)
    for z in (.10, .30, .70, .90):
        z = int(h * z)
        img[z - 10: z + 13] *= 0.55
        img[z - 10: z + 10] = shade((0.33, 0.33, 0.33), 1 + 0.2 * fbm(20, w, (30, 10), 19))
        img[z - 10: z - 7] *= 1.3
    put("barrel", img)

    h, w = size("crate")
    img = wood(h, w, np.array(PLANK) * .85, 20, "x", 6)
    y, x = np.mgrid[:h, :w]
    band = np.abs(x - y) < 24
    img[np.abs(x - y) < 29] *= 0.55
    img[band] = wood(h, w, np.array(PLANK) * 1.05, 21, "y")[band]
    frame(img, 0, 0, w, h, 32, np.array(PLANK) * 1.1, 22)
    put("crate", img)

    h, w = size("awning")
    x = np.arange(w) * 8 // w
    base = np.where((x % 2 == 0)[:, None], (0.60, 0.17, 0.15), (0.83, 0.79, 0.71))
    put("awning", base[None] * (1 + 0.08 * fbm(h, w, (40, 90), 23))[..., None] * np.linspace(1.03, .9, h)[:, None, None])

    h, w = size("clay")
    put("clay", shade((0.55, 0.29, 0.20), 1 + 0.2 * fbm(h, w, (40, 20), 24)))
    h, w = size("iron")
    put("iron", shade((0.17, 0.165, 0.16), 1 + 0.3 * fbm(h, w, (20, 20), 25)))
    h, w = size("hide")
    y, x = np.mgrid[:h, :w] / 128 - .5
    put("hide", shade((0.56, 0.38, 0.23), 1 + 0.28 * fbm(h, w, (30, 30), 26) - 0.6 * np.maximum(np.abs(x), np.abs(y)) ** 2))
    h, w = size("lamp")
    img = shade((1.0, 0.82, 0.48), 1 + 0.1 * fbm(h, w, (30, 30), 27))
    frame(img, 0, 0, w, h, 9, (0.17, 0.165, 0.16), 28)
    put("lamp", img)
    h, w = size("lid")
    put("lid", wood(h, w, PLANK, 29, "x", 5))
    return atlas


# ============================================================================
# Geometría
# ============================================================================

class Geo:
    """Caras sueltas con su zona de textura."""

    def __init__(self, seed):
        self.faces, self.uvs, self.rng = [], [], random.Random(seed)

    def poly(self, points, region, up=(0, 0, 1), turn=False, strip=None):
        """Cara plana, en sentido antihorario vista desde fuera.

        up: dirección que en la textura va hacia arriba. turn: girar la textura un cuarto
        de vuelta. strip: hilera de tejas de la que se toma la textura."""
        p = [np.array(q, float) for q in points]
        normal = np.zeros(3)
        for a, b in zip(p, p[1:] + p[:1]):
            normal += np.cross(a, b)
        if np.linalg.norm(normal) < 1e-7:
            return
        normal /= np.linalg.norm(normal)
        v = np.array(up, float) - normal * np.dot(up, normal)
        if np.linalg.norm(v) < 1e-3:
            v = np.array((0, 1.0, 0)) - normal * normal[1]
        v /= np.linalg.norm(v)
        u = np.cross(v, normal)
        if turn:
            u, v = v, -u
        s = np.array([(np.dot(q, u), np.dot(q, v)) for q in p])
        s -= s.min(0)
        x, y, w, h, ppm = REGION[region]
        span = s.max(0)
        if ppm:
            if strip is not None:
                y, h = y + strip * ROW * ppm, ROW * ppm
                s[:, 1] *= h / (span[1] * ppm)
                span = s.max(0)
            s *= ppm
            span = span * ppm
            room = np.array((w - 4, h - (0 if strip is not None else 4)), float)
            s *= np.minimum(1, room / np.maximum(span, 1e-6))
            free = np.maximum(room - s.max(0), 0)
            s += (2 + self.rng.random() * free[0], (0 if strip is not None else 2) + self.rng.random() * free[1])
        else:
            s = s / span * (w - 4, h - 4) + 2
        self.faces.append([tuple(q) for q in p])
        self.uvs.append([((x + a) / ATLAS, 1 - (y + h - b) / ATLAS) for a, b in s])

    def box(self, low, high, region, top=None, bottom=False, turn=False, side=None):
        (x0, y0, z0), (x1, y1, z1) = low, high
        self.poly([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], region, turn=turn)
        self.poly([(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], region, turn=turn)
        self.poly([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], side or region, turn=turn)
        self.poly([(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], side or region, turn=turn)
        self.poly([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top or region, up=(0, 1, 0))
        if bottom:
            self.poly([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], top or region, up=(0, 1, 0))

    def beam(self, a, b, width, depth, normal=(0, -1, 0), region="timber"):
        """Viga de a hasta b. depth se mide a lo largo de normal."""
        a, b, n = (np.array(q, float) for q in (a, b, normal))
        axis = (b - a) / np.linalg.norm(b - a)
        if abs(np.dot(n, axis)) > 0.99:
            n = np.array((1.0, 0, 0)) if abs(axis[0]) < 0.9 else np.array((0, 0, 1.0))
        n = n - axis * np.dot(n, axis)
        n /= np.linalg.norm(n)
        s = np.cross(axis, n) * width / 2
        n = n * depth / 2
        ring = [s + n, -s + n, -s - n, s - n]
        # La veta de la madera sigue la viga: su eje va a lo largo de la textura.
        for i in range(4):
            c, d = ring[i], ring[(i + 1) % 4]
            face = [a + c, a + d, b + d, b + c]
            out = np.cross(face[1] - face[0], face[3] - face[0])
            if np.dot(out, c + d) < 0:
                face.reverse()
            self.poly(face, region, up=np.cross(axis, c + d))
        self.poly([a + q for q in self._order(ring, -axis)], region, up=n)
        self.poly([b + q for q in self._order(ring, axis)], region, up=n)

    @staticmethod
    def _order(ring, out):
        return ring if np.dot(np.cross(ring[1] - ring[0], ring[2] - ring[1]), out) > 0 else ring[::-1]

    def drum(self, x, y, z0, z1, radius, bulge, sides, region, top):
        """Barril, maceta o tubo."""
        levels = [(z0, radius), ((z0 + z1) / 2, radius * bulge), (z1, radius)] if bulge != 1 else [(z0, radius), (z1, radius)]
        rx, ry, rw, rh, ppm = REGION[region]
        ring = lambda z, r: [(x + r * math.cos(2 * math.pi * i / sides), y + r * math.sin(2 * math.pi * i / sides), z) for i in range(sides)]
        for k in range(len(levels) - 1):
            low, high = ring(*levels[k]), ring(*levels[k + 1])
            for i in range(sides):
                j = (i + 1) % sides
                self.faces.append([low[i], low[j], high[j], high[i]])
                u = [(rx + 2 + (rw - 4) * t / sides) / ATLAS for t in (i, i + 1)]
                v = [1 - (ry + rh - 2 - (rh - 4) * t / (len(levels) - 1)) / ATLAS for t in (k, k + 1)]
                self.uvs.append([(u[0], v[0]), (u[1], v[0]), (u[1], v[1]), (u[0], v[1])])
        self.poly(ring(z1, levels[-1][1]), top, up=(0, 1, 0))

    def roof(self, eave0, eave1, ridge1, ridge0, region, lift=0.045):
        """Faldón de tejas en hileras superpuestas. Los puntos van en sentido antihorario visto desde fuera."""
        e0, e1, r1, r0 = (np.array(q, float) for q in (eave0, eave1, ridge1, ridge0))
        slope = max(np.linalg.norm((r0 + r1) / 2 - (e0 + e1) / 2), 0.05)
        normal = np.cross(e1 - e0, (r0 + r1) / 2 - e0)
        normal /= np.linalg.norm(normal)
        n = max(round(slope / ROW), 1)
        up = (r0 + r1) / 2 - (e0 + e1) / 2
        for i in range(n):
            a, b = i / n, (i + 1) / n
            p0, p1 = e0 + (r0 - e0) * a, e1 + (r1 - e1) * a
            q0, q1 = e0 + (r0 - e0) * b, e1 + (r1 - e1) * b
            raised = normal * lift
            row = self.rng.randrange(int(REGION[region][3] / (ROW * REGION[region][4])))
            top = [p0 + raised, p1 + raised, q1 + normal * 0.004, q0 + normal * 0.004]
            if np.linalg.norm(q1 - q0) < 0.02:
                top = top[:3]
            self.poly(top, region, up=up, strip=row)
            low = -normal * (0.05 if i == 0 else 0)
            self.poly([p0 + low, p1 + low, p1 + raised, p0 + raised], "iron" if region == "slate" else "timber", up=normal)

    def slab(self, points, thick, region="timber"):
        """Cara inferior de un alero, para que el tejado no se vea hueco desde abajo."""
        p = [np.array(q, float) for q in points]
        self.poly([(q - np.array((0, 0, thick))) for q in p[::-1]], region)


def wall_frame(geo, a, b, z0, z1, posts, normal, rails=(), width=0.17, braces=True):
    """Entramado de una pared: postes, travesaños y riostras pequeñas en las esquinas."""
    a, b, n = np.array(a, float), np.array(b, float), np.array(normal, float)
    at = lambda t, z: np.append(a + (b - a) * t, z) + n * 0.03
    length = np.linalg.norm(b - a)
    for t in posts:
        geo.beam(at(t, z0), at(t, z1), width, 0.12, n)
    for t0, t1, z in rails:
        geo.beam(at(t0, z), at(t1, z), width * 0.8, 0.11, n)
    if braces:
        d = 0.30
        for t0, t1 in zip(posts, posts[1:]):
            for t, s in ((t0, 1), (t1, -1)):
                geo.beam(at(t + s * 0.06 / length, z1 - d), at(t + s * d / length, z1 - 0.07), 0.09, 0.08, n)


def opening(geo, center, width, height, normal, region, trim=0.10, sill=True, shutters=False, depth=0.05):
    """Puerta o ventana aplicada a la pared, con marco, repisa y contraventanas."""
    c, n = np.array(center, float), np.array(normal, float)
    s = np.array((-n[1], n[0], 0.0))
    up = np.array((0, 0, 1.0))
    at = lambda u, v, d: c + s * u + up * v + n * d
    w, h = width / 2, height / 2
    geo.poly([at(-w, -h, depth), at(w, -h, depth), at(w, h, depth), at(-w, h, depth)], region)
    geo.beam(at(-w - trim / 2, -h, 0.05), at(-w - trim / 2, h, 0.05), trim, 0.14, n)
    geo.beam(at(w + trim / 2, -h, 0.05), at(w + trim / 2, h, 0.05), trim, 0.14, n)
    geo.beam(at(-w - trim, h + trim / 2, 0.055), at(w + trim, h + trim / 2, 0.055), trim, 0.16, n)
    if sill:
        geo.beam(at(-w - trim * 1.6, -h - trim / 2, 0.09), at(w + trim * 1.6, -h - trim / 2, 0.09), trim * 0.9, 0.24, n)
    if shutters:
        k = w * 0.95
        for side in (-1, 1):
            u = side * (w + trim + k / 2 + 0.01)
            q = [at(u - k / 2, -h, 0.13), at(u + k / 2, -h, 0.13), at(u + k / 2, h, 0.13), at(u - k / 2, h, 0.13)]
            back = [p - n * 0.09 for p in q]
            geo.poly(q, "shutter")
            for i in range(4):
                j = (i + 1) % 4
                geo.poly([back[i], back[j], q[j], q[i]], "timber")


def lantern(geo, x, y, z):
    geo.box((x - .06, y - .06, z), (x + .06, y + .06, z + .20), "lamp", "iron", True)
    geo.box((x - .08, y - .08, z + .20), (x + .08, y + .08, z + .24), "iron", bottom=True)


def crate(geo, x, y, z, s):
    geo.box((x - s / 2, y - s / 2, z), (x + s / 2, y + s / 2, z + s), "crate")


# ============================================================================
# Carnicería
# ============================================================================

def butchery(stage):
    geo = Geo(11)
    x0, x1, y0, y1 = -1.55, 2.95, -2.35, 2.35
    base, floor, wall = 0.22, 2.45, 4.45
    front, back, left, right = (0, -1, 0), (0, 1, 0), (-1, 0, 0), (1, 0, 0)
    geo.box((x0 - .08, y0 - .08, -.25), (x1 + .08, y1 + .08, base), "stone")
    if stage == "build01":
        for i in range(4):
            geo.beam((-2.75 + i * .26, -1.9, .10), (-2.75 + i * .26, 1.2, .10), .2, .2)
        for i in range(3):
            geo.beam((-2.62 + i * .26, -1.8, .30), (-2.62 + i * .26, 1.1, .30), .2, .2)
        geo.box((1.2, .9, base), (2.0, 1.7, .95), "stone")
        for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            sx, sy = (.09 if x < 0 else -.09), (.09 if y < 0 else -.09)
            geo.beam((x + sx, y + sy, base), (x + sx, y + sy, 1.3), .18, .18)
        return geo

    sides = [((x0, y0), (x1, y0), front), ((x1, y1), (x0, y1), back), ((x0, y1), (x0, y0), left), ((x1, y0), (x1, y1), right)]
    done = stage == "mesh"
    if done:
        for (a, b, n) in sides:
            for z in ((base, floor), (floor, wall)):
                geo.poly([(*a, z[0]), (*b, z[0]), (*b, z[1]), (*a, z[1])], "brick")
    for a, b, n in sides:
        n = n[:2]
        n3 = (*n, 0)
        A, B = np.array(a, float), np.array(b, float)
        for z in (floor, wall - .05):
            o = np.array(n) * .04
            geo.beam((*(A + o), z), (*(B + o), z), .24, .16, n3)
        if n == (0, -1):
            wall_frame(geo, A, B, base, floor, (0.02, .50, .98), (*n, 0))
            wall_frame(geo, A, B, floor, wall, (0.02, .98), (*n, 0))
        else:
            posts = (0.02, .34, .66, .98)
            wall_frame(geo, A, B, base, floor, posts, (*n, 0), [(.02, .34, .95), (.66, .98, .95)])
            wall_frame(geo, A, B, floor, wall, posts, (*n, 0), [(.02, .34, 3.4), (.34, .66, 3.55), (.66, .98, 3.4)])

    # Tejado abuhardillado: la cumbrera va de adelante hacia atrás.
    mid, over = (x0 + x1) / 2, .26
    e, k, top = (x0 - .22, wall - .10), (x0 + .62, 5.75), 6.75
    eR, kR = x1 + .22, x1 - .62
    f, g = y0 - over, y1 + over
    outline = [(x0, wall), (x1, wall), (kR - .04, k[1] - .06), (mid, top - .08), (k[0] + .04, k[1] - .06)]
    if done:
        geo.poly([(x, y0, z) for x, z in outline], "shingle")
        geo.poly([(x, y1, z) for x, z in outline[::-1]], "shingle")
        geo.roof((e[0], g, e[1]), (e[0], f, e[1]), (k[0], f, k[1]), (k[0], g, k[1]), "tiles")
        geo.roof((k[0] - .05, g, k[1]), (k[0] - .05, f, k[1]), (mid, f, top), (mid, g, top), "tiles")
        geo.roof((eR, f, e[1]), (eR, g, e[1]), (kR, g, k[1]), (kR, f, k[1]), "tiles")
        geo.roof((kR + .05, f, k[1]), (kR + .05, g, k[1]), (mid, g, top), (mid, f, top), "tiles")
        geo.beam((mid, f - .02, top + .05), (mid, g + .02, top + .05), .20, .12, (0, 0, 1))
        # Cara inferior de los aleros
        for y, s in ((f, 1), (g, -1)):
            pts = [(e[0], e[1]), k, (mid, top), (kR, k[1]), (eR, e[1])]
            for (ax, az), (bx, bz) in zip(pts, pts[1:]):
                quad = [(ax, y, az - .03), (ax, y + s * over, az - .03), (bx, y + s * over, bz - .03), (bx, y, bz - .03)]
                geo.poly(quad if s > 0 else quad[::-1], "timber")
        geo.poly([(e[0], f, e[1] - .02), (e[0], g, e[1] - .02), (x0, g, e[1] - .02), (x0, f, e[1] - .02)], "timber")
        geo.poly([(x1, f, e[1] - .02), (x1, g, e[1] - .02), (eR, g, e[1] - .02), (eR, f, e[1] - .02)], "timber")
    for y, n in ((f + .05, front), (g - .05, back)):
        for a, b in ((e, k), (k, (mid, top)), ((mid, top), (kR, k[1])), ((kR, k[1]), (eR, e[1]))):
            geo.beam((a[0], y, a[1] - .06), (b[0], y, b[1] - .06), .22, .12, n)
    for y, n in ((y0 - .04, front), (y1 + .04, back)):
        geo.beam((mid, y, wall), (mid, y, top - .1), .17, .12, n)
        for x in (x0 + .78, x1 - .78):
            geo.beam((x, y, wall), (x, y, k[1] + .1), .15, .11, n)
        geo.beam((x0 + .45, y, 5.18), (x1 - .45, y, 5.18), .15, .10, n)
    if not done:
        for i in range(1, 6):
            y = f + (g - f) * i / 6
            for a, b in ((e, k), (k, (mid, top)), ((mid, top), (kR, k[1])), ((kR, k[1]), (eR, e[1]))):
                geo.beam((a[0], y, a[1] - .06), (b[0], y, b[1] - .06), .13, .10, front)
        geo.beam((mid, f, top), (mid, g, top), .14, .14, (0, 0, 1))
        geo.box((1.15, .5, base), (2.05, 1.35, 3.2), "stone")
        for y in (-1.5, -.5, .5, 1.5):
            geo.beam((x0, y, floor), (x1, y, floor), .14, .14, (0, 0, 1))
        return geo

    # Chimenea de piedra con dos tubos de barro
    cx, cy = -.35, .35
    geo.box((cx - .42, cy - .36, 5.3), (cx + .42, cy + .36, 7.45), "stone")
    geo.box((cx - .47, cy - .41, 7.45), (cx + .47, cy + .41, 7.58), "stone", bottom=True)
    for d in (-.2, .2):
        geo.drum(cx + d, cy, 7.58, 7.95, .14, 1, 8, "clay", "iron")

    # Frente: puerta, ventana con barrotes y dos ventanas con contraventanas
    opening(geo, (-.45, y0, base + .98), .92, 1.92, front, "door", sill=False)
    geo.box((-1.05, y0 - .42, -.2), (.15, y0, .16), "stone")
    opening(geo, (1.85, y0, 1.35), 1.45, 1.15, front, "bars")
    for x in (-.35, 1.78):
        opening(geo, (x, y0, 3.42), .72, 1.02, front, "window", .08, shutters=True)
    opening(geo, (x1, .05, 1.45), .75, .85, right, "window", .08)
    opening(geo, (x1, -1.5, 3.15), .70, .75, right, "window", .08)
    opening(geo, (x1, 1.5, 3.15), .70, .75, right, "window", .08)
    opening(geo, (x0, .05, 3.05), .60, .62, left, "window", .08)
    opening(geo, (.7, y1, 3.42), .72, 1.02, back, "window", .08, shutters=True)
    opening(geo, (1.75, y1, base + .95), .90, 1.86, back, "door", sill=False)

    # Barriles y cajas de madera junto a la pared izquierda
    for x, y, r in ((-2.05, -2.0, .34), (-2.1, -1.2, .34), (-2.78, -1.65, .32)):
        geo.drum(x, y, 0, .92, r * .86, 1.16, 12, "barrel", "lid")
    crate(geo, -2.15, .35, 0, .85)
    crate(geo, -2.22, 1.30, 0, .85)
    crate(geo, -2.12, .80, .85, .72)
    return geo


# ============================================================================
# Taller de curtido
# ============================================================================

def tannery(stage):
    geo = Geo(23)
    front, back, left, right = (0, -1, 0), (0, 1, 0), (-1, 0, 0), (1, 0, 0)
    base = .42
    # Nave principal (derecha) y ala de la torre (izquierda, sobresale hacia el frente)
    M = (-.55, 3.75, -.95, 3.15, base + 2.05)
    W = (-3.65, -.35, -2.75, 1.9, base + 2.05)
    geo.box((M[0], M[2] - .30, -.25), (M[1] + .22, M[3] + .22, base), "stone")
    geo.box((W[0] - .22, W[2] - .35, -.25), (W[1] + .22, W[3] + .22, base), "stone")
    if stage != "build01" or True:
        for i in range(2):
            geo.box((-1.95, W[2] - .35 - .36 * (i + 1), -.25), (-.65, W[2] - .35 - .36 * i, base - .14 * (i + 1)), "stone")
    if stage == "build01":
        for i in range(5):
            geo.beam((.4, -2.9 + i * .25, .10), (3.4, -2.9 + i * .25, .10), .2, .2, (0, 0, 1))
        for i in range(3):
            geo.beam((.5, -2.75 + i * .25, .30), (3.3, -2.75 + i * .25, .30), .2, .2, (0, 0, 1))
        for r in (M, W):
            for x in r[:2]:
                for y in r[2:4]:
                    geo.beam((x, y, base), (x, y, base + 1.0), .18, .18)
        return geo
    done = stage == "mesh"

    for (x0, x1, y0, y1, top), skip in ((M, "left"), (W, "")):
        for a, b, n, posts in (((x0, y0), (x1, y0), front, (.02, .34, .66, .98)), ((x1, y1), (x0, y1), back, (.02, .34, .66, .98)),
                               ((x0, y1), (x0, y0), left, (.02, .35, .68, .98)), ((x1, y0), (x1, y1), right, (.02, .35, .68, .98))):
            if done:
                geo.poly([(*a, base), (*b, base), (*b, top), (*a, top)], "plaster")
            wall_frame(geo, a, b, base, top, posts, n[:2] + (0,), [(0, 1, base + .08), (0, 1, top - .08)], braces=False)

    # Tejado empinado de la nave: la cumbrera va de izquierda a derecha
    x0, x1, y0, y1, top = M
    L, R = x0 - .12, x1 + .30
    ym, ridge, F, B, eave = (y0 + y1) / 2, 6.35, y0 - .42, y1 + .42, top - .42
    if done:
        geo.roof((L, F, eave), (R, F, eave), (R, ym, ridge), (L, ym, ridge), "slate")
        geo.roof((R, B, eave), (L, B, eave), (L, ym, ridge), (R, ym, ridge), "slate")
        geo.beam((L - .02, ym, ridge + .05), (R + .02, ym, ridge + .05), .18, .12, (0, 0, 1), "iron")
        gable = lambda x: [(x, y0, top), (x, y1, top), (x, ym, ridge - .22)]
        geo.poly(gable(x1), "planks")
        geo.poly(gable(x0)[::-1], "planks")
        for x, s in ((L, 1), (R, -1)):
            for (ya, yb) in ((F, ym), (B, ym)):
                q = [(x, ya, eave - .04), (x + s * .3, ya, eave - .04), (x + s * .3, yb, ridge - .04), (x, yb, ridge - .04)]
                nz = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[1]))[2]
                geo.poly(q if nz < 0 else q[::-1], "timber")
        geo.poly([(L, y0, eave + .02), (R, y0, eave + .02), (R, F, eave - .04), (L, F, eave - .04)], "timber")
        geo.poly([(L, B, eave - .04), (R, B, eave - .04), (R, y1, eave + .02), (L, y1, eave + .02)], "timber")
    for x in ((R - .05,) if done else [L + (R - L) * i / 6 for i in range(7)]):
        geo.beam((x, F, eave - .07), (x, ym, ridge - .07), .18, .11, right)
        geo.beam((x, B, eave - .07), (x, ym, ridge - .07), .18, .11, right)
    if not done:
        geo.beam((L, ym, ridge - .05), (R, ym, ridge - .05), .14, .14, (0, 0, 1))

    # Tres buhardillas puntiagudas con luz
    slope = (ridge - eave) / (ym - F)
    plane = lambda y: eave + (y - F) * slope
    if done:
        for x in (.60, 1.80, 3.00):
            yf, w, z = -.42, .40, plane(-.42)
            tip, sill = z + 1.62, z + .02
            yb = lambda h: F + (h - eave) / slope
            geo.poly([(x - w, yf, sill), (x + w, yf, sill), (x + w * .72, yf, sill + .58), (x, yf, tip - .10), (x - w * .72, yf, sill + .58)], "timber")
            geo.poly([(x - .2, yf - .03, sill + .10), (x + .2, yf - .03, sill + .10), (x + .2, yf - .03, sill + .72), (x, yf - .03, sill + 1.08), (x - .2, yf - .03, sill + .72)], "window_lit")
            o, low = .16, sill + .05
            geo.roof((x - w - .14, yb(low), low), (x - w - .14, yf - o, low), (x, yf - o, tip), (x, yb(tip), tip), "slate", .03)
            geo.roof((x + w + .14, yf - o, low), (x + w + .14, yb(low), low), (x, yb(tip), tip), (x, yf - o, tip), "slate", .03)
            for s in (-1, 1):
                geo.beam((x + s * (w + .12), yf - o + .03, low - .03), (x, yf - o + .03, tip - .04), .11, .07, front)

    # Ala baja: tejado a cuatro aguas que muere en la torre
    x0, x1, y0, y1, top = W
    cx, cy, half = -2.05, -.45, .78
    E, foot = top - .22, 3.72
    ex0, ex1, ey0, ey1 = x0 - .42, x1 + .36, y0 - .42, y1 + .42
    tower = [(cx - half, cy - half), (cx + half, cy - half), (cx + half, cy + half), (cx - half, cy + half)]
    corner = [(ex0, ey0), (ex1, ey0), (ex1, ey1), (ex0, ey1)]
    for i in range(4):
        a, b, c, d = corner[i], corner[(i + 1) % 4], tower[(i + 1) % 4], tower[i]
        if done:
            geo.roof((*a, E), (*b, E), (*c, foot), (*d, foot), "slate")
        geo.beam((*a, E + (.05 if done else -.05)), (*d, foot + (.05 if done else -.05)), .13, .10, (0, 0, 1), "iron" if done else "timber")
    if done:
        geo.poly([(ex0, ey0, E - .05), (ex0, ey1, E - .05), (ex1, ey1, E - .05), (ex1, ey0, E - .05)], "timber")

    # Torre: cuerpo de madera, falda ancha y remate alto a dos aguas
    z0, z1 = 3.55, 4.55
    if done:
        geo.box((cx - half, cy - half, z0), (cx + half, cy + half, z1), "planks", turn=True)
    for x, y in tower:
        geo.beam((x, y, z0 if done else base), (x, y, z1), .16, .16)
    out, high = half + .52, z1 + .55
    inner = .50
    skirt = [(cx - out, cy - out), (cx + out, cy - out), (cx + out, cy + out), (cx - out, cy + out)]
    neck = [(cx - inner, cy - inner), (cx + inner, cy - inner), (cx + inner, cy + inner), (cx - inner, cy + inner)]
    for i in range(4):
        j = (i + 1) % 4
        if done:
            geo.roof((*skirt[i], z1 - .12), (*skirt[j], z1 - .12), (*neck[j], high), (*neck[i], high), "slate")
        else:
            geo.beam((*skirt[i], z1 - .12), (*skirt[j], z1 - .12), .12, .12)
            geo.beam((*skirt[i], z1 - .12), (*neck[i], high), .12, .12)
    if done:
        geo.poly([(*q, z1 - .16) for q in skirt[::-1]], "timber")
        for x, y in skirt:
            lantern(geo, x * .93 + cx * .07, y * .93 + cy * .07, z1 - .42)
    # El remate se abre hacia el frente: dos faldones largos y un triángulo de madera hundido
    zt, w, d = 7.95, .66, .72
    if done:
        q = [(cx - w, cy - d, high - .18), (cx - w, cy + d, high - .18), (cx + w, cy + d, high - .18), (cx + w, cy - d, high - .18)]
        geo.roof(q[1], q[0], (cx, cy - .34, zt), (cx, cy + .34, zt), "slate", .04)
        geo.roof(q[3], q[2], (cx, cy + .34, zt), (cx, cy - .34, zt), "slate", .04)
        for s in (-1, 1):
            tri = [(cx - w * .86, cy + s * (d - .16), high - .12), (cx + w * .86, cy + s * (d - .16), high - .12), (cx, cy + s * .24, zt - .25)]
            geo.poly(tri if s < 0 else tri[::-1], "planks", turn=True)
            for t in (-1, 1):
                geo.beam((cx + t * w, cy + s * (d - .03), high - .18), (cx, cy + s * .31, zt - .02), .13, .10, (0, s, 0))
        geo.beam((cx, cy - .36, zt + .04), (cx, cy + .36, zt + .04), .13, .10, (0, 0, 1), "iron")
    else:
        for s in (-1, 1):
            for t in (-1, 1):
                geo.beam((cx + t * w, cy + s * d, high), (cx, cy + s * .34, zt), .12, .12)
        geo.beam((cx, cy - .34, zt), (cx, cy + .34, zt), .12, .12, (0, 0, 1))
        return geo

    # Porche con la puerta iluminada
    px, y = -1.30, y0
    opening(geo, (px, y, base + .93), .92, 1.84, front, "door_lit", sill=False)
    pf, pe, pr = y - .72, base + 2.02, base + 2.75
    for s in (-1, 1):
        geo.beam((px + s * .72, pf + .10, base - .3), (px + s * .72, pf + .10, pe), .15, .15)
        geo.beam((px + s * .72, pf + .10, pe - .4), (px + s * .38, pf + .10, pe - .02), .09, .09)
        lantern(geo, px + s * .88, pf - .02, pe - .42)
    geo.roof((px - .95, y + .4, pe - .05), (px - .95, pf - .12, pe - .05), (px, pf - .12, pr), (px, y + .4, pr), "slate", .035)
    geo.roof((px + .95, pf - .12, pe - .05), (px + .95, y + .4, pe - .05), (px, y + .4, pr), (px, pf - .12, pr), "slate", .035)
    geo.poly([(px - .80, pf, pe), (px + .80, pf, pe), (px, pf, pr - .10)], "planks")
    geo.poly([(px - .92, y, pe - .09), (px + .92, y, pe - .09), (px + .92, pf - .1, pe - .09), (px - .92, pf - .1, pe - .09)][::-1], "timber")
    for s in (-1, 1):
        geo.beam((px + s * .95, pf - .09, pe - .09), (px, pf - .09, pr - .05), .12, .08, front)

    # Ventanas
    opening(geo, (-2.95, y0, base + 1.15), .62, .85, front, "window", .08)
    for yy in (-1.95, -.45, 1.05):
        opening(geo, (x0, yy, base + 1.15), .60, .85, left, "window", .08)
    x0, x1, y0, y1, top = M
    for xx in (.42, 1.62, 2.98):
        opening(geo, (xx, y0, base + 1.12), .78, .90, front, "window", .08)
    for yy in (.1, 2.1):
        opening(geo, (x1, yy, base + 1.15), .66, .88, right, "window", .08)
    opening(geo, (x1, ym, 3.45), .52, .80, right, "window_lit", .08)
    for xx in (.6, 2.6):
        opening(geo, (xx, y1, base + 1.15), .66, .88, back, "window", .08)

    # Toldo de rayas sobre el frente de la nave
    ax0, ax1, ya, yb, za, zb = .15, 3.65, y0 - .04, y0 - 1.45, base + 1.82, base + 1.22
    n = 2
    for i in range(n):
        a, b = ax0 + (ax1 - ax0) * i / n, ax0 + (ax1 - ax0) * (i + 1) / n
        geo.poly([(a, yb, zb), (b, yb, zb), (b, ya, za), (a, ya, za)], "awning")
        geo.poly([(a, ya, za - .03), (b, ya, za - .03), (b, yb, zb - .03), (a, yb, zb - .03)], "awning", up=(0, 1, 0))
        geo.poly([(a, yb, zb - .22), (b, yb, zb - .22), (b, yb, zb), (a, yb, zb)], "awning")
        geo.poly([(b, yb + .01, zb - .22), (a, yb + .01, zb - .22), (a, yb + .01, zb), (b, yb + .01, zb)], "awning")
    for x in (ax0 + .06, ax1 - .06):
        geo.beam((x, yb + .06, -.1), (x, yb + .06, zb), .09, .09)
        geo.beam((x, yb + .06, zb - .04), (x, ya, za - .04), .07, .07, right)

    # Bastidor con una piel tensada, junto a la pared del fondo
    hx, hy = 2.0, y1 + .42
    for s in (-1, 1):
        geo.beam((hx + s * .75, hy, -.1), (hx + s * .75, hy, 1.75), .10, .10)
    for z in (.45, 1.65):
        geo.beam((hx - .85, hy, z), (hx + .85, hy, z), .09, .09)
    skin = [(-.60, .62), (-.30, .72), (.30, .72), (.60, .62), (.45, 1.05), (.62, 1.50), (.15, 1.42), (0, 1.58), (-.15, 1.42), (-.62, 1.50), (-.45, 1.05)]
    geo.poly([(hx + a, hy - .02, z) for a, z in skin], "hide")
    geo.poly([(hx + a, hy + .02, z) for a, z in skin[::-1]], "hide")
    return geo


# ============================================================================
# Exportación
# ============================================================================

# Puntos: nombre, x, y, z, giro. Quedan en las casillas libres que rodean el edificio.
BUILDINGS = {
    "Butchery": (butchery, (8, 7), [
        ("build_001", -1.0, -3.0, 0, 90), ("build_002", 2.0, -3.0, 0, 90), ("build_003", 3.5, 0.5, 0, 180), ("build_004", 0.5, 3.0, 0, 270),
        ("create_001", -2.5, -3.0, 0, 0), ("create_002", 0.8, -3.0, 0, 0), ("create_003", 2.5, -3.0, 0, 0), ("create_004", 3.5, -1.5, 0, 0),
        ("use_001", -0.45, -3.0, 0, 90), ("use_002", 1.85, -3.0, 0, 90), ("smoke1", -0.55, 0.35, 7.95, 0)]),
    "Tannery": (tannery, (10, 9), [
        ("build_001", -3.0, -4.0, 0, 90), ("build_002", 2.0, -4.0, 0, 90), ("build_003", 4.5, 1.0, 0, 180), ("build_004", -1.0, 4.0, 0, 270),
        ("create_001", 0.5, -4.0, 0, 0), ("create_002", 1.8, -4.0, 0, 0), ("create_003", 3.2, -4.0, 0, 0), ("create_004", 4.5, -1.5, 0, 0),
        ("use_001", -1.3, -4.0, 0, 90), ("use_002", 1.8, 4.0, 0, 270), ("smoke1", 2.9, 1.1, 6.4, 0)]),
}


def save(image, path):
    """image: filas de arriba abajo, RGB o RGBA entre 0 y 1."""
    h, w = image.shape[:2]
    data = np.ones((h, w, 4), np.float32)
    data[..., :image.shape[2]] = image
    img = bpy.data.images.new("salida", w, h, alpha=image.shape[2] == 4)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(data[::-1].ravel())
    img.filepath_raw, img.file_format = path, "PNG"
    img.save()
    bpy.data.images.remove(img)


def make_mesh(name, geo, material):
    mesh = bpy.data.meshes.new(name)
    verts, faces = [], []
    for face in geo.faces:
        faces.append(range(len(verts), len(verts) + len(face)))
        verts += face
    mesh.from_pydata(verts, [], [list(f) for f in faces])
    mesh.uv_layers.new(name="UVChannel_1").data.foreach_set("uv", np.array([c for f in geo.uvs for uv in f for c in uv], np.float32))
    mesh.uv_layers.new(name="UVChannel_2")
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    for other in bpy.context.view_layer.objects:
        other.select_set(other == obj)
    # Segundo canal: cada cara con su propio sitio, para la oclusión ambiental.
    mesh.uv_layers.active_index = 1
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0.003)
    bpy.ops.uv.pack_islands(margin=0.003)
    bpy.ops.object.mode_set(mode="OBJECT")
    # Banished solo lee las normales guardadas por esquina.
    normals = [tuple(p.normal) for p in mesh.polygons for _ in p.loop_indices]
    mesh.normals_split_custom_set(normals)
    return obj


def bake_ao(obj, material, path, size=512):
    scene = bpy.context.scene
    scene.render.engine, scene.cycles.samples = "CYCLES", 48
    for other in scene.objects:
        other.hide_render = other != obj and other.name != "suelo"
    image = bpy.data.images.new("ao", size, size)
    image.colorspace_settings.name = "Non-Color"
    node = material.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = image
    material.node_tree.nodes.active = node
    obj.data.uv_layers.active_index = 1
    obj.data.uv_layers[1].active_render = True
    for other in bpy.context.view_layer.objects:
        other.select_set(other == obj)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.bake(type="AO", margin=6)
    data = np.empty(size * size * 4, np.float32)
    image.pixels.foreach_get(data)
    grey = np.clip(data.reshape(size, size, 4)[::-1, :, :1], 0, 1) ** 0.8
    save(np.repeat(0.12 + 0.88 * grey, 3, 2), path)
    material.node_tree.nodes.remove(node)
    bpy.data.images.remove(image)
    obj.data.uv_layers.active_index = 0
    obj.data.uv_layers[0].active_render = True


def footprint(cells, seed):
    """Suelo de tierra pisada con bordes irregulares y un paso de piedra al frente."""
    w, h = cells[0] * 64, cells[1] * 64
    y, x = np.mgrid[:h, :w]
    y, x = y / h, x / w
    edge = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
    noise = fbm(h, w, (60, 60), seed)
    alpha = np.clip((edge - 0.045 + 0.035 * noise) / 0.05, 0, 1)
    color = shade((0.37, 0.30, 0.215), 1 + 0.22 * fbm(h, w, (50, 50), seed + 2) + 0.12 * fbm(h, w, (9, 9), seed + 6))
    slabs = masonry(h, w, 26, 26, 4, (0.43, 0.42, 0.385), 0.16, (0.25, 0.215, 0.165), seed + 8, 0.2)
    path = np.clip((y - 1 + 1.35 / cells[1] + 0.02 * noise) / 0.015, 0, 1)[..., None]
    # 64 píxeles por casilla, en una esquina de una imagen cuadrada como piden los .rsc.
    size = 512 if max(w, h) <= 512 else 1024
    image = np.zeros((size, size, 4))
    image[:h, :w] = np.dstack([color * (1 - path) + slabs * path, alpha * 0.92])
    return image


def generate(name, mod):
    build, cells, points = BUILDINGS[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    folder = os.path.join(mod, "Models", "MaterialInstance")
    # El nombre del material es el del archivo .rsc que lo describe.
    material = bpy.data.materials.new("BA_Buildings")
    if material.node_tree is None:
        material.use_nodes = True
    bpy.ops.mesh.primitive_plane_add(size=40)
    bpy.context.object.name = "suelo"
    exported = []
    for stage, suffix in (("build01", "Build01"), ("build02", "Build02"), ("mesh", "")):
        geo = build(stage)
        obj = make_mesh(stage, geo, material)
        bake_ao(obj, material, os.path.join(folder, f"BA_{name}{suffix}AO.png"))
        exported.append(obj)
        print(name, stage, sum(len(f) - 2 for f in geo.faces), "triángulos", flush=True)
    root = bpy.data.objects.new("points", None)
    bpy.context.scene.collection.objects.link(root)
    exported.append(root)
    for label, x, y, z, turn in points:
        node = bpy.data.objects.new(label, None)
        node.location, node.rotation_euler, node.parent = (x, y, z), (0, 0, math.radians(turn)), root
        bpy.context.scene.collection.objects.link(node)
        exported.append(node)
    save(footprint(cells, 40 + len(name)), os.path.join(folder, f"BA_{name}Footprint.png"))
    for obj in bpy.context.view_layer.objects:
        obj.select_set(obj in exported)
    bpy.ops.export_scene.fbx(
        filepath=os.path.join(mod, "Models", f"BA_{name}.fbx"), use_selection=True, object_types={"MESH", "EMPTY"},
        apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
        mesh_smooth_type="FACE", bake_anim=False, path_mode="STRIP")


def main():
    parser = argparse.ArgumentParser(prog="generar_edificios.py")
    parser.add_argument("--mod", required=True, help="carpeta BetterAnimalsMod")
    parser.add_argument("--solo", default=",".join(BUILDINGS), help="Butchery, Tannery o ambos")
    opts = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    # Los dos edificios comparten la textura.
    save(make_atlas(), os.path.join(os.path.abspath(opts.mod), "Models", "MaterialInstance", "BA_Buildings.png"))
    for name in opts.solo.split(","):
        generate(name.strip(), os.path.abspath(opts.mod))


if __name__ == "__main__":
    main()
