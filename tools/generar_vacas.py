# -*- coding: utf-8 -*-
"""
Genera 5 prototipos de vacas y toros para Banished, cada uno con 4 niveles de
polígonos, y los exporta a FBX con textura, esqueleto y animaciones.

Uso, desde una terminal:
    blender -b --python generar_vacas.py

Opciones (después de «--»):
    --salida CARPETA     dónde escribir (por defecto «vacas_prototipos» junto al script)
    --solo P1,P4         generar solo algunos modelos
    --niveles Low,High   generar solo algunos niveles
    --blend              guardar además un .blend por modelo con todos sus niveles
    --mod CARPETA        escribir directamente en BetterAnimalsMod: un FBX por modelo
                         con los 4 niveles dentro (los usa _detailLevel) y sus texturas

También se puede abrir en la pestaña Scripting de Blender y pulsar «Run Script»;
en ese caso se vacía la escena abierta, así que hazlo en un archivo nuevo.

Convenciones del mod: 1 unidad = 1 m, Z arriba en Blender (Y arriba en el FBX),
el animal mira a +X y pisa en Z = 0. El armature se llama «root». Animaciones a
24 fps: Walk 10-42, Idle0 50-130, Idle1 140-220 (pastar), Idle2 230-310.
"""

import argparse
import math
import os
import struct
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

TEX = 1024               # lado de la textura de color
AO_TEX = 256             # lado de la textura de oclusión ambiental
K = 12                   # lados del tronco (6 por costado)

# Cada nivel: anillos que conserva, subdivisiones del cuerpo y detalle de las piezas.
LEVELS = {
    "Low":   dict(body=(0, 1, 2, 3, 5, 6, 7, 8, 9, 11, 13, 14, 16, 17), legs=(0, 1, 3, 4, 5, 8), sub=0, d=0),
    "Mid":   dict(body=tuple(range(18)), legs=tuple(range(9)), sub=0, d=1),
    "High":  dict(body=tuple(range(18)), legs=tuple(range(9)), sub=1, d=2),
    "Ultra": dict(body=tuple(range(18)), legs=tuple(range(9)), sub=2, d=3),
}

# Reparto de la textura: nombre -> (u0, v0, u1, v1). Sin solapes, para que sirva
# también como segundo canal UV (oclusión ambiental).
ATLAS = {
    "sideL": (0.0, 0.64, 1.0, 1.0), "sideR": (0.0, 0.28, 1.0, 0.64),
    "leg0": (0.0, 0.0, 0.125, 0.28), "leg1": (0.125, 0.0, 0.25, 0.28),
    "leg2": (0.25, 0.0, 0.375, 0.28), "leg3": (0.375, 0.0, 0.5, 0.28),
    "tail": (0.5, 0.0, 0.565, 0.28), "rump": (0.565, 0.14, 0.685, 0.28), "nose": (0.565, 0.0, 0.685, 0.14),
    "ear": (0.685, 0.14, 0.805, 0.28), "horn": (0.685, 0.0, 0.805, 0.14),
    "udder": (0.805, 0.12, 0.935, 0.28), "hoof": (0.805, 0.0, 0.935, 0.12),
    "eye": (0.935, 0.19, 1.0, 0.28), "metal": (0.935, 0.09, 1.0, 0.19), "teat": (0.935, 0.0, 1.0, 0.09),
}
PARTS = list(ATLAS)
PAD = 0.005


def atlas(part, s, t):
    u0, v0, u1, v1 = ATLAS[part]
    return (u0 + PAD + (u1 - u0 - 2 * PAD) * s, v0 + PAD + (v1 - v0 - 2 * PAD) * t)


# ============================================================================
# Definición de los modelos
# ============================================================================
# Anillo del cuerpo: (punto superior xz, punto inferior xz, semiancho,
#                     redondez, altura del ancho máximo, estrechamiento inferior)
# Redondez 2 = elipse, 3 = más cuadrado. Altura > 1 sube el punto más ancho.

COW_BODY = [
    ((-0.865, 1.27), (-0.84, 0.90), 0.150, 2.6, 1.10, 0.0),     # 0 grupa
    ((-0.79, 1.375), (-0.76, 0.76), 0.235, 2.7, 1.10, 0.0),
    ((-0.59, 1.415), (-0.57, 0.70), 0.280, 2.7, 1.15, 0.0),
    ((-0.36, 1.415), (-0.34, 0.66), 0.300, 2.6, 1.10, 0.0),     # 3 caderas
    ((-0.10, 1.395), (-0.10, 0.60), 0.325, 2.3, 0.95, 0.0),
    ((0.14, 1.39), (0.12, 0.585), 0.330, 2.2, 0.92, 0.0),       # 5 barriga
    ((0.32, 1.405), (0.29, 0.615), 0.290, 2.2, 0.92, 0.0),
    ((0.47, 1.435), (0.46, 0.63), 0.255, 2.2, 0.88, 0.0),       # 7 cruz
    ((0.62, 1.435), (0.64, 0.64), 0.220, 2.1, 0.90, 0.0),
    ((0.77, 1.44), (0.82, 0.76), 0.165, 2.0, 0.90, 0.1),        # 9 pecho
    ((0.93, 1.485), (0.985, 1.00), 0.118, 2.0, 0.95, 0.2),
    ((1.085, 1.565), (1.13, 1.185), 0.100, 2.1, 1.00, 0.2),     # 11 garganta
    ((1.195, 1.655), (1.235, 1.265), 0.122, 2.5, 1.25, 0.25),   # 12 nuca
    ((1.315, 1.625), (1.335, 1.250), 0.128, 2.6, 1.45, 0.30),   # 13 ojos
    ((1.420, 1.560), (1.415, 1.215), 0.103, 2.5, 1.25, 0.20),
    ((1.510, 1.478), (1.490, 1.185), 0.086, 2.5, 1.05, 0.05),
    ((1.585, 1.425), (1.550, 1.165), 0.097, 2.6, 1.00, 0.0),
    ((1.632, 1.378), (1.596, 1.185), 0.086, 2.5, 1.00, 0.0),    # 17 morro
]
# Anillo de pata: (x, y, z, semilargo, semiancho). El primero lo da el tronco.
COW_HIND = [(-0.565, 0.195, 0.800, 0.190, 0.095), (-0.605, 0.195, 0.675, 0.130, 0.072),
            (-0.665, 0.190, 0.565, 0.085, 0.052), (-0.700, 0.185, 0.475, 0.070, 0.046),
            (-0.685, 0.185, 0.365, 0.046, 0.037), (-0.665, 0.185, 0.210, 0.043, 0.036),
            (-0.650, 0.185, 0.130, 0.053, 0.046), (-0.630, 0.185, 0.075, 0.048, 0.046)]
COW_FRONT = [(0.470, 0.180, 0.770, 0.130, 0.080), (0.475, 0.175, 0.650, 0.090, 0.064),
             (0.480, 0.170, 0.530, 0.063, 0.053), (0.485, 0.170, 0.425, 0.061, 0.054),
             (0.475, 0.170, 0.345, 0.044, 0.041), (0.473, 0.170, 0.210, 0.039, 0.037),
             (0.478, 0.170, 0.130, 0.050, 0.046), (0.495, 0.170, 0.075, 0.047, 0.046)]

BULL_BODY = [
    ((-0.845, 1.20), (-0.82, 0.88), 0.160, 2.5, 1.05, 0.0),
    ((-0.775, 1.31), (-0.745, 0.75), 0.255, 2.6, 1.05, 0.0),
    ((-0.58, 1.355), (-0.56, 0.72), 0.300, 2.5, 1.05, 0.0),
    ((-0.36, 1.350), (-0.34, 0.72), 0.300, 2.4, 1.05, 0.0),
    ((-0.10, 1.350), (-0.10, 0.665), 0.310, 2.2, 0.98, 0.0),
    ((0.14, 1.410), (0.12, 0.63), 0.330, 2.2, 0.95, 0.0),
    ((0.32, 1.490), (0.29, 0.625), 0.325, 2.2, 0.88, 0.0),
    ((0.47, 1.565), (0.46, 0.62), 0.310, 2.1, 0.82, 0.0),
    ((0.63, 1.610), (0.66, 0.60), 0.280, 2.0, 0.82, 0.0),
    ((0.79, 1.625), (0.86, 0.70), 0.225, 2.0, 0.85, 0.1),
    ((0.94, 1.640), (1.015, 0.93), 0.180, 2.1, 0.92, 0.25),
    ((1.085, 1.655), (1.145, 1.115), 0.150, 2.2, 1.00, 0.3),
    ((1.205, 1.685), (1.250, 1.225), 0.145, 2.6, 1.20, 0.25),
    ((1.330, 1.645), (1.350, 1.225), 0.150, 2.7, 1.40, 0.30),
    ((1.430, 1.570), (1.425, 1.195), 0.120, 2.6, 1.25, 0.20),
    ((1.515, 1.490), (1.495, 1.165), 0.102, 2.6, 1.05, 0.05),
    ((1.590, 1.430), (1.555, 1.145), 0.112, 2.7, 1.00, 0.0),
    ((1.638, 1.380), (1.602, 1.168), 0.098, 2.6, 1.00, 0.0),
]
BULL_HIND = [(-0.560, 0.205, 0.810, 0.195, 0.115), (-0.600, 0.205, 0.680, 0.145, 0.088),
             (-0.660, 0.200, 0.565, 0.092, 0.062), (-0.695, 0.195, 0.470, 0.076, 0.054),
             (-0.680, 0.195, 0.360, 0.054, 0.045), (-0.660, 0.195, 0.210, 0.051, 0.044),
             (-0.645, 0.195, 0.130, 0.062, 0.055), (-0.625, 0.195, 0.075, 0.056, 0.054)]
BULL_FRONT = [(0.475, 0.215, 0.780, 0.160, 0.105), (0.480, 0.205, 0.655, 0.112, 0.084),
              (0.485, 0.198, 0.530, 0.078, 0.068), (0.490, 0.195, 0.420, 0.070, 0.063),
              (0.480, 0.195, 0.340, 0.054, 0.050), (0.478, 0.195, 0.210, 0.049, 0.046),
              (0.483, 0.195, 0.130, 0.060, 0.055), (0.500, 0.195, 0.075, 0.056, 0.054)]

