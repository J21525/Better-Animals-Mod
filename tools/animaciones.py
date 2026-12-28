# -*- coding: utf-8 -*-
"""
Movimiento de los animales de Better Animals. Lo usan generar_animales.py y generar_vacas.py.

- Los pies se calculan con cinemática inversa: mientras una pata apoya, el pie no resbala.
- Todas las curvas son periódicas y con aceleración gradual. Cada animación empieza ya en
  movimiento (respiración, cola, peso del cuerpo) y termina igual que empieza, sin pausas.
- El cuello, la cabeza y la cola siguen al cuerpo con un pequeño retraso.

PROFILES describe cómo se mueve cada especie:
    cycle    fotogramas de un ciclo de pasos    cycles  ciclos dentro de Walk
    swing    grados de cada pata en el paso     duty    parte del ciclo con el pie apoyado
    lift     altura del paso (1 = cadera)       bob     subida y bajada del cuerpo
    breath   respiraciones por reposo           look    amplitud al mirar
    nod      cabeceo al andar                   tail    amplitud de la cola
    chew     masticación al pastar              sweep   barrido del morro al pastar
    third    tercer reposo: shake, rest, alert, sniff, flap
"""

import math

import bpy
from mathutils import Matrix, Vector

FPS = 30                 # Banished siempre lee los fotogramas del FBX a 30 por segundo
WALK_START = 10
IDLES = ((150, 630), (660, 1140), (1170, 1650))  # mirar, comer, tercer reposo (16 s cada uno)
LAST_FRAME = 1660
TAU = 2 * math.pi

BASE = dict(cycle=60, cycles=1, swing=17, duty=.64, lift=.10, bob=.010, breath=4, look=1.0, nod=1.0, tail=1.0, chew=1.0, sweep=1.0, third="shake")
BIRD = dict(BASE, cycle=40, cycles=2, duty=.62, lift=.22, bob=.022, breath=7, look=1.1, third="flap")
PROFILES = {
    "Bear": dict(BASE, cycle=68, swing=13, lift=.09, bob=.012, look=.8, nod=1.5, tail=.2, sweep=1.5, third="sniff"),
    "Bison": dict(BASE, cycle=68, swing=15, lift=.09, look=.6, nod=1.4, tail=1.1, third="rest"),
    "Chicken": dict(BIRD, swing=22),
    "Cow": dict(BASE, cycle=68, swing=16, look=.8, nod=1.2, tail=1.2, third="shake"),
    "Deer": dict(BASE, cycle=58, swing=18, lift=.14, look=1.1, nod=.9, tail=.9, chew=.8, third="alert"),
    "Donkey": dict(BASE, look=.9, nod=1.3, third="rest"),
    "Duck": dict(BIRD, swing=19, lift=.30, look=.8),
    "Fox": dict(BASE, cycle=44, cycles=2, swing=18, lift=.12, breath=6, look=1.1, tail=.8, sweep=1.4, third="alert"),
    "Goat": dict(BASE, cycle=52, swing=18, lift=.13, third="shake"),
    "GuineaPig": dict(BASE, cycle=38, cycles=2, swing=18, breath=10, look=.7, chew=.7, third="sniff"),
    "Horse": dict(BASE, cycle=64, swing=17, lift=.12, look=.9, nod=1.4, tail=1.3, third="rest"),
    "Llama": dict(BASE, cycle=62, swing=17, look=1.1, nod=1.2, tail=.5, third="alert"),
    "Pig": dict(BASE, cycle=52, swing=16, look=.7, nod=.8, tail=1.2, sweep=1.8, third="shake"),
    "Rabbit": dict(BASE, cycle=44, cycles=2, swing=24, duty=.42, gait="hop", breath=10, look=.7, chew=.7, tail=.4, third="sniff"),
    "Sheep": dict(BASE, cycle=56, swing=16, look=.8, tail=.7, third="shake"),
    "Turkey": dict(BIRD, cycle=50, swing=20, lift=.26, look=1.0, breath=6),
    "Wolf": dict(BASE, cycle=52, swing=18, lift=.12, look=1.0, nod=1.2, tail=.7, sweep=1.4, third="alert"),
}


def walk_range(profile):
    return WALK_START, WALK_START + profile["cycle"] * profile["cycles"]


