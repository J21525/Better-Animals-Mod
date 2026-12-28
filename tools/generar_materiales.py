"""Escribe los recursos, recetas, edificios y oficios de Better Animals.

Uso: python generar_materiales.py --mod BetterAnimalsMod --kit BanishedKit_1.0.7.170910
Necesita Pillow. Los números del equilibrio están en economia_datos.py.
"""

import argparse
import math
import os
import re

from PIL import Image, ImageDraw, ImageFilter

import economia_datos as eco

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET, STRINGS = "UI/AnimalSpriteSheet.rsc", "UI/AnimalStringTable.rsc"


# ============================================================================
# Tablas derivadas
# ============================================================================

def skin_value(animal):
    """Las pieles de un lote valen menos que el cuero que dan: curtir siempre compensa."""
    return max(round(50 * 0.65 / eco.ANIMALS[animal][5]), 1)


def materials():
    """Recursos nuevos: clave -> (texto, valor, paquete, mín, máx, peso, categorías, malla, icono)."""
    out = {}
    for a, (name, low, high, *_, mesh) in eco.ANIMALS.items():
        out["Raw" + a] = (f"Raw {name} Meat", 1, 500, low, high, 1, "Custom0", mesh, ("raw", a))
    for a, (name, *_, mesh) in eco.ANIMALS.items():
        _, low, high = eco.PREPARED[a in eco.SMALL]
        out["Prepared" + a] = (f"Prepared {name} Meat", 2, 500, low, high, 1, "Edible | Protein", mesh, ("prepared", a))
    for key, (name, low, high, icon, _) in eco.MEALS.items():
        mesh = "Mutton" if icon in ("roast", "ham") else "Beef"
        out[key] = (name, 3, 500, low, high, 1, "Edible | Protein", mesh, (icon, key))
    for a, (name, _, _, low, high, need, _) in eco.ANIMALS.items():
        if need:
            out[a + "Skin"] = (f"{name} Skin", skin_value(a), 100, low, high, 4, "Custom1", "Leather", ("skin", a))
    out["Feathers"] = ("Feathers", 2, 200, 3, 4, 1, "Custom1", "Wool", ("feathers", ""))
    out["LlamaWool"] = ("Llama Wool", 5, 100, 4, 5, 4, "Custom1", "Wool", ("wool", "Llama"))
    for a in eco.MILK:
        out[a + "Milk"] = (f"{eco.ANIMALS[a][0]} Milk", 1, 1000, 10, 10, 1, "Edible | Protein", "Ale", ("milk", a))
    return out


def recipes_butchery():
    out = []
    for a, (name, *_) in eco.ANIMALS.items():
        need = eco.PREPARED[a in eco.SMALL][0]
        out.append(("Prepared" + a, {"Raw" + a: need}, f"Prepared {name} Meat [{need} Raw]", "Food"))
    for key, (name, _, _, _, options) in eco.MEALS.items():
        for needs, text in options:
            out.append((key, {k.replace("Raw:", "Raw"): v for k, v in needs.items()}, f"{name} [{text}]", "Food"))
    return out


def recipes_tannery():
    out = [("Leather", {a + "Skin": v[5]}, f"Leather [{v[5]} {v[0]} Skins]", "Textile") for a, v in eco.ANIMALS.items() if v[5]]
    out.sort(key=lambda r: r[1] != {"CowSkin": eco.ANIMALS["Cow"][5]})
    out.append(("Wool", {"LlamaWool": 5}, "Wool [5 Llama Wool]", "Textile"))
    out.append(("WinterCoat", {"Leather": 2, "Feathers": 6}, "Winter Coat [2 Leather, 6 Feathers]", "Clothing"))
    return out


def drops(animal):
    out = ["Raw" + animal]
    if eco.ANIMALS[animal][5]:
        out.append(animal + "Skin")
    if animal in eco.FEATHERS:
        out.append("Feathers")
    return out


# ============================================================================
# Iconos
# ============================================================================

MEAT = {"Chicken": "dc9a86", "Duck": "b0504a", "Turkey": "cf8576", "GuineaPig": "c87468", "Rabbit": "d6897c", "Goat": "a83a36",
        "Sheep": "b2403c", "Llama": "9c3432", "Pig": "d97f7c", "Donkey": "86282b", "Horse": "7a2226", "Cow": "a82a2a", "Deer": "74201f",
        "Bear": "661c1e", "Bison": "8a2323", "Fox": "a4524a", "Wolf": "8c3d39"}
COAT = {"Rabbit": "a9a9ab", "Goat": "d5d0c4", "Sheep": "cdbfa0", "Llama": "b8703a", "Pig": "cf9a86", "Donkey": "b48c5c", "Horse": "4a4644",
        "Cow": "8d5836", "Deer": "8f6b45", "Bear": "6a3f25", "Bison": "5d4632", "Fox": "bd5b28", "Wolf": "8b7f6c"}


def rgb(code):
    return tuple(int(code[i:i + 2], 16) for i in (0, 2, 4))


def tone(color, k):
    return tuple(max(0, min(255, int(c * k))) for c in color)