# Relieve: (inicio, fin, radio, altura). Se refleja en ambos costados; altura negativa = hueco.
COW_BUMPS = [
    ((-0.36, 0.26, 1.35), (-0.30, 0.27, 1.32), 0.060, 0.030),   # punta de la cadera
    ((-0.83, 0.11, 1.24), (-0.80, 0.14, 1.22), 0.055, 0.022),   # isquion
    ((-0.20, 0.33, 1.20), (-0.12, 0.34, 1.12), 0.110, -0.028),  # ijar
    ((-0.62, 0.28, 1.16), (-0.52, 0.30, 0.92), 0.110, 0.022),   # muslo
    ((-0.36, 0.28, 0.84), (-0.42, 0.26, 0.76), 0.060, 0.018),   # babilla
    ((0.44, 0.20, 1.36), (0.62, 0.24, 1.02), 0.055, 0.018),     # escápula
    ((0.64, 0.22, 1.00), (0.52, 0.25, 0.86), 0.075, 0.022),     # hombro
    ((0.28, 0.30, 1.22), (0.26, 0.30, 0.90), 0.055, -0.012),    # detrás del hombro
    ((1.30, 0.12, 1.555), (1.36, 0.11, 1.53), 0.030, 0.014),    # arco del ojo
    ((1.27, 0.11, 1.36), (1.37, 0.09, 1.31), 0.050, 0.010),     # quijada
    ((1.42, 0.09, 1.42), (1.52, 0.08, 1.34), 0.030, -0.006),    # cara
    ((-0.735, 0.185, 0.505), (-0.75, 0.185, 0.48), 0.030, 0.010),
]
BULL_BUMPS = [
    ((-0.34, 0.26, 1.27), (-0.28, 0.28, 1.24), 0.070, 0.016),
    ((-0.74, 0.24, 1.12), (-0.62, 0.29, 0.90), 0.120, 0.034),
    ((-0.46, 0.29, 1.18), (-0.44, 0.29, 0.88), 0.080, 0.022),
    ((-0.56, 0.31, 1.16), (-0.55, 0.30, 0.84), 0.030, -0.010),
    ((-0.20, 0.32, 1.12), (-0.14, 0.32, 0.92), 0.090, -0.022),
    ((0.40, 0.24, 1.42), (0.58, 0.31, 1.08), 0.085, 0.030),
    ((0.68, 0.26, 1.02), (0.50, 0.32, 0.86), 0.090, 0.036),
    ((0.25, 0.33, 1.26), (0.27, 0.33, 0.90), 0.055, -0.018),
    ((0.76, 0.22, 1.32), (1.06, 0.15, 1.46), 0.070, 0.018),
    ((0.80, 0.21, 1.14), (1.08, 0.13, 1.30), 0.045, -0.012),
    ((1.315, 0.14, 1.575), (1.38, 0.13, 1.545), 0.032, 0.016),
    ((1.28, 0.13, 1.36), (1.39, 0.10, 1.30), 0.055, 0.014),
    ((-0.735, 0.195, 0.500), (-0.75, 0.195, 0.47), 0.032, 0.012),
]
MUSCLE_BUMPS = BULL_BUMPS + [
    ((-0.78, 0.20, 1.10), (-0.72, 0.23, 0.82), 0.045, 0.020),   # semitendinoso
    ((-0.52, 0.31, 1.24), (-0.60, 0.30, 0.96), 0.050, 0.020),   # cuadriceps
    ((-0.30, 0.31, 1.24), (-0.34, 0.31, 0.88), 0.034, -0.016),  # pliegue del ijar
    ((0.56, 0.30, 1.34), (0.50, 0.32, 1.10), 0.045, 0.020),     # deltoides
    ((0.38, 0.32, 1.06), (0.30, 0.33, 0.96), 0.055, 0.020),     # triceps
    ((0.70, 0.27, 1.22), (0.74, 0.26, 0.86), 0.028, -0.014),    # surco del cuello
    ((0.86, 0.20, 1.20), (1.12, 0.12, 1.24), 0.040, 0.014),
    ((0.52, 0.24, 0.72), (0.50, 0.24, 0.58), 0.024, 0.010),
    ((-0.62, 0.26, 0.72), (-0.66, 0.24, 0.60), 0.026, 0.010),
    ((-0.70, 0.27, 1.06), (-0.66, 0.28, 0.86), 0.028, -0.012),
    ((-0.40, 0.24, 1.32), (-0.72, 0.20, 1.28), 0.055, 0.016),
    ((-0.32, 0.20, 1.35), (0.20, 0.17, 1.43), 0.045, 0.012),
    ((0.46, 0.30, 1.16), (0.36, 0.32, 1.00), 0.050, 0.022),
    ((0.52, 0.27, 1.30), (0.64, 0.29, 1.06), 0.022, -0.010),
    ((0.60, 0.29, 0.98), (0.44, 0.32, 0.94), 0.020, -0.010),
    ((0.50, 0.29, 0.76), (0.50, 0.26, 0.64), 0.040, 0.012),
    ((0.72, 0.18, 1.50), (1.02, 0.14, 1.56), 0.040, 0.014),
] + [((0.18 - 0.075 * i, 0.325, 1.10), (0.12 - 0.075 * i, 0.315, 0.86), 0.020, 0.0065) for i in range(5)]


def stretch(rings, bottom=0.0, width=1.0, top=0.0, only=range(18)):
    """Variante de un cuerpo: baja la barriga, ensancha o sube el lomo."""
    out = []
    for i, (t, b, w, p, g, tp) in enumerate(rings):
        if i in only:
            t, b, w = (t[0], t[1] + top), (b[0], b[1] - bottom), w * width
        out.append((t, b, w, p, g, tp))
    return out


def shape_head(rings, dx, dz):
    """Mover la cabeza; el cuello acompaña de forma gradual."""
    out = []
    for i, (t, b, w, p, g, tp) in enumerate(rings):
        f = min(max((i - 8) / 4.0, 0.0), 1.0)
        out.append(((t[0] + dx * f, t[1] + dz * f), (b[0] + dx * f, b[1] + dz * f), w, p, g, tp))
    return out


# Manchas: (x, z, semieje x, semieje z, inclinación en grados) por costado.
SPOTS_1R = [(-0.76, 1.18, 0.13, 0.22, 20), (-0.36, 1.12, 0.20, 0.24, -20), (-0.18, 0.92, 0.10, 0.22, 25),
            (0.05, 1.28, 0.09, 0.07, 10), (0.20, 1.16, 0.12, 0.08, -10), (0.16, 0.83, 0.09, 0.16, -10),
            (0.40, 1.39, 0.14, 0.06, 0), (0.72, 1.30, 0.17, 0.17, -30), (0.98, 1.38, 0.17, 0.19, 20),
            (0.70, 0.78, 0.12, 0.07, 15), (0.36, 0.89, 0.05, 0.03, 0), (-0.82, 0.93, 0.05, 0.08, 0),
            (-0.10, 1.38, 0.06, 0.04, 0)]
SPOTS_1L = [(-0.66, 1.22, 0.17, 0.17, -20), (-0.28, 1.00, 0.16, 0.20, 20), (0.06, 1.18, 0.15, 0.15, 0),
            (0.24, 0.80, 0.10, 0.10, 0), (0.46, 1.32, 0.12, 0.12, 0), (0.78, 1.18, 0.16, 0.20, 20),
            (1.00, 1.38, 0.16, 0.18, 0), (-0.80, 0.95, 0.06, 0.10, 0), (-0.32, 1.38, 0.10, 0.05, 0)]
SPOTS_2L = [(0.70, 1.08, 0.24, 0.38, -18), (0.98, 1.36, 0.17, 0.26, 0), (0.12, 1.20, 0.26, 0.17, -20),
            (-0.10, 0.96, 0.18, 0.20, 20), (0.10, 1.37, 0.24, 0.06, 0), (-0.40, 1.23, 0.08, 0.06, 0),
            (-0.60, 1.02, 0.09, 0.15, 15), (-0.80, 1.22, 0.10, 0.17, 0), (-0.45, 1.41, 0.12, 0.04, 0),
            (0.36, 0.90, 0.03, 0.04, 0)]
SPOTS_2R = [(0.78, 1.14, 0.22, 0.32, 0), (1.00, 1.36, 0.17, 0.26, 0), (0.22, 1.10, 0.18, 0.28, 15),
            (-0.22, 1.22, 0.20, 0.16, 10), (-0.66, 1.14, 0.16, 0.22, -15), (-0.30, 0.86, 0.09, 0.07, 0)]
SPOTS_3L = [(0.76, 1.08, 0.25, 0.36, 10), (1.00, 1.36, 0.17, 0.26, 0), (0.30, 1.14, 0.13, 0.32, 14),
            (-0.10, 0.96, 0.14, 0.27, 22), (-0.22, 1.30, 0.17, 0.09, -14), (-0.66, 1.18, 0.15, 0.30, 12),
            (-0.34, 0.98, 0.035, 0.05, 0), (0.12, 0.80, 0.04, 0.04, 0), (-0.82, 1.05, 0.03, 0.04, 0),
            (-0.55, 1.40, 0.20, 0.04, 0)]
SPOTS_3R = [(0.74, 1.14, 0.24, 0.32, 0), (1.00, 1.36, 0.17, 0.26, 0), (0.20, 1.06, 0.20, 0.26, -15),
            (-0.26, 1.18, 0.16, 0.24, 15), (-0.70, 1.20, 0.15, 0.20, 0), (-0.02, 0.78, 0.05, 0.04, 0)]

WHITE, CREAM = (0.84, 0.80, 0.73), (0.80, 0.71, 0.56)
PINK = (0.80, 0.52, 0.46)