def ranges(species):
    """[(nombre, primer fotograma, último)] para el archivo <Especie>Anims.rsc."""
    return [("Walk", *walk_range(PROFILES[species]))] + [(f"Idle{i}", *r) for i, r in enumerate(IDLES)]


# ----------------------------------------------------------------------------
# Curvas
# ----------------------------------------------------------------------------

def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * x * (x * (6 * x - 15) + 10)


def pulse(t, start, full, release, end):
    """Sube y baja con suavidad entre «start» y «end»; se repite con el bucle."""
    t %= 1.0
    return ease((t - start) / (full - start)) * (1 - ease((t - release) / (end - release)))


def drift(t, seed):
    """Vaivén lento e irregular que se repite cada bucle."""
    return .55 * math.sin(TAU * t + seed) + .30 * math.sin(2 * TAU * t + 2.1 * seed) + .15 * math.sin(3 * TAU * t + 3.7 * seed)


def foot_path(p, duty):
    """(avance de +1 a -1, altura 0-1) de un pie. Al despegar y al posarse ya lleva la velocidad del suelo."""
    if p < duty:
        return 1 - 2 * p / duty, 0.0
    u = (p - duty) / (1 - duty)
    m = -2 * (1 - duty) / duty
    x = -(2 * u ** 3 - 3 * u ** 2 + 1) + (u ** 3 - 2 * u ** 2 + u) * m + (3 * u ** 2 - 2 * u ** 3) + (u ** 3 - u ** 2) * m
    return x, math.sin(math.pi * u ** .85) ** 2


# ----------------------------------------------------------------------------
# Patas
# ----------------------------------------------------------------------------

class Leg:
    """Pata de dos huesos en el plano lateral. Resuelve los giros para llevar el pie a un punto."""

    def __init__(self, bones, up, low):
        hip, knee, foot = bones[up].head_local, bones[low].head_local, bones[low].tail_local
        self.up, self.low, self.front = up, low, up.startswith("Front")
        a, b = (knee.x - hip.x, knee.z - hip.z), (foot.x - knee.x, foot.z - knee.z)
        self.a, self.b = math.hypot(*a), math.hypot(*b)
        self.rest_a, self.rest_b = self.angle(a), self.angle(b)
        self.foot = (foot.x - hip.x, foot.z - hip.z)
        self.hip, self.length = hip.z - foot.z, math.hypot(*self.foot)
        bend = self.rest_a - self.rest_b                 # >0: la articulación queda detrás
        self.side = math.copysign(1, bend) if abs(bend) > .06 else (-1 if self.front else 1)

    @staticmethod
    def angle(v):
        return math.atan2(-v[0], -v[1])                  # 0 = hacia abajo, positivo = hacia atrás

    def solve(self, dx, dz):
        """Giros (arriba, abajo) en grados con el pie desplazado (dx, dz) desde su sitio, visto desde la cadera."""
        x, z = self.foot[0] + dx, self.foot[1] + dz
        d = min(max(math.hypot(x, z), abs(self.a - self.b) + 1e-4), (self.a + self.b) * .9995)
        inner = math.acos(min(max((self.a ** 2 + d ** 2 - self.b ** 2) / (2 * self.a * d), -1), 1))
        line = self.angle((x, z))
        top = line + self.side * inner
        kx, kz = -self.a * math.sin(top), -self.a * math.cos(top)
        fx, fz = -d * math.sin(line), -d * math.cos(line)
        up = top - self.rest_a
        low = self.angle((fx - kx, fz - kz)) - self.rest_b - up
        return math.degrees(up), math.degrees(low)


# ----------------------------------------------------------------------------
# Poses
# ----------------------------------------------------------------------------