class Pen:
    """Dibujo a 384 px sobre una cuadrícula de 96."""

    def __init__(self):
        self.image = Image.new("RGBA", (384, 384))
        self.draw = ImageDraw.Draw(self.image)

    @staticmethod
    def curve(points, steps=10):
        """Curva cerrada que pasa por los puntos."""
        n, out = len(points), []
        for i in range(n):
            p = [points[(i + k - 1) % n] for k in range(4)]
            for s in range(steps):
                t = s / steps
                out.append(tuple(0.5 * (2 * p[1][k] + (p[2][k] - p[0][k]) * t + (2 * p[0][k] - 5 * p[1][k] + 4 * p[2][k] - p[3][k]) * t * t
                                        + (3 * p[1][k] - p[0][k] - 3 * p[2][k] + p[3][k]) * t ** 3) for k in (0, 1)))
        return out

    def blob(self, points, color, line=None, width=0, smooth=True):
        pts = [(x * 4, y * 4) for x, y in (self.curve(points) if smooth else points)]
        self.draw.polygon(pts, fill=color)
        if line:
            self.draw.line(pts + pts[:2], fill=line, width=width * 4, joint="curve")

    def oval(self, x0, y0, x1, y1, color, line=None, width=0):
        self.draw.ellipse((x0 * 4, y0 * 4, x1 * 4, y1 * 4), fill=color, outline=line, width=width * 4)

    def stroke(self, points, color, width):
        pts = [(x * 4, y * 4) for x, y in points]
        self.draw.line(pts, fill=color, width=int(width * 4), joint="curve")
        r = width * 2
        for x, y in (pts[0], pts[-1]):
            self.draw.ellipse((x - r, y - r, x + r, y + r), fill=color)


STEAK = [(10, 44), (22, 20), (48, 12), (74, 20), (86, 42), (78, 64), (54, 66), (38, 80), (18, 72)]


