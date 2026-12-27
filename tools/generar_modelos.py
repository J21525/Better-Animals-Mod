# -*- coding: utf-8 -*-
"""
Genera los modelos animados propios de Better Animals.

Uso (siempre en segundo plano, para no tocar una escena abierta):
    blender -b --python "tools/generar_modelos.py"

Escribe dentro de BetterAnimalsMod:
    Models/BA_*.fbx                    malla + esqueleto + animación
    Models/MaterialInstance/BA_*.png   paleta de color de cada animal
    Models/MaterialInstance/BA_*AO.png oclusión ambiental (blanca)
    UI/Sprite/*.png                    iconos de los animales de granja nuevos

Convenciones: 1 unidad = 1 casilla, Z arriba, el animal mira a +X y pisa en Z = 0.
Las formas se describen mirando a -Y y se giran al crear la malla.
"""

import math
import os

import bpy
import bmesh
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOD = os.path.join(ROOT, "BetterAnimalsMod")
MODELS = os.path.join(MOD, "Models")
MATERIALS = os.path.join(MODELS, "MaterialInstance")
SPRITES = os.path.join(MOD, "UI", "Sprite")

# Fotogramas de cada animación. Deben coincidir con los archivos *Anims.rsc.
FPS = 24
WALK = (10, 42)
IDLES = ((50, 130), (140, 220), (230, 310))
LAST_FRAME = 320
WALK_SWING = {"quadruped": 20, "bird": 24}    # grados que oscila la pata a cada lado

GRID, CELL_PX = 4, 32    # paleta: 4 x 4 colores en una textura de 128 px
AO_GRID = 5              # segundo canal UV: hasta 25 piezas sin solaparse
TO_GAME = Matrix.Rotation(math.pi / 2, 3, "Z")    # de -Y a +X

PALETTE = {
    "cow_body": (0.35, 0.25, 0.15), "cow_muzzle": (0.7, 0.5, 0.3), "cow_horn": (0.5, 0.35, 0.25),
    "goat_body": (0.4, 0.35, 0.3), "goat_muzzle": (0.7, 0.55, 0.45), "goat_horn": (0.6, 0.4, 0.25),
    "chicken_body": (0.75, 0.35, 0.2), "chicken_head": (0.65, 0.4, 0.25), "chicken_wattle": (0.9, 0.3, 0.15),
    "turkey_body": (0.35, 0.3, 0.25), "turkey_head": (0.7, 0.5, 0.35),
    "turkey_wattle": (0.95, 0.25, 0.15), "turkey_crest": (0.55, 0.35, 0.25),
    "duck_body": (0.5, 0.4, 0.3), "duck_muzzle": (0.45, 0.35, 0.25),
    "duck_bill": (0.6, 0.4, 0.25), "duck_wing": (0.35, 0.27, 0.2),
    "horse_body": (0.45, 0.35, 0.25), "horse_muzzle": (0.7, 0.55, 0.4), "horse_mane": (0.3, 0.2, 0.1),
    "pig_body": (0.55, 0.35, 0.25), "pig_muzzle": (0.5, 0.35, 0.2), "pig_nose": (0.65, 0.4, 0.32),
    "hoof": (0.08, 0.06, 0.05), "eye": (0.01, 0.01, 0.01), "bird_leg": (0.6, 0.35, 0.08),
}


# ============================================================================
# Construcción de malla y esqueleto
# ============================================================================