def pose(anim, t, p, legs, graze, dip, bird):
    """
    Pose en el instante t (0-1) de una animación.
    Devuelve ({hueso: (cabeceo, giro, balanceo)}, desplazamiento del cuerpo, {pata: (dx, dz)}).
    Cabeceo positivo: morro abajo o pata atrás. Las distancias van en alturas de cadera.
    """
    sin, cos = math.sin, math.cos
    if anim == "Walk":
        c = t * p["cycles"]
        feet, stride = {}, math.sin(math.radians(p["swing"]))
        if p.get("gait") == "hop":                       # las patas traseras empujan casi a la vez
            for name in legs:
                lag = (0 if name.startswith("Back") else .5) + (.03 if name.endswith("R") else 0)
                x, z = foot_path((c + lag) % 1, p["duty"])
                feet[name] = (stride * x, .20 * z)
            air = .5 - .5 * cos(TAU * (c - .02))
            wave = sin(TAU * c)
            rot = dict(Body=(-7 * sin(TAU * (c - .02)), 0, 0), Neck=(3 * sin(TAU * (c - .07)), 0, 0), Neck2=(2 * sin(TAU * (c - .09)), 0, 0),
                       Head=(3 * sin(TAU * (c - .12)), 0, 0), Tail=(-6 * wave, 0, 0))
            return rot, (0, 0, .15 * air - .05), feet
        phase = {"BackL": 0, "BackR": .5} if bird else {"BackL": 0, "FrontL": .25, "BackR": .5, "FrontR": .75}
        for name in legs:
            x, z = foot_path((c + phase[name]) % 1, p["duty"])
            feet[name] = (stride * x, p["lift"] * z)
        two = lambda lag: sin(2 * TAU * (c - lag))
        one = lambda lag: sin(TAU * (c - lag))
        n = p["nod"]
        shift = (0, -.020 * one(.05) * (1.6 if bird else 1), -.028 + p["bob"] * two(.10))
        if bird:
            rot = dict(Body=(1.2 * two(.05), 2.0 * one(.02), 3.0 * one(.05)), Neck=(5 * two(.10), 0, -1.5 * one(.08)), Neck2=(2 * two(.14), 0, 0),
                       Head=(-7 * two(.12), 0, -1.5 * one(.10)), Tail=(1.5 * two(.16), 3 * one(.14), 0), WingL=(0, 0, 1.5 * two(.12)), WingR=(0, 0, -1.5 * two(.12)))
        else:
            sway = 6 * p["tail"] * one(.20) + 2 * p["tail"] * two(.3)
            rot = dict(Body=(.7 * two(.04), 1.0 * one(.0), 1.6 * one(.06)), Neck=(1.8 * n * two(.09), -1.2 * one(.05), -.6 * one(.08)),
                       Neck2=(1.4 * n * two(.13), -.8 * one(.09), 0), Head=(-1.6 * n * two(.17), .8 * one(.13), -.8 * one(.10)), Tail=(1.5 * two(.12), -sway, sway))
        return rot, shift, feet

    # Reposos: capa viva común (respirar, cambiar el peso de pata, cola) y gesto encima.
    seed = {"Idle0": .4, "Idle1": 1.9, "Idle2": 3.3}[anim]
    air = lambda lag: sin(TAU * (p["breath"] * t - lag))
    side = drift(t, seed)
    follow = drift(t - .02, seed)
    rot = {b: [0.0, 0.0, 0.0] for b in ("Body", "Neck", "Neck2", "Head", "Tail", "WingL", "WingR")}
    feet = {name: [0.0, 0.0] for name in legs}

    def add(bone, pitch=0.0, yaw=0.0, roll=0.0):
        rot[bone][0] += pitch
        rot[bone][1] += yaw
        rot[bone][2] += roll

    def wag(angle, pitch=0.0):                           # vale para colas colgantes y horizontales
        add("Tail", pitch, -angle, angle if not bird else 0)

    shift = [.004 * drift(t, seed + 2), .016 * side, -.012 + .0035 * air(0)]
    add("Body", -.45 * air(.02), .5 * follow, .9 * follow)
    add("Neck", .7 * air(.14) + 1.0 * drift(t, seed + 1), .8 * drift(t, seed + 3))
    add("Neck2", .5 * air(.20) + .8 * drift(t - .015, seed + 1), .8 * drift(t - .015, seed + 3))
    add("Head", -.6 * air(.26) - 1.0 * drift(t - .03, seed + 1), 1.2 * drift(t - .03, seed + 3), .8 * drift(t, seed + 4))
    add("WingL", 0, 0, .9 * air(.05) + .6)
    add("WingR", 0, 0, -.9 * air(.05) - .6)
    wag(p["tail"] * (4.5 * sin(3 * TAU * t + seed) + 2.0 * sin(7 * TAU * t + 2 * seed)))

    if anim == "Idle0":                                  # mirar a los lados; la cabeza va primero y el cuello la sigue
        gaze = lambda lag: pulse(t - lag, .04, .22, .36, .52) - .85 * pulse(t - lag, .48, .68, .80, .97)
        k = p["look"]
        add("Head", -2 * abs(gaze(0)), 15 * k * gaze(0), 2.5 * gaze(.01))
        add("Neck2", -1.5 * abs(gaze(.012)), 12 * k * gaze(.012))
        add("Neck", -2 * abs(gaze(.024)), 9 * k * gaze(.024))
        add("Body", 0, 1.5 * gaze(.035), .6 * gaze(.035))
        shift[1] += .010 * gaze(.03)
    elif anim == "Idle1":                                # bajar la cabeza, comer sin prisa y volver a subirla
        # Se queda un momento de pie, baja en unos 5 s (primero el cuello, luego la cabeza) y sube igual de despacio.
        down = lambda lag=0.0: pulse(t - lag, .05, .37, .72, .96)
        eating = pulse(t, .33, .42, .69, .76)
        if bird:
            peck = eating * (.5 - .5 * cos(9 * TAU * t)) ** 1.5
            reach_ = .80 * down() + .20 * peck
        else:
            peck = 0.0
            reach_ = down()
        bite = eating * p["chew"] * (1.4 * sin(19 * TAU * t) + .9 * sin(7 * TAU * t + 1)) * (0 if bird else 1)
        across = p["sweep"] * eating * (.7 * sin(2 * TAU * t - .6) + .3 * sin(4 * TAU * t))
        add("Body", dip * down(.01))
        add("Neck", graze[0] * reach_, 3.0 * across)
        add("Neck2", graze[1] * (.80 * down(.025) + .20 * peck if bird else down(.025)), 2.5 * across)
        add("Head", graze[2] * (.80 * down(.045) + .20 * peck if bird else down(.045)) + bite, 2.0 * across, 1.5 * across)
        if not bird:                                     # adelanta una mano para llegar mejor
            moving = pulse(t, .10, .15, .16, .22) + pulse(t, .84, .89, .90, .96)
            feet["FrontL"][0] += .11 * pulse(t, .10, .22, .84, .96)
            feet["FrontL"][1] += .035 * moving
            shift[0] += .012 * down()
    else:
        kind = p["third"]
        if kind == "flap":                               # ahuecar las alas, batirlas despacio y recolocarse
            open_ = pulse(t, .10, .24, .42, .56)
            beat = open_ * (.55 - .45 * cos(13 * TAU * t))
            add("WingL", 0, 0, 52 * beat)
            add("WingR", 0, 0, -52 * beat)
            add("Body", -6 * open_)
            add("Neck", -7 * pulse(t - .01, .08, .23, .44, .58))
            add("Head", 5 * pulse(t - .02, .08, .23, .44, .58))
            shift[2] += .012 * open_
            add("Tail", 0, 7 * pulse(t, .66, .74, .84, .94) * sin(17 * TAU * t))
        elif kind in ("alert", "sniff"):                 # levantar la cabeza y escuchar u olfatear
            up = lambda lag=0.0: pulse(t - lag, .06, .22, .70, .92)
            turn = lambda lag=0.0: pulse(t - lag, .28, .38, .48, .58) - pulse(t - lag, .48, .60, .68, .82)
            k = 1.0 if kind == "alert" else .8
            add("Body", -1.2 * up(.02))
            add("Neck", -9 * k * up(.02), 5 * turn(.02))
            add("Neck2", -7 * k * up(.01), 6 * turn(.01))
            add("Head", (12 if kind == "alert" else 2) * k * up(), 8 * turn(), 2 * turn())
            if kind == "sniff":
                add("Head", 1.8 * up() * sin(25 * TAU * t) * (.6 + .4 * sin(3 * TAU * t)))
            wag(p["tail"] * 9 * pulse(t, .30, .40, .56, .70) * sin(13 * TAU * t))
        elif kind == "rest":                             # descansar una pata trasera y espantar moscas
            lean = pulse(t, .04, .24, .72, .94)
            shift[1] += -.035 * lean
            shift[2] -= .010 * lean
            feet["BackL"][0] += .05 * lean
            feet["BackL"][1] += .035 * lean
            add("Body", 0, 0, -1.6 * lean)
            add("Neck", 7 * pulse(t - .02, .04, .30, .68, .94))
            add("Neck2", 5 * pulse(t - .03, .04, .30, .68, .94))
            add("Head", 3 * pulse(t - .04, .04, .30, .68, .94))
            wag(p["tail"] * 15 * pulse(t, .22, .34, .62, .78) * sin(10 * TAU * t))
        else:                                            # sacudir la cabeza con calma y mover la cola
            shake = lambda lag=0.0: pulse(t - lag, .12, .20, .27, .38) * sin(22 * TAU * (t - lag))
            low = pulse(t, .06, .20, .28, .46)
            add("Neck", 6 * low, 0, 2.0 * shake(.012))
            add("Neck2", 4 * low, 0, 3.0 * shake(.006))
            add("Head", -2 * low, 2.0 * shake(), 7.0 * shake())
            wag(p["tail"] * 15 * pulse(t, .46, .58, .80, .94) * sin(10 * TAU * t))
    return rot, tuple(shift), feet