def draw_item(kind, animal):
    p = Pen()
    if kind == "raw":
        c = rgb(MEAT[animal])
        if animal in eco.SMALL and animal != "Fox":  # pieza entera, pequeña
            p.stroke([(66, 66), (82, 82)], (236, 224, 200), 9)
            p.blob([(16, 38), (30, 16), (56, 16), (74, 38), (74, 64), (56, 72), (30, 64)], tone(c, .72))
            p.blob([(20, 38), (32, 21), (54, 20), (69, 39), (69, 60), (54, 66), (33, 59)], c)
            p.blob([(28, 36), (36, 27), (50, 27), (44, 36), (34, 44)], tone(c, 1.22))
        else:
            p.blob(STEAK, (238, 214, 196))
            p.blob([(48 + (x - 48) * .86, 45 + (y - 45) * .84) for x, y in STEAK], c, tone(c, .7), 1)
            for a, b in (((26, 40), (44, 30)), ((40, 52), (62, 40)), ((26, 60), (40, 58)), ((56, 28), (70, 34))):
                p.stroke([a, ((a[0] + b[0]) / 2, a[1] - 7), b], tone(c, 1.45), 2.5)
            p.oval(60, 44, 72, 56, (240, 226, 206), tone(c, .6), 1)
    elif kind == "prepared":
        c = tone(rgb(MEAT[animal]), 1.0)
        c = tuple(int(a * .35 + b * .65) for a, b in zip(c, (142, 82, 42)))
        p.oval(4, 34, 92, 88, (112, 78, 48))
        p.oval(8, 34, 88, 82, (168, 122, 76))
        for i, x in enumerate((60, 42, 24)):
            p.blob([(x - 12, 40), (x, 26), (x + 16, 34), (x + 18, 54), (x + 4, 68), (x - 10, 60)], tone(c, .62))
            p.blob([(x - 9, 42), (x, 31), (x + 12, 37), (x + 14, 53), (x + 4, 63), (x - 7, 57)], tone(c, 1.35))
        p.blob([(60, 20), (74, 14), (84, 22), (76, 34), (64, 32)], (92, 132, 54), (54, 84, 34), 1)
    elif kind == "skin":
        c = rgb(COAT[animal])
        hide = [(48, 8), (56, 20), (74, 14), (84, 8), (88, 18), (74, 34), (72, 52), (86, 70), (82, 82), (64, 72), (52, 78), (48, 92),
                (44, 78), (32, 72), (14, 82), (10, 70), (24, 52), (22, 34), (8, 18), (12, 8), (22, 14), (40, 20)]
        p.blob(hide, tone(c, .55))
        p.blob([(48 + (x - 48) * .92, 47 + (y - 47) * .92) for x, y in hide], c)
        p.blob([(48, 18), (58, 34), (58, 56), (48, 76), (38, 56), (38, 34)], tone(c, 1.18))
        p.stroke([(48, 20), (48, 74)], tone(c, .78), 2)
        if animal == "Cow":
            for q in ((28, 28, 42, 42), (56, 52, 70, 64), (54, 24, 64, 34)):
                p.oval(*q, (226, 216, 198))
    elif kind == "feathers":
        for (x0, y0), (x1, y1), c in (((18, 84), (34, 10), (150, 146, 140)), ((30, 86), (84, 26), (240, 236, 226)), ((22, 88), (62, 12), (196, 172, 138))):
            dx, dy = x1 - x0, y1 - y0
            n = math.hypot(dx, dy)
            u, v = (dx / n, dy / n), (-dy / n, dx / n)
            at = lambda t, s: (x0 + u[0] * n * t + v[0] * s, y0 + u[1] * n * t + v[1] * s)
            p.blob([at(.22, 0), at(.40, 9), at(.70, 11), at(1, 1), at(.72, -9), at(.42, -8)], c, tone(c, .55), 1)
            p.stroke([at(0, 0), at(.95, 0)], tone(c, .6), 2)
    elif kind == "wool":
        for x, y, r in ((34, 50, 24), (60, 46, 24), (48, 32, 22), (48, 60, 24)):
            p.oval(x - r, y - r, x + r, y + r, (150, 84, 42))
        for x, y, r in ((34, 48, 21), (60, 44, 21), (48, 30, 19), (48, 58, 21)):
            p.oval(x - r, y - r, x + r, y + r, (212, 140, 82))
            p.draw.arc(((x - r * .5) * 4, (y - r * .5) * 4, (x + r * .5) * 4, (y + r * .5) * 4), 20, 290, fill=(166, 98, 54), width=10)
    elif kind == "milk":
        c = {"Cow": (152, 92, 52), "Donkey": (150, 128, 98), "Goat": (108, 124, 140), "Llama": (190, 116, 58)}[animal]
        p.draw.arc((200, 120, 328, 280), -100, 100, fill=tone(c, .65), width=30)
        p.blob([(26, 14), (58, 14), (56, 28), (68, 44), (68, 74), (58, 86), (26, 86), (16, 74), (16, 44), (28, 28)], tone(c, .6))
        p.blob([(29, 18), (55, 18), (52, 30), (64, 46), (64, 72), (56, 82), (28, 82), (20, 72), (20, 46), (32, 30)], c)
        p.blob([(28, 34), (26, 48), (26, 68), (32, 74), (32, 50)], tone(c, 1.35))
        p.oval(26, 8, 58, 22, (250, 248, 240), tone(c, .6), 2)
    elif kind == "sausage":
        for pts in ([(10, 30), (30, 46), (58, 42), (80, 22)], [(16, 56), (36, 70), (64, 66), (86, 48)]):
            p.stroke(Pen.curve([pts[0], pts[1], pts[2], pts[3], (48, -20 + pts[0][1])])[0:30], (96, 38, 26), 21)
            p.stroke(Pen.curve([pts[0], pts[1], pts[2], pts[3], (48, -20 + pts[0][1])])[0:30], (178, 80, 52), 16)
            p.stroke([(pts[1][0] - 6, pts[1][1] - 5), (pts[2][0], pts[2][1] - 4)], (222, 134, 100), 3)
    elif kind == "cured":
        p.stroke([(48, 4), (48, 18)], (186, 160, 112), 4)
        p.blob([(48, 14), (66, 26), (76, 54), (66, 84), (48, 90), (30, 84), (20, 54), (30, 26)], (84, 32, 26))
        p.blob([(48, 20), (62, 30), (70, 54), (62, 79), (48, 84), (34, 79), (26, 54), (34, 30)], (140, 56, 44))
        for y in (34, 50, 66):
            p.stroke([(26, y), (48, y + 7), (70, y)], (218, 196, 152), 3)
        p.stroke([(48, 18), (48, 86)], (218, 196, 152), 3)
    elif kind == "ham":
        p.stroke([(66, 30), (84, 10)], (238, 226, 204), 10)
        p.oval(78, 4, 90, 14, (238, 226, 204))
        p.blob([(66, 24), (76, 40), (64, 72), (38, 88), (14, 76), (12, 50), (34, 28)], (104, 46, 28))
        p.blob([(62, 30), (69, 42), (58, 68), (37, 82), (20, 72), (19, 52), (38, 34)], (184, 92, 52))
        p.oval(20, 50, 46, 78, (228, 140, 122), (242, 214, 190), 4)
        p.oval(30, 60, 38, 68, (244, 232, 212))
    elif kind == "roast":
        body = {"RoastChicken": (196, 122, 52), "DuckConfit": (150, 78, 38), "RoastTurkey": (176, 96, 40)}[animal]
        p.oval(4, 50, 92, 90, (92, 92, 96))
        p.oval(8, 50, 88, 84, (164, 164, 168))
        p.blob([(12, 56), (22, 28), (48, 16 if animal != "DuckConfit" else 24), (74, 28), (84, 56), (66, 74), (30, 74)], tone(body, .6))
        p.blob([(17, 55), (26, 32), (48, 21 if animal != "DuckConfit" else 29), (70, 32), (79, 55), (64, 69), (32, 69)], body)
        p.blob([(28, 42), (40, 28), (56, 28), (48, 38), (34, 50)], tone(body, 1.35))
        for s in (-1, 1):
            p.stroke([(48 + s * 30, 58), (48 + s * 40, 40)], (240, 228, 204), 6)
            p.blob([(48 + s * 14, 60), (48 + s * 22, 46), (48 + s * 36, 48), (48 + s * 34, 64), (48 + s * 22, 72)], tone(body, 1.12), tone(body, .6), 1)
    elif kind == "stew":
        c = {"RabbitStew": (196, 134, 62), "BeefStew": (132, 62, 34), "MuttonStew": (150, 128, 58), "HunterStew": (92, 60, 40)}[animal]
        p.blob([(8, 42), (88, 42), (82, 72), (66, 88), (30, 88), (14, 72)], (84, 60, 42))
        p.blob([(14, 46), (82, 46), (76, 70), (62, 82), (34, 82), (20, 70)], (138, 100, 68))
        p.oval(6, 26, 90, 58, (84, 60, 42))
        p.oval(11, 30, 85, 54, c)
        for x, y, q in ((28, 36, (206, 108, 40)), (48, 33, (112, 58, 38)), (62, 39, (226, 200, 120)), (40, 43, (98, 134, 58)), (68, 33, (112, 58, 38))):
            p.oval(x - 7, y - 4, x + 7, y + 6, q, tone(q, .6), 1)
        for x in (34, 50, 66):
            p.stroke([(x, 22), (x - 4, 15), (x + 3, 9), (x, 3)], (226, 226, 226, 150), 3)
    elif kind == "skewer":
        for d in (0, 24):
            p.stroke([(8, 66 + d * .8), (88, 14 + d * .8)], (202, 172, 116), 4)
            for i, c in enumerate(((150, 76, 38), (194, 60, 42), (164, 88, 44), (104, 140, 58), (150, 76, 38))):
                x, y = 22 + i * 13, 57 - i * 8.5 + d * .8
                p.oval(x - 9, y - 10, x + 9, y + 10, c, tone(c, .55), 1)
    elif kind == "jerky":
        for x, h, c in ((22, 74, (120, 42, 28)), (46, 82, (146, 56, 34)), (70, 70, (108, 38, 26))):
            p.blob([(x - 10, 12), (x + 9, 14), (x + 11, h * .6), (x + 5, h), (x - 7, h - 5), (x - 11, h * .5)], c, tone(c, .55), 2)
            p.stroke([(x - 3, 22), (x + 2, h * .5), (x - 2, h - 14)], tone(c, 1.6), 2.5)
        p.stroke([(4, 12), (92, 12)], (190, 158, 104), 4)
    elif kind == "pie":
        p.blob([(8, 50), (88, 50), (78, 82), (18, 82)], (126, 96, 70), (78, 56, 40), 2, False)
        p.oval(4, 24, 92, 66, (146, 92, 42))
        p.oval(9, 24, 87, 60, (220, 164, 88))
        for s in (-1, 1):
            p.stroke([(48 - s * 4, 32), (48 + s * 16, 52)], (150, 86, 38), 4)
        p.stroke([(28, 42), (68, 42)], (150, 86, 38), 4)
    return p.image


