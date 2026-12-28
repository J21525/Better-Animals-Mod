# Better Animals
**Better Animals** is a mod for Banished. It adds a new range of animals, reworks some of the vanilla ones and turns meat, skins and livestock into a production chain of their own.

## Version and Info
Version 0.6.0

- 17 animals with 84 models. Every animal in a pasture or in the wild gets one of its species' models at random. Models only differ in looks: products, prices, growth and behavior are the same for the whole species.
- Each model has three quality levels, chosen by camera distance.
- Each model has a walk and three idle animations, and every species moves in its own way. Animals keep breathing, shifting their weight and moving their tails while they rest, and their feet stay in place while they step.
- Fur, wool and feathers are painted in the textures, with muted colors close to the terrain.
- Every animal drops its own raw meat, and most drop their own skin. Raw meat cannot be eaten.
- Two new buildings with their own workers: the Butchery (Butcher) and the Textile Treatment (Tanner).
- 66 new resources with their own icons, 43 butchery recipes and 15 textile recipes.
- New livestock: llamas and guinea pigs.
- New wild herds: bears, bison, foxes and wolves.
- Vanilla cows, chickens, sheep and deer use the new models.

Still based on Toolkit or vanilla content:

- On the ground, the new resources use the vanilla models of meat, leather, wool and ale. Their icons are new.
- Sounds are the vanilla ones. Goats use the sheep sound, ducks and turkeys use the chicken sound, and bison use the cow sound. The other new animals are silent.
- Bears, wolves and foxes behave like any other wild herd: they roam, rest and can be hunted. They do not attack citizens or livestock, because the Mod Kit has no setting for that.

## Animals

### Livestock
| Animal | Models | While alive | When slaughtered (twice as much as in the wild) |
| --- | --- | --- | --- |
| Chicken | 8 | Eggs | Raw meat, feathers |
| Cow | 5 | Milk | Raw meat, skin |
| Donkey | 4 | Milk | Raw meat, skin |
| Duck | 5 | Duck eggs | Raw meat, feathers |
| Goat | 7 | Milk | Raw meat, skin |
| Guinea Pig | 5 | None | Raw meat |
| Horse | 6 | None | Raw meat, skin |
| Llama | 4 | Milk | Raw meat, skin, llama wool |
| Pig | 6 | None | Raw meat, skin |
| Rabbit | 6 | None | Raw meat, skin |
| Sheep | 6 | Wool | Raw meat, skin |
| Turkey | 4 | Turkey eggs | Raw meat, feathers |

### Wild herds
| Herd | Models | Animals per herd | Herds on a small / medium / large map | Lives in | Products |
| --- | --- | --- | --- | --- | --- |
| Bears | 2 | 1 | 1 / 1 / 4 | Forest | Raw meat, skin |
| Bison | 4 | 3 to 6 | 1 / 1 / 4 | Open land | Raw meat, skin |
| Chickens | 8 | 3 to 5 | 1 / 4 / 4 | Open land | Raw meat, feathers |
| Cows | 5 | 2 to 4 | 1 / 4 / 4 | Open land | Raw meat, skin |
| Deer (vanilla) | 5 | 4 to 7 | 9 / 16 / 36 | Forest | Raw meat, skin |
| Foxes | 3 | 1 to 2 | 1 / 4 / 4 | Forest | Raw meat, skin |
| Horses | 6 | 2 to 4 | 1 / 4 / 4 | Open land | Raw meat, skin |
| Pigs | 6 | 3 to 5 | 1 / 4 / 4 | Forest | Raw meat, skin |
| Sheep | 6 | 3 to 5 | 1 / 4 / 4 | Open land | Raw meat, skin |
| Wolves | 4 | 2 to 4 | 1 / 1 / 4 | Forest | Raw meat, skin |

Every herd has a single species. Up to 0.5.1 there were 16, 36 or 64 herds of each species, so different herds ended up in the same place. Now there are at most 18, 43 or 72 herds in total. The Mod Kit has no setting that forbids two herds from crossing, so it can still happen from time to time.

These settings are in the `Template/Population*.rsc` files:

- `_largeCellSize`: the size of each herd's territory, in tiles. The number of herds is (map size / `_largeCellSize`)², without decimals inside the parentheses. Maps are 256, 384 or 512 tiles wide. A higher value gives fewer herds, farther apart. Do not use more than 256, or small maps will have none.
- `_allowedPathing` and `_disallowedPathing`: where the herd can stop. `Obstacle` means trees and rocks. Herds never stop in areas with water, roads, buildings or fields.

Herds are created with the map, so start a new game to see these changes.

To change how many animals there are, edit `_minAnimals` and `_maxAnimals` in the `Template/Population*.rsc` files. To remove a whole herd, delete its line from `Game/StartCondition/StartConditions.rsc`.

All the livestock above can appear at the start of a game when the difficulty gives you animals (Easy).

## Production

Start a new game with this version. It changes what the storage buildings and the citizens can carry, and saved games from older versions may not adapt well.

### Drops
Each animal drops this amount when it dies. The first number is for workers without education and the second for educated ones. Livestock drops it twice.

| Animal | Raw meat | Skins | Skins for a batch of leather |
| --- | --- | --- | --- |
| Chicken | 5 to 7 | 0 | - |
| Duck | 7 to 9 | 0 | - |
| Turkey | 14 to 18 | 0 | - |
| Guinea Pig | 5 to 7 | 0 | - |
| Rabbit | 8 to 10 | 1 | 12 |
| Goat | 35 to 45 | 2 | 6 |
| Sheep | 55 to 70 | 2 to 3 | 5 |
| Llama | 70 to 85 | 2 to 3 | 5 |
| Pig | 35 to 45 | 1 to 2 | 5 |
| Donkey | 75 to 90 | 3 to 4 | 5 |
| Horse | 60 to 75 | 3 to 4 | 5 |
| Cow | 90 to 110 | 4 to 5 | 4 |
| Deer | 110 to 140 | 3 to 4 | 5 |
| Bear | 170 to 210 | 5 to 6 | 3 |
| Bison | 230 to 280 | 6 to 8 | 3 |
| Fox | 14 to 18 | 1 to 2 | 8 |
| Wolf | 28 to 36 | 2 to 3 | 6 |

Chickens, ducks and turkeys also drop 3 to 4 feathers, and llamas 4 to 5 llama wool (livestock twice). Guinea pigs have no usable skin. Animals that die of old age drop nothing, as in the vanilla game.

### Butchery
In the food menu. One or two Butchers. Costs 32 logs, 32 stone and 8 iron. Pick the product in the building's window. Production stops at the food limit.

- **Prepared meat**, one recipe for each of the 17 animals: 100 raw meat gives 120 to 140 (40 gives 48 to 56 for chicken, duck, turkey, guinea pig, rabbit and fox).
- **Meals** give more food for each unit of meat and sell for a higher price. Their batches are smaller or need a second ingredient, so they take more work:

| Meal | Ingredients (raw meat) | Result |
| --- | --- | --- |
| Sausages | 50 Pig; 50 Donkey; 50 Horse | 64 to 76 |
| Cured Meat | 60 Cow, 4 Firewood; 60 Sheep, 4 Firewood; 60 Goat, 4 Firewood; 60 Donkey, 4 Firewood; 60 Horse, 4 Firewood; 60 Bison, 4 Firewood; 60 Bear, 4 Firewood | 76 to 90 |
| Smoked Ham | 60 Pig, 4 Firewood | 78 to 92 |
| Roast Chicken | 40 Chicken, 2 Firewood | 52 to 62 |
| Duck Confit | 40 Duck, 2 Firewood | 52 to 62 |
| Roast Turkey | 40 Turkey, 2 Firewood | 52 to 62 |
| Rabbit Stew | 40 Rabbit, 20 Roots | 72 to 84 |
| Grilled Skewers | 40 Guinea Pig, 2 Firewood | 52 to 62 |
| Jerky | 50 Deer; 50 Llama; 50 Bison | 64 to 76 |
| Meat Pie | 40 Goat, 20 Wheat; 40 Chicken, 20 Wheat | 76 to 90 |
| Beef Stew | 60 Cow, 20 Potato | 98 to 116 |
| Mutton Stew | 60 Sheep, 20 Cabbage | 98 to 116 |
| Hunter's Stew | 40 Wolf, 10 Mushroom; 40 Fox, 10 Mushroom; 40 Bear, 10 Mushroom | 64 to 76 |