MODELS = {
    "P1": dict(
        title="Vaca pinta roja (Model 1)", kind="cow",
        body=shape_head(COW_BODY, 0.0, 0.01), hind=COW_HIND, front=COW_FRONT, muscle=1.25, bumps=COW_BUMPS,
        coat=(0.17, 0.058, 0.026), base=WHITE, spots=(SPOTS_1L, SPOTS_1R), edge=0.10,
        muzzle=PINK, hoof=(0.10, 0.075, 0.06), ear_len=0.20, ear_droop=-0.02,
        horns=[(0.0, 0.0, 0.0, 0.021), (0.004, 0.028, 0.020, 0.018), (0.012, 0.046, 0.050, 0.006)],
        horn=((0.42, 0.30, 0.20), (0.70, 0.58, 0.42)), tuft=(0.80, 0.74, 0.66), udder=1.0, graze=(58, 50, -44)),
    "P2": dict(
        title="Vaca roja y blanca robusta (Model 2)", kind="cow",
        body=stretch(COW_BODY, 0.035, 1.07, 0.02, range(0, 10)), hind=COW_HIND, front=COW_FRONT, muscle=1.15, bumps=COW_BUMPS,
        coat=(0.42, 0.155, 0.052), base=WHITE, spots=(SPOTS_2L, SPOTS_2R), edge=0.06,
        muzzle=PINK, hoof=(0.36, 0.31, 0.26), ear_len=0.23, ear_droop=-0.03,
        horns=None, tuft=(0.82, 0.76, 0.66), udder=1.0, graze=(58, 50, -44)),
    "P3": dict(
        title="Vaca Holstein (Model 3)", kind="cow",
        body=shape_head(stretch(COW_BODY, 0.015, 0.97, 0.0, range(0, 10)), 0.01, -0.03),
        hind=COW_HIND, front=COW_FRONT, muscle=1.6, bumps=COW_BUMPS,
        coat=(0.017, 0.016, 0.017), base=WHITE, spots=(SPOTS_3L, SPOTS_3R), edge=0.06,
        muzzle=PINK, muzzle_spots=True, hoof=(0.36, 0.32, 0.28), ear_len=0.22, ear_droop=-0.02,
        horns=None, tuft=(0.80, 0.77, 0.72), udder=1.18, graze=(58, 50, -44)),
    "P4": dict(
        title="Toro negro con cadena (Model 4)", kind="bull",
        body=BULL_BODY, hind=BULL_HIND, front=BULL_FRONT, muscle=1.35, bumps=BULL_BUMPS,
        coat=(0.012, 0.0115, 0.013), base=WHITE, spots=None, edge=0.05,
        muzzle=(0.13, 0.12, 0.12), hoof=(0.27, 0.23, 0.19), ear_len=0.17, ear_droop=-0.03,
        horns=[(0.0, 0.0, 0.0, 0.045), (0.0, 0.075, 0.015, 0.041), (0.035, 0.155, 0.050, 0.033),
               (0.075, 0.195, 0.125, 0.022), (0.085, 0.200, 0.205, 0.006)],
        horn=((0.42, 0.37, 0.30), (0.05, 0.045, 0.04)), tuft=None, chain=True, udder=0, graze=(54, 46, -44)),
    "P5": dict(
        title="Toro bravo musculoso (Model 5)", kind="bull",
        body=shape_head(stretch(BULL_BODY, 0.0, 1.06, 0.0, range(0, 10)), 0.0, -0.08),
        hind=[(x, y * 1.03, z, a * 1.07, b * 1.09) for x, y, z, a, b in BULL_HIND],
        front=[(x, y * 1.03, z, a * 1.05, b * 1.08) for x, y, z, a, b in BULL_FRONT], muscle=1.9, bumps=MUSCLE_BUMPS,
        coat=(0.20, 0.075, 0.046), base=(0.20, 0.075, 0.046), spots=None, edge=0.0,
        muzzle=(0.25, 0.115, 0.085), hoof=(0.15, 0.085, 0.065), ear_len=0.16, ear_droop=-0.05,
        horns=[(0.0, 0.0, 0.0, 0.046), (0.01, 0.10, -0.005, 0.043), (0.07, 0.205, -0.005, 0.036),
               (0.175, 0.255, 0.045, 0.027), (0.255, 0.255, 0.130, 0.007)],
        horn=((0.74, 0.62, 0.50), (0.62, 0.50, 0.40)), tuft=None, udder=0, graze=(54, 46, -44)),
}


# ============================================================================
# Cuerpo: jaula de cuadriláteros soldada (tronco, cuello, cabeza y patas)
# ============================================================================

LEG_NAMES = ("BackL", "BackR", "FrontL", "FrontR")
HOLES = {"Back": 1, "Front": 6}      # primer anillo del hueco de cada pata (ocupa 2 tramos)
BODY_WEIGHTS = {9: {"Body": 0.7, "Neck": 0.3}, 10: {"Neck": 1.0}, 11: {"Neck": 0.4, "Neck2": 0.6},
                12: {"Neck2": 0.35, "Head": 0.65}}


def ring_points(ring):
    (tx, tz), (bx, bz), width, power, gamma, taper = ring
    pts = []
    for k in range(K):
        c, s = math.cos(2 * math.pi * k / K), math.sin(2 * math.pi * k / K)
        h = math.copysign(abs(c) ** (2 / power), c)
        t = ((1 - h) / 2) ** gamma
        y = math.copysign(abs(s) ** (2 / power), s) * width * (1 - taper * t)
        pts.append((tx + (bx - tx) * t, 0.0 if k in (0, 6) else y, tz + (bz - tz) * t))
    return pts


class Cage:
    """Malla base. Los vértices se identifican por clave para poder quitar anillos."""

    def __init__(self, cfg):
        self.cfg = cfg
        self.pos, self.weight = {}, {}
        body = cfg["body"]
        for i, ring in enumerate(body):
            for k, p in enumerate(ring_points(ring)):
                self.pos["b", i, k] = p
                self.weight["b", i, k] = BODY_WEIGHTS.get(i, {"Body": 1.0} if i < 9 else {"Head": 1.0})
        for end, i, out in (("rump", 0, -0.03), ("nose", len(body) - 1, 0.026)):
            for j in range(1, 6):
                a, b = self.pos["b", i, j], self.pos["b", i, K - j]
                bulge = out * math.sin(math.pi * j / 6)
                self.pos[end, j] = ((a[0] + b[0]) / 2 + bulge, 0.0, (a[2] + b[2]) / 2)
                self.weight[end, j] = {"Body": 1.0} if end == "rump" else {"Head": 1.0}
        angles = [135, 90, 45, 0, -45, -90, -135, 180]
        for n, name in enumerate(LEG_NAMES):
            sign = 1 if name[-1] == "L" else -1
            up, low = name[:-1] + "Up" + name[-1], name[:-1] + "Low" + name[-1]
            table = [{up: 0.8, "Body": 0.2}, {up: 1.0}, {up: 0.85, low: 0.15}, {up: 0.5, low: 0.5}] + [{low: 1.0}] * 4
            rings = cfg["hind"] if name.startswith("Back") else cfg["front"]
            for r, (x, y, z, rx, ry) in enumerate(rings, 1):
                tilt = 0.45 if r == 1 else 0.15 if r == 2 else 0.0
                for q, a in enumerate(angles):
                    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
                    self.pos["l", n, r, q] = (x + rx * c, sign * (y + ry * s), z + tilt * ry * s)
                    self.weight["l", n, r, q] = table[r - 1]

    def hole(self, n):
        i = HOLES[LEG_NAMES[n][:-1]]
        side = (lambda k: k) if LEG_NAMES[n][-1] == "L" else (lambda k: K - k)
        return [("b", i, side(3)), ("b", i + 1, side(3)), ("b", i + 2, side(3)), ("b", i + 2, side(4)),
                ("b", i + 2, side(5)), ("b", i + 1, side(5)), ("b", i, side(5)), ("b", i, side(4))]

    def faces(self, body_keep, leg_keep):
        """Lista de (claves, pieza, coordenadas s,t de cada esquina)."""
        out = []
        body = self.cfg["body"]
        # Reparto horizontal: la cabeza recibe más textura que el tronco.
        length = [0.0]
        for i in range(1, len(body)):
            a, b = body[i - 1], body[i]
            mid = lambda r: ((r[0][0] + r[1][0]) / 2, (r[0][1] + r[1][1]) / 2)
            length.append(length[-1] + math.dist(mid(a), mid(b)) * (1.7 if i >= 12 else 1.0))
        s_of = [v / length[-1] for v in length]
        holes = {(HOLES[n[:-1]] + d, k if n[-1] == "L" else K - 1 - k)
                 for n in LEG_NAMES for d in (0, 1) for k in (3, 4)}
        for i0, i1 in zip(body_keep, body_keep[1:]):
            for k in range(K):
                if (i0, k) in holes:
                    continue
                n = (k + 1) % K
                left = k < 6
                t0, t1 = (1 - k / 6, 1 - (k + 1) / 6) if left else ((k - 6) / 6, (k - 5) / 6)
                part = "sideL" if left else "sideR"
                out.append(([("b", i0, k), ("b", i0, n), ("b", i1, n), ("b", i1, k)], part,
                            [(s_of[i0], t0), (s_of[i0], t1), (s_of[i1], t1), (s_of[i1], t0)]))
        for end, i in (("rump", 0), ("nose", len(body) - 1)):
            B = lambda k: ("b", i, k % K)
            quads = [[B(0), B(1), (end, 1), B(-1)], [B(5), B(6), B(7), (end, 5)]]
            for j in range(1, 5):
                quads.append([B(j), B(j + 1), (end, j + 1), (end, j)])
                quads.append([(end, j), (end, j + 1), B(K - j - 1), B(K - j)])
            ring = [self.pos[B(k)] for k in range(K)]
            zmax, zmin = ring[0][2], ring[6][2]
            wide = max(abs(p[1]) for p in ring) * 1.02
            for q in quads:
                if end == "rump":
                    q = q[::-1]
                st = [(0.5 + 0.5 * self.pos[v][1] / wide,
                       min(max((self.pos[v][2] - zmin) / (zmax - zmin), 0), 1)) for v in q]
                out.append((q, end, st))
        for n, name in enumerate(LEG_NAMES):
            get = lambda r, q: self.hole(n)[q % 8] if r == 0 else ("l", n, r, q % 8)
            for r0, r1 in zip(leg_keep, leg_keep[1:]):
                for q in range(8):
                    f = [get(r0, q), get(r1, q), get(r1, q + 1), get(r0, q + 1)]
                    st = [(q / 8, 1 - r0 * 0.115), (q / 8, 1 - r1 * 0.115),
                          ((q + 1) / 8, 1 - r1 * 0.115), ((q + 1) / 8, 1 - r0 * 0.115)]
                    out.append((f, f"leg{n}", st) if name[-1] == "L" else (f[::-1], f"leg{n}", st[::-1]))
            r = leg_keep[-1]
            for q in ((0, 1, 2, 3), (0, 3, 4, 7), (7, 4, 5, 6)):
                f = [get(r, x) for x in q]
                ring = [(0.5 + 0.4 * math.cos(2 * math.pi * x / 8), 0.036 + 0.03 * math.sin(2 * math.pi * x / 8)) for x in q]
                out.append((f[::-1], f"leg{n}", ring[::-1]) if name[-1] == "L" else (f, f"leg{n}", ring))
        return [(f[::-1], part, st[::-1]) for f, part, st in out]    # normales hacia fuera

    def fit(self, rounds=6):
        """Ajustar la jaula para que la superficie subdividida pase por los anillos."""
        faces = self.faces(LEVELS["Ultra"]["body"], LEVELS["Ultra"]["legs"])
        keys = sorted({v for f, _, _ in faces for v in f}, key=str)
        idx = {k: i for i, k in enumerate(keys)}
        n = len(keys)
        edge, diag, val = np.zeros((n, n)), np.zeros((n, n)), np.zeros(n)
        for f, _, _ in faces:
            ids = [idx[v] for v in f]
            for a in range(4):
                val[ids[a]] += 1
                edge[ids[a], ids[(a + 1) % 4]] = edge[ids[(a + 1) % 4], ids[a]] = 1
                diag[ids[a], ids[(a + 2) % 4]] += 1
        limit = (np.diag(val * val) + 4 * edge + diag) / (val * (val + 5))[:, None]
        target = np.array([self.pos[k] for k in keys])
        cage = target.copy()
        for _ in range(rounds):
            cage += 0.7 * (target - limit @ cage)
        self.surface = {k: tuple(p) for k, p in zip(keys, limit @ cage)}
        self.control = {k: tuple(p) for k, p in zip(keys, cage)}