# ----------------------------------------------------------------------------
# Fotogramas
# ----------------------------------------------------------------------------

def animate(rig, species, graze, dip=4.5):
    """Graba todas las animaciones en el armature y devuelve la acción, para compartirla entre niveles."""
    p = PROFILES[species]
    bones = rig.data.bones
    bird = "WingL" in bones
    legs = {}
    for name in ("BackL", "BackR", "FrontL", "FrontR"):
        up, low = f"{name[:-1]}Up{name[-1]}", f"{name[:-1]}Low{name[-1]}"
        if up in bones:
            legs[name] = Leg(bones, up, low)
    hip = sum(leg.hip for leg in legs.values()) / len(legs)
    start, end = walk_range(p)
    # Banished mueve al animal según lo que avanza «root» durante Walk.
    distance = 2 * hip * math.sin(math.radians(p["swing"])) / p["duty"] * p["cycles"]
    rest = {b.name: b.matrix_local.to_3x3() for b in bones}
    for bone in rig.pose.bones:
        bone.rotation_mode = "QUATERNION"
    spans = [("Walk", start, end)] + [(f"Idle{i}", *r) for i, r in enumerate(IDLES)]
    for frame in range(LAST_FRAME + 1):
        name, first, last = min(spans, key=lambda s: max(s[1] - frame, frame - s[2], 0))
        t = (frame - first) / (last - first)
        resting = frame < 5                              # los primeros fotogramas son la postura de modelado
        rot, shift, feet = pose(name, t % 1.0 if t != 1 else 0.0, p, legs, graze, dip, bird)
        if resting:
            rot, shift, feet = {}, (0, 0, 0), {key: (0, 0) for key in legs}
        rig.location.x = 0.0 if resting else distance * t if name == "Walk" else 0.0
        rig.keyframe_insert("location", frame=frame)
        rot = {k: tuple(v) for k, v in rot.items()}
        for key, leg in legs.items():
            dx, dz = feet[key]
            up, low = (0, 0) if resting else leg.solve((dx - shift[0]) * hip, (dz - shift[2]) * hip)
            lean = -math.degrees(shift[1] * hip / leg.hip)   # el pie no se mueve cuando el cuerpo se ladea
            rot[leg.up], rot[leg.low] = (up, 0, lean), (low, 0, 0)
        for bone in rig.pose.bones:
            pitch, yaw, roll = (math.radians(a) for a in rot.get(bone.name, (0, 0, 0)))
            turn = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(pitch, 3, "Y") @ Matrix.Rotation(roll, 3, "X")
            base = rest[bone.name]
            quat = (base.inverted() @ turn @ base).to_quaternion()
            if quat.w < 0:
                quat.negate()
            bone.rotation_quaternion = quat
            bone.keyframe_insert("rotation_quaternion", frame=frame)
            if bone.name == "RootBone":
                bone.location = base.inverted() @ (Vector(shift) * hip)
                bone.keyframe_insert("location", frame=frame)
    return rig.animation_data.action


def share(rig, action):
    """Los tres niveles de un modelo usan exactamente la misma animación."""
    for bone in rig.pose.bones:
        bone.rotation_mode = "QUATERNION"
    data = rig.animation_data_create()
    data.action = action
    if hasattr(action, "slots") and action.slots:
        data.action_slot = action.slots[0]