A pasture or a hunting lodge without a butchery gives no meat to eat, so build one early. Raw meat takes up space in the barns until it is prepared.

### Textile Treatment
In the resources menu. One or two Tanners. Costs 40 logs, 40 stone and 12 iron.

- **Leather**: one recipe for each of the 13 skins. Each batch gives 4 to 6 leather, and the smaller the animal, the more skins it takes (see the table above).
- **Wool**: 5 llama wool gives 6 wool.
- **Winter coat**: 2 leather and 6 feathers give 1 to 2 coats.

### Livestock
Estimates for a full 20 x 20 pasture, for a year, calculated from the settings and not measured in the game:

| Animal | Capacity | Slaughtered | Raw meat | As prepared meat | Milk, eggs or wool | Skins | Feathers | Years to fill from 8 animals |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Chicken | 66 | 34 % (22) | 268 | 349 | 792 | 0 | 157 | 7.2 |
| Duck | 66 | 33 % (22) | 345 | 448 | 528 | 0 | 151 | 7.7 |
| Turkey | 50 | 31 % (16) | 500 | 650 | 300 | 0 | 109 | 6.6 |
| Cow | 20 | 24 % (5) | 943 | 1226 | 480 | 42 | 0 | 4.0 |
| Donkey | 20 | 21 % (4) | 682 | 887 | 300 | 29 | 0 | 4.2 |
| Goat | 33 | 26 % (9) | 697 | 907 | 528 | 35 | 0 | 5.5 |
| Llama | 25 | 26 % (6) | 997 | 1296 | 400 | 32 | 0 | 4.6 |
| Sheep | 25 | 26 % (6) | 805 | 1047 | 120 | 32 | 0 | 4.6 |
| Pig | 33 | 58 % (19) | 1543 | 2005 | 0 | 58 | 0 | 2.4 |
| Horse | 20 | 49 % (10) | 1322 | 1718 | 0 | 69 | 0 | 1.7 |
| Rabbit | 66 | 95 % (62) | 1125 | 1462 | 0 | 125 | 0 | 2.2 |
| Guinea Pig | 66 | 107 % (71) | 849 | 1104 | 0 | 0 | 0 | 1.9 |

- The game slaughters the oldest adult each time the pasture goes over its limit. It has no setting to slaughter a percentage at once. The birth rate is set so that this adds up to about 20 to 35 % of the herd every year for the animals that give milk, eggs or wool, and to 50 % or more for the others.
- To slaughter a part of the herd at once, lower the limit in the pasture's window. For example, set it to 75 % of the capacity and raise it again later.
- Each birth is always a single baby, so the animals that give nothing while alive reproduce by giving birth more often.
- Each type of livestock can only have one product while alive. That is why feathers and llama wool come when the animal is slaughtered.

### Changing the balance
The numbers are in `tools/economia_datos.py`. After editing them, run this from the project folder. It needs Python with Pillow and the Mod Kit folder:

```
python tools/generar_materiales.py --mod BetterAnimalsMod --kit ../BanishedKit_1.0.7.170910
```

### Other mods
Raw meats use the `Custom0` category, and skins, feathers and llama wool use `Custom1`. To store and trade them, this mod replaces a part of `Citizen.rsc`, `StorageBarn.rsc`, `StorageCart.rsc` and `TradingPost.rsc`. Another mod that replaces the same parts, or that uses those two categories, will conflict with this one. Barns added by other mods will not accept the new resources unless they accept those categories.