# ============================================================================
# Acumulador de geometría y piezas sueltas
# ============================================================================

class Geo:
    def __init__(self):
        self.v, self.f, self.uv, self.part, self.w = [], [], [], [], []

    def add(self, verts, faces, uvs, parts, weights):
        v = np.asarray(verts, float)
        v = v - v.mean(0)
        volume = sum(np.dot(v[f[0]], np.cross(v[f[i]], v[f[i + 1]])) for f in faces for i in range(1, len(f) - 1))
        if volume < 0:                     # Banished no dibuja las caras vistas por detrás
            faces, uvs = [f[::-1] for f in faces], [u[::-1] for u in uvs]
        base = len(self.v)
        self.v.extend(tuple(map(float, p)) for p in verts)
        self.f.extend([base + i for i in f] for f in faces)
        self.uv.extend(uvs)
        self.part.extend(parts)
        self.w.extend(weights)


def catmull(points, steps):
    """Interpolación suave de una lista de vectores (columnas = centro, radios...)."""
    p = np.asarray(points, float)
    if steps <= 1:
        return p, np.arange(len(p), dtype=float)
    ext = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out, par = [], []
    for i in range(len(p) - 1):
        a, b, c, d = ext[i:i + 4]
        for j in range(steps):
            t = j / steps
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                              + (3 * b - a - 3 * c + d) * t ** 3))
            par.append(i + t)
    out.append(p[-1])
    par.append(len(p) - 1.0)
    return np.array(out), np.array(par)


def loft(geo, part, rings, bones, sides, steps, ref=(0, 0, 1), cup=0.0, hard=False, caps=(True, True), axis=None):
    """Pieza cerrada que pasa por anillos (x, y, z, ra, rb). ra sigue a «ref»."""
    data, par = catmull(rings, steps)
    centers, radii = data[:, :3], np.maximum(data[:, 3:5], 0.0015)
    rows, count = len(data), sides
    grid, weights = [], []
    ref = np.asarray(ref, float)
    for i in range(rows):
        tangent = centers[min(i + 1, rows - 1)] - centers[max(i - 1, 0)]
        if axis:                       # secciones siempre perpendiculares a este eje
            tangent = np.array(axis, float)
        tangent /= np.linalg.norm(tangent)
        a = ref - tangent * tangent.dot(ref)
        a /= np.linalg.norm(a)
        b = np.cross(tangent, a)
        for q in range(count):
            t = 2 * math.pi * q / count
            grid.append(centers[i] + a * radii[i, 0] * math.cos(t)
                        + b * (radii[i, 1] * math.sin(t) + cup * radii[i, 0] * math.cos(t) ** 2))
        lo = min(int(par[i]), len(bones) - 1)
        hi, f = min(lo + 1, len(bones) - 1), par[i] - int(par[i])
        mix = {}
        for table, amount in ((bones[lo], 1 - f), (bones[hi], f)):
            for name, value in table.items():
                if value * amount > 1e-4:
                    mix[name] = mix.get(name, 0) + value * amount
        weights.extend([mix] * count)
    faces, uvs = [], []
    along = par / par[-1]
    for i in range(rows - 1):
        for q in range(count):
            n = (q + 1) % count
            faces.append([i * count + q, i * count + n, (i + 1) * count + n, (i + 1) * count + q])
            uvs.append([atlas(part, s, 0.1 + 0.8 * t) for s, t in
                        ((q / count, along[i]), ((q + 1) / count, along[i]),
                         ((q + 1) / count, along[i + 1]), (q / count, along[i + 1]))])
    verts = list(grid)
    for which, row in ((0, 0), (1, rows - 1)):
        if not caps[which]:
            continue
        ids = [row * count + q for q in range(count)]
        if hard:
            weights.extend(weights[i] for i in ids)
            verts.extend(verts[i] for i in ids)
            ids = list(range(len(verts) - count, len(verts)))
        ring_uv = [atlas(part, 0.5 + 0.4 * math.cos(2 * math.pi * q / count),
                         (0.05 if which == 0 else 0.95) + 0.04 * math.sin(2 * math.pi * q / count)) for q in range(count)]
        # Tapa en tiras de cuadriláteros, sin polígonos de más de 4 lados.
        lo, hi = 0, count - 1
        while hi - lo >= 2:
            f = [lo, lo + 1, hi - 1, hi] if hi - lo >= 3 else [lo, lo + 1, hi]
            f = f[::-1] if which == 0 else f
            faces.append([ids[x] for x in f])
            uvs.append([ring_uv[x] for x in f])
            lo, hi = lo + 1, hi - 1
    geo.add(verts, faces, uvs, [part] * len(faces), weights)