def finish(image, animal, sizes):
    """Contorno oscuro, y el animal en la esquina para distinguir unas carnes de otras."""
    if animal:
        badge = Image.open(os.path.join(HERE, "iconos_animales", animal + ".png")).convert("RGBA")
        badge = badge.crop(badge.getbbox())
        k = 232 / max(badge.size)
        badge = badge.resize((int(badge.width * k), int(badge.height * k)), Image.LANCZOS)
        badge = Image.merge("RGBA", [c.point(lambda v: min(int(v * 1.25), 255)) for c in badge.split()[:3]] + [badge.split()[3]])
        at = (384 - badge.width - 6, 384 - badge.height - 6)
        halo = Image.new("L", image.size)
        halo.paste(badge.split()[3], at)
        halo = halo.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(3))
        image.paste((24, 19, 15, 255), (0, 0), halo)
        image.alpha_composite(badge, at)
    edge = image.split()[3].filter(ImageFilter.MaxFilter(9))
    out = Image.new("RGBA", image.size, (28, 22, 18, 255))
    out.putalpha(edge.point(lambda v: int(v * .8)))
    out.alpha_composite(image)
    return [out.resize((s, s), Image.LANCZOS) for s in sizes]


def white_icon(kind):
    """Iconos blancos de la barra de herramientas y de los oficios."""
    p, w, off = Pen(), (255, 255, 255), (0, 0, 0, 0)
    if kind == "Butcher":  # hacha de carnicero sobre un hueso
        p.blob([(10, 14), (66, 14), (66, 50), (22, 50), (10, 42)], w, None, 0, False)
        p.stroke([(64, 22), (88, 22)], w, 9)
        p.oval(17, 20, 25, 28, off)
        p.stroke([(22, 76), (72, 76)], w, 8)
        for x in (18, 76):
            for y in (70, 82):
                p.oval(x - 8, y - 7, x + 8, y + 7, w)
    else:  # piel tensada en un bastidor
        for a, b in (((10, 8), (10, 90)), ((86, 8), (86, 90)), ((4, 14), (92, 14)), ((4, 84), (92, 84))):
            p.stroke([a, b], w, 6)
        p.blob([(48, 22), (58, 30), (74, 24), (70, 44), (74, 74), (58, 68), (48, 78), (38, 68), (22, 74), (26, 44), (22, 24), (38, 30)], w)
        for a, b in (((74, 25), (84, 16)), ((22, 25), (12, 16)), ((74, 73), (84, 82)), ((22, 73), (12, 82))):
            p.stroke([a, b], w, 3)
    return p.image


# ============================================================================
# Archivos .rsc
# ============================================================================

