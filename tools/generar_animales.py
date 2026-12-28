# -*- coding: utf-8 -*-
"""
Genera los animales de Better Animals (todos menos las vacas) dentro de la carpeta
del mod: un FBX por variante con los niveles Ultra, High y Mid, y sus texturas.

Uso, desde la carpeta del proyecto (necesita generar_vacas.py al lado):
    blender -b --python tools/generar_animales.py -- --mod BetterAnimalsMod

Opciones:
    --solo Horse,Bear3    generar solo algunas especies o variantes
    --iconos              volver a dibujar también los iconos de la interfaz

Las formas y los colores están en animales_datos.py. Un cuerpo es una lista de 18
secciones, de la grupa al morro:
    (x, z, media altura, medio ancho, inclinación en grados, redondez)
"""

import argparse
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generar_vacas as gv
from generar_vacas import catmull, loft, noise, fbm, step, segment_distance

# Los animales pequeños se ven siempre de lejos: usan una subdivisión menos.
BIG = {"Ultra": ("Ultra", 2, 3), "High": ("High", 1, 2), "Mid": ("Mid", 0, 1)}
SMALL = {"Ultra": ("Ultra", 1, 2), "High": ("Mid", 0, 1), "Mid": ("Low", 0, 0)}
GAME_LEVELS = (("root", "Ultra"), ("root_high", "High"), ("root_mid", "Mid"))
PART = {name: i for i, name in enumerate(gv.PARTS)}


def rgb(code):
    return np.array([int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)])


# ============================================================================
# Jaula
# ============================================================================

def ring(x, z, h, w, tilt=0.0, power=2.2, gamma=1.0, taper=0.0):
    a = math.radians(tilt)
    return ((x - h * math.sin(a), z + h * math.cos(a)), (x + h * math.sin(a), z - h * math.cos(a)), w, power, gamma, taper)


def leg(base, x, y, top, reach=1.0, up=1.0, low=1.0, foot=0.0):
    """Pata a partir de la de la vaca: posición, altura y grosor arriba y abajo."""
    out, x0, z0 = [], base[0][0], base[0][2]
    for i, (px, _, pz, rx, ry) in enumerate(base):
        f = min(i / 3, 1.0)
        k = up * (1 - f) + low * f
        px = x + (px - x0) * reach + foot * max(0.0, (z0 - pz) / z0)
        out.append((px, y, pz / z0 * top, rx * k, ry * k))
    return out


class Cage(gv.Cage):
    """Igual que la de las vacas, pero admite cuerpos sin patas (aves)."""

    def __init__(self, cfg):
        self.bird = cfg["kind"] == "bird"
        names = gv.LEG_NAMES
        gv.LEG_NAMES = () if self.bird else names
        try:
            super().__init__(cfg)
        finally:
            gv.LEG_NAMES = names

    def faces(self, body_keep, leg_keep):
        if not self.bird:
            return super().faces(body_keep, leg_keep)
        names, gv.LEG_NAMES = gv.LEG_NAMES, ()
        try:
            return super().faces(body_keep, leg_keep)
        finally:
            gv.LEG_NAMES = names


def spine_s(rings):
    """Coordenada horizontal de la textura en cada sección (como en gv.Cage.faces)."""
    mid = lambda r: ((r[0][0] + r[1][0]) / 2, (r[0][1] + r[1][1]) / 2)
    out = [0.0]
    for i in range(1, len(rings)):
        out.append(out[-1] + math.dist(mid(rings[i - 1]), mid(rings[i])) * (1.7 if i >= 12 else 1.0))
    return np.array(out) / out[-1]


def auto_bumps(cfg):
    """Relieve muscular común a los cuadrúpedos, colocado según las secciones."""
    g = cfg.get("muscle", 1.0)
    if cfg["kind"] == "bird" or not g:
        return []
    P = lambda i, t, k=0.97: (cfg["body"][i][0][0] * (1 - t) + cfg["body"][i][1][0] * t, cfg["body"][i][2] * k,
                              cfg["body"][i][0][1] * (1 - t) + cfg["body"][i][1][1] * t)
    s = cfg["body"][5][2] / 0.33
    return [(P(2, .40), P(2, .85), .115 * s, .024 * s), (P(3, .72), P(3, .92, .85), .06 * s, .016 * s),
            (P(4, .45), P(4, .72), .10 * s, -.022 * s), (P(3, .12, .75), P(3, .2, .85), .06 * s, .018 * s),
            (P(7, .15, .8), P(8, .55), .055 * s, .016 * s), (P(8, .55), P(7, .85), .075 * s, .020 * s),
            (P(6, .4), P(6, .85), .055 * s, -.010 * s),
            *([(P(1, .5), P(3, .75), .14 * s, .022 * s)] if cfg.get("gait") == "hop" else []),
            (P(13, .16, .8), P(14, .16, .8), .022 * s, .008 * s), (P(12, .75, .85), P(13, .8, .75), .045 * s, .008 * s)]


def landmarks(cage):
    cfg = cage.cfg
    S = lambda i, k: np.array(cage.surface["b", i, k])
    nose = lambda j: np.array(cage.surface["nose", j])
    m = {"eye": 0.62 * S(13, 2) + 0.38 * S(13, 3), "ear": 0.5 * S(12, 1) + 0.5 * S(12, 2),
         "horn": 0.75 * S(12, 1) + 0.25 * S(12, 2), "poll": S(12, 0), "brow": S(13, 0),
         "tail": 0.6 * S(0, 0) + 0.4 * S(1, 0), "tip": 0.5 * (S(17, 0) + S(17, 6)), "chin": .5 * (S(14, 6) + S(15, 6)), "throat": S(12, 6),
         "nostril": 0.6 * S(17, 2) + 0.4 * nose(2),
         "mouth": [0.45 * nose(5) + 0.55 * nose(4)] + [0.45 * S(i, 4) + 0.55 * S(i, 5) for i in (17, 16, 15)]}
    m["hs"] = cfg["body"][13][2] / 0.128                # tamaño de la cabeza respecto a la vaca
    m["eye"][1] += 0.006 * m["hs"]
    return m


# ============================================================================
# Piezas
# ============================================================================

SIDES, FEW, STEPS = (4, 6, 10, 14), (3, 4, 6, 8), (1, 1, 2, 3)


def add_eyes(geo, cfg, mark, d):
    r = cfg.get("eye", 0.026) * (mark["hs"] if "eye" not in cfg else 1)
    ex, ey, ez = mark["eye"]
    prof = [(-0.9, 0.5), (0.35, 0.95), (0.95, 0.35)] if d == 0 else [(-0.9, 0.45), (-0.2, 1.0), (0.45, 0.88), (0.95, 0.30)]
    for sign in (1, -1):
        loft(geo, "eye", [(ex, sign * (ey - 0.55 * r + r * t), ez, r * s * 1.15, r * s) for t, s in prof],
             [{"Head": 1.0}], (4, 6, 8, 12)[d], (1, 1, 1, 2)[d], ref=(1, 0, 0), caps=(False, True))


EAR_SHAPE = {"leaf": [(-0.1, .5), (.22, .8), (.55, 1.0), (.84, .65), (1.02, .08)],
             "point": [(-0.1, .95), (.25, 1.0), (.55, .75), (.82, .38), (1.02, .05)],
             "round": [(-0.1, .8), (.3, 1.0), (.62, .95), (.88, .65), (1.0, .15)]}


