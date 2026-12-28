"""Equilibrio de Better Animals: recursos, recetas y ganadería.

Para cambiar el equilibrio, edita estas tablas y ejecuta generar_materiales.py.
Todos los animales sueltan sus productos al morir: el salvaje una vez, el de corral
dos veces (LIVESTOCK_DROPS).
"""

LIVESTOCK_DROPS = 2

# clave: (nombre en inglés, carne cruda mín, máx, piel mín, máx, pieles por lote de cuero, malla de la carne)
# mín es lo que obtiene un trabajador sin estudios; máx, uno con estudios.
ANIMALS = {
    "Chicken": ("Chicken", 5, 7, 0, 0, 0, "Chicken"),
    "Duck": ("Duck", 7, 9, 0, 0, 0, "Chicken"),
    "Turkey": ("Turkey", 14, 18, 0, 0, 0, "Chicken"),
    "GuineaPig": ("Guinea Pig", 5, 7, 0, 0, 0, "Chicken"),
    "Rabbit": ("Rabbit", 8, 10, 1, 1, 12, "Chicken"),
    "Goat": ("Goat", 35, 45, 2, 2, 6, "Mutton"),
    "Sheep": ("Sheep", 55, 70, 2, 3, 5, "Mutton"),
    "Llama": ("Llama", 70, 85, 2, 3, 5, "Mutton"),
    "Pig": ("Pig", 35, 45, 1, 2, 5, "Beef"),
    "Donkey": ("Donkey", 75, 90, 3, 4, 5, "Venison"),
    "Horse": ("Horse", 60, 75, 3, 4, 5, "Venison"),
    "Cow": ("Cow", 90, 110, 4, 5, 4, "Beef"),
    "Deer": ("Deer", 110, 140, 3, 4, 5, "Venison"),
    "Bear": ("Bear", 170, 210, 5, 6, 3, "Venison"),
    "Bison": ("Bison", 230, 280, 6, 8, 3, "Beef"),
    "Fox": ("Fox", 14, 18, 1, 2, 8, "Venison"),
    "Wolf": ("Wolf", 28, 36, 2, 3, 6, "Venison"),
}
FEATHERS = ("Chicken", "Duck", "Turkey")

# Animales pequeños: lotes de 40. Los demás: lotes de 100.
SMALL = ("Chicken", "Duck", "Turkey", "GuineaPig", "Rabbit", "Fox")
PREPARED = {True: (40, 48, 56), False: (100, 120, 140)}  # gasto, mín, máx