class Builder:
    """Acumula piezas cerradas, sus pesos y los huesos que las mueven."""

    def __init__(self):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVChannel_1")
        self.ao = self.bm.loops.layers.uv.new("UVChannel_2")
        self.deform = self.bm.verts.layers.deform.verify()
        self.colors = []
        self.groups = []
        self.bones = {}
        self.parts = 0
        self.bone("RootBone", (0, 0, 0), (0, 0, 0.1), None)

    def bone(self, name, head, tail, parent):
        self.bones[name] = (Vector(head), Vector(tail), parent)

    def group(self, name):
        if name not in self.bones:
            raise KeyError(f"El hueso {name} no está definido")
        if name not in self.groups:
            self.groups.append(name)
        return self.groups.index(name)

    def tube(self, color, rings, bone, sides=8):
        """Volumen que pasa por varias secciones (centro, semiancho, semigrosor).

        bone: un hueso para toda la pieza, o una lista con uno por sección. Una
        tupla de dos huesos reparte el peso a partes iguales (articulaciones).
        """
        centers = [Vector(r[0]) for r in rings]
        last = len(rings) - 1
        ring_bones = bone if isinstance(bone, list) else [bone] * len(rings)
        if len(ring_bones) != len(rings):
            raise ValueError("Hace falta un hueso por sección")

        loops = []
        for i, (_, ra, rb) in enumerate(rings):
            tangent = (centers[min(i + 1, last)] - centers[max(i - 1, 0)]).normalized()
            ref = Vector((0, 1, 0)) if abs(tangent.x) > 0.9 else Vector((1, 0, 0))
            axis_a = (ref - tangent * tangent.dot(ref)).normalized()
            axis_b = tangent.cross(axis_a)
            names = ring_bones[i] if isinstance(ring_bones[i], tuple) else (ring_bones[i],)
            loop = []
            for k in range(sides):
                angle = 2 * math.pi * k / sides
                vert = self.bm.verts.new(centers[i] + axis_a * (ra * math.cos(angle))
                                         + axis_b * (rb * math.sin(angle)))
                for name in names:
                    vert[self.deform][self.group(name)] = 1.0 / len(names)
                loop.append(vert)
            loops.append(loop)

        if color not in self.colors:
            self.colors.append(color)
        index, part = self.colors.index(color), self.parts
        self.parts += 1
        if index >= GRID * GRID or part >= AO_GRID * AO_GRID:
            raise RuntimeError("Demasiados colores o piezas")

        def color_uv(u, v):
            return ((index % GRID + 0.2 + 0.6 * u) / GRID, (index // GRID + 0.2 + 0.6 * v) / GRID)

        def ao_uv(u, v):
            return ((part % AO_GRID + 0.05 + 0.9 * u) / AO_GRID,
                    (part // AO_GRID + 0.05 + 0.9 * v) / AO_GRID)

        faces = []
        for i in range(last):
            for k in range(sides):
                n = (k + 1) % sides
                face = self.bm.faces.new((loops[i][k], loops[i][n], loops[i + 1][n], loops[i + 1][k]))
                for loop, (u, v) in zip(face.loops, ((k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1))):
                    loop[self.uv].uv = color_uv(u / sides, v / last)
                    loop[self.ao].uv = ao_uv(u / sides, 0.6 * v / last)
                faces.append(face)
        for cap, ring in enumerate((loops[0], loops[-1])):
            face = self.bm.faces.new(ring)
            for k, loop in enumerate(face.loops):
                c, s = math.cos(2 * math.pi * k / sides), math.sin(2 * math.pi * k / sides)
                loop[self.uv].uv = color_uv(0.5 + 0.5 * c, 0.5 + 0.5 * s)
                loop[self.ao].uv = ao_uv(0.25 + 0.5 * cap + 0.17 * c, 0.82 + 0.17 * s)
            faces.append(face)
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)

    def blob(self, color, center, size, bone, sides=6):
        """Elipsoide sencillo de dimensiones size = (x, y, z)."""
        x, y, z = center
        sx, sy, sz = (s / 2 for s in size)
        self.tube(color, [((x, y + sy * t, z), sx * r, sz * r) for t, r in
                          ((-1.0, 0.35), (-0.55, 0.85), (0.0, 1.0), (0.55, 0.85), (1.0, 0.35))], bone, sides)

    def mirror(self, color, rings, bone, sides=6):
        """Pieza y su simétrica. «#» en el nombre del hueso se cambia por L o R."""
        def side_name(b, side):
            if isinstance(b, (list, tuple)):
                return type(b)(side_name(x, side) for x in b)
            return b.replace("#", side)

        for sign, side in ((1, "L"), (-1, "R")):
            self.tube(color, [((c[0] * sign, c[1], c[2]), a, b) for c, a, b in rings],
                      side_name(bone, side), sides)

    def eyes(self, x, y, z, size):
        for sign in (1, -1):
            self.blob("eye", (sign * x, y, z), (size, size, size), "Head", sides=5)

    def legs(self, prefix, color, x, y, top, thigh, ankle, hoof):
        """Par de patas de mamífero con rodilla."""
        knee = top * 0.5
        for sign, side in ((1, "L"), (-1, "R")):
            self.bone(f"{prefix}Up{side}", (sign * x, y, top), (sign * x, y, knee), "RootBone")
            self.bone(f"{prefix}Low{side}", (sign * x, y, knee), (sign * x, y, 0), f"{prefix}Up{side}")
        up, low = f"{prefix}Up#", f"{prefix}Low#"
        self.mirror(color, [((x, y, top), thigh, thigh * 1.25), ((x, y, knee), ankle * 1.25, ankle * 1.35),
                            ((x, y, hoof), ankle, ankle)], [up, (up, low), low])
        self.mirror("hoof", [((x, y, hoof), ankle * 1.1, ankle * 1.1),
                             ((x, y - ankle * 0.3, 0), ankle * 1.35, ankle * 1.5)], low)

    def bird_legs(self, x, y, top, radius):
        """Par de patas de ave; el pie tiene hueso propio para apoyar plano."""
        foot, knee = radius * 1.2, top * 0.55
        for sign, side in ((1, "L"), (-1, "R")):
            self.bone(f"Up{side}", (sign * x, y, top), (sign * x, y, knee), "RootBone")
            self.bone(f"Low{side}", (sign * x, y, knee), (sign * x, y, foot), f"Up{side}")
            self.bone(f"Foot{side}", (sign * x, y, foot), (sign * x, y - radius * 7, foot), f"Low{side}")
        self.mirror("bird_leg", [((x, y, top), radius * 1.4, radius * 1.4), ((x, y, knee), radius * 1.2, radius * 1.2),
                                 ((x, y, foot * 0.5), radius, radius)], ["Up#", ("Up#", "Low#"), "Low#"], 5)
        self.mirror("bird_leg", [((x, y + radius * 2, foot), radius, foot),
                                 ((x, y - radius * 7, foot), radius * 3.5, foot)], "Foot#", 4)

    def spine(self, body, neck, head, nose, tail, tail_tip):
        """Huesos centrales, dados por sus articulaciones."""
        self.bone("Body", body, neck, "RootBone")
        self.bone("Neck", neck, head, "Body")
        self.bone("Head", head, nose, "Neck")
        self.bone("Tail", tail, tail_tip, "Body")


# ============================================================================
# Animales
# ============================================================================

def build_cow(b):
    b.spine((0, 0.1, 1.0), (0, -0.65, 1.12), (0, -1.02, 1.38), (0, -1.53, 1.11), (0, 0.97, 1.20), (0, 1.08, 0.6))
    b.tube("cow_body", [((0, 1.00, 1.08), 0.18, 0.22), ((0, 0.80, 1.05), 0.32, 0.36), ((0, 0.10, 0.98), 0.38, 0.42),
                        ((0, -0.55, 1.02), 0.33, 0.40), ((0, -0.85, 1.10), 0.20, 0.27)], "Body", 10)
    b.tube("cow_body", [((0, -0.65, 1.12), 0.20, 0.30), ((0, -1.10, 1.32), 0.14, 0.18)], ["Body", "Neck"])
    b.tube("cow_body", [((0, -0.98, 1.42), 0.13, 0.13), ((0, -1.15, 1.36), 0.15, 0.16),
                        ((0, -1.40, 1.20), 0.10, 0.12)], "Head")
    b.tube("cow_muzzle", [((0, -1.36, 1.22), 0.105, 0.12), ((0, -1.53, 1.11), 0.10, 0.09)], "Head")
    b.mirror("cow_horn", [((0.09, -1.03, 1.50), 0.035, 0.035), ((0.24, -1.05, 1.56), 0.028, 0.028),
                          ((0.29, -1.08, 1.70), 0.008, 0.008)], "Head")
    b.mirror("cow_body", [((0.12, -1.02, 1.42), 0.03, 0.03), ((0.22, -1.01, 1.41), 0.05, 0.025),
                          ((0.31, -1.00, 1.37), 0.012, 0.01)], "Head")
    b.eyes(0.135, -1.20, 1.38, 0.05)
    b.legs("Front", "cow_body", 0.21, -0.55, 0.85, 0.12, 0.06, 0.09)
    b.legs("Back", "cow_body", 0.21, 0.72, 0.90, 0.14, 0.06, 0.09)
    b.blob("cow_muzzle", (0, 0.45, 0.58), (0.30, 0.34, 0.20), "Body")
    b.tube("cow_body", [((0, 0.97, 1.20), 0.035, 0.035), ((0, 1.07, 0.95), 0.025, 0.025),
                        ((0, 1.08, 0.60), 0.02, 0.02)], ["Body", "Tail", "Tail"], 5)
    b.blob("hoof", (0, 1.08, 0.53), (0.08, 0.08, 0.20), "Tail")


def build_goat(b):
    b.spine((0, 0, 0.56), (0, -0.34, 0.64), (0, -0.52, 0.89), (0, -0.77, 0.76), (0, 0.45, 0.68), (0, 0.56, 0.75))
    b.tube("goat_body", [((0, 0.48, 0.60), 0.09, 0.11), ((0, 0.36, 0.58), 0.15, 0.18), ((0, 0.00, 0.55), 0.18, 0.20),
                         ((0, -0.32, 0.58), 0.15, 0.18), ((0, -0.45, 0.62), 0.09, 0.12)], "Body", 10)
    b.tube("goat_body", [((0, -0.34, 0.64), 0.09, 0.13), ((0, -0.56, 0.86), 0.06, 0.08)], ["Body", "Neck"])
    b.tube("goat_body", [((0, -0.49, 0.93), 0.055, 0.06), ((0, -0.58, 0.90), 0.065, 0.075),
                         ((0, -0.70, 0.81), 0.045, 0.05)], "Head")
    b.tube("goat_muzzle", [((0, -0.68, 0.825), 0.047, 0.05), ((0, -0.77, 0.76), 0.038, 0.035)], "Head")
    b.tube("goat_muzzle", [((0, -0.70, 0.77), 0.025, 0.025), ((0, -0.71, 0.63), 0.006, 0.006)], "Head", 5)
    b.mirror("goat_horn", [((0.03, -0.53, 0.96), 0.02, 0.025), ((0.045, -0.47, 1.08), 0.016, 0.02),
                           ((0.07, -0.35, 1.13), 0.005, 0.005)], "Head")
    b.mirror("goat_body", [((0.05, -0.51, 0.92), 0.015, 0.015), ((0.11, -0.51, 0.89), 0.025, 0.012),
                           ((0.16, -0.51, 0.84), 0.006, 0.005)], "Head")
    b.eyes(0.058, -0.61, 0.905, 0.025)
    b.legs("Front", "goat_body", 0.10, -0.30, 0.50, 0.055, 0.026, 0.045)
    b.legs("Back", "goat_body", 0.10, 0.34, 0.52, 0.065, 0.026, 0.045)
    b.tube("goat_body", [((0, 0.45, 0.68), 0.035, 0.025), ((0, 0.56, 0.75), 0.012, 0.01)], "Tail", 5)


def build_horse(b):
    b.spine((0, 0.05, 1.12), (0, -0.52, 1.22), (0, -0.98, 1.80), (0, -1.45, 1.46), (0, 0.88, 1.30), (0, 1.05, 0.5))
    b.tube("horse_body", [((0, 0.90, 1.18), 0.16, 0.20), ((0, 0.70, 1.17), 0.28, 0.31), ((0, 0.05, 1.10), 0.29, 0.32),
                          ((0, -0.50, 1.14), 0.27, 0.33), ((0, -0.76, 1.20), 0.16, 0.22)], "Body", 10)
    b.tube("horse_body", [((0, -0.52, 1.22), 0.17, 0.28), ((0, -0.82, 1.55), 0.11, 0.18),
                          ((0, -1.00, 1.80), 0.08, 0.12)], ["Body", "Neck", ("Neck", "Head")])
    b.tube("horse_body", [((0, -0.92, 1.88), 0.08, 0.09), ((0, -1.06, 1.80), 0.10, 0.13),
                          ((0, -1.32, 1.58), 0.07, 0.085)], "Head")
    b.tube("horse_muzzle", [((0, -1.29, 1.605), 0.074, 0.09), ((0, -1.45, 1.46), 0.06, 0.06)], "Head")
    b.tube("horse_mane", [((0, -0.44, 1.50), 0.03, 0.05), ((0, -0.66, 1.72), 0.035, 0.09), ((0, -0.88, 1.95), 0.035, 0.08),
                          ((0, -1.05, 1.95), 0.02, 0.03)], ["Body", "Neck", ("Neck", "Head"), "Head"], 6)
    b.mirror("horse_body", [((0.055, -0.95, 1.92), 0.03, 0.025), ((0.065, -0.95, 2.00), 0.03, 0.018),
                            ((0.07, -0.96, 2.08), 0.005, 0.005)], "Head", 5)
    b.eyes(0.09, -1.12, 1.80, 0.045)
    b.legs("Front", "horse_body", 0.16, -0.52, 1.00, 0.11, 0.05, 0.09)
    b.legs("Back", "horse_body", 0.16, 0.66, 1.05, 0.13, 0.05, 0.09)
    b.tube("horse_mane", [((0, 0.86, 1.32), 0.04, 0.04), ((0, 1.02, 1.15), 0.07, 0.06), ((0, 1.06, 0.80), 0.07, 0.06),
                          ((0, 1.05, 0.50), 0.015, 0.015)], ["Body", "Tail", "Tail", "Tail"], 6)


def build_pig(b):
    b.spine((0, 0, 0.48), (0, -0.48, 0.55), (0, -0.62, 0.55), (0, -0.935, 0.45), (0, 0.60, 0.60), (0, 0.73, 0.55))
    b.tube("pig_body", [((0, 0.62, 0.52), 0.12, 0.14), ((0, 0.48, 0.50), 0.23, 0.25), ((0, 0.00, 0.46), 0.27, 0.28),
                        ((0, -0.42, 0.50), 0.23, 0.25), ((0, -0.58, 0.54), 0.16, 0.18)], "Body", 10)
    b.tube("pig_body", [((0, -0.48, 0.55), 0.17, 0.20), ((0, -0.68, 0.55), 0.14, 0.16),
                        ((0, -0.80, 0.50), 0.09, 0.10)], ["Neck", "Head", "Head"])
    b.tube("pig_muzzle", [((0, -0.77, 0.51), 0.085, 0.09), ((0, -0.91, 0.46), 0.065, 0.065)], "Head")
    b.tube("pig_nose", [((0, -0.90, 0.463), 0.072, 0.07), ((0, -0.935, 0.45), 0.068, 0.066)], "Head")
    b.mirror("pig_body", [((0.09, -0.62, 0.68), 0.05, 0.02), ((0.12, -0.67, 0.77), 0.05, 0.015),
                          ((0.13, -0.76, 0.78), 0.008, 0.006)], "Head", 5)
    b.eyes(0.105, -0.745, 0.59, 0.03)
    b.legs("Front", "pig_body", 0.14, -0.38, 0.40, 0.085, 0.045, 0.06)
    b.legs("Back", "pig_body", 0.14, 0.44, 0.42, 0.095, 0.045, 0.06)
    b.tube("pig_body", [((0, 0.60, 0.60), 0.016, 0.016), ((0.03, 0.67, 0.65), 0.014, 0.014),
                        ((-0.02, 0.70, 0.60), 0.012, 0.012), ((0.02, 0.73, 0.55), 0.005, 0.005)], "Tail", 5)


def add_wings(b, color, x, center, size):
    """Alas con el hueso en su borde superior."""
    _, y, z = center
    for sign, side in ((1, "L"), (-1, "R")):
        b.bone(f"Wing{side}", (sign * x, y, z + size[2] * 0.4), (sign * x, y, z - size[2] * 0.5), "Body")
        b.blob(color, (sign * x, y, z), size, f"Wing{side}")


def build_chicken(b):
    b.spine((0, 0, 0.20), (0, -0.10, 0.25), (0, -0.14, 0.36), (0, -0.225, 0.36), (0, 0.11, 0.25), (0, 0.25, 0.40))
    b.tube("chicken_body", [((0, 0.15, 0.27), 0.03, 0.04), ((0, 0.08, 0.23), 0.075, 0.08), ((0, -0.02, 0.20), 0.09, 0.09),
                            ((0, -0.11, 0.22), 0.065, 0.075), ((0, -0.15, 0.25), 0.03, 0.04)], "Body")
    b.tube("chicken_body", [((0, 0.11, 0.25), 0.025, 0.05), ((0, 0.20, 0.36), 0.03, 0.06),
                            ((0, 0.25, 0.40), 0.01, 0.03)], "Tail")
    b.tube("chicken_head", [((0, -0.10, 0.25), 0.05, 0.055), ((0, -0.14, 0.35), 0.028, 0.03)], ["Body", "Neck"])
    b.blob("chicken_head", (0, -0.15, 0.37), (0.06, 0.08, 0.065), "Head")
    b.tube("bird_leg", [((0, -0.18, 0.37), 0.014, 0.014), ((0, -0.225, 0.36), 0.003, 0.003)], "Head", 5)
    b.blob("chicken_wattle", (0, -0.145, 0.402), (0.014, 0.075, 0.045), "Head")
    b.blob("chicken_wattle", (0, -0.172, 0.338), (0.022, 0.022, 0.04), "Head")
    b.eyes(0.028, -0.165, 0.378, 0.012)
    add_wings(b, "chicken_body", 0.085, (0, 0.01, 0.215), (0.035, 0.18, 0.10))
    b.bird_legs(0.04, -0.01, 0.15, 0.009)


def build_turkey(b):
    b.spine((0, 0, 0.40), (0, -0.20, 0.50), (0, -0.32, 0.78), (0, -0.44, 0.78), (0, 0.24, 0.48), (0, 0.32, 0.86))
    b.tube("turkey_body", [((0, 0.28, 0.48), 0.06, 0.08), ((0, 0.17, 0.44), 0.16, 0.17), ((0, -0.02, 0.40), 0.20, 0.20),
                           ((0, -0.18, 0.44), 0.14, 0.16), ((0, -0.26, 0.50), 0.07, 0.09)], "Body", 10)
    for i in range(9):    # cola en abanico
        a = math.radians(-80 + 20 * i)
        dx, dz = math.sin(a), math.cos(a)
        b.tube("turkey_crest" if i % 2 else "turkey_body",
               [((dx * 0.05, 0.24, 0.48 + dz * 0.05), 0.03, 0.012), ((dx * 0.26, 0.30, 0.48 + dz * 0.26), 0.055, 0.012),
                ((dx * 0.38, 0.32, 0.48 + dz * 0.38), 0.035, 0.008)], "Tail", 4)
    b.tube("turkey_head", [((0, -0.20, 0.50), 0.07, 0.08), ((0, -0.31, 0.66), 0.035, 0.035),
                           ((0, -0.32, 0.78), 0.03, 0.03)], ["Body", "Neck", ("Neck", "Head")])
    b.blob("turkey_head", (0, -0.34, 0.80), (0.075, 0.11, 0.08), "Head")
    b.tube("bird_leg", [((0, -0.38, 0.80), 0.018, 0.018), ((0, -0.44, 0.78), 0.004, 0.004)], "Head", 5)
    b.blob("turkey_wattle", (0, -0.36, 0.72), (0.03, 0.035, 0.13), "Head")
    b.eyes(0.035, -0.36, 0.815, 0.015)
    add_wings(b, "turkey_crest", 0.185, (0, 0.03, 0.42), (0.06, 0.36, 0.20))
    b.bird_legs(0.08, 0.0, 0.28, 0.014)


def build_duck(b):
    b.spine((0, 0, 0.16), (0, -0.12, 0.19), (0, -0.17, 0.33), (0, -0.295, 0.326), (0, 0.13, 0.19), (0, 0.24, 0.24))
    b.tube("duck_body", [((0, 0.24, 0.24), 0.02, 0.015), ((0, 0.16, 0.19), 0.07, 0.055), ((0, 0.02, 0.16), 0.10, 0.085),
                         ((0, -0.12, 0.17), 0.08, 0.075), ((0, -0.18, 0.19), 0.035, 0.04)],
           ["Tail", ("Body", "Tail"), "Body", "Body", "Body"])
    b.tube("duck_muzzle", [((0, -0.12, 0.19), 0.05, 0.055), ((0, -0.17, 0.28), 0.028, 0.03),
                           ((0, -0.17, 0.33), 0.028, 0.03)], ["Body", "Neck", ("Neck", "Head")])
    b.blob("duck_muzzle", (0, -0.185, 0.345), (0.07, 0.10, 0.075), "Head")
    b.tube("duck_bill", [((0, -0.225, 0.340), 0.022, 0.016), ((0, -0.265, 0.328), 0.024, 0.008),
                         ((0, -0.295, 0.326), 0.016, 0.005)], "Head", 6)
    b.eyes(0.031, -0.20, 0.36, 0.013)
    add_wings(b, "duck_wing", 0.09, (0, 0.05, 0.18), (0.035, 0.26, 0.11))
    b.bird_legs(0.045, 0.0, 0.10, 0.009)


# ============================================================================
# Animación
# ============================================================================
# Cada función devuelve {hueso: (cabeceo, giro, balanceo)} en grados respecto a la
# pose de reposo. Cabeceo positivo: morro hacia abajo, o pata hacia atrás.

def hold(t, start, full, release, end):
    """Curva suave 0 -> 1 -> 0."""
    def smooth(x):
        x = min(max(x, 0.0), 1.0)
        return x * x * (3 - 2 * x)
    return smooth((t - start) / (full - start)) * (1 - smooth((t - release) / (end - release)))


def step(t, swing, bend):
    """Ángulos de una pata: avanza doblada y retrocede estirada."""
    p = (t % 1.0) * 2 * math.pi
    return swing * math.cos(p), bend * max(0.0, math.sin(p))


def quadruped_pose(anim, t, graze):
    wave = math.sin(2 * math.pi * t)
    pose = {}
    if anim == "walk":
        for name, phase in (("BackL", 0.0), ("FrontL", 0.25), ("BackR", 0.5), ("FrontR", 0.75)):
            up, low = step(t + phase, WALK_SWING["quadruped"], 38)
            pose[f"{name[:-1]}Up{name[-1]}"] = (up, 0, 0)
            pose[f"{name[:-1]}Low{name[-1]}"] = (low, 0, 0)
        nod = math.sin(4 * math.pi * t)
        pose["Body"] = (0.6 * nod, 0, 1.2 * wave)
        pose["Neck"] = (3 * nod, 0, 0)
        pose["Head"] = (-2 * nod, 0, 0)
        pose["Tail"] = (0, 0, 8 * wave)
    elif anim == 0:      # mirar a los lados
        look = hold(t, 0.08, 0.2, 0.36, 0.46) - hold(t, 0.52, 0.64, 0.8, 0.92)
        pose["Neck"] = (0, 18 * look, 0)
        pose["Head"] = (0, 14 * look, 0)
        pose["Tail"] = (0, 0, 14 * math.sin(4 * math.pi * t))
    elif anim == 1:      # pastar
        down = hold(t, 0.05, 0.28, 0.75, 0.95)
        chew = down * math.sin(12 * math.pi * t)
        pose["Neck"] = (graze * down, 0, 0)
        pose["Head"] = (3 * chew, 4 * down * math.sin(4 * math.pi * t), 0)
        pose["Tail"] = (0, 0, 10 * wave)
    else:                # sacudir la cabeza y espantar moscas con la cola
        shake = hold(t, 0.1, 0.2, 0.35, 0.45)
        pose["Neck"] = (-6 * shake, 0, 0)
        pose["Head"] = (0, 0, 14 * shake * math.sin(16 * math.pi * t))
        pose["Tail"] = (0, 0, 28 * hold(t, 0.45, 0.55, 0.85, 0.95) * math.sin(12 * math.pi * t))
    return pose


def bird_pose(anim, t, graze):
    body_dip, neck_dip = graze
    wave = math.sin(2 * math.pi * t)
    pose = {}
    if anim == "walk":
        for side, phase in (("L", 0.0), ("R", 0.5)):
            up, low = step(t + phase, WALK_SWING["bird"], 45)
            pose[f"Up{side}"] = (up, 0, 0)
            pose[f"Low{side}"] = (low, 0, 0)
            pose[f"Foot{side}"] = (-(up + low), 0, 0)
        nod = math.sin(4 * math.pi * t)
        pose["Body"] = (0, 0, 4 * wave)
        pose["Neck"] = (9 * nod, 0, 0)
        pose["Head"] = (-9 * nod, 0, 0)
        pose["Tail"] = (0, 5 * wave, 0)
    elif anim == 0:      # mirar a los lados
        look = hold(t, 0.06, 0.12, 0.36, 0.42) - hold(t, 0.5, 0.56, 0.8, 0.86)
        pose["Neck"] = (0, 12 * look, 0)
        pose["Head"] = (0, 32 * look, 0)
    elif anim == 1:      # picotear
        down = hold(t, 0.05, 0.2, 0.8, 0.95)
        peck = down * (0.5 - 0.5 * math.cos(12 * math.pi * t))
        pose["Body"] = (body_dip * down, 0, 0)
        pose["Neck"] = (neck_dip * (0.75 * down + 0.25 * peck), 0, 0)
    else:                # aletear
        flap = hold(t, 0.15, 0.25, 0.6, 0.7) * (0.5 - 0.5 * math.cos(16 * math.pi * t))
        pose["WingL"] = (0, 0, 60 * flap)
        pose["WingR"] = (0, 0, -60 * flap)
        pose["Neck"] = (-8 * hold(t, 0.12, 0.25, 0.6, 0.72), 0, 0)
        pose["Tail"] = (0, 10 * hold(t, 0.65, 0.72, 0.85, 0.95) * math.sin(16 * math.pi * t), 0)
    return pose


def pose_at(frame, pose_func, graze):
    for anim, (start, end) in (("walk", WALK), (0, IDLES[0]), (1, IDLES[1]), (2, IDLES[2])):
        if start <= frame <= end:
            return pose_func(anim, (frame - start) / (end - start), graze)
    return {}


def walk_distance(rig):
    """Metros que avanza el animal en un ciclo de caminar sin que patinen las patas."""
    if "FrontUpL" in rig.data.bones:
        hip, swing = "FrontUpL", WALK_SWING["quadruped"]
    else:
        hip, swing = "UpL", WALK_SWING["bird"]
    return 4 * rig.data.bones[hip].head_local.z * math.sin(math.radians(swing))


def animate(rig, pose_func, graze):
    # Banished mueve al animal según lo que avanza el nodo «root» durante Walk. Si
    # root no se desplaza, el animal se queda clavado en el sitio.
    distance = walk_distance(rig)
    for frame in range(LAST_FRAME + 1):
        progress = (frame - WALK[0]) / (WALK[1] - WALK[0])
        walking = WALK[0] - 4 <= frame <= WALK[1] + 4
        rig.location.x = distance * progress if walking else 0.0
        rig.keyframe_insert("location", frame=frame)

    rest = {bone.name: bone.matrix_local.to_3x3() for bone in rig.data.bones}
    for pose_bone in rig.pose.bones:
        pose_bone.rotation_mode = "QUATERNION"
    for frame in range(LAST_FRAME + 1):
        pose = pose_at(frame, pose_func, graze)
        for pose_bone in rig.pose.bones:
            pitch, yaw, roll = (math.radians(a) for a in pose.get(pose_bone.name, (0, 0, 0)))
            turn = (Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(pitch, 3, "Y")
                    @ Matrix.Rotation(roll, 3, "X"))
            base = rest[pose_bone.name]
            pose_bone.rotation_quaternion = (base.inverted() @ turn @ base).to_quaternion()
            pose_bone.keyframe_insert("rotation_quaternion", frame=frame)


# ============================================================================
# Archivos
# ============================================================================

def save_image(name, path, size, cells):
    """Guardar un PNG con una cuadrícula de colores planos."""
    image = bpy.data.images.new(name, size, size, alpha=True)
    grid = math.isqrt(len(cells))
    pixels = []
    for y in range(size):
        for x in range(size):
            pixels.extend((*cells[(y * grid // size) * grid + x * grid // size], 1.0))
    image.pixels = pixels
    image.filepath_raw = path
    image.file_format = "PNG"
    image.save()
    return image


def create_material(name, image):
    mat = bpy.data.materials.new(name)    # Banished busca MaterialInstance/<name>.rsc
    if mat.node_tree is None:
        mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.9
    texture = nodes.new("ShaderNodeTexImage")
    texture.image = image
    mat.node_tree.links.new(texture.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def create_objects(name, builder, material):
    """Crear la malla y su esqueleto, ya girados hacia +X."""
    bm = builder.bm
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    offset = Vector((0, 0, -min(v.co.z for v in bm.verts)))
    for vert in bm.verts:
        vert.co = TO_GAME @ (vert.co + offset)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material)
    body = bpy.data.objects.new(name, mesh)
    for group in builder.groups:
        body.vertex_groups.new(name=group)

    # El motor localiza el modelo por el nombre «root» (_subObject en *Mesh.rsc).
    rig = bpy.data.objects.new("root", bpy.data.armatures.new("root"))
    for obj in (body, rig):
        bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for bone_name, (head, tail, parent) in builder.bones.items():
        bone = rig.data.edit_bones.new(bone_name)
        lift = Vector() if bone_name == "RootBone" else offset
        bone.head, bone.tail = TO_GAME @ (head + lift), TO_GAME @ (tail + lift)
        if parent:
            bone.parent = rig.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    body.modifiers.new("Armature", "ARMATURE").object = rig
    return body, rig


def export_fbx(path, objects):
    for obj in bpy.context.view_layer.objects:
        obj.select_set(obj in objects)
    bpy.ops.export_scene.fbx(
        filepath=path,
        use_selection=True,
        object_types={"ARMATURE", "MESH"},
        # Números del FBX en metros, igual que los BA_*.fbx que ya tenía el mod.
        apply_scale_options="FBX_SCALE_UNITS",
        axis_forward="-Z",
        axis_up="Y",
        mesh_smooth_type="FACE",
        add_leaf_bones=False,
        bake_anim=True,
        bake_anim_use_all_bones=True,
        bake_anim_use_nla_strips=False,
        bake_anim_use_all_actions=False,
        bake_anim_simplify_factor=0.0,
        path_mode="STRIP",
    )


def render_icons(body, singular, plural):
    """Dibujar los iconos de la interfaz: vista lateral, mirando a la derecha."""
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 64
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("World")
    if scene.world.node_tree is None:
        scene.world.use_nodes = True
    background = next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND")
    background.inputs["Color"].default_value = (1, 1, 1, 1)
    background.inputs["Strength"].default_value = 0.9

    corners = [Vector(c) for c in body.bound_box]
    low = Vector([min(c[i] for c in corners) for i in range(3)])
    high = Vector([max(c[i] for c in corners) for i in range(3)])
    camera = bpy.data.objects.new("IconCamera", bpy.data.cameras.new("IconCamera"))
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = max(high.x - low.x, high.z - low.z) * 1.04
    camera.location = ((low.x + high.x) / 2, -10, (low.z + high.z) / 2)
    camera.rotation_euler = (math.pi / 2, 0, 0)
    sun = bpy.data.objects.new("IconSun", bpy.data.lights.new("IconSun", "SUN"))
    sun.data.energy = 3
    sun.rotation_euler = (math.radians(45), 0, math.radians(25))
    for obj in (camera, sun):
        scene.collection.objects.link(obj)
    scene.camera = camera

    for filename, size in ((singular, 32), (plural, 32), (plural + "Small", 16)):
        scene.render.resolution_x = scene.render.resolution_y = size
        scene.render.filepath = os.path.join(SPRITES, filename + ".png")
        bpy.ops.render.render(write_still=True)


# (nombre del archivo, constructor, animación, inclinación al comer, iconos)
ANIMALS = [
    ("BA_Cow1", build_cow, quadruped_pose, 65, None),
    ("BA_Goat1", build_goat, quadruped_pose, 85, ("Goat", "Goats")),
    ("BA_FarmHorse1", build_horse, quadruped_pose, 85, ("Horse", "Horses")),
    ("BA_WildPig1", build_pig, quadruped_pose, 40, None),
    ("BA_Chicken1", build_chicken, bird_pose, (35, 75), None),
    ("BA_Turkey1", build_turkey, bird_pose, (30, 79), ("Turkey", "Turkeys")),
    ("BA_Duck1", build_duck, bird_pose, (20, 53), ("Duck", "Ducks")),
]


def main():
    if not bpy.app.background:
        raise RuntimeError("Ejecuta este script con: blender -b --python tools/generar_modelos.py")
    for name, build, pose_func, graze, icons in ANIMALS:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.preferences.addon_enable(module="cycles")
        scene = bpy.context.scene
        scene.render.fps = FPS
        scene.frame_start, scene.frame_end = 0, LAST_FRAME

        builder = Builder()
        build(builder)
        cells = [PALETTE[c] for c in builder.colors]
        cells += [cells[0]] * (GRID * GRID - len(cells))
        image = save_image(name, os.path.join(MATERIALS, name + ".png"), GRID * CELL_PX, cells)
        save_image(name + "AO", os.path.join(MATERIALS, name + "AO.png"), 32, [(1.0, 1.0, 1.0)])

        body, rig = create_objects(name, builder, create_material(name, image))
        animate(rig, pose_func, graze)
        scene.frame_set(0)
        export_fbx(os.path.join(MODELS, name + ".fbx"), (body, rig))
        if icons:
            render_icons(body, *icons)
        print(f"{name}.fbx creado: {len(rig.data.bones)} huesos")


if __name__ == "__main__":
    main()