class Mod:
    def __init__(self, folder, kit):
        self.folder, self.kit = folder, kit

    def read(self, path):
        with open(os.path.join(self.folder, path), encoding="utf-8", newline="") as f:
            return f.read().replace("\r\n", "\n")

    def original(self, path):
        with open(os.path.join(self.kit, "resource", path), encoding="latin-1", newline="") as f:
            return f.read().replace("\r\n", "\n")

    def write(self, path, text):
        path = os.path.join(self.folder, path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\r\n") as f:
            f.write(text.strip("\n") + "\n")


def template(key):
    return f"Template/RawMaterial{key}.rsc"


def raw_material(key, data):
    _, value, stack, low, high, weight, flags, mesh, _ = data
    return f"""
// layout of the entity
ComponentDescription resource
{{
	// how often to update
	UpdatePriority _updatePriority = Fourth;
	
	// declare types that will be used
	Description _descriptions
	[
		"value",
		"map",
		"model",
		"work",
		"rawmaterial",
	]
}}

ValueDescription value
{{
	SpriteSheet _spriteSheet = "{SHEET}";
	String _spriteName = "{key}Small";
	StringTable _stringTable = "{STRINGS}";
	String _stringName = "{key}";
		
	// how much the item is worth, +- some tolerance
	int _baseValue = {value};

	// how much is sold in a single sale
	int _stackCount = {stack};
}}

MapDescription map
{{
	PathType _pathType = Obstacle;
	bool _addOnCreate = true;
}}

ModelDescription model
{{
	MeshGroup _meshes
	[
		{{ GraphicsMesh _mesh [ "Models\\Resources\\{mesh}Mesh.rsc" ] }}
	]

	int _displayIndex = 0;
	int _subIndex = 0;	
	bool _randomIndex = false;
}}

WorkDescription work
{{
	int _defaultWorkers = 1;
}}

RawMaterialDescription rawmaterial
{{
	SpriteSheet _spriteSheet = "{SHEET}";
	StringTable _stringTable = "{STRINGS}";
	String _name = "{key}";
		
	int _lowCreateCount = {low};
	int _highCreateCount = {high};
	int _weight = {weight};
	int _createChance = 1;

	RawMaterialFlags _flags = {flags};

	float _carryScale = 0.5;
}}
"""


def block(text, kind, name, body):
    """Cambiar el contenido de un objeto de un .rsc."""
    pattern = re.compile(rf"^{kind} {name}\b[^\n{{]*\s*\{{.*?^\}}", re.S | re.M)
    assert pattern.search(text), (kind, name)
    return pattern.sub(lambda _: f"{kind} {name}\n{{\n{body.strip(chr(10))}\n}}", text, count=1)


def building(mod, name, key, width, height, solid, work, cost, volume, flags, recipes, profession, limit):
    """Plantilla de un edificio, a partir de la sastrería del juego."""
    text = mod.original("Template/Tailor.rsc")
    text = text.replace("TailorLocationDescription marketlocation { }\n", "")
    text = text.replace('"Common.rsc:fireProduction"', '"Template/Common.rsc:fireProduction"')
    text = text.replace('"ToolMaker.rsc:inventoryTab"', '"Template/ToolMaker.rsc:inventoryTab"')
    for part in ("Build01Picking", "Build02Picking", "Picking", "Build01Mesh", "Build02Mesh", "Mesh", "Points"):
        text = text.replace(f"Models\\Buildings\\Tailor\\Tailor{part}.rsc", f"Models\\BA_{key}{part}.rsc")
    text = block(text, "ToolbarDescription", "toolbar", f"""
	SpriteSheet _spriteSheet = "{SHEET}";
	String _spriteName = "Build{key}";

	StringTable _stringTable = "{STRINGS}";
	String _stringName = "{key}";
	String _stringNameLwr = "{key}Lwr";
	String _toolTip = "{key}Tip";

	String _statusStrings
	[
		"CreateOk",
		"CreateBlocked",		
	]

	int _group = 2;""")
    row = lambda cells: "\n\t\t ".join(cells)
    place = row(["0" * width] * (height - 1) + ["1" * width])
    free = (width - solid[0]) // 2
    path = row(["_" * width] + ["_" * free + "#" * solid[0] + "_" * free] * solid[1] + ["." * width])
    text = block(text, "CreatePlacedDescription", "createplaced", f"""
	PathBits _placeBits = Normal | Obstacle;

	int _width = {width};
	int _height = {height};
	int _footprintRotation = 0;
	
	PathBits _placeBitArray
	[
		Normal | Obstacle,
		Normal | Obstacle | Fast | Faster,
	]
	String _placeBitmap =
		"{place}";

	ComponentDescription _allowAndRemove = "Template/Clear.rsc";""")
    text = block(text, "MapDescription", "map", f"""
	PathType _pathType = Immovable;
	String _pathBitmap =
		"{path}";

	bool _addToOverhead = true;
	Color _mapColor = 0xFF545454;""")
    text = block(text, "DecalDescription", "decal", f"""
	MaterialInstance _materials 
	[ 
		"Models/MaterialInstance/BA_{key}FootprintMaterial.rsc" 
		"Models/MaterialInstance/BA_{key}FootprintDamageMaterial.rsc" 
	]
	bool _tiled = false;
	float _initialAlpha = 0.5;
	
	float _mapWidth = {512 if width <= 8 else 1024}.0;

	DecalLocation _decalLocations
	[
		{{
			float _x0 = 0.0;
			float _y0 = 0.0;
			float _x1 = {width * 64}.0;
			float _y1 = {height * 64}.0;	
		}}
	]""")
    text = block(text, "ParticleDescription", "particle", f"""
	PointList _pointList = "Models\\BA_{key}Points.rsc";

	ParticleAttachment _systems 
	[
		{{
			Time _fadeInOutTime = 2.0;
			bool _addOnCreate = false;
			bool _addOnNotify = false;
			Particle _particle = "ParticleSystems\\Fire\\FireMedium.rsc";
		}}
		{{
			bool _addOnCreate = false;
			Particle _particle = "ParticleSystems\\ChimneySmoke\\ChimneySmoke.rsc";
			String _attachNode = "smoke1";
		}}
	]""")
    text = block(text, "StorageDescription", "storage", f"""
	RawMaterialFlags _storageFlags = {flags};
	bool _areaBasedLimit = false;
	bool _available = false;
	int _volumeLimit = {volume};""")
    text = block(text, "WorkDescription", "work", """
	int _defaultWorkers = 1;

	bool _allowCountChange = true;
	int _minWorkerCount = 1;
	int _maxWorkerCount = 2;""")
    text = block(text, "WorkPlaceDescription", "workplace", f"""
	Profession _profession = "Profession/Profession.rsc:{profession}";
	Profession _pickupProfession = "Profession/Profession.rsc:{profession}";""")
    needs = "\n".join(f"""		{{
			ComponentDescription _rawMaterial = "{template(m)}";
			int _count = {n};
		}}""" for m, n in cost.items())
    text = block(text, "BuildDescription", "build", f"""
	int _workRequired = {work};

	BuildRequirement _buildRequirement
	[
{needs}
	]""")
    products = []
    for i, (product, needs, _, group) in enumerate(recipes):
        items = "\n".join(f"""				{{
					ComponentDescription _material = "{template(m)}";
					int _count = {n};
				}}""" for m, n in needs.items())
        products.append(f"""		{{
			ComponentDescription _produceMaterial = "{template(product)}";
			ConsumeRawMaterial _consumeMaterials
			[
{items}
			]
			ResourceLimit _resourceLimit = {group};
			String _requirements = "{key}Recipe{i}";
		}}""")
    body = "\n".join(products)
    text = block(text, "ConsumeProduceDescription", "consumeproduce", f"""
	Product _products
	[
{body}
	]
	StringTable _stringTable = "{STRINGS}";
	int _workRequired = 8;
	float _workTime = 4.0;""")
    text = text.replace('"Dialog/Production.rsc:production"', '"Dialog/Production.rsc:production4"')
    text = text.replace("enableTailorWorkButton", f"enable{key}WorkButton").replace("labelTailorWork", f"label{key}Work")
    text = text.replace('	String _spriteName = "TailorWork";', f'	SpriteSheet _spriteSheet = "{SHEET}";\n	String _spriteName = "{key}Work";')
    label, sprite = {"Food": ("Food", "Potato"), "Textile": ("Textile", "Leather")}[limit]
    text = text.replace("ResourceLimit _resourceLimit = Clothing;\n}", f"ResourceLimit _resourceLimit = {limit};\n}}")
    text = text.replace('"ClothesLimitTip"', f'"{label}LimitTip"').replace('"ClothesLimit"', f'"{label}Limit"')
    text = text.replace('	String _spriteName = "WinterCoat";', f'	String _spriteName = "{sprite}";')
    assert "Tailor" not in text, re.findall(r".*Tailor.*", text)
    mod.write(f"Template/{key}.rsc", text)

    skin = '''
	Skin _skins
	[
		{
			MaterialInstance _materials
			[
				"Models\\MaterialInstance\\BA_Buildings.rsc:damage"
			]
		}
	]
'''
    for part, node in (("Build01", "build01"), ("Build02", "build02"), ("", "mesh")):
        mod.write(f"Models/BA_{key}{part}Mesh.rsc", f"""
GraphicsMesh resource
{{
	String _meshName = "Models\\BA_{key}.fbx";

	DetailLevel _detailLevel
	[
		{{
			float _transitionDistance = 10000.0;
			String _subObject = "{node}";
			ImageBuffer _image = "Models\\MaterialInstance\\BA_{key}{part}AO.rsc";
		}}
	]
{skin}}}

EdgeMesh edge
{{
	GraphicsMesh _graphicsMesh = "resource";

	MaterialInstance _maskMaterial = "Material/SelectionMask/SelectionMask.rsc";
	MaterialInstance _skinMaskMaterial = "Material/SelectionMask/SelectionMaskSkin.rsc";
	MaterialInstance _edgeMaterial = "Material/SelectionEdge/SelectionEdge.rsc";
	MaterialInstance _skinEdgeMaterial = "Material/SelectionEdge/SelectionEdgeSkin.rsc";
}}
""")
        mod.write(f"Models/BA_{key}{part}Picking.rsc", f"""
PickingMesh resource
{{
	String _meshName = "Models\\BA_{key}.fbx";
	String _subObject = "{node}";
}}
""")
        mod.write(f"Models/MaterialInstance/BA_{key}{part}AO.rsc", f"""
ImageBuffer resource : "Texture/AOTexture.rsc"
{{
	String _imageName = "Models\\MaterialInstance\\BA_{key}{part}AO.png";
}}
""")
    mod.write(f"Models/BA_{key}Points.rsc", f"""
PointList resource
{{
	String _meshName = "Models\\BA_{key}.fbx";
	String _subObject = "points";
}}
""")
    base = f"Models/MaterialInstance/BA_{key}Footprint"
    mod.write(base + "Texture.rsc", f"""
ImageBuffer resource : "Texture/DecalTexture.rsc"
{{
	String _imageName = "Models\\MaterialInstance\\BA_{key}Footprint.png";
}}
""")
    diffuse = f"""		{{
			String _name = "diffuse";
			ImageBuffer _texture = "Models\\MaterialInstance\\BA_{key}FootprintTexture.rsc";
		}}"""
    damage = """
		{
			String _name = "damage";
			ImageBuffer _texture = "Terrain\\TiledDecals\\DamageTexture.rsc";
		}"""
    for suffix, material, extra in (("Material", "TerrainDecal", ""), ("DamageMaterial", "TerrainDamageDecal", damage)):
        mod.write(base + suffix + ".rsc", f"""
MaterialInstance resource
{{
	Material _material = "Material\\TerrainDecal\\{material}Material.rsc";
	Texture _textures
	[ 
{diffuse}{extra}
	]
}}
""")


def shared_files(mod):
    """Texturas, oficios y barra de herramientas comunes a los dos edificios."""
    texture = lambda name, file: f"""		{{
			String _name = "{name}";
			ImageBuffer _texture = "{file}";
		}}
"""
    diffuse = texture("diffuse", "Models\\MaterialInstance\\BA_BuildingsTexture.rsc")
    damage, snow = texture("damage", "Models\\Buildings\\DamageTexture.rsc"), texture("snow", "Terrain\\TerrainSnowTexture.rsc")
    mod.write("Models/MaterialInstance/BA_Buildings.rsc", "\n\n".join(f"""MaterialInstance {name}
{{
	Material _material = "Material\\OpaqueSnow\\{file}.rsc";
	Texture _textures
	[ 
{body}	]
}}""" for name, file, body in (("resource", "OpaqueSnowMaterial", diffuse + snow), ("damage", "OpaqueSnowDamageMaterial", diffuse + damage + snow))))
    mod.write("Models/MaterialInstance/BA_BuildingsTexture.rsc", """
ImageBuffer resource : "Texture/ModelTexture.rsc"
{
	String _imageName = "Models\\MaterialInstance\\BA_Buildings.png";
	AddressMode _addressU = Clamp;
	AddressMode _addressV = Clamp;
}
""")
    with open(os.path.join(mod.kit, "example", "building", "Texture", "DecalTexture.rsc"), encoding="latin-1") as f:
        mod.write("Texture/DecalTexture.rsc", f.read())
    mod.write("Profession/Profession.rsc", "\n\n".join(f"""Profession {key.lower()}
{{
	StringTable _stringTable = "{STRINGS}";
	SpriteSheet _spriteSheet = "{SHEET}";

	String _text = "Profession{key}";
	String _toolTipText = "Profession{key}Tip";
	String _deathText = "Profession{key}Death";

	int _sortPriority = {order};
	bool _transient = false;

	RandomSelection _deathSelector
	{{
		float _years = 50;
		float _population = 100;
	}}
}}""" for key, order in (("Butcher", 660), ("Tanner", 1290))))
    mod.write("BuildingToolbar.rsc", "\n\n".join(f"""Toolbar {key.lower()}
{{
	Toolbar _parent = "Game\\Toolbar.rsc:{group}";
	int _sortPriority = {order};

	Action _action = Tool;
	ComponentDescription _tool = "Template/{key}.rsc";

	bool _autoHotKey = true;
}}""" for key, group, order in (("Butchery", "food", 700), ("Tannery", "resources", 550))))


def storage_overrides(mod):
    """Los almacenes del juego no aceptan las categorías nuevas: Custom0 (carne cruda) y Custom1 (pieles)."""
    for name in ("Citizen", "StorageBarn", "StorageCart", "TradingPost"):
        text = mod.original(f"Template/{name}.rsc")
        text, n = re.subn(r"(RawMaterialFlags _storageFlags = [^;]+);", r"\1 | Custom0 | Custom1;", text)
        assert n == 1, name
        if name == "TradingPost":
            text = text.replace('String _text = "AlcoholLimitShort"; }\n', 'String _text = "AlcoholLimitShort"; }\n'
                                '		{ RawMaterialFlags _flags = Custom0; String _spriteName = "BeefSmall"; String _text = "MeatLimitShort"; }\n'
                                '		{ RawMaterialFlags _flags = Custom1; String _spriteName = "LeatherSmall"; String _text = "TextileLimitShort"; }\n')
            text, n = re.subn(r"(RawMaterialFlags _wantFlags = [^;]*Textile[^;]*);", r"\1 | Custom1;", text)
            assert n == 5 and text.count("Custom0") == 2, n
        mod.write(f"Template/{name}.rsc", text)


def animals(mod):
    def raw_list(keys):
        lines = "\n".join(f'		"{template(k)}"' for k in keys)
        return f"ComponentDescription _rawMaterial\n	[\n{lines}\n	]"

    def edit(path, keys, numbers):
        text = mod.read(path)
        text, n = re.subn(r"ComponentDescription _rawMaterial\s*\[.*?\]", raw_list(keys), text, count=1, flags=re.S)
        assert n == 1, path
        for field, value in numbers.items():
            text, n = re.subn(rf"(\b{field} = )[\d.]+;", rf"\g<1>{value};", text, count=1)
            assert n == 1, (path, field)
        return text

    for file, (animal, area, age, adult, term, extra, months, group) in eco.LIVESTOCK.items():
        path = f"Template/{file}.rsc"
        keys = drops(animal) * eco.LIVESTOCK_DROPS
        if animal == "Llama":
            keys += ["LlamaWool"] * eco.LIVESTOCK_DROPS
        text = edit(path, keys, {"_requiredArea": area, "_maxAge": age, "_ageForOffspring": adult, "_offspringTerm": term})
        body = "" if not extra else f"""	ComponentDescription _additionalRawMaterial = "{extra}";
	float _additionalCreateInMonths = {float(months)};
	ResourceLimit _resourceLimit = {group};"""
        mod.write(path, block(text, "LivestockDescription", "livestock", body))
    for animal in eco.WILD:
        path = f"Template/WildAnimal{animal}.rsc"
        mod.write(path, edit(path, drops(animal), {}))


def interface(mod, items, butchery, tannery):
    folder = os.path.join(mod.folder, "UI", "Sprite")
    names = []
    for key, data in items.items():
        kind, subject = data[8]
        big, small = finish(draw_item(kind, subject), subject if subject in eco.ANIMALS else None, (32, 16))
        big.save(os.path.join(folder, key + ".png"))
        small.save(os.path.join(folder, key + "Small.png"))
        names += [key, key + "Small"]
    for job, place in (("Butcher", "Butchery"), ("Tanner", "Tannery")):
        icon = white_icon(job)
        for name, size in (("Build" + place, 32), (place + "Work", 32), ("Profession" + job, 16)):
            icon.resize((size, size), Image.LANCZOS).save(os.path.join(folder, name + ".png"))
            names.append(name)

    sheet = mod.read(SHEET)
    sheet = re.sub(r"_image(Width|Height) = \d+", r"_image\1 = 512", sheet)
    for name in names:
        line = f'		{{ String _name = "{name}";	String _source = "UI/Sprite/{name}.png"; }}\n'
        if f'_name = "{name}";' not in sheet:
            sheet = sheet[:sheet.rindex("	]")] + line + sheet[sheet.rindex("	]"):]
    mod.write(SHEET, sheet)

    texts = {key: data[0] for key, data in items.items()}
    texts |= {
        "Butchery": "Butchery", "ButcheryLwr": "butchery",
        "ButcheryTip": "Butchers turn raw meat into edible prepared meat, sausages, cured meat and other meals.",
        "Tannery": "Textile Treatment", "TanneryLwr": "textile treatment",
        "TanneryTip": "Tanners turn animal skins into leather, spin llama wool and make coats lined with feathers.",
        "ProfessionButcher": "Butcher", "ProfessionButcherTip": "Butchers work at a butchery and turn raw meat into food.",
        "ProfessionButcherDeath": "had an accident with a cleaver.",
        "ProfessionTanner": "Tanner", "ProfessionTannerTip": "Tanners work at a textile treatment workshop and turn skins into leather.",
        "ProfessionTannerDeath": "fell into a tanning vat.",
    }
    for key, recipes in (("Butchery", butchery), ("Tannery", tannery)):
        texts |= {f"{key}Recipe{i}": r[2] for i, r in enumerate(recipes)}
    table = mod.read(STRINGS)
    for key, value in texts.items():
        line = f'		{{ String _name = "{key}";	String _text = "{value}"; }}\n'
        table = re.sub(rf'[ \t]*\{{ String _name = "{key}";[^\n]*\n', "", table)
        table = table[:table.rindex("	]")] + line + table[table.rindex("	]"):]
    mod.write(STRINGS, table)


def main():
    parser = argparse.ArgumentParser(prog="generar_materiales.py")
    parser.add_argument("--mod", required=True, help="carpeta BetterAnimalsMod")
    parser.add_argument("--kit", required=True, help="carpeta del kit de Banished")
    opts = parser.parse_args()
    mod = Mod(opts.mod, opts.kit)
    items, butchery, tannery = materials(), recipes_butchery(), recipes_tannery()
    for key, data in items.items():
        mod.write(template(key), raw_material(key, data))
    shared_files(mod)
    building(mod, "Butchery", "Butchery", 8, 7, (6, 5), 60, {"Wood": 32, "Stone": 32, "Iron": 8}, 1000,
             "Edible | Fuel | Custom0", butchery, "butcher", "Food")
    building(mod, "Tannery", "Tannery", 10, 9, (8, 7), 70, {"Wood": 40, "Stone": 40, "Iron": 12}, 1000,
             "Textile | Custom1", tannery, "tanner", "Textile")
    storage_overrides(mod)
    animals(mod)
    interface(mod, items, butchery, tannery)

    listing = mod.read("farmAnimalsResources.rsc")
    for entry in ("BuildingToolbar.rsc:butchery", "BuildingToolbar.rsc:tannery", "Template/Citizen.rsc:storage", "Template/StorageBarn.rsc:storage",
                  "Template/StorageCart.rsc:storage", "Template/TradingPost.rsc:storage", "Template/TradingPost.rsc:trade"):
        if f'"{entry}"' not in listing:
            listing = listing[:listing.rindex("	]")] + f'		"{entry}",\n' + listing[listing.rindex("	]"):]
    mod.write("farmAnimalsResources.rsc", listing)
    print(len(items), "recursos;", len(butchery), "recetas de carnicería;", len(tannery), "de curtido")


if __name__ == "__main__":
    main()