## Build and Run
You need the [Banished Mod Kit](https://shiningrocksoftware.com/game/mods/) 1.0.7.

1. Copy the `BetterAnimalsMod` folder into the Mod Kit folder, next to `bin`, `example` and `resource`.
2. Run `build.bat` to compile the resources and open the game with the mod loaded.
3. Run `build.bat package` to create the package file (`.pkm`) for the game's `WinData` folder.

If you had built an older version, delete `BetterAnimalsMod/bin` and `BetterAnimalsMod/Build` first so that everything is compiled again.

## Project Structure
- `BetterAnimalsMod/Template`: animals, herds, raw materials and buildings.
- `BetterAnimalsMod/Profession` and `BetterAnimalsMod/BuildingToolbar.rsc`: the new workers and menu buttons.
- `BetterAnimalsMod/Models`: `.fbx` models with their `*Mesh.rsc` and `*Anims.rsc` files.
- `BetterAnimalsMod/Models/MaterialInstance`: materials and textures. Each material has the same name as the material inside its `.fbx`.
- `BetterAnimalsMod/UI`: names and icons.
- `BetterAnimalsMod/Game/StartCondition`: starting conditions and wild herds.
- `tools/generar_animales.py`: Blender script that creates every animal except the cows.
- `tools/animales_datos.py`: shapes and colors of those animals.
- `tools/generar_vacas.py`: Blender script that creates the cows. The other script also needs it.
- `tools/animaciones.py`: how each species moves. Both scripts use it.
- `tools/generar_edificios.py`: Blender script that creates the two buildings and their textures.
- `tools/economia_datos.py`: drops, recipes and livestock numbers.
- `tools/generar_materiales.py`: writes the resources, recipes, building files, names and icons from those numbers.

### Models
Files are named `BA_<Animal><number>`, such as `BA_Horse3`, and the number matches the reference image. Cows are `BA_CowP1` to `BA_CowP5`. Deer are `BA_Deer1` to `BA_Deer3` (stags), `BA_Deer4` (fawn) and `BA_Deer5` (doe).

Each `.fbx` has three versions of the model, and its `*Mesh.rsc` says up to which distance each one is used:

| Version | Object in the `.fbx` | Large animals | Birds, foxes, rabbits and guinea pigs | `_transitionDistance` |
| --- | --- | --- | --- | --- |
| Ultra | `root` | 17,100 to 25,600 triangles | 3,800 to 5,000 triangles | 35 |
| High | `root_high` | 4,800 to 7,600 | 1,200 to 1,500 | 80 |
| Mid | `root_mid` | 1,300 to 1,800 | 800 to 900 | Any farther distance |

- **Random models:** each model needs its own `MeshGroup` in the animal's template. `_randomIndex` picks a group. If several meshes share one group, the game only shows the first one.
- **To remove a model:** delete its `MeshGroup` from the animal's files in `Template`. Keep the files of model 1, because all the models of a species share its animations.
- **If the game slows down:** lower the `_transitionDistance` values.
- **To use a single quality:** leave only one entry in `_detailLevel`, with `_transitionDistance = 10000.0`.
- **Size:** edit `_scale` in the `*Mesh.rsc` files. Use the same value for all the models of a species.
- **Colors:** edit the `BA_*.png` files in `MaterialInstance`. To make every animal lighter or darker, change `top` in the `grade` function of `generar_vacas.py` and run the scripts. The fur, wool and feathers come from `coat_texture`, in the same file.
- **Shapes:** edit `animales_datos.py` or `generar_vacas.py`.
- **Animations:** edit the species in `PROFILES`, in `animaciones.py`. If you change `cycle` or `cycles`, set the last frame of `Walk` in its `*Anims.rsc` to 10 + `cycle` × `cycles`.
- **Normals:** the game only reads normals stored per face corner (`ByPolygonVertex` in the `.fbx`). With any other kind the sun does not light the model and it looks flat and dark. The scripts already export them this way.
- After editing the scripts, run them from the project folder. They overwrite the models and textures.

```
blender -b --python tools/generar_animales.py -- --mod BetterAnimalsMod --solo Horse,Bear2
blender -b --python tools/generar_vacas.py -- --mod BetterAnimalsMod
blender -b --python tools/generar_edificios.py -- --mod BetterAnimalsMod
```

`--solo` limits the first script to some species or models. Add `--iconos` to draw the menu icons again.

The idle animations use the same frames for every animal (30 fps, the speed at which the game reads them): `Idle0`, look around, 150 to 630; `Idle1`, graze, sniff or peck, 660 to 1140; `Idle2`, 1170 to 1650. Each one lasts 16 seconds. They use `_instanced = false`, so every animal starts them from the first frame, standing. The walk and `Idle2` depend on the species:

| Species | Walk frames | In `Idle2` it |
| --- | --- | --- |
| Bear | 10 to 78 | raises its head and sniffs |
| Bison | 10 to 78 | rests a hind leg |
| Chicken | 10 to 90 | flaps its wings |
| Cow | 10 to 78 | shakes its head |
| Deer | 10 to 68 | raises its head and listens |
| Donkey | 10 to 70 | rests a hind leg |
| Duck | 10 to 90 | flaps its wings |
| Fox | 10 to 98 | raises its head and listens |
| Goat | 10 to 62 | shakes its head |
| GuineaPig | 10 to 86 | raises its head and sniffs |
| Horse | 10 to 74 | rests a hind leg |
| Llama | 10 to 72 | raises its head and listens |
| Pig | 10 to 62 | shakes its head |
| Rabbit | 10 to 98 | raises its head and sniffs |
| Sheep | 10 to 66 | shakes its head |
| Turkey | 10 to 110 | flaps its wings |
| Wolf | 10 to 62 | raises its head and listens |

`_defaultAnimationBlendTime` in each animal's template sets how slowly it changes from one animation to another. It is now 1.2 seconds.

The game moves an animal by the distance its `root` node travels during `Walk`. A model whose `root` stays still in that range will not move around the map. In the idle animations `root` must stay in place.

### Going back to the vanilla animals
To restore the vanilla deer, remove `Template/WildAnimalDeer.rsc`. To restore vanilla cows, chickens or sheep in pastures, remove `Template/LivestockCow.rsc`, `Template/LivestockChicken.rsc` or `Template/LivestockSheep.rsc`, along with its line in `farmAnimalsResources.rsc`.

## Next Steps
- Sounds for the silent animals.
- Models on the ground for the new resources.

## Changelog
### 0.6.0
- Raw meat and prepared meat for the 17 animals, 13 meals, 13 skins, feathers, llama wool and four kinds of milk. The animals no longer drop vanilla meat or leather.
- New Butchery, with Butchers, and Textile Treatment, with Tanners.
- Livestock gives milk, eggs or wool while alive, and twice the meat and skins of a wild animal when slaughtered.
- New birth rates, ages and space for all the livestock: slower for the animals that give something while alive, faster for the others.
- Raw meat and skins can be stored in barns, carried by citizens and sold at the trading post.

### 0.5.2
- Fixed the lighting: the sun did not light the models, so they looked flat and dark.
- Lighter colors, and new textures with fur, wool and feathers.
- Fixed the mixed herds: far fewer herds, each with its own territory. Bears, wolves, foxes, pigs and deer stay in the forest, and no herd stops in areas with water, roads, buildings or fields.
- Animals start eating from a standing pose and lower their heads slowly. Before, they joined an animation that was already halfway through.
- Animations now play at their intended speed. They were playing 25% too fast.
- The Ultra and High models are used up to a greater distance.

### 0.5.1
- New animations for all the animals: slower and softer, without static poses at the start, and with feet that no longer slide. Each species has its own movement.
- Longer blending between animations and smoother turns.
- Five new deer models replace the vanilla deer: three stags, a fawn and a doe. They behave and produce the same as before.
- All the textures are darker and less saturated, to match the deer and the terrain.
- Smaller wild herds, including deer.
- Wild cows, sheep, chickens and deer no longer choose areas with obstacles, like the other herds.

### 0.5.0
- Fixed the random models: the game only showed the first model of each animal.
- Added 74 models for 15 animals. They replace all the previous models except the cows.
- Added llamas and guinea pigs as livestock, with icons and names.
- Added wild herds of bears, bison, foxes and wolves.
- Sheep now use the new models, in pastures and in wild herds.
- All the animals have three quality levels. The Low level of the cows was removed.
- Replaced the old model script with `generar_animales.py`.

### 0.3.0
- Added five cow models, chosen at random for each cow in pastures and wild herds. They replace the previous cow model.
- Added four quality levels to the cows, chosen by distance.
- Added the script that generates the cows.

### 0.2.1
- Fixed the new animals staying in place: their `root` node now moves forward during the walk animation.

### 0.2.0
- Added new models for cows, chickens, goats, turkeys, ducks, horses and wild pigs.
- Added horses as livestock, and to the possible starting animals.
- Added icons for goats, turkeys, ducks and horses.
- Added the script that generates the models.

### 0.1.0
- First version with goats, donkeys, ducks, pigs, turkeys and rabbits.
- Wild herds, starting conditions, and duck and turkey eggs.