def add_ears(geo, cfg, mark, d):
    e = cfg.get("ears")
    if not e:
        return
    way = np.array(e["way"], float)
    way /= np.linalg.norm(way)
    at = mark["ear"] + np.array(e.get("at", (0, 0, 0)))
    prof = EAR_SHAPE[e.get("shape", "leaf")]
    prof = [prof[0], prof[2], prof[4]] if d == 0 else prof
    upright = abs(way[2]) > abs(way[1])
    for sign in (1, -1):
        m = np.array((1, sign, 1))
        rings = []
        for t, w in prof:
            p = (at + way * e["len"] * t + np.array((0, 0, -e.get("droop", 0) * e["len"] * max(t, 0) ** 2))) * m
            rings.append((*p, e["wide"] * w, e["wide"] * (0.34 if t < 0.1 else 0.16)))
        ref = (0.35, 1, 0) if upright and sign > 0 else (-0.35, 1, 0) if upright else (0.2, 0, 1)
        # El borde de la oreja se curva hacia delante.
        cup = -0.35 if upright else 0.35 * sign
        loft(geo, "ear", rings, [{"Head": 1.0}], SIDES[d], STEPS[d], ref=ref, cup=cup)


def add_horns(geo, cfg, mark, d):
    if not cfg.get("horns"):
        return
    path = cfg["horns"]
    if d == 0:
        path = [path[0], path[len(path) // 2], path[-1]] if len(path) < 6 else path[::2] + ([] if len(path) % 2 else [path[-1]])
    for sign in (1, -1):
        hx, hy, hz = mark["horn"]
        loft(geo, "horn", [(hx + x, sign * (hy + y), hz + z, r, r * .85) for x, y, z, r in path],
             [{"Head": 1.0}], SIDES[d], STEPS[d], ref=(0.1, 1, 0.1))


def curl(turns=1.15, radius=0.11, thick=0.040, out=0.13, count=10):
    """Cuerno de carnero: espiral hacia atrás, abajo y adelante."""
    pts = []
    for i in range(count):
        t = i / (count - 1)
        a = math.radians(70) + t * turns * 2 * math.pi
        r = radius * (1 - 0.35 * t)
        pts.append((-radius * 0.35 + r * math.cos(a), out * t ** 0.9 - 0.01, -radius * 0.85 + r * math.sin(a), thick * (1 - 0.85 * t)))
    return pts


def add_tail(geo, cfg, mark, d):
    """Cola: lista de (dx, dz, radio) desde la base, y opcionalmente el radio lateral."""
    path = cfg.get("tail")
    if not path:
        return
    base = mark["tail"]
    rings = [(base[0] + .6 * path[0][2], 0, base[2] - .4 * path[0][2], path[0][2] * .9, path[0][2] * .9)]
    rings += [(base[0] + p[0], 0, base[2] + p[1], p[-1], p[2]) for p in path]
    bones = [{"Body": 1.0}, {"Body": .5, "Tail": .5}] + [{"Tail": 1.0}] * (len(path) - 1)
    if d == 0 and len(rings) > 5:
        keep = [0, 1] + list(range(3, len(rings), 2))
        keep += [] if keep[-1] == len(rings) - 1 else [len(rings) - 1]
        rings, bones = [rings[i] for i in keep], [bones[i] for i in keep]
    loft(geo, "tail", rings, bones, SIDES[d], STEPS[d], ref=(0, 1, 0))


def add_feet(geo, cfg, d):
    kind, k = cfg["foot"], cfg.get("foot_size", 1.0)
    for sign in (1, -1):
        for name in ("Back", "Front"):
            fx, fy, fz, rx, ry = (cfg["hind"] if name == "Back" else cfg["front"])[-1]
            bone = [{f"{name}Low{'L' if sign > 0 else 'R'}": 1.0}]
            y = sign * fy
            if kind == "cloven":
                for claw in (1, -1):
                    cy = y + claw * ry * .5
                    rings = [(fx - .1 * rx, cy, fz * 1.15, rx, ry * .5), (fx + .25 * rx, cy, fz * .55, rx * 1.2, ry * .53),
                             (fx + .5 * rx, cy, 0, rx * 1.4, ry * .53)]
                    loft(geo, "hoof", rings[::2] if d < 2 else rings, bone, (4, 5, 8, 10)[d], 1, ref=(1, 0, 0), hard=True,
                         caps=(d > 0, True), axis=(0, 0, -1))
            elif kind == "hoof":
                rings = [(fx, y, fz * 1.1, rx * 1.02, ry * 1.02), (fx + .35 * rx, y, fz * .5, rx * 1.25, ry * 1.2),
                         (fx + .6 * rx, y, 0, rx * 1.5, ry * 1.35)]
                loft(geo, "hoof", rings[::2] if d == 0 else rings, bone, (5, 7, 10, 14)[d], 1, ref=(1, 0, 0), hard=True,
                     caps=(d > 0, True), axis=(0, 0, -1))
            else:                          # garra: almohadilla que avanza sobre el suelo
                size = rx * cfg.get("paw", 1.9) * (cfg.get("paw_back", 1.0) if name == "Back" else 1.0) * k
                h = max(fz * 1.25, 0 if cfg["small"] else size * .62)   # sube hasta tapar el final de la pata
                rings = [(fx - size * .60, y, h * .45, ry * .7, h * .42), (fx - size * .1, y, h * .60, ry * 1.15, h * .58),
                         (fx + size * .55, y, h * .5, ry * 1.25, h * .48), (fx + size * 1.0, y, h * .3, ry * .8, h * .28)]
                loft(geo, "hoof", rings, bone, SIDES[d], (1, 1, 2, 3)[d], ref=(0, 1, 0))
                if d >= 2 and cfg.get("claws"):
                    for c in (-.7, -.23, .23, .7):
                        x0 = fx + size * (.98 - .1 * abs(c))
                        loft(geo, "horn", [(x0 - .1 * size, y + c * ry, h * .38, .1 * ry, .13 * ry), (x0 + .2 * size, y + c * ry, h * .28, .08 * ry, .1 * ry),
                                           (x0 + .38 * size, y + c * ry, h * .04, .02 * ry, .02 * ry)], bone, FEW[d], 1, ref=(0, 1, 0))


def add_hair(geo, cfg, mark, cage, d):
    """Barba, crin, flequillo y ubres. Usan la isla «udder»."""
    S = lambda i, k: np.array(cage.surface["b", i, k])
    head = [{"Head": 1.0}]
    if cfg.get("beard"):
        L, w = cfg["beard"]
        p = mark["chin"] + np.array((0, 0, .25 * w))
        loft(geo, "udder", [(p[0], 0, p[2], w * .9, w * .8), (p[0] - .16 * L, 0, p[2] - .45 * L, w, w * .75),
                           (p[0] - .22 * L, 0, p[2] - L, w * .15, w * .15)], head, SIDES[d], STEPS[d], ref=(1, 0, 0))
    if cfg.get("mane"):                    # crin: lámina gruesa que cae hacia un lado
        h, thick, fall = cfg["mane"]
        tops = [S(i, 0) for i in (8, 9, 10, 11, 12)]
        way = [{"Body": 1.0}, {"Body": .7, "Neck": .3}, {"Neck": 1.0}, {"Neck": .4, "Neck2": .6}, {"Neck2": .35, "Head": .65}]
        rings = []
        for i, p in enumerate(tops):
            k = (.12, .75, 1, 1, .7)[i]
            back = p - 0.5 * (S(8 + i, 0) + S(8 + i, 6))
            back /= np.linalg.norm(back)
            q = p + back * h * .25 * k
            rings.append((q[0], fall * thick, q[2], h * k, thick))
        loft(geo, "udder", rings, way, SIDES[d], STEPS[d], ref=(-.6, .9 * fall, .7))
        if cfg.get("forelock", True):
            p, b = mark["poll"], mark["brow"]
            v = b - p
            loft(geo, "udder", [(*(p - .2 * v), .028, .014), (*(p + .5 * v + np.array((.004, 0, .004))), .030, .014),
                               (*(p + 1.25 * v + np.array((.004, 0, .002))), .008, .006)], head, SIDES[d], STEPS[d], ref=(0, 1, 0))
    if cfg.get("cap"):                     # copete de lana
        r = cfg["cap"]
        p = .5 * (mark["poll"] + mark["brow"])
        loft(geo, "udder", [(p[0] - 1.1 * r, 0, p[2] - .1 * r, r * .7, r * .5), (p[0] - .2 * r, 0, p[2] + .15 * r, r * 1.05, r * .75),
                           (p[0] + .8 * r, 0, p[2] - .25 * r, r * .6, r * .42)], head, SIDES[d], STEPS[d], ref=(0, 1, 0))
    if cfg.get("teats") and d:
        for i in range(4):
            x = .5 * (cage.surface["b", 3 + i, 6][0] + cage.surface["b", 4 + i, 6][0]) if i < 3 else cage.surface["b", 6, 6][0]
            z, w = np.interp(x, [cage.surface["b", j, 6][0] for j in range(9)], [cage.surface["b", j, 6][2] for j in range(9)]), .055
            for sy in (1, -1):
                loft(geo, "teat", [(x, sy * w, z + .03, .026, .024), (x, sy * w, z - .008, .018, .017), (x, sy * w, z - .035, .007, .007)],
                     [{"Body": 1.0}], FEW[d], 1, ref=(1, 0, 0), caps=(False, True))


# ---------------------------------------------------------------- aves

def add_bird(geo, cfg, mark, cage, d):
    u = cfg["unit"]                        # tamaño respecto a la gallina
    S = lambda i, k: np.array(cage.surface["b", i, k])
    head = [{"Head": 1.0}]
    hs = cfg["body"][13][2] / .029 / u
    # Pico
    b = cfg["beak"]
    p = mark["tip"]
    L, w = b["len"] * u, b["wide"] * u
    if b.get("flat"):
        prof = [(-.12, .55, .0, .75), (.25, .62, -.02, .42), (.7, .78, -.10, .20), (1.0, .35, -.13, .09)]
    else:
        prof = [(-.15, .8, .02, .85), (.35, .62, -.02, .6), (.75, .32, -.14, .33), (1.05, .05, -.34, .06)]
    loft(geo, "horn", [(p[0] + L * t, 0, p[2] + L * z, w * a, w * h) for t, a, z, h in prof], head, SIDES[d], STEPS[d], ref=(0, 1, 0))
    # Cresta y barbillas
    if cfg.get("comb"):
        c = cfg["comb"] * u
        top = [S(14, 0), S(13, 0), S(12, 0)]
        line, _ = catmull(np.array(top), 6)
        n = (3, 4, 5, 6)[d]
        loft(geo, "udder", [(*(q + np.array((0, 0, c * k))), .12 * c + .0015, c * r) for q, k, r in
                            ((top[0], .0, .25), (top[1], .22, .55), (top[2], .18, .5), (top[2] + np.array((-.5 * c, 0, 0)), .1, .15))],
             head, SIDES[d], 1, ref=(0, 1, 0))
        for i in range(n):
            q = line[int(round(i / (n - 1) * (len(line) - 1)))]
            tall = c * (.75 + .5 * math.sin(math.pi * (i + .6) / n))
            loft(geo, "udder", [(q[0], 0, q[2] + .3 * c, .24 * c, .11 * c), (q[0] - .12 * c, 0, q[2] + .3 * c + tall * .5, .17 * c, .09 * c),
                                (q[0] - .28 * c, 0, q[2] + .3 * c + tall, .04 * c, .03 * c)], head, FEW[d], 1, ref=(1, 0, 0))
    if cfg.get("wattle"):
        c = cfg["wattle"] * u
        q = .5 * (S(15, 6) + S(14, 6))
        for sign in (1, -1) if not cfg.get("snood") else (0,):
            y = sign * .008 * u * hs
            loft(geo, "udder", [(q[0], y, q[2] + .15 * c, .25 * c, .12 * c), (q[0], y * 1.5, q[2] - .45 * c, .42 * c, .16 * c),
                                (q[0] - .05 * c, y * 1.6, q[2] - c, .12 * c, .06 * c)], head, SIDES[d], STEPS[d], ref=(1, 0, 0))
    if cfg.get("snood"):
        q, c = S(16, 0), cfg["snood"] * u
        loft(geo, "udder", [(q[0] - .1 * c, .004 * u, q[2], .13 * c, .13 * c), (q[0] + .35 * c, .010 * u, q[2] + .05 * c, .14 * c, .13 * c),
                            (q[0] + .5 * c, .014 * u, q[2] - .6 * c, .12 * c, .11 * c), (q[0] + .5 * c, .014 * u, q[2] - c, .05 * c, .05 * c)],
             head, SIDES[d], STEPS[d], ref=(0, 1, 0))
    # Alas: hoja gruesa pegada al costado
    wing = cfg.get("wing", {})
    a, z = np.array(cage.surface["b", 8, 3]), np.array(cage.surface["b", 1, 2])
    for sign, side, part in ((1, "L", "leg0"), (-1, "R", "leg1")):
        rings = []
        long, spread = wing.get("long", 1.0), wing.get("spread", 0.0)
        prof = [(-.04, .22, .55), (.12, .62, 1.0), (.38, .92, 1.1), (.65, .82, .9), (.9, .42, .6), (1.12, .06, .2)]
        for t, h, th in prof if d else prof[::2] + prof[-1:]:
            c = a * (1 - t * long) + z * t * long
            i = np.interp(c[0], [cage.surface["b", j, 3][0] for j in range(9)], [abs(cage.surface["b", j, 3][1]) for j in range(9)])
            y = (i + .006 * u) * (1 if t < .8 else .86) + spread * u * .30 * t
            zc = a[2] * (1 - t) + z[2] * t + .012 * u - spread * u * .10 * t
            rings.append((c[0], sign * y, zc, .078 * u * wing.get("tall", 1.0) * h, .017 * u * th))
        bone = [{"Body": .5, f"Wing{side}": .5}] + [{f"Wing{side}": 1.0}] * (len(rings) - 1)
        loft(geo, part, rings, bone, SIDES[d], STEPS[d], ref=(0, sign * .35, 1))
        if d:                              # puntas de las plumas de vuelo
            for f in range(3):
                t = .62 + .13 * f
                c = a * (1 - t * long) + z * t * long
                q = np.array((c[0], sign * (rings[3][1] * sign * (1 - .06 * f) + .010 * u + spread * u * .05), rings[3][2] - (.045 - .012 * f) * u))
                e = q + np.array((-.085 * u * long, sign * spread * .10 * u, (.006 + .010 * f) * u))
                loft(geo, part, [(*q, .020 * u, .006 * u), (*(.5 * (q + e)), .021 * u, .005 * u), (*e, .004 * u, .002 * u)],
                     [{f"Wing{side}": 1.0}], FEW[d], STEPS[d], ref=(0, 0, 1))
    # Patas
    lg = cfg["legs"]
    top, lx, ly = lg["top"] * u, lg["x"] * u, lg["y"] * u
    r = .0085 * u * lg.get("thick", 1.0)
    for sign, side, part in ((1, "L", "leg2"), (-1, "R", "leg3")):
        y, up, low = sign * ly, [{f"BackUp{side}": .6, "Body": .4}, {f"BackUp{side}": 1.0}, {f"BackUp{side}": 1.0}], [{f"BackLow{side}": 1.0}]
        knee = top * .52
        loft(geo, part, [(lx + .01 * u, y * .9, top * 1.28, .055 * u, .040 * u), (lx, y, top * .86, .040 * u, .030 * u),
                         (lx - .014 * u, y, knee * .95, r * 1.35, r * 1.3)], up, SIDES[d], STEPS[d], ref=(1, 0, 0))
        fx = lx + .004 * u
        loft(geo, "hoof", [(lx - .014 * u, y, knee * 1.05, r * 1.15, r * 1.1), (lx - .008 * u, y, knee * .5, r * .9, r * .85),
                           (fx, y, .010 * u, r, r)], low, FEW[d], 1, ref=(1, 0, 0))
        toe = lg.get("toe", 1.0) * u
        ends = [(math.radians(g), .062 * toe) for g in (-28, 0, 28)] + [(math.radians(180), .030 * toe)]
        for g, long in ends:
            e = (fx + long * math.cos(g), y + long * math.sin(g))
            loft(geo, "hoof", [(fx, y, .012 * u, r * .85, r * .9), ((fx + e[0]) / 2, (y + e[1]) / 2, .008 * u, r * .75, r * .7),
                               (*e, .003 * u, r * .3, r * .25)], low, FEW[d], 1, ref=(0, 1, .01))
        if cfg.get("webbed"):
            loft(geo, "hoof", [(fx, y, .007 * u, .008 * u, .004 * u), (fx + .030 * toe, y, .005 * u, .022 * toe, .003 * u),
                               (fx + .056 * toe, y, .003 * u, .034 * toe, .002 * u)], low, SIDES[d], 1, ref=(0, 1, 0))
        if cfg.get("boots"):               # plumas en los pies
            loft(geo, part, [(lx - .012 * u, y, knee * .95, .020 * u, .020 * u), (fx, y * 1.05, .030 * u, .030 * u, .030 * u),
                             (fx + .020 * u, y * 1.15, .006 * u, .042 * u, .040 * u)], low, SIDES[d], STEPS[d], ref=(1, 0, 0))
    add_bird_tail(geo, cfg, mark, u, d)


def add_bird_tail(geo, cfg, mark, u, d):
    t = cfg["tail"]
    base = mark["tail"] + np.array((.015, 0, -.012)) * u
    count = max(3, int(round(t["count"] * (.45, .6, 1.0, 1.0)[d])))
    lift, L, wide = math.radians(t["lift"]), t["len"] * u, t["wide"] * u * (t["count"] / count) ** .7
    bones = [{"Body": .5, "Tail": .5}, {"Tail": 1.0}, {"Tail": 1.0}, {"Tail": 1.0}]
    for i in range(count):
        f = 2 * i / (count - 1) - 1        # -1 a 1
        if t["kind"] == "fan":             # abanico: plumas en un plano inclinado hacia atrás
            g = math.radians(t["spread"]) * f
            v = np.array((-math.cos(lift) * math.cos(g) - .25 * abs(math.sin(g)) * math.cos(lift), math.sin(g), math.sin(lift) * math.cos(g)))
            v /= np.linalg.norm(v)
            n = np.array((math.sin(lift), 0, math.cos(lift)))
            ref = np.cross(n, v)
            pts = [base + v * L * k for k in (0, .4, .8, 1.0)]
            curve = [0, 0, 0, 0]
        else:                              # gallo y pato: plumas en vertical que se arquean
            g = lift - math.radians(t["spread"]) * (i / (count - 1))
            long = L * (1 - .35 * i / (count - 1))
            side = (.010 + .006 * i) * u * (1 if i % 2 else -1)
            pts = [base + np.array((-math.cos(g) * long * k, side * (.3 + k), math.sin(g) * long * k - t.get("arch", 0) * long * k * k)) for k in (0, .4, .8, 1.0)]
            ref = (0, .25, 1)
        w = [.45, .9, 1.0, .35]
        loft(geo, "tail", [(*p, wide * k, wide * .16 * k + .001 * u) for p, k in zip(pts, w)], bones, FEW[d], STEPS[d], ref=tuple(ref))


# ============================================================================
# Montaje de un nivel
# ============================================================================

def build_level(cfg, cage, mark, level):
    source, sub, d = (SMALL if cfg["small"] else BIG)[level]
    spec = gv.LEVELS[source]
    raw = cage.faces(spec["body"], spec["legs"])
    keys = sorted({v for f, _, _ in raw for v in f}, key=str)
    idx = {k: i for i, k in enumerate(keys)}
    table = cage.control if sub else cage.surface
    verts = np.array([table[k] for k in keys])
    faces = [[idx[v] for v in f] for f, _, _ in raw]
    uvs = [[gv.atlas(part, *c) for c in st] for _, part, st in raw]
    parts = [part for _, part, _ in raw]
    weights = [cage.weight[k] for k in keys]
    if sub:
        verts, faces, uvs, weights = gv.subdivide(verts.tolist(), faces, uvs, weights, sub)
        parts = [p for p in parts for _ in range(4 ** sub)]
    normals = gv.vertex_normals(verts, faces)
    scale = cfg["body"][5][2] / 0.33
    small = (.05, .05, .027, 0)[d] * scale
    verts = verts + normals * gv.relief(verts, [b for b in cfg["bumps"] if b[2] >= small], cfg.get("muscle", 1.0))[:, None]
    if cfg.get("wool"):                    # rizos de lana hasta la sección indicada
        amount, size, last = cfg["wool"]
        s_of, on = spine_s(cfg["body"]), np.zeros(len(verts))
        for f, uv, p in zip(faces, uvs, parts):
            if p in ("sideL", "sideR", "rump"):
                for v, c in zip(f, uv):
                    on[v] = 1.0 if p == "rump" else np.clip(last + 1 - np.interp(c[0], s_of, np.arange(18)), 0, 1)
        lumps = noise(verts, size, 5) + .5 * noise(verts, size * 2.1, 6)
        verts = verts + normals * (amount * (.55 + .7 * lumps * (.4 if d < 2 else 1)) * on)[:, None]
    geo = gv.Geo()
    geo.add(verts, faces, uvs, parts, weights)
    add_eyes(geo, cfg, mark, d)
    if cage.bird:
        add_bird(geo, cfg, mark, cage, d)
    else:
        add_ears(geo, cfg, mark, d)
        add_horns(geo, cfg, mark, d)
        add_tail(geo, cfg, mark, d)
        add_feet(geo, cfg, d)
        add_hair(geo, cfg, mark, cage, d)
    return geo


# ============================================================================
# Pintura por capas
# ============================================================================

def cells(points, size, seed):
    """Distancia al centro de la celda más cercana (0 en el centro) e identificador."""
    p = points * size + 50.0
    base = np.floor(p).astype(np.int64)
    best, name = np.full(len(p), 9.0), np.zeros(len(p))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = base + np.array((dx, dy, dz))
                h = (c[:, 0] * 73856093 ^ c[:, 1] * 19349663 ^ c[:, 2] * 83492791 ^ seed * 7919) & 0x7FFFFFFF
                h = (h * 1103515245 + 12345) & 0x7FFFFFFF
                j = np.stack([(h >> s & 1023) / 1023.0 for s in (3, 11, 19)], 1)
                e = np.linalg.norm(c + .15 + .7 * j - p, axis=1)
                name = np.where(e < best, (h >> 7 & 255) / 255.0, name)
                best = np.minimum(best, e)
    return best, name


def window(value, span, soft):
    lo, hi = span
    return step(value, lo - soft, lo + soft) * (1 - step(value, hi - soft, hi + soft))


def mix(a, b, t):
    return a * (1 - t)[:, None] + b * t[:, None]


def flat(color, n):
    return np.tile(rgb(color), (n, 1))


def stops(t, table):
    """Color según t: lista de (t, color)."""
    xs, cs = [x for x, _ in table], np.array([rgb(c) for _, c in table])
    return np.stack([np.interp(t, xs, cs[:, i]) for i in range(3)], 1)


def paint(cfg, mark, pos, nrm, occ, part, st):
    n = len(pos)
    bird = cfg["kind"] == "bird"
    unit = cfg["body"][5][2] / 0.33        # tamaño del animal respecto a la vaca
    q = pos / unit
    rings = cfg["body"]
    s_of = spine_s(rings)
    fold = np.abs(pos) * np.array((0, 1, 0)) + pos * np.array((1, 0, 1))
    is_ = lambda *names: np.isin(part, [PART[p] for p in names])
    trunk, legs = is_("sideL", "sideR"), is_("leg0", "leg1", "leg2", "leg3") & (not bird)
    hide = trunk | legs | is_("rump", "nose")

    # b = sección del cuerpo (0 grupa, 17 morro); t = altura (0 vientre, 1 lomo); l = avance en la pata.
    b = np.interp(st[:, 0], s_of, np.arange(18.0))
    t = np.clip(st[:, 1], 0, 1)
    b, t = np.where(is_("rump"), 0, b), np.where(is_("rump", "nose"), st[:, 1], t)
    b = np.where(is_("nose"), 17, b)
    other = ~(trunk | is_("rump", "nose"))
    centre = np.array([((r[0][0] + r[1][0]) / 2, (r[0][1] + r[1][1]) / 2, r[0][1] - r[1][1], r[2]) for r in rings])
    b = np.where(other, np.interp(pos[:, 0], centre[:9, 0], np.arange(9.0)), b)
    at = lambda col: np.interp(b, np.arange(18.0), centre[:, col])
    t = np.where(other, (pos[:, 2] - at(1)) / at(2) + .5, t)
    w = np.abs(pos[:, 1]) / at(3)
    l = np.where(legs, 1 - st[:, 1], -1.0)
    front = is_("leg2", "leg3")

    fur = noise(q, (50, 150, 150), 21) * .6 + noise(q, (110, 320, 320), 22) * .4
    broad = fbm(q, 3.0, 31, 3)
    wob = fbm(q, 7.0, 3) + .5 * noise(q, 36.0, 9)
    memo = {}

    def cell(size, seed=1):
        if (size, seed) not in memo:
            memo[size, seed] = cells(q, size, seed)
        return memo[size, seed]

    def mask(c):
        m = np.ones(n)
        soft, edge = c.get("soft", .5), c.get("wob", 1.0)
        if "b" in c:
            m *= window(b + .55 * edge * wob, c["b"], soft)
        if "t" in c:
            m *= window(t + .055 * edge * wob, c["t"], soft * .12)
        if "l" in c:
            m *= window(l + .035 * edge * wob, c["l"], soft * .06) * legs * step(l, .02, .20)
        elif c.get("only") == "body" or c.get("t", (0, 1))[1] <= .2:
            m *= ~legs
        if "w" in c:
            m *= window(w + .06 * edge * wob, c["w"], soft * .2)
        if "f" in c:
            m *= front if c["f"] else ~front
        if "s" in c:
            m *= pos[:, 1] * c["s"] > 0
        if "n" in c:                       # manchas irregulares: (escala, umbral)
            blur = soft * (.24 if c.get("a", 1) < 1 else .06)
            m *= step(fbm(q, c["n"][0], c.get("seed", 7), 3) + .10 * wob, c["n"][1] - blur, c["n"][1] + blur)
        if "spots" in c:                   # lunares: (escala, radio)
            m *= 1 - step(cell(c["spots"][0], c.get("seed", 1))[0] + .10 * wob, c["spots"][1] - .10 * soft, c["spots"][1] + .10 * soft)
        if "lace" in c:                    # borde de pluma: celdas al tresbolillo
            size = c["lace"]
            row = b * size if trunk.any() else b
            v = t * 7 * size + .5 * (np.floor(row) % 2)
            fx, fy = row % 1, v % 1 - .5
            m *= step(np.sqrt(((1 - fx) * .9) ** 2 + (fy * 1.5) ** 2), c.get("edge", .62), c.get("edge", .62) + .14)
        if "bars" in c:
            m *= step(np.sin(2 * math.pi * (b * c["bars"] + .4 * wob)), -.1, .3)
        return m * c.get("a", 1.0)

    out = flat(cfg["coat"], n)
    for c in cfg.get("layers", ()):
        out = mix(out, flat(c["c"], n), mask(c))
    grain = cfg.get("grain", .10)
    if cfg.get("wool"):
        near, name = cell(cfg.get("curl", 26), 4)
        wool = step(cfg["wool"][2] + 1 - b, 0, .8) * ~legs
        out = out * (1 + wool * (.10 * (name - .5) + .20 * (.45 - near)))[:, None]
    if bird:
        row, v = b * 1.8, t * 13
        v = v + .5 * (np.floor(row) % 2)
        e = np.sqrt(((1 - row % 1) * .9) ** 2 + ((v % 1 - .5) * 1.5) ** 2)
        out = out * (1 - .16 * step(e, .55, .8) * (b < 11))[:, None]
    out = out * (1 + grain * fur + .10 * broad)[:, None]
    hair = 1 + grain * 1.2 * noise(q, (160, 160, 22), 81)

    hs = mark["hs"]
    if not bird:                           # morro, ollares, boca y párpados
        nose = cfg.get("nose")
        if nose:
            color, where, low = nose
            m = step(b + .12 * wob, where - .15, where + .15) * step(t + .03 * wob, low - .05, low + .05) * hide
            out = mix(out, flat(color, n) * (1 + .06 * broad)[:, None], m)
        near = np.linalg.norm((fold - mark["nostril"]) * np.array((1, 1, 1.25)), axis=1) / hs
        out = mix(out, flat("1c1210", n), (1 - step(near, *((.006, .013) if cfg["small"] else (.012, .021)))) * hide)
        lips = np.full(n, 9.0)
        for p0, p1 in zip(mark["mouth"], mark["mouth"][1:]):
            lips = np.minimum(lips, segment_distance(fold, p0, p1) / hs)
        out = mix(out, flat("2a1a18", n), (1 - step(lips, .002, .008)) * .75 * hide)
        lid = np.linalg.norm(fold - mark["eye"], axis=1) / hs
        out = mix(out, flat(cfg.get("lid", "1e1714"), n), (1 - step(lid, .027, .040)) * .8 * hide)

    s, a = st[:, 0], st[:, 1]              # coordenadas de cada pieza: a va de la base a la punta

    def put(where, value):
        if where.any():
            out[where] = value[where]

    ex, ey, ez = mark["eye"]
    if is_("eye").any():
        r = cfg.get("eye", .026 * hs)
        iris = mix(flat(cfg.get("iris", "3a2415"), n), flat("0c0807", n), step(a, .62, .72))
        glint = np.linalg.norm(fold - np.array((ex + .25 * r, ey + .3 * r, ez + .45 * r)), axis=1) / r
        put(is_("eye"), mix(iris, flat("b9b9c0", n), 1 - step(glint, .12, .24)))
    if not bird:
        e = cfg.get("ears") or {}
        outer = flat(e.get("c", cfg["coat"]), n) * (1 + grain * fur)[:, None]
        if "tip" in e:
            outer = mix(outer, flat(e["tip"], n), step(a, .55, .85))
        rim = step(np.abs(np.cos(2 * math.pi * s)), .5, .88)
        put(is_("ear"), mix(outer, flat(e.get("inner", "b98a7a"), n), step(nrm[:, 0], .15, .4) * (1 - rim) * .85))
        c0, c1 = cfg.get("horn", ("6b5a48", "2e2620"))
        horn = mix(flat(c0, n), flat(c1, n), step(a + .06 * broad, .35, .95))
        put(is_("horn"), horn * (1 + cfg.get("rings", .06) * np.sin(a * 95 + 3 * broad) * (1 - .6 * a) + .05 * fur)[:, None])
        put(is_("hoof"), flat(cfg.get("hoof", "3a332c"), n) * (1 + .08 * noise(q, (14, 14, 150), 61) + (.10 * fur if cfg["foot"] == "paw" else 0))[:, None])
        put(is_("teat"), flat(cfg.get("teat", "cf9584"), n))
        tail = stops(a + .04 * broad, cfg.get("tail_c") or [(0, cfg["coat"])]) * hair[:, None]
        mane = flat(cfg.get("mane_c", cfg["coat"]), n) * hair[:, None]
        put(is_("tail"), tail)
        put(is_("udder"), mane)
    else:
        put(is_("horn"), stops(a, cfg["beak"]["c"]))
        put(is_("udder"), stops(a, cfg.get("comb_c", [(0, "b3201c"), (1, "c8322a")])) * (1 + .10 * noise(q, 60, 5))[:, None])
        put(is_("hoof"), flat(cfg["legs"]["c"], n) * (1 - .16 * step(np.sin(a * 80), .3, .9) + .05 * broad)[:, None])
        put(is_("leg2", "leg3"), flat(cfg["legs"].get("thigh", cfg["coat"]), n) * (1 + .14 * fur)[:, None])
        wing = cfg.get("wing", {})
        value = stops(a, wing.get("c", [(0, cfg["coat"])]))
        if "bars" in wing:
            color, count, start = wing["bars"]
            value = mix(value, flat(color, n), step(np.sin(a * 2 * math.pi * count + 2.2 * np.cos(2 * math.pi * s) + wob), .1, .5) * step(a, start - .05, start + .05))
        if "band" in wing:                 # espejo del ala: (color, desde, hasta)
            value = mix(value, flat(wing["band"][0], n), window(a + .02 * wob, wing["band"][1:], .025))
        row, v = a * 9, np.cos(2 * math.pi * s) * 3.2
        v = v + .5 * (np.floor(row) % 2)
        e = np.sqrt((row % 1) ** 2 + ((v % 1 - .5) * 1.5) ** 2)
        value = value * (1 - .22 * step(e, .6, .85))[:, None] * (1 + .10 * fur)[:, None]
        put(is_("leg0", "leg1"), value)
        tail = stops(a, cfg["tail"].get("c", [(0, cfg["coat"])]))
        if "bars" in cfg["tail"]:
            color, count = cfg["tail"]["bars"]
            tail = mix(tail, flat(color, n), step(np.sin(a * 2 * math.pi * count + .6 * wob), .2, .6) * (a < .74))
        put(is_("tail"), tail * (1 + .10 * np.sin(np.cos(2 * math.pi * s) * 24) + .08 * fur)[:, None])

    height = gv.relief(pos, cfg["bumps"], cfg.get("muscle", 1.0)) / unit
    shade = (.62 + .38 * occ) * (1 + np.clip(height, -.03, .04) * 5.5 * hide)
    return np.clip(out * shade[:, None], 0, 1)


# ============================================================================
# Esqueleto y animación
# ============================================================================

def skeleton(cfg, cage, mark):
    mid = lambda i, f=.4: np.array(cage.surface["b", i, 0]) * (1 - f) + np.array(cage.surface["b", i, 6]) * f
    size = cfg["body"][5][2] / .33
    t = mark["tail"]
    bones = {"RootBone": ((0, 0, 0), (0, 0, .1 * size), None), "Body": (tuple(mid(4)), tuple(mid(8)), "RootBone"),
             "Neck": (tuple(mid(8)), tuple(mid(10)), "Body"), "Neck2": (tuple(mid(10)), tuple(mid(12, .3)), "Neck"),
             "Head": (tuple(mid(12, .3)), tuple(mid(17)), "Neck2"),
             "Tail": ((t[0], 0, t[2] - .01 * size), (t[0] - .25 * size, 0, t[2] - .05 * size), "Body")}
    if cage.bird:
        u, lg = cfg["unit"], cfg["legs"]
        a, z = np.array(cage.surface["b", 8, 2]), np.array(cage.surface["b", 3, 2])
        for sign, side in ((1, "L"), (-1, "R")):
            m = np.array((1, sign, 1))
            x, y, top = lg["x"] * u, sign * lg["y"] * u, lg["top"] * u
            knee = (x - .014 * u, y, top * .5)
            bones["BackUp" + side] = ((x + .01 * u, y, top * 1.25), knee, "RootBone")
            bones["BackLow" + side] = (knee, (x + .01 * u, y, 0.0), "BackUp" + side)
            bones["Wing" + side] = (tuple(a * m), tuple(z * m), "Body")
        return bones
    for prefix, rings, at in (("Back", cfg["hind"], 2), ("Front", cfg["front"], 7)):
        joint, foot = rings[3], rings[7]
        for sign, side in ((1, "L"), (-1, "R")):
            hip = (rings[0][0] + .02 * size, sign * joint[1], float(mid(at)[2]))
            knee = (joint[0], sign * joint[1], joint[2])
            bones[f"{prefix}Up{side}"] = (hip, knee, "RootBone")
            bones[f"{prefix}Low{side}"] = (knee, (foot[0], sign * foot[1], 0.0), f"{prefix}Up{side}")
    return bones


def reach(bones, tip, body):
    """Ángulos (cuello, cuello alto, cabeza) con los que el morro llega al suelo."""
    p = [np.array(bones[n][0])[[0, 2]] for n in ("Body", "Neck", "Neck2", "Head")] + [np.array(tip)[[0, 2]]]
    v = [p[i + 1] - p[i] for i in range(4)]
    turn = lambda q, g: np.array((q[0] * math.cos(g) + q[1] * math.sin(g), -q[0] * math.sin(g) + q[1] * math.cos(g)))
    head0 = math.degrees(math.atan2(v[3][1], v[3][0]))
    best = None
    for a in range(0, 86, 3):
        for share in (.7, 1.0):
            n1, n2 = a, a * share
            h = min(max(head0 + 62 - (body + n1 + n2), -80), 45)   # la cabeza queda a unos -62°
            z = p[0][1] + turn(v[0], math.radians(body))[1] + turn(v[1], math.radians(body + n1))[1] \
                + turn(v[2], math.radians(body + n1 + n2))[1] + turn(v[3], math.radians(body + n1 + n2 + h))[1]
            score = abs(z - .03 * p[0][1]) + .0004 * p[0][1] * a
            if best is None or score < best[0]:
                best = (score, (n1, n2, h))
    return best[1]


def pose_at(frame, cfg, graze):
    walk, idles = gv.WALK, gv.IDLES
    hold, sin, tau = gv.hold, math.sin, 2 * math.pi
    kind, dip = cfg["kind"], cfg.get("dip", 4.5)
    if walk[0] <= frame <= walk[1]:
        t = (frame - walk[0]) / (walk[1] - walk[0])
        pose, nod, wave = {}, sin(2 * tau * t), sin(tau * t)
        swing = cfg.get("swing", 17)
        if cfg.get("gait") == "hop":       # conejo: las patas traseras empujan a la vez
            jump = max(0.0, sin(tau * t))
            for side, lag in (("L", 0.0), ("R", .05)):
                p, f = tau * (t + lag), tau * (t + .42 + 2 * lag)
                pose["BackUp" + side] = (swing * math.cos(p), 0, 0)
                pose["BackLow" + side] = (30 * max(0.0, sin(p)), 0, 0)
                pose["FrontUp" + side] = (.8 * swing * math.cos(f), 0, 0)
                pose["FrontLow" + side] = (30 * max(0.0, sin(f)), 0, 0)
            pose.update(Body=(-7 * jump + 4 * max(0.0, -wave), 0, 0), Neck=(4 * jump, 0, 0), Head=(3 * jump, 0, 0), lift=jump)
            return pose
        steps = (("BackL", 0.0), ("BackR", .5)) if kind == "bird" else (("BackL", 0.0), ("FrontL", .25), ("BackR", .5), ("FrontR", .75))
        for name, phase in steps:
            p = ((t + phase) % 1.0) * tau
            bend = 42 if kind == "bird" else 28 if name.startswith("Back") else 36
            pose[f"{name[:-1]}Up{name[-1]}"] = (swing * math.cos(p), 0, 0)
            pose[f"{name[:-1]}Low{name[-1]}"] = (bend * max(0.0, sin(p)), 0, 0)
        if kind == "bird":
            pose.update(Body=(0, 0, 3.5 * wave), Neck=(9 * nod, 0, 0), Head=(-9 * nod, 0, 0), Tail=(0, 4 * wave, 0))
        else:
            pose.update(Body=(.5 * nod, 0, 1.0 * wave), Neck=(2 * nod, 0, 0), Neck2=(1.5 * nod, 0, 0), Head=(-2 * nod, 0, 0), Tail=(0, 8 * wave, 0))
        return pose
    for anim, (start, end) in enumerate(idles):
        if not start <= frame <= end:
            continue
        t = (frame - start) / (end - start)
        wave = sin(tau * t)
        if anim == 0:                      # mirar a los lados
            look = hold(t, .08, .2, .36, .46) - hold(t, .52, .64, .8, .92)
            k = 1.3 if kind == "bird" else 1
            return dict(Neck=(0, 10 * look, 0), Neck2=(0, 12 * look, 0), Head=(0, 14 * look * k, 0), Tail=(0, 10 * sin(2 * tau * t), 0))
        if anim == 1:                      # pastar, olfatear o picotear
            down = hold(t, .05, .28, .75, .95)
            peck = .5 - .5 * math.cos(6 * tau * t) if kind == "bird" else 1.0
            k = down * (1 if kind != "bird" else .78 + .22 * peck)
            chew = 3 * down * sin(6 * tau * t) if kind != "bird" else 0
            return dict(Body=(dip * down, 0, 0), Neck=(graze[0] * k, 0, 0), Neck2=(graze[1] * k, 0, 0),
                        Head=(graze[2] * k + chew, 4 * down * sin(2 * tau * t), 0), Tail=(0, 8 * wave, 0))
        if kind == "bird":                 # aletear
            flap = hold(t, .15, .25, .6, .7) * (.5 - .5 * math.cos(8 * tau * t))
            return dict(WingL=(0, 0, 62 * flap), WingR=(0, 0, -62 * flap), Neck=(-8 * hold(t, .12, .25, .6, .72), 0, 0),
                        Tail=(0, 9 * hold(t, .65, .72, .85, .95) * sin(8 * tau * t), 0))
        if cfg.get("alert"):               # depredadores y conejos: levantar la cabeza y alertar
            up = hold(t, .1, .25, .7, .85)
            return dict(Neck=(-14 * up, 0, 0), Neck2=(-10 * up, 0, 0), Head=(12 * up, 9 * up * sin(2 * tau * t), 0), Tail=(0, 14 * up * sin(4 * tau * t), 0))
        shake = hold(t, .1, .2, .35, .45)  # sacudir la cabeza y espantar moscas
        return dict(Neck=(-3 * shake, 0, 0), Neck2=(-3 * shake, 0, 0), Head=(0, 0, 14 * shake * sin(8 * tau * t)),
                    Tail=(0, 24 * hold(t, .45, .55, .85, .95) * sin(6 * tau * t), 0))
    return {}


def animate(rig, cfg, graze):
    # Banished mueve al animal según lo que avanza «root» durante Walk.
    bones = rig.data.bones
    hip = bones["BackUpL" if cfg["kind"] == "bird" else "FrontUpL"].head_local.z
    distance = 4 * hip * math.sin(math.radians(cfg.get("swing", 17))) * cfg.get("stride", 1.0)
    rest = {b.name: b.matrix_local.to_3x3() for b in bones}
    for bone in rig.pose.bones:
        bone.rotation_mode = "QUATERNION"
    for frame in range(gv.LAST_FRAME + 1):
        walking = gv.WALK[0] - 4 <= frame <= gv.WALK[1] + 4
        rig.location.x = distance * (frame - gv.WALK[0]) / (gv.WALK[1] - gv.WALK[0]) if walking else 0.0
        rig.keyframe_insert("location", frame=frame)
        pose = pose_at(frame, cfg, graze)
        for bone in rig.pose.bones:
            pitch, yaw, roll = (math.radians(a) for a in pose.get(bone.name, (0, 0, 0)))
            turn = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(pitch, 3, "Y") @ Matrix.Rotation(roll, 3, "X")
            base = rest[bone.name]
            bone.rotation_quaternion = (base.inverted() @ turn @ base).to_quaternion()
            bone.keyframe_insert("rotation_quaternion", frame=frame)
            if bone.name == "RootBone" and cfg.get("gait") == "hop":
                bone.location = base.inverted() @ Vector((0, 0, .35 * hip * pose.get("lift", 0)))
                bone.keyframe_insert("location", frame=frame)


# ============================================================================
# Archivos
# ============================================================================

def prepare(cfg):
    cfg["bumps"] = auto_bumps(cfg)
    cfg.setdefault("horns", None)
    cage = Cage(cfg)
    cage.fit()
    return cage, landmarks(cage)


def shared_skeleton(species, data):
    """Todas las variantes de una especie usan el mismo esqueleto y las mismas animaciones."""
    every, tips = [], []
    for cfg in data.variants(species):
        cage, mark = prepare(cfg)
        every.append(skeleton(cfg, cage, mark))
        tips.append(mark["tip"] + (np.array((cfg["beak"]["len"] * cfg["unit"], 0, 0)) if cage.bird else 0))
    mean = lambda name, i: tuple(float(v) for v in np.mean([b[name][i] for b in every], axis=0))
    return {n: (mean(n, 0), mean(n, 1), p) for n, (_, _, p) in every[0].items()}, np.mean(tips, axis=0)


def make_textures(name, cfg, geo, mark, folder, size):
    normals = gv.vertex_normals(geo.v, geo.f)
    pos, nrm, occ, part = gv.rasterize(geo, normals, gv.ambient(geo, normals), size)
    mask = part >= 0
    rect = np.array([gv.ATLAS[p] for p in gv.PARTS])[part[mask]]
    yy, xx = np.nonzero(mask)
    uv = (np.stack([xx, yy], 1) + .5) / size
    st = np.clip((uv - rect[:, :2] - gv.PAD) / (rect[:, 2:] - rect[:, :2] - 2 * gv.PAD), 0, 1)
    body = np.isin(part[mask], [PART[p] for p in ("sideL", "sideR", "rump", "nose") + (() if cfg["kind"] == "bird" else ("leg0", "leg1", "leg2", "leg3"))])
    st[:, 1] = np.where(body, st[:, 1], np.clip((st[:, 1] - .1) / .8, 0, 1))
    color = np.zeros((size, size, 3), np.float32)
    color[mask] = paint(cfg, mark, pos[mask].astype(float), nrm[mask].astype(float), occ[mask], part[mask], st)
    image = gv.save_png(name, os.path.join(folder, name + ".png"), gv.dilate(color, mask, 8))
    k = size // 256
    grey = gv.dilate(np.where(mask[..., None], np.repeat(occ[..., None], 3, 2), 0), mask, 8)
    grey[grey[..., 0] == 0] = 1
    gv.save_png(name + "AO", os.path.join(folder, name + "AO.png"), grey.reshape(256, k, 256, k, 3).mean((1, 3)))
    return image


def generate(species, index, cfg, bones, tip, mod, icons):
    name = f"BA_{species}{index}"
    cage, mark = prepare(cfg)
    gv.clean_scene()
    folder = os.path.join(mod, "Models", "MaterialInstance")
    image = make_textures(name, cfg, build_level(cfg, cage, mark, "Ultra"), mark, folder, 512 if cfg["small"] else 1024)
    material = gv.make_material(name, image)
    graze = reach(bones, tip, cfg.get("dip", 4.5))
    objects, pairs, count = [], {}, []
    for root, level in GAME_LEVELS:
        geo = gv.triangulate(build_level(cfg, cage, mark, level))
        body, rig = gv.make_objects(f"{name}_{level}", geo, material, bones)
        pairs[body.name] = root
        rig.name = rig.data.name = root
        animate(rig, cfg, graze)
        objects += [body, rig]
        count.append(len(geo.f))
    bpy.context.scene.frame_set(0)
    path = os.path.join(mod, "Models", name + ".fbx")
    gv.export_fbx(path, objects)
    gv.nest_meshes(path, pairs)
    print(name, *count, "triángulos", flush=True)
    if icons and index == 1 and cfg.get("icon"):
        for obj in objects[2:]:
            obj.hide_render = True
        render_icons(objects[0], *cfg["icon"], os.path.join(mod, "UI", "Sprite"))


def render_icons(body, singular, plural, folder):
    """Iconos de la interfaz: vista lateral, mirando a la derecha."""
    scene = bpy.context.scene
    scene.render.engine, scene.cycles.samples = "CYCLES", 64
    scene.render.film_transparent = True
    scene.render.image_settings.file_format, scene.render.image_settings.color_mode = "PNG", "RGBA"
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("World")
    if scene.world.node_tree is None:
        scene.world.use_nodes = True
    back = next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND")
    back.inputs["Color"].default_value, back.inputs["Strength"].default_value = (1, 1, 1, 1), 1.0
    corners = np.array([tuple(c) for c in body.bound_box])
    low, high = corners.min(0), corners.max(0)
    camera = bpy.data.objects.new("IconCamera", bpy.data.cameras.new("IconCamera"))
    camera.data.type, camera.data.ortho_scale = "ORTHO", float(max(high[0] - low[0], high[2] - low[2])) * 1.04
    camera.location, camera.rotation_euler = ((low[0] + high[0]) / 2, -10, (low[2] + high[2]) / 2), (math.pi / 2, 0, 0)
    sun = bpy.data.objects.new("IconSun", bpy.data.lights.new("IconSun", "SUN"))
    sun.data.energy, sun.rotation_euler = 3, (math.radians(45), 0, math.radians(25))
    for obj in (camera, sun):
        scene.collection.objects.link(obj)
    scene.camera = camera
    for filename, size in ((singular, 32), (plural, 32), (plural + "Small", 16)):
        scene.render.resolution_x = scene.render.resolution_y = size
        scene.render.filepath = os.path.join(folder, filename + ".png")
        bpy.ops.render.render(write_still=True)


def main():
    import animales_datos as data
    parser = argparse.ArgumentParser(prog="generar_animales.py")
    parser.add_argument("--mod", required=True)
    parser.add_argument("--solo", default=",".join(data.SPECIES))
    parser.add_argument("--iconos", action="store_true")
    opts = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    for item in opts.solo.split(","):
        species = item.strip().rstrip("0123456789")
        only = item.strip()[len(species):]
        bones, tip = shared_skeleton(species, data)
        for i, cfg in enumerate(data.variants(species), 1):
            if not only or int(only) == i:
                generate(species, i, cfg, bones, tip, os.path.abspath(opts.mod), opts.iconos)


if __name__ == "__main__":
    main()