def torus(geo, center, axis_u, axis_v, ru, rv, thick, bone, seg, sides):
    """Eslabón o argolla: elipse en el plano (axis_u, axis_v)."""
    center, u, v = (np.asarray(x, float) for x in (center, axis_u, axis_v))
    n = np.cross(u, v)
    verts, faces, uvs = [], [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        radial = u * math.cos(a) + v * math.sin(a)
        c = center + u * ru * math.cos(a) + v * rv * math.sin(a)
        for j in range(sides):
            b = 2 * math.pi * j / sides
            verts.append(c + (radial * math.cos(b) + n * math.sin(b)) * thick)
    for i in range(seg):
        for j in range(sides):
            i1, j1 = (i + 1) % seg, (j + 1) % sides
            faces.append([i * sides + j, i1 * sides + j, i1 * sides + j1, i * sides + j1])
            uvs.append([atlas("metal", s, t) for s, t in
                        ((i / seg, j / sides), ((i + 1) / seg, j / sides),
                         ((i + 1) / seg, (j + 1) / sides), (i / seg, (j + 1) / sides))])
    geo.add(verts, faces, uvs, ["metal"] * len(faces), [{bone: 1.0}] * len(verts))


def landmarks(cage):
    """Puntos de la cabeza y la grupa, tomados de la superficie ya ajustada."""
    S = lambda i, k: np.array(cage.surface["b", i, k])
    mark = {
        "eye": 0.55 * S(13, 2) + 0.45 * S(13, 3), "ear": 0.55 * S(12, 2) + 0.45 * S(12, 1),
        "horn": 0.70 * S(12, 1) + 0.30 * S(12, 2), "poll": S(12, 0), "brow": S(13, 0),
        "tail": 0.6 * S(0, 0) + 0.4 * S(1, 0), "nose_top": S(17, 0), "nose_low": S(17, 6),
        "bridge": [S(i, 0) for i in (13, 14, 15, 16, 17)],
        "nostril": 0.62 * S(17, 2) + 0.38 * np.array(cage.surface["nose", 2]),
        "mouth": [np.array(cage.surface["nose", 5]) * 0.45 + 0.55 * np.array(cage.surface["nose", 4])]
                 + [0.45 * S(i, 4) + 0.55 * S(i, 5) for i in (17, 16, 15)],
    }
    # El ojo asoma sobre el relieve del arco.
    mark["eye"][1] += relief(mark["eye"][None], cage.cfg["bumps"], cage.cfg["muscle"])[0] + 0.009
    if cage.cfg["horns"]:
        mark["ear"] = 0.6 * S(12, 2) + 0.4 * S(12, 3)
    return mark


def add_parts(geo, cfg, mark, d):
    """Ojos, orejas, cuernos, cola, pezuñas, ubre y arreos. d = detalle de 0 a 3."""
    head = [{"Head": 1.0}]
    bull = cfg["kind"] == "bull"
    for sign in (1, -1):
        # Ojo: un elipsoide hundido en la cuenca.
        ex, ey, ez = mark["eye"]
        r = 0.024 if bull else 0.026
        prof = [(-0.9, 0.5), (0.35, 0.95), (0.95, 0.35)] if d == 0 else \
               [(-0.9, 0.45), (-0.2, 1.0), (0.45, 0.88), (0.95, 0.30)]
        rings = [(ex + 0.10 * r * t, sign * (ey - 0.015 + r * t), ez, r * s * 1.2, r * s * 0.95) for t, s in prof]
        loft(geo, "eye", rings, head, (4, 6, 10, 16)[d], (1, 1, 2, 3)[d], ref=(1, 0, 0), caps=(False, True))

        # Oreja: hoja curvada, abierta hacia delante.
        ax, ay, az = mark["ear"]
        L, droop = cfg["ear_len"], cfg["ear_droop"]
        prof = [(-0.12, 0.16, 0.13), (0.22, 0.25, 0.10), (0.55, 0.34, 0.06), (0.84, 0.23, 0.04), (1.02, 0.03, 0.015)]
        if d == 0:
            prof = [prof[0], prof[2], prof[4]]
        rings = [(ax - 0.02 - 0.05 * t * t, sign * (ay + L * t * 0.97), az + droop * t + 0.03 * math.sin(math.pi * max(t, 0)),
                  L * w, L * h) for t, w, h in prof]
        loft(geo, "ear", rings, head, (4, 6, 10, 16)[d], (1, 1, 2, 3)[d], ref=(0.15, 0, 1), cup=0.35 * sign)

        if cfg["horns"]:
            hx, hy, hz = mark["horn"]
            prof = cfg["horns"]
            if d == 0 and len(prof) == 5:
                prof = [prof[0], prof[2], prof[3], prof[4]]
            rings = [(hx + x, sign * (hy - 0.015 + y), hz - 0.012 + z, w, w) for x, y, z, w in prof]
            loft(geo, "horn", rings, head, (4, 6, 10, 16)[d], (1, 1, 2, 4)[d], ref=(1, 0, 0))

        for name in ("Back", "Front"):
            fx, fy, _, _, _ = (cfg["hind"] if name == "Back" else cfg["front"])[-1]
            k = 1.13 if bull else 1.0
            low = [{f"{name}Low{'L' if sign > 0 else 'R'}": 1.0}]
            for claw in (1, -1):       # pezuña hendida: dos dedos por pata
                cy = fy + claw * 0.0235 * k
                rings = [(fx - 0.006, sign * cy, 0.090, 0.046 * k, 0.0225 * k),
                         (fx + 0.012, sign * cy, 0.045, 0.058 * k, 0.0245 * k),
                         (fx + 0.026, sign * (cy - claw * 0.001), 0.0, 0.070 * k, 0.0245 * k)]
                loft(geo, "hoof", [rings[0], rings[2]] if d == 0 else rings, low, (4, 6, 8, 12)[d], (1, 1, 1, 3)[d],
                     ref=(1, 0, 0), hard=True, caps=(d > 0, True), axis=(0, 0, -1))
                if d >= 2:             # espolones
                    x0 = fx - 0.052 * k
                    loft(geo, "hoof", [(x0 + 0.018, sign * cy, 0.150, 0.010, 0.010), (x0 - 0.004, sign * cy, 0.138, 0.010, 0.010),
                                       (x0 - 0.010, sign * cy, 0.120, 0.004, 0.004)], low, (0, 0, 6, 8)[d], d - 1, ref=(0, 1, 0))

    # Cola, con mechón en la punta.
    tx, _, tz = mark["tail"]
    end = 0.36 if bull else 0.44
    rings = [(tx + 0.05, 0, tz - 0.02, 0.032, 0.034), (tx - 0.030, 0, tz - 0.020, 0.030, 0.030),
             (tx - 0.062, 0, tz - 0.17, 0.022, 0.022), (tx - 0.072, 0, tz - 0.45, 0.016, 0.016),
             (tx - 0.080, 0, end + 0.22, 0.017, 0.017), (tx - 0.095, 0, end + 0.10, 0.036, 0.032), (tx - 0.085, 0, end - 0.03, 0.004, 0.004)]
    bones = [{"Body": 1.0}, {"Body": 0.5, "Tail": 0.5}] + [{"Tail": 1.0}] * 5
    if d == 0:
        rings, bones = [rings[i] for i in (0, 1, 3, 5, 6)], [bones[i] for i in (0, 1, 3, 5, 6)]
    loft(geo, "tail", rings, bones, (4, 6, 8, 12)[d], (1, 1, 2, 3)[d], ref=(0, 1, 0))

    if cfg["udder"]:
        u, body = cfg["udder"], [{"Body": 1.0}]
        top = 0.76
        rings = [(-0.36, 0, top, 0.175 * u, 0.135 * u), (-0.38, 0, 0.665, 0.190 * u, 0.150 * u),
                 (-0.385, 0, 0.600 - 0.05 * (u - 1), 0.168 * u, 0.137 * u), (-0.385, 0, 0.560 - 0.16 * (u - 1), 0.120 * u, 0.102 * u),
                 (-0.385, 0, 0.538 - 0.18 * (u - 1), 0.030 * u, 0.026 * u)]
        loft(geo, "udder", rings if d else [rings[0], rings[2], rings[4]], body, (6, 8, 14, 24)[d], (1, 1, 2, 4)[d],
             ref=(1, 0, 0), caps=(False, True), axis=(0, 0, -1))
        if d:
            base = 0.585 - 0.10 * (u - 1)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    x, y = -0.385 + sx * 0.075 * u, sy * 0.060 * u
                    loft(geo, "teat", [(x, y, base, 0.019, 0.019), (x * 1.0, y * 1.1, base - 0.045, 0.014, 0.014),
                                       (x, y * 1.12, base - 0.080, 0.008, 0.008)], body, (0, 4, 6, 10)[d], (1, 1, 1, 3)[d],
                         ref=(1, 0, 0), caps=(False, True))
    else:
        body = [{"Body": 1.0}]
        loft(geo, "udder", [(-0.50, 0, 0.78, 0.050, 0.060), (-0.51, 0, 0.67, 0.058, 0.074), (-0.51, 0, 0.605, 0.045, 0.060), (-0.51, 0, 0.578, 0.012, 0.016)],
             body, (4, 6, 10, 16)[d], (1, 1, 2, 4)[d], ref=(1, 0, 0), caps=(False, True), axis=(0, 0, -1))
        if d:
            loft(geo, "udder", [(-0.02, 0, 0.70, 0.070, 0.035), (0.01, 0, 0.635, 0.042, 0.026), (0.025, 0, 0.600, 0.014, 0.012)],
                 body, (0, 6, 8, 12)[d], (1, 1, 1, 3)[d], ref=(1, 0, 0), caps=(False, True), axis=(0, 0, -1))

    if cfg["tuft"]:                    # mechón entre las orejas
        p, b = mark["poll"], mark["brow"]
        way = b - p
        rings = [(*(p - way * 0.35 + np.array((0, 0, -0.014))), 0.030, 0.014), (*(p + way * 0.10 + np.array((0, 0, 0.002))), 0.046, 0.022),
                 (*(p + way * 0.60 + np.array((0.004, 0, -0.002))), 0.038, 0.018), (*(p + way * 1.05 + np.array((0.004, 0, -0.004))), 0.010, 0.008)]
        if d:
            geo_part = "horn" if not cfg["horns"] else "tail"
            loft(geo, geo_part, rings, head, (0, 6, 10, 18)[d], (1, 1, 2, 4)[d], ref=(0, 1, 0))

    if cfg.get("chain"):
        add_chain(geo, mark, d)


def add_chain(geo, mark, d):
    """Cadena de la testuz al hocico, y argolla en la nariz."""
    up = np.array((0.55, 0.0, 0.83))
    nose = mark["nose_top"] + np.array((0.030, 0, -0.040))
    torus(geo, nose + np.array((0.004, 0, -0.030)), (0, 1, 0), (0.25, 0, 0.968), 0.036, 0.042, 0.0058, "Head",
          (6, 10, 16, 28)[d], (3, 4, 5, 8)[d])
    front = [p + up * 0.012 for p in mark["bridge"]] + [nose + np.array((0.012, 0, 0.018))]
    hx, hy, hz = mark["horn"]
    around = [np.array((hx + 0.045, hy + 0.035, hz - 0.010)), np.array((hx + 0.075, hy * 0.45, hz + 0.022)), front[0]]
    paths = [front, around, [p * np.array((1, -1, 1)) for p in around]]
    for path in paths:
        line, _ = catmull(np.array(path), 12)
        if d < 2:                      # versión simple: una tira
            pick = path if d else [path[0], path[len(path) // 2], path[-1]]
            loft(geo, "metal", [(*p, 0.011, 0.006) for p in pick], [{"Head": 1.0}], 4 if d else 3, 1, ref=(0, 1, 0.01))
            continue
        dist = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        count = max(3, int(round(dist[-1] / 0.030)))
        for i in range(count):
            at = (i + 0.5) / count * dist[-1]
            c = np.array([np.interp(at, dist, line[:, j]) for j in range(3)])
            e = np.array([np.interp(min(at + 0.01, dist[-1]), dist, line[:, j]) for j in range(3)])
            s = np.array([np.interp(max(at - 0.01, 0), dist, line[:, j]) for j in range(3)])
            t = (e - s) / np.linalg.norm(e - s)
            side = np.cross(up, t)
            side /= np.linalg.norm(side)
            other = side if i % 2 == 0 else np.cross(t, side)
            torus(geo, c, t, other, 0.0185, 0.0105, 0.0038, "Head", (0, 0, 8, 14)[d], (0, 0, 4, 6)[d])


# ============================================================================
# Montaje de un nivel
# ============================================================================

def segment_distance(points, a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    ab = b - a
    t = np.clip(((points - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
    return np.linalg.norm(points - (a + t[:, None] * ab), axis=1)


def relief(points, bumps, gain=1.0):
    total = np.zeros(len(points))
    folded = points * np.array((1, 0, 1)) + np.abs(points) * np.array((0, 1, 0))
    for a, b, radius, height in bumps:
        total += gain * height * np.exp(-(segment_distance(folded, a, b) / radius) ** 2 * 1.2)
    return total


def subdivide(verts, faces, uvs, weights, levels):
    """Subdividir con el modificador de Blender; los pesos y las UV se interpolan."""
    mesh = bpy.data.meshes.new("tmp")
    mesh.from_pydata(verts, [], faces)
    layer = mesh.uv_layers.new(name="uv")
    layer.data.foreach_set("uv", np.array([c for f in uvs for c in f], dtype=np.float32).ravel())
    obj = bpy.data.objects.new("tmp", mesh)
    bpy.context.scene.collection.objects.link(obj)
    names = sorted({n for w in weights for n in w})
    for name in names:
        group = obj.vertex_groups.new(name=name)
        for i, w in enumerate(weights):
            if name in w:
                group.add([i], w[name], "REPLACE")
    mod = obj.modifiers.new("sub", "SUBSURF")
    mod.levels = mod.render_levels = levels
    mod.uv_smooth = "NONE"
    mod.quality = 4
    deps = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(deps)
    out = ev.to_mesh()
    co = np.empty(len(out.vertices) * 3, dtype=np.float32)
    out.vertices.foreach_get("co", co)
    new_faces = [list(p.vertices) for p in out.polygons]
    data = out.uv_layers[0].data
    new_uvs = [[tuple(data[i].uv) for i in p.loop_indices] for p in out.polygons]
    new_weights = [{names[g.group]: g.weight for g in v.groups if g.weight > 1e-3} for v in out.vertices]
    ev.to_mesh_clear()
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    return co.reshape(-1, 3).astype(float), new_faces, new_uvs, new_weights


def vertex_normals(verts, faces):
    v = np.asarray(verts, float)
    out = np.zeros_like(v)
    quads = np.array([f if len(f) == 4 else f + f[-1:] for f in faces])
    n = np.cross(v[quads[:, 2]] - v[quads[:, 0]], v[quads[:, 3]] - v[quads[:, 1]])
    tri = quads[:, 2] == quads[:, 3]
    n[tri] = np.cross(v[quads[tri, 1]] - v[quads[tri, 0]], v[quads[tri, 2]] - v[quads[tri, 0]])
    for c in range(4):
        use = ~tri if c == 3 else slice(None)
        np.add.at(out, quads[use, c], n[use])
    return out / np.maximum(np.linalg.norm(out, axis=1), 1e-12)[:, None]


def build_level(cfg, cage, mark, level):
    spec = LEVELS[level]
    raw = cage.faces(spec["body"], spec["legs"])
    keys = sorted({v for f, _, _ in raw for v in f}, key=str)
    idx = {k: i for i, k in enumerate(keys)}
    source = cage.control if spec["sub"] else cage.surface
    verts = np.array([source[k] for k in keys])
    faces = [[idx[v] for v in f] for f, _, _ in raw]
    uvs = [[atlas(part, *c) for c in st] for _, part, st in raw]
    parts = [part for _, part, _ in raw]
    weights = [cage.weight[k] for k in keys]
    if spec["sub"]:
        many = 4 ** spec["sub"]
        verts, faces, uvs, weights = subdivide(verts.tolist(), faces, uvs, weights, spec["sub"])
        parts = [p for p in parts for _ in range(many)]
    small = {0: 0.05, 1: 0.05, 2: 0.027, 3: 0.0}[spec["d"]]    # detalle que la malla puede mostrar
    normals = vertex_normals(verts, faces)
    bumps = [b for b in cfg["bumps"] if b[2] >= small]
    verts = verts + normals * relief(verts, bumps, cfg["muscle"])[:, None]
    if spec["d"] >= 2:                 # ollares y cuenca de los ojos
        fold = verts * np.array((1, 0, 1)) + np.abs(verts) * np.array((0, 1, 0))
        near = np.linalg.norm(fold - mark["nostril"], axis=1)
        lid = np.linalg.norm(fold - mark["eye"], axis=1)
        verts = verts + normals * (-0.015 * np.exp(-(near / 0.016) ** 2) + 0.007 * np.exp(-((near - 0.026) / 0.010) ** 2)
                                   + 0.006 * np.exp(-((lid - 0.034) / 0.010) ** 2) - 0.004 * np.exp(-(lid / 0.018) ** 2))[:, None]
    geo = Geo()
    geo.add(verts, faces, uvs, parts, weights)
    add_parts(geo, cfg, mark, spec["d"])
    return geo


# ============================================================================
# Texturas: se pintan en 3D y se proyectan a la UV, así no hay costuras
# ============================================================================

def noise(points, scale, seed):
    """Ruido de valor suave en 3D, entre -1 y 1."""
    p = np.asarray(points) * np.asarray(scale) + 100.0
    base = np.floor(p).astype(np.int64)
    f = p - base
    f = f * f * (3 - 2 * f)
    out = np.zeros(len(p))
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = ((base[:, 0] + dx) * 73856093 ^ (base[:, 1] + dy) * 19349663 ^ (base[:, 2] + dz) * 83492791 ^ seed * 2654435761) & 0x7FFFFFFF
                h = (h * 1103515245 + 12345) & 0x7FFFFFFF
                h = ((h >> 13) ^ h) * 1274126177 & 0x7FFFFFFF
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out += w * ((h >> 8 & 0xFFFF) / 32767.5 - 1)
    return out


def fbm(points, scale, seed, octaves=4):
    return sum(noise(points, np.asarray(scale) * 2 ** o, seed + o) * 0.5 ** o for o in range(octaves))


def rasterize(geo, normals, ao, size):
    """Para cada téxel: posición 3D, normal, pieza y oclusión."""
    pos = np.zeros((size, size, 3), np.float32)
    nrm = np.zeros((size, size, 3), np.float32)
    occ = np.ones((size, size), np.float32)
    part = np.full((size, size), -1, np.int16)
    v = np.asarray(geo.v)
    for f, uv, name in zip(geo.f, geo.uv, geo.part):
        uv = np.asarray(uv) * size - 0.5
        for tri in ((0, 1, 2), (0, 2, 3)) if len(f) == 4 else ((0, 1, 2),):
            a, b, c = uv[list(tri)]
            det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(det) < 1e-9:
                continue
            x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int)
            x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int)
            x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, size - 1), min(y1, size - 1)
            X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
            w1 = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / det
            w2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / det
            w0 = 1 - w1 - w2
            ok = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
            if not ok.any():
                continue
            w = np.stack([w0[ok], w1[ok], w2[ok]], 1)
            ids = [f[t] for t in tri]
            pos[Y[ok], X[ok]] = w @ v[ids]
            nrm[Y[ok], X[ok]] = w @ normals[ids]
            occ[Y[ok], X[ok]] = w @ ao[ids]
            part[Y[ok], X[ok]] = PARTS.index(name)
    return pos, nrm, occ, part


def dilate(image, mask, rounds):
    """Extender el borde de cada isla para que no aparezcan costuras al alejarse."""
    image, mask = image.copy(), mask.copy()
    for _ in range(rounds):
        total, count = np.zeros_like(image), np.zeros(mask.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            m = np.roll(mask, (dy, dx), (0, 1))
            total += np.roll(image, (dy, dx), (0, 1)) * m[..., None]
            count += m
        new = ~mask & (count > 0)
        image[new] = total[new] / count[new][:, None]
        mask |= new
    return image


def ambient(geo, normals):
    """Oclusión ambiental por vértice con 48 rayos."""
    tree = BVHTree.FromPolygons([Vector(p) for p in geo.v], geo.f)
    dirs = []
    for i in range(48):
        z = 1 - (i + 0.5) / 48
        a = i * 2.399963
        r = math.sqrt(1 - z * z)
        dirs.append(Vector((r * math.cos(a), r * math.sin(a), z)))
    out = np.ones(len(geo.v))
    for i, (p, n) in enumerate(zip(geo.v, normals)):
        n = Vector(n)
        q = Vector((0, 0, 1)).rotation_difference(n)
        hit = total = 0.0
        for d in dirs:
            w = d.z
            total += w
            h = tree.ray_cast(Vector(p) + n * 0.004, q @ d, 0.6)
            if h[0] is not None:
                hit += w * (1 - h[3] / 0.6)
        out[i] = 1 - hit / total
    return out


def step(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def paint(cfg, mark, pos, nrm, occ, part, st):
    """Color (sRGB, 0-1) de cada téxel a partir de su posición en el animal."""
    n = len(pos)
    P = {name: part == i for i, name in enumerate(PARTS)}
    side = pos[:, 1]
    fold = pos * np.array((1, 0, 1)) + np.abs(pos) * np.array((0, 1, 0))
    x, z = pos[:, 0], pos[:, 2]
    rgb = lambda c: np.asarray(c, float)
    srgb = lambda c: np.power(rgb(c), 1 / 2.2)           # los colores del guion son lineales
    mix = lambda a, b, t: a * (1 - t)[:, None] + b * t[:, None]

    hide = (np.isin(part, [PARTS.index(p) for p in ("sideL", "sideR", "leg0", "leg1", "leg2", "leg3", "rump", "nose", "tail")]))
    # Dónde hay pelaje de color y dónde blanco.
    wobble = fbm(pos, 6.0, 3) * 0.34 + fbm(pos, 38.0, 9, 2) * cfg["edge"]
    white = np.zeros(n)
    ex, ey, ez = mark["eye"]
    px, _, pz = mark["poll"]
    if cfg["spots"]:
        field = np.full(n, 9.0)
        for spots, sel in ((cfg["spots"][0], side >= 0), (cfg["spots"][1], side < 0)):
            for sx, sz, rx, rz, tilt in spots:
                c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
                dx, dz = x - sx, z - sz
                q = np.sqrt(((dx * c + dz * s) / rx) ** 2 + ((dz * c - dx * s) / rz) ** 2)
                field = np.where(sel, np.minimum(field, q), field)
        white = step(field + wobble, 0.97, 1.05)
        white = np.maximum(white, step(0.62 + 0.03 * wobble - z, 0, 0.02))
        # Cabeza: mejillas de color y lucero blanco.
        on_head = step(x - px + 0.16 + 0.10 * wobble, -0.01, 0.01)
        blaze = 1 - step(np.abs(side) + 0.022 * wobble, 0.045, 0.053)
        blaze *= (x > px - 0.05) * step(nrm[:, 2] + nrm[:, 0], 0.2, 0.5)
        low_face = step(x - 0.25 * (z - ez) + 0.10 * wobble, ex + 0.125, ex + 0.140)
        jaw = step(ez - 0.150 + 1.1 * (x - ex) * (x < ex) + 0.10 * wobble - z, 0, 0.02) * (x > px - 0.10)
        white = np.where(on_head > 0.5, np.maximum(np.maximum(blaze, low_face), jaw), white)
    elif cfg["base"] != cfg["coat"]:                     # toro negro: blanco abajo y atrás
        belly = step(0.735 + 0.05 * wobble - z, 0, 0.012) * step(0.27 + 0.10 * wobble - x, 0, 0.02)
        thigh = step(0.98 - 0.42 * (x + 0.80) + 0.13 * wobble - z, 0, 0.012) * step(-0.30 + 0.12 * wobble - x, 0, 0.02)
        patch = step(1 - np.sqrt(((x + 0.80) / 0.075) ** 2 + ((z - 1.02) / 0.10) ** 2) + 0.7 * wobble, 0, 0.05)
        socks = step(0.42 + 0.09 * wobble - z, 0, 0.012) * (x > 0.2)
        white = np.maximum.reduce([belly, thigh, patch, socks])
    white = np.where(P["tail"], 0.0, white)

    fur = noise(pos, (55, 160, 160), 21) * 0.6 + noise(pos, (110, 330, 330), 22) * 0.4
    broad = fbm(pos, 3.0, 31, 3)
    coat = srgb(cfg["coat"]) * (1 + 0.15 * fur + 0.12 * broad)[:, None]
    coat = coat + (np.clip(nrm[:, 2], 0, 1) * 0.012)[:, None]
    pale = srgb(cfg["base"]) * (1 + 0.035 * fur + 0.03 * broad)[:, None]
    if cfg["base"] != cfg["coat"]:
        dirt = step(0.55 - z + 0.12 * broad, 0, 0.5) * 0.45
        pale = mix(pale, srgb(CREAM) * (1 + 0.05 * fur)[:, None], dirt)
    out = mix(coat, pale, white)

    if cfg["kind"] == "bull":                            # cabos algo más oscuros
        dark = step(x, 0.45, 1.25) * 0.28 if cfg["base"] == cfg["coat"] else np.zeros(n)
        dark = np.maximum(dark, step(0.40 - z, 0, 0.3) * 0.35 if cfg["base"] == cfg["coat"] else 0)
        out = out * (1 - dark)[:, None]

    # Morro, ollares y boca.
    plane = np.array((mark["nose_top"][2] - mark["nose_low"][2], 0, mark["nose_low"][0] - mark["nose_top"][0]))
    ahead = (pos - mark["nose_low"]) @ (plane / np.linalg.norm(plane))
    muzzle = step(ahead + 0.10 * (z - mark["nose_low"][2] - 0.10) + 0.016 * wobble, -0.022, -0.010) * hide
    muzzle *= step(z - mark["nose_low"][2] - 0.055 - 0.10 * np.abs(side) + 0.02 * wobble, 0, 0.012)
    tone = srgb(cfg["muzzle"]) * (1 + 0.05 * noise(pos, 130, 5) + 0.04 * broad)[:, None]
    if cfg.get("muzzle_spots"):
        dots = step(noise(pos, 42, 77) + 0.4 * noise(pos, 90, 78), 0.22, 0.30)
        tone = mix(tone, np.tile(srgb((0.05, 0.045, 0.045)), (n, 1)), dots)
    out = mix(out, tone, muzzle)
    nostril = np.linalg.norm((fold - mark["nostril"]) * np.array((1, 1.0, 1.25)), axis=1)
    out = mix(out, np.tile(srgb((0.03, 0.012, 0.012)), (n, 1)), (1 - step(nostril, 0.013, 0.021)) * hide)
    lips = np.full(n, 9.0)
    for a, b in zip(mark["mouth"], mark["mouth"][1:]):
        lips = np.minimum(lips, segment_distance(fold, a, b))
    out = mix(out, np.tile(srgb((0.05, 0.022, 0.02)), (n, 1)), (1 - step(lips, 0.002, 0.007)) * 0.85 * hide)
    # Párpado oscuro.
    lid = np.linalg.norm((fold - mark["eye"]) * np.array((0.85, 1, 1.1)), axis=1)
    out = mix(out, np.tile(srgb((0.03, 0.022, 0.02)), (n, 1)), (1 - step(lid, 0.027, 0.036)) * 0.85 * hide)

    s, t = st[:, 0], st[:, 1]
    if P["eye"].any():
        # t crece hacia fuera del ojo; el brillo queda arriba.
        glint = np.linalg.norm((pos - np.stack([np.full(n, ex + 0.006), np.sign(side) * (ey + 0.012), np.full(n, ez + 0.009)], 1)), axis=1)
        eye = np.tile(srgb((0.018, 0.010, 0.007)), (n, 1))
        eye = mix(eye, np.tile(srgb((0.09, 0.045, 0.022)), (n, 1)), step(t, 0.45, 0.6) * (1 - step(t, 0.68, 0.76)))
        eye = mix(eye, np.tile(srgb((0.62, 0.62, 0.64)), (n, 1)), 1 - step(glint, 0.004, 0.008))
        out[P["eye"]] = eye[P["eye"]]
    if P["ear"].any():
        inner_side = np.sin(2 * math.pi * s) > 0.12      # cara cóncava
        inner = srgb((0.50, 0.26, 0.20)) * (1 + 0.12 * fur)[:, None]
        edge = step(np.abs(np.cos(2 * math.pi * s)), 0.45, 0.85)
        ear = mix(coat, inner, inner_side * (1 - edge) * 0.8 * (1 - step(t, 0.75, 0.9)))
        out[P["ear"]] = ear[P["ear"]]
    if P["horn"].any():
        if cfg["horns"]:
            a, b = cfg["horn"]
            tip = step(t + 0.05 * broad, 0.45, 0.88)
            horn = mix(np.tile(srgb(a), (n, 1)), np.tile(srgb(b), (n, 1)), tip)
            horn *= (1 + 0.025 * np.sin(t * 90 + 3 * broad) * (1 - tip) + 0.05 * fur)[:, None]
        else:
            horn = srgb(cfg["tuft"]) * (0.97 + 0.22 * noise(pos, (30, 260, 60), 51))[:, None]
        out[P["horn"]] = horn[P["horn"]]
    if P["udder"].any():
        if cfg["udder"]:
            tone = mix(np.tile(srgb((0.72, 0.42, 0.37)), (n, 1)), pale, step(z, 0.62, 0.74) * 0.6)
        else:
            tone = np.where((x < -0.3)[:, None], srgb(np.minimum(rgb(cfg["coat"]) * 0.8 + 0.045, 1)), pale)
        out[P["udder"]] = (tone * (1 + 0.05 * broad)[:, None])[P["udder"]]
    out[P["teat"]] = (srgb((0.74, 0.40, 0.36)) * (1 + 0.05 * broad)[:, None])[P["teat"]]
    if P["hoof"].any():
        hoof = srgb(cfg["hoof"]) * (1 + 0.10 * noise(pos, (12, 12, 170), 61) - 0.12 * step(0.02 - z, 0, 0.02))[:, None]
        out[P["hoof"]] = hoof[P["hoof"]]
    out[P["metal"]] = (srgb((0.17, 0.165, 0.16)) * (1 + 0.18 * noise(pos, 90, 71))[:, None])[P["metal"]]
    tail = P["tail"]
    if tail.any():
        rumpz = mark["tail"][2]
        pale_tail = cfg["base"] != cfg["coat"]
        tip = step(0.80 + 0.08 * broad - z, 0, 0.12) if pale_tail else step(0.62 + 0.05 * broad - z, 0, 0.12)
        tone = pale * 0.97 if pale_tail else coat * 0.45
        strands = 1 + 0.16 * noise(pos, (170, 170, 14), 81) * step(0.75 - z, 0, 0.1)
        base = mix(coat, pale, step(broad + 0.1, 0, 0.1)) if cfg["spots"] else coat
        painted = mix(base, tone, tip) * strands[:, None]
        if cfg["tuft"] and cfg["horns"]:                 # el mechón de P1 usa la isla de la cola
            painted = np.where((x > 1.0)[:, None], srgb(cfg["tuft"]) * (1 + 0.14 * fur)[:, None], painted)
        out[tail] = painted[tail]

    # Sombreado suave horneado, para que el relieve se lea también en las mallas ligeras.
    height = relief(pos, cfg["bumps"], cfg["muscle"])
    shade = (0.62 + 0.38 * occ) * (1 + np.clip(height, -0.03, 0.04) * 6.5 * hide)
    return np.clip(out * shade[:, None], 0, 1)


def save_png(name, path, rgb):
    size = rgb.shape[0]
    image = bpy.data.images.new(name, size, size, alpha=True)
    data = np.ones((size, size, 4), np.float32)
    data[..., :3] = rgb
    image.pixels.foreach_set(data.ravel())
    image.filepath_raw = path
    image.file_format = "PNG"
    image.save()
    image.source = "FILE"
    return image


def make_textures(name, cfg, geo, mark, folder):
    normals = vertex_normals(geo.v, geo.f)
    pos, nrm, occ, part = rasterize(geo, normals, ambient(geo, normals), TEX)
    mask = part >= 0
    rect = np.array([ATLAS[p] for p in PARTS])[part[mask]]
    yy, xx = np.nonzero(mask)
    uv = (np.stack([xx, yy], 1) + 0.5) / TEX
    st = np.clip((uv - rect[:, :2] - PAD) / (rect[:, 2:] - rect[:, :2] - 2 * PAD), 0, 1)
    st[:, 1] = np.clip((st[:, 1] - 0.1) / 0.8, 0, 1)
    color = np.zeros((TEX, TEX, 3), np.float32)
    color[mask] = paint(cfg, mark, pos[mask].astype(float), nrm[mask].astype(float), occ[mask], part[mask], st)
    image = save_png(name, os.path.join(folder, name + ".png"), dilate(color, mask, 10))
    k = TEX // AO_TEX
    grey = np.repeat(occ[..., None], 3, 2)
    grey = dilate(np.where(mask[..., None], grey, 0), mask, 10)
    grey[grey[..., 0] == 0] = 1
    grey = grey.reshape(AO_TEX, k, AO_TEX, k, 3).mean((1, 3))
    save_png(name + "AO", os.path.join(folder, name + "AO.png"), grey)
    return image


# ============================================================================
# Esqueleto y animación (mismos huesos y fotogramas que el resto del mod)
# ============================================================================

FPS, LAST_FRAME = 24, 320
WALK, IDLES = (10, 42), ((50, 130), (140, 220), (230, 310))
SWING = 17               # grados que oscila cada pata a cada lado


def shared_skeleton():
    """Esqueleto promedio de todos los modelos. Al ser el mismo, comparten CowAnims.rsc."""
    every = []
    for cfg in MODELS.values():
        cage = Cage(cfg)
        cage.fit()
        every.append(skeleton(cfg, cage, landmarks(cage)))
    return {name: (tuple(np.mean([b[name][0] for b in every], axis=0)),
                   tuple(np.mean([b[name][1] for b in every], axis=0)), parent)
            for name, (_, _, parent) in every[0].items()}


def skeleton(cfg, cage, mark):
    mid = lambda i, f=0.4: np.array(cage.surface["b", i, 0]) * (1 - f) + np.array(cage.surface["b", i, 6]) * f
    tx, _, tz = mark["tail"]
    bones = {
        "RootBone": ((0, 0, 0), (0, 0, 0.1), None),
        "Body": ((-0.15, 0, 1.05), tuple(mid(8)), "RootBone"),
        "Neck": (tuple(mid(8)), tuple(mid(10)), "Body"),
        "Neck2": (tuple(mid(10)), tuple(mid(12, 0.3)), "Neck"),
        "Head": (tuple(mid(12, 0.3)), tuple(mid(17)), "Neck2"),
        "Tail": ((tx - 0.045, 0, tz - 0.015), (tx - 0.09, 0, 0.45), "Body"),
    }
    for prefix, rings, top in (("Back", cfg["hind"], 1.02), ("Front", cfg["front"], 0.98)):
        joint, foot = rings[3], rings[7]
        for sign, side in ((1, "L"), (-1, "R")):
            hip = (rings[0][0] + 0.02, sign * joint[1], top)
            knee = (joint[0], sign * joint[1], joint[2])
            bones[f"{prefix}Up{side}"] = (hip, knee, "RootBone")
            bones[f"{prefix}Low{side}"] = (knee, (foot[0], sign * foot[1], 0.0), f"{prefix}Up{side}")
    return bones


def hold(t, start, full, release, end):
    smooth = lambda x: (lambda c: c * c * (3 - 2 * c))(min(max(x, 0.0), 1.0))
    return smooth((t - start) / (full - start)) * (1 - smooth((t - release) / (end - release)))


def pose_at(frame, graze):
    """{hueso: (cabeceo, giro, balanceo)} en grados. Cabeceo positivo: morro abajo o pata atrás."""
    if WALK[0] <= frame <= WALK[1]:
        t = (frame - WALK[0]) / (WALK[1] - WALK[0])
        pose, nod, wave = {}, math.sin(4 * math.pi * t), math.sin(2 * math.pi * t)
        for name, phase in (("BackL", 0.0), ("FrontL", 0.25), ("BackR", 0.5), ("FrontR", 0.75)):
            p = ((t + phase) % 1.0) * 2 * math.pi
            bend = 26 if name.startswith("Back") else 38
            pose[f"{name[:-1]}Up{name[-1]}"] = (SWING * math.cos(p), 0, 0)
            pose[f"{name[:-1]}Low{name[-1]}"] = (bend * max(0.0, math.sin(p)), 0, 0)
        pose.update(Body=(0.5 * nod, 0, 1.0 * wave), Neck=(2 * nod, 0, 0), Neck2=(1.5 * nod, 0, 0),
                    Head=(-2 * nod, 0, 0), Tail=(0, 0, 8 * wave))
        return pose
    for anim, (start, end) in enumerate(IDLES):
        if not start <= frame <= end:
            continue
        t = (frame - start) / (end - start)
        wave = math.sin(2 * math.pi * t)
        if anim == 0:        # mirar a los lados
            look = hold(t, 0.08, 0.2, 0.36, 0.46) - hold(t, 0.52, 0.64, 0.8, 0.92)
            return dict(Neck=(0, 10 * look, 0), Neck2=(0, 12 * look, 0), Head=(0, 14 * look, 0),
                        Tail=(0, 0, 14 * math.sin(4 * math.pi * t)))
        if anim == 1:        # pastar
            down = hold(t, 0.05, 0.28, 0.75, 0.95)
            chew = down * math.sin(12 * math.pi * t)
            return dict(Neck=(graze[0] * down, 0, 0), Neck2=(graze[1] * down, 0, 0),
                        Body=(4.5 * down, 0, 0), Head=(graze[2] * down + 3 * chew, 4 * down * math.sin(4 * math.pi * t), 0),
                        Tail=(0, 0, 10 * wave))
        shake = hold(t, 0.1, 0.2, 0.35, 0.45)     # sacudir la cabeza y espantar moscas
        return dict(Neck=(-3 * shake, 0, 0), Neck2=(-3 * shake, 0, 0), Head=(0, 0, 14 * shake * math.sin(16 * math.pi * t)),
                    Tail=(0, 0, 28 * hold(t, 0.45, 0.55, 0.85, 0.95) * math.sin(12 * math.pi * t)))
    return {}


def animate(rig, graze):
    # Banished mueve al animal según lo que avanza «root» durante Walk.
    hip = rig.data.bones["FrontUpL"].head_local.z
    distance = 4 * hip * math.sin(math.radians(SWING))
    rest = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}
    for bone in rig.pose.bones:
        bone.rotation_mode = "QUATERNION"
    for frame in range(LAST_FRAME + 1):
        walking = WALK[0] - 4 <= frame <= WALK[1] + 4
        rig.location.x = distance * (frame - WALK[0]) / (WALK[1] - WALK[0]) if walking else 0.0
        rig.keyframe_insert("location", frame=frame)
        pose = pose_at(frame, graze)
        for bone in rig.pose.bones:
            pitch, yaw, roll = (math.radians(a) for a in pose.get(bone.name, (0, 0, 0)))
            turn = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(pitch, 3, "Y") @ Matrix.Rotation(roll, 3, "X")
            base = rest[bone.name]
            bone.rotation_quaternion = (base.inverted() @ turn @ base).to_quaternion()
            bone.keyframe_insert("rotation_quaternion", frame=frame)


# ============================================================================
# Objetos y archivos
# ============================================================================

def make_material(name, image):
    mat = bpy.data.materials.new(name)       # Banished buscaría MaterialInstance/<name>.rsc
    if mat.node_tree is None:
        mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.85
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = image
    mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def make_objects(name, geo, material, bones):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(geo.v, [], geo.f)
    flat = np.array([c for f in geo.uv for c in f], dtype=np.float32).ravel()
    for channel in ("UVChannel_1", "UVChannel_2"):
        mesh.uv_layers.new(name=channel).data.foreach_set("uv", flat)
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.materials.append(material)
    mesh.validate()
    mesh.update()
    body = bpy.data.objects.new(name, mesh)
    rig = bpy.data.objects.new("root", bpy.data.armatures.new("root"))
    for obj in (body, rig):
        bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for bone_name, (head, tail, parent) in bones.items():
        bone = rig.data.edit_bones.new(bone_name)
        bone.head, bone.tail = Vector(head), Vector(tail)
        if parent:
            bone.parent = rig.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    for bone_name in bones:
        body.vertex_groups.new(name=bone_name)
    for i, w in enumerate(geo.w):
        best = sorted(w.items(), key=lambda p: -p[1])[:4]
        total = sum(v for _, v in best)
        for bone_name, value in best:
            body.vertex_groups[bone_name].add([i], value / total, "REPLACE")
    body.modifiers.new("Armature", "ARMATURE").object = rig
    body.parent = rig
    return body, rig


def export_fbx(path, objects):
    for obj in bpy.context.view_layer.objects:
        obj.select_set(obj in objects)
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={"ARMATURE", "MESH"},
        apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
        mesh_smooth_type="FACE", add_leaf_bones=False,
        bake_anim=True, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=False,
        bake_anim_use_all_actions=False, bake_anim_simplify_factor=0.0, path_mode="STRIP")


def clean_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 0, LAST_FRAME


def triangles(geo):
    return sum(len(f) - 2 for f in geo.f)


def generate(key, folder, levels):
    """Crear los archivos de un modelo. Devuelve {nivel: triángulos}."""
    cfg = MODELS[key]
    name = "BA_Cow" + key
    cage = Cage(cfg)
    cage.fit()
    mark = landmarks(cage)
    bones = skeleton(cfg, cage, mark)
    clean_scene()
    # La textura se hornea desde el nivel más fino y la comparten todos.
    image = make_textures(name, cfg, build_level(cfg, cage, mark, "Ultra"), mark, folder)
    material = make_material(name, image)
    report = {}
    for level in levels:
        geo = build_level(cfg, cage, mark, level)
        body, rig = make_objects(f"{name}_{level}", geo, material, bones)
        animate(rig, cfg["graze"])
        bpy.context.scene.frame_set(0)
        export_fbx(os.path.join(folder, f"{name}_{level}.fbx"), (body, rig))
        report[level] = triangles(geo)
        print(f"{name}_{level}.fbx  {report[level]} triángulos, {len(geo.v)} vértices", flush=True)
        # El nombre «root» debe quedar libre para el siguiente nivel.
        rig.name = rig.data.name = f"root_{level}"
        rig.animation_data_clear()
        rig.location.x = 0
        for bone in rig.pose.bones:
            bone.rotation_quaternion = (1, 0, 0, 0)
    return report


GAME_LEVELS = (("root", "Ultra"), ("root_high", "High"), ("root_mid", "Mid"), ("root_low", "Low"))
GAME_GRAZE = (57, 49, -44)


def triangulate(geo):
    faces, uvs = [], []
    for f, uv in zip(geo.f, geo.uv):
        for i in range(1, len(f) - 1):
            faces.append([f[0], f[i], f[i + 1]])
            uvs.append([uv[0], uv[i], uv[i + 1]])
    geo.f, geo.uv = faces, uvs
    return geo


def nest_meshes(path, pairs):
    """Colgar cada malla de su armature dentro del FBX. pairs: {malla: armature}.

    El exportador de Blender deja las mallas con esqueleto en la raíz de la escena, y
    Banished suma toda malla con esqueleto que encuentre ahí a cada nivel de detalle.
    """
    data = bytearray(open(path, "rb").read())
    if struct.unpack_from("<I", data, 23)[0] >= 7500:
        raise RuntimeError("Se esperaba un FBX binario anterior a 7.5")
    width = {b"Y": 2, b"C": 1, b"I": 4, b"F": 4, b"D": 8, b"L": 8}

    def props(at, count):
        """[(tipo, posición, valor)] de las propiedades de un nodo."""
        out = []
        for _ in range(count):
            kind, at = bytes(data[at:at + 1]), at + 1
            if kind in b"SR":
                size = struct.unpack_from("<I", data, at)[0]
                out.append((kind, at + 4, bytes(data[at + 4:at + 4 + size])))
                at += 4 + size
            elif kind in width:
                value = struct.unpack_from("<q", data, at)[0] if kind == b"L" else None
                out.append((kind, at, value))
                at += width[kind]
            else:                          # listas de números: no hacen falta aquí
                out.append((kind, at, None))
                at += 12 + struct.unpack_from("<I", data, at + 8)[0]
        return out

    def children(start, stop):
        """(nombre, propiedades, inicio y fin de los hijos) de cada nodo."""
        at = start
        while at < stop:
            end, count, size = struct.unpack_from("<III", data, at)
            if end == 0:
                break
            n = data[at + 12]
            first = at + 13 + n
            yield bytes(data[at + 13:first]), props(first, count), first + size, end
            at = end

    top = {name: (a, b) for name, _, a, b in children(27, len(data))}
    models = {}
    for name, p, a, b in children(*top[b"Objects"]):
        if name == b"Model":
            models[p[1][2].split(b"\0")[0].decode()] = (p[0][2], a, b)
    parent = {models[mesh][0]: models[rig][0] for mesh, rig in pairs.items()}
    moved = 0
    for _, p, _, _ in children(*top[b"Connections"]):
        if p[0][2] == b"OO" and p[1][2] in parent and p[2][2] == 0:
            struct.pack_into("<q", data, p[2][1], parent[p[1][2]])
            moved += 1
    if moved != len(pairs):
        raise RuntimeError("No se encontraron todas las mallas en el FBX")
    for mesh in pairs:                     # el giro de ejes ya lo aporta el armature
        for name, _, a, b in children(*models[mesh][1:]):
            if name != b"Properties70":
                continue
            for _, p, _, _ in children(a, b):
                neutral = {b"Lcl Rotation": 0.0, b"Lcl Translation": 0.0, b"Lcl Scaling": 1.0}.get(p[0][2])
                if neutral is not None:
                    for kind, at, _ in p[4:]:
                        struct.pack_into("<d", data, at, neutral)
    with open(path, "wb") as out:
        out.write(data)


def generate_game(key, mod, bones):
    """FBX único con los 4 niveles; cada uno cuelga de su propio armature."""
    cfg = MODELS[key]
    name = "BA_Cow" + key
    materials = os.path.join(mod, "Models", "MaterialInstance")
    cage = Cage(cfg)
    cage.fit()
    mark = landmarks(cage)
    clean_scene()
    image = make_textures(name, cfg, build_level(cfg, cage, mark, "Ultra"), mark, materials)
    material = make_material(name, image)
    objects, pairs = [], {}
    for root, level in GAME_LEVELS:
        body, rig = make_objects(f"{name}_{level}", triangulate(build_level(cfg, cage, mark, level)), material, bones)
        pairs[body.name] = root
        rig.name = rig.data.name = root
        # Todos los niveles llevan la misma animación: el motor busca los huesos por nombre.
        animate(rig, GAME_GRAZE)
        objects += [body, rig]
    bpy.context.scene.frame_set(0)
    path = os.path.join(mod, "Models", name + ".fbx")
    export_fbx(path, objects)
    nest_meshes(path, pairs)
    print(f"{name}.fbx creado con {len(GAME_LEVELS)} niveles", flush=True)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.expanduser("~")
    if not os.path.isdir(here):             # script abierto dentro de un .blend
        here = os.path.expanduser("~")
    parser = argparse.ArgumentParser(prog="generar_vacas.py")
    parser.add_argument("--salida", default=os.path.join(here, "vacas_prototipos"))
    parser.add_argument("--solo", default=",".join(MODELS))
    parser.add_argument("--niveles", default=",".join(LEVELS))
    parser.add_argument("--blend", action="store_true")
    parser.add_argument("--mod")
    opts = parser.parse_args(args)
    if opts.mod:
        bones = shared_skeleton()
        for key in opts.solo.split(","):
            generate_game(key.strip(), os.path.abspath(opts.mod), bones)
        return
    folder = os.path.abspath(opts.salida)
    os.makedirs(folder, exist_ok=True)
    for key in opts.solo.split(","):
        generate(key.strip(), folder, [n.strip() for n in opts.niveles.split(",")])
        if opts.blend:
            for i, level in enumerate(opts.niveles.split(",")):
                bpy.data.objects[f"root_{level.strip()}"].location.y = -1.5 * i
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, f"BA_Cow{key.strip()}.blend"))
    print("Listo. Archivos en", folder)


if __name__ == "__main__":
    main()