# Platos de la carnicería: clave: (nombre, mín, máx, tipo de icono, [recetas]).
# Cada receta: ({ingrediente: cantidad}, texto del ingrediente). "Raw:X" es la carne cruda de X.
MEALS = {
    "Sausage": ("Sausages", 64, 76, "sausage", [
        ({"Raw:Pig": 50}, "50 Pig"), ({"Raw:Donkey": 50}, "50 Donkey"), ({"Raw:Horse": 50}, "50 Horse")]),
    "CuredMeat": ("Cured Meat", 76, 90, "cured", [
        ({f"Raw:{a}": 60, "Firewood": 4}, f"60 {n}, 4 Firewood") for a, n in
        (("Cow", "Cow"), ("Sheep", "Sheep"), ("Goat", "Goat"), ("Donkey", "Donkey"), ("Horse", "Horse"), ("Bison", "Bison"), ("Bear", "Bear"))]),
    "SmokedHam": ("Smoked Ham", 78, 92, "ham", [({"Raw:Pig": 60, "Firewood": 4}, "60 Pig, 4 Firewood")]),
    "RoastChicken": ("Roast Chicken", 52, 62, "roast", [({"Raw:Chicken": 40, "Firewood": 2}, "40 Chicken, 2 Firewood")]),
    "DuckConfit": ("Duck Confit", 52, 62, "roast", [({"Raw:Duck": 40, "Firewood": 2}, "40 Duck, 2 Firewood")]),
    "RoastTurkey": ("Roast Turkey", 52, 62, "roast", [({"Raw:Turkey": 40, "Firewood": 2}, "40 Turkey, 2 Firewood")]),
    "RabbitStew": ("Rabbit Stew", 72, 84, "stew", [({"Raw:Rabbit": 40, "Root": 20}, "40 Rabbit, 20 Roots")]),
    "Skewers": ("Grilled Skewers", 52, 62, "skewer", [({"Raw:GuineaPig": 40, "Firewood": 2}, "40 Guinea Pig, 2 Firewood")]),
    "Jerky": ("Jerky", 64, 76, "jerky", [
        ({"Raw:Deer": 50}, "50 Deer"), ({"Raw:Llama": 50}, "50 Llama"), ({"Raw:Bison": 50}, "50 Bison")]),
    "MeatPie": ("Meat Pie", 76, 90, "pie", [
        ({"Raw:Goat": 40, "Wheat": 20}, "40 Goat, 20 Wheat"), ({"Raw:Chicken": 40, "Wheat": 20}, "40 Chicken, 20 Wheat")]),
    "BeefStew": ("Beef Stew", 98, 116, "stew", [({"Raw:Cow": 60, "Potato": 20}, "60 Cow, 20 Potato")]),
    "MuttonStew": ("Mutton Stew", 98, 116, "stew", [({"Raw:Sheep": 60, "Cabbage": 20}, "60 Sheep, 20 Cabbage")]),
    "HunterStew": ("Hunter's Stew", 64, 76, "stew", [
        ({"Raw:Wolf": 40, "Mushroom": 10}, "40 Wolf, 10 Mushroom"), ({"Raw:Fox": 40, "Mushroom": 10}, "40 Fox, 10 Mushroom"),
        ({"Raw:Bear": 40, "Mushroom": 10}, "40 Bear, 10 Mushroom")]),
}

MILK = ("Cow", "Donkey", "Goat", "Llama")

# Ganadería: superficie por animal, edad máxima, edad adulta, plazo entre crías (años),
# producto en vida, meses por unidad y animal, límite que detiene ese producto.
# El motor multiplica el plazo por un número al azar entre 1 y 2.
LIVESTOCK = {
    "LivestockChicken": ("Chicken", 6, 6.0, .33, .70, "Template/RawMaterialEgg.rsc", 1.0, "Food"),
    "Duck": ("Duck", 6, 6.0, .40, .72, "Template/RawMaterialDuckEgg.rsc", 1.5, "Food"),
    "Turkey": ("Turkey", 8, 6.5, .60, .70, "Template/RawMaterialTurkeyEgg.rsc", 2.0, "Food"),
    "LivestockCow": ("Cow", 20, 8.0, .80, .90, "Template/RawMaterialCowMilk.rsc", .5, "Food"),
    "Donkey": ("Donkey", 20, 12.0, 1.6, .85, "Template/RawMaterialDonkeyMilk.rsc", .8, "Food"),
    "Goat": ("Goat", 12, 8.0, 1.0, .78, "Template/RawMaterialGoatMilk.rsc", .75, "Food"),
    "Llama": ("Llama", 16, 9.0, 1.0, .80, "Template/RawMaterialLlamaMilk.rsc", .75, "Food"),
    "LivestockSheep": ("Sheep", 16, 8.0, .80, .85, "Template/RawMaterialWool.rsc", 2.5, "Textile"),
    "Pig": ("Pig", 12, 6.0, .50, .33, None, 0, None),
    "Horse": ("Horse", 20, 12.0, .80, .33, None, 0, None),
    "Rabbit": ("Rabbit", 6, 3.5, .30, .20, None, 0, None),
    "GuineaPig": ("GuineaPig", 6, 3.0, .25, .18, None, 0, None),
}
WILD = ("Bear", "Bison", "Chicken", "Cow", "Deer", "Fox", "Horse", "Pig", "Sheep", "Wolf")
