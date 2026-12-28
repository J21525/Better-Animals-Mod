# Better Animals
**Better Animals** is a mod for Banished. It adds a new range of animals, reworks some of the vanilla ones and gives more weight to hunting and trading.

## Version and Info
Version 0.5.1

- 17 animals with 84 models. Every animal in a pasture or in the wild gets one of its species' models at random. Models only differ in looks: products, prices, growth and behavior are the same for the whole species.
- Each model has three quality levels, chosen by camera distance.
- Each model has a walk and three idle animations, and every species moves in its own way. Animals keep breathing, shifting their weight and moving their tails while they rest, and their feet stay in place while they step.
- Coats use muted colors, close to the terrain.
- New livestock: llamas and guinea pigs.
- New wild herds: bears, bison, foxes and wolves.
- Vanilla cows, chickens, sheep and deer use the new models.

Still based on Toolkit or vanilla content:

- Meats, leather and wool are the vanilla ones. Only duck and turkey eggs are unique.
- Sounds are the vanilla ones. Goats use the sheep sound, ducks and turkeys use the chicken sound, and bison use the cow sound. The other new animals are silent.
- Bears, wolves and foxes behave like any other wild herd: they roam, rest and can be hunted. They do not attack citizens or livestock, because the Mod Kit has no setting for that.

## Animals

### Livestock
| Animal | Models | Products |
| --- | --- | --- |
| Chickens (vanilla) | 8 | Chicken meat, eggs |
| Cows (vanilla) | 5 | Beef, leather |
| Donkeys | 4 | Leather |
| Ducks | 5 | Chicken meat, duck eggs |
| Goats | 7 | Mutton, leather |
| Guinea pigs | 5 | Chicken meat |
| Horses | 6 | Venison, leather |
| Llamas | 4 | Mutton, leather, wool |
| Pigs | 6 | Beef, leather |
| Rabbits | 6 | Chicken meat |
| Sheep (vanilla) | 6 | Mutton, wool |
| Turkeys | 4 | Chicken meat, turkey eggs |

### Wild herds
| Herd | Models | Animals per herd | Before 0.5.1 | Products |
| --- | --- | --- | --- | --- |
| Bears | 2 | 1 | 1 to 2 | Venison, leather |
| Bison | 4 | 3 to 6 | 5 to 10 | Beef, leather |
| Chickens | 8 | 3 to 5 | 4 to 8 | Unchanged |
| Cows | 5 | 2 to 4 | 3 to 6 | Unchanged |
| Deer (vanilla) | 5 | 4 to 7 | 5 to 10 | Venison, leather |
| Foxes | 3 | 1 to 2 | 1 to 3 | Leather |
| Horses | 6 | 2 to 4 | 3 to 6 | Unchanged |
| Pigs | 6 | 3 to 5 | 4 to 8 | Unchanged |
| Sheep | 6 | 3 to 5 | 4 to 8 | Unchanged |
| Wolves | 4 | 2 to 4 | 3 to 6 | Leather |

To change how many animals there are, edit `_minAnimals` and `_maxAnimals` in the `Template/Population*.rsc` files. To remove a whole herd, delete its line from `Game/StartCondition/StartConditions.rsc`.

All the livestock above can appear at the start of a game when the difficulty gives you animals (Easy).

## Build and Run
You need the [Banished Mod Kit](https://shiningrocksoftware.com/game/mods/) 1.0.7.

1. Copy the `BetterAnimalsMod` folder into the Mod Kit folder, next to `bin`, `example` and `resource`.
2. Run `build.bat` to compile the resources and open the game with the mod loaded.
3. Run `build.bat package` to create the package file (`.pkm`) for the game's `WinData` folder.

If you had built an older version, delete `BetterAnimalsMod/bin` and `BetterAnimalsMod/Build` first so that everything is compiled again.

## Project Structure
- `BetterAnimalsMod/Template`: animals, herds and raw materials.
- `BetterAnimalsMod/Models`: `.fbx` models with their `*Mesh.rsc` and `*Anims.rsc` files.
- `BetterAnimalsMod/Models/MaterialInstance`: materials and textures. Each material has the same name as the material inside its `.fbx`.
- `BetterAnimalsMod/UI`: names and icons.
- `BetterAnimalsMod/Game/StartCondition`: starting conditions and wild herds.
- `tools/generar_animales.py`: Blender script that creates every animal except the cows.
- `tools/animales_datos.py`: shapes and colors of those animals.
- `tools/generar_vacas.py`: Blender script that creates the cows. The other script also needs it.
- `tools/animaciones.py`: how each species moves. Both scripts use it.

### Models
Files are named `BA_<Animal><number>`, such as `BA_Horse3`, and the number matches the reference image. Cows are `BA_CowP1` to `BA_CowP5`. Deer are `BA_Deer1` to `BA_Deer3` (stags), `BA_Deer4` (fawn) and `BA_Deer5` (doe).

Each `.fbx` has three versions of the model, and its `*Mesh.rsc` says up to which distance each one is used:

| Version | Object in the `.fbx` | Large animals | Birds, foxes, rabbits and guinea pigs | `_transitionDistance` |
| --- | --- | --- | --- | --- |
| Ultra | `root` | 17,100 to 25,600 triangles | 3,800 to 5,000 triangles | 20 |
| High | `root_high` | 4,800 to 7,600 | 1,200 to 1,500 | 45 |
| Mid | `root_mid` | 1,300 to 1,800 | 800 to 900 | Any farther distance |

- **Random models:** each model needs its own `MeshGroup` in the animal's template. `_randomIndex` picks a group. If several meshes share one group, the game only shows the first one.
- **To remove a model:** delete its `MeshGroup` from the animal's files in `Template`. Keep the files of model 1, because all the models of a species share its animations.
- **If the game slows down:** lower the `_transitionDistance` values.
- **To use a single quality:** leave only one entry in `_detailLevel`, with `_transitionDistance = 10000.0`.
- **Size:** edit `_scale` in the `*Mesh.rsc` files. Use the same value for all the models of a species.
- **Colors:** edit the `BA_*.png` files in `MaterialInstance`. To make every animal lighter or darker, change `top` in the `grade` function of `generar_vacas.py` and run the scripts.
- **Shapes:** edit `animales_datos.py` or `generar_vacas.py`.
- **Animations:** edit the species in `PROFILES`, in `animaciones.py`. If you change `cycle` or `cycles`, set the last frame of `Walk` in its `*Anims.rsc` to 10 + `cycle` × `cycles`.
- After editing the scripts, run them from the project folder. They overwrite the models and textures.

```
blender -b --python tools/generar_animales.py -- --mod BetterAnimalsMod --solo Horse,Bear2
blender -b --python tools/generar_vacas.py -- --mod BetterAnimalsMod
```

`--solo` limits the first script to some species or models. Add `--iconos` to draw the menu icons again.

The idle animations use the same frames for every animal (24 fps): `Idle0`, look around, 120 to 336; `Idle1`, graze, sniff or peck, 350 to 590; `Idle2`, 604 to 820. The walk and `Idle2` depend on the species:

| Species | Walk frames | In `Idle2` it |
| --- | --- | --- |
| Bear | 10 to 64 | raises its head and sniffs |
| Bison | 10 to 64 | rests a hind leg |
| Chicken | 10 to 74 | flaps its wings |
| Cow | 10 to 64 | shakes its head |
| Deer | 10 to 56 | raises its head and listens |
| Donkey | 10 to 58 | rests a hind leg |
| Duck | 10 to 74 | flaps its wings |
| Fox | 10 to 82 | raises its head and listens |
| Goat | 10 to 52 | shakes its head |
| GuineaPig | 10 to 70 | raises its head and sniffs |
| Horse | 10 to 62 | rests a hind leg |
| Llama | 10 to 60 | raises its head and listens |
| Pig | 10 to 52 | shakes its head |
| Rabbit | 10 to 82 | raises its head and sniffs |
| Sheep | 10 to 54 | shakes its head |
| Turkey | 10 to 90 | flaps its wings |
| Wolf | 10 to 52 | raises its head and listens |

`_defaultAnimationBlendTime` in each animal's template sets how slowly it changes from one animation to another. It is now 0.7 seconds.

The game moves an animal by the distance its `root` node travels during `Walk`. A model whose `root` stays still in that range will not move around the map. In the idle animations `root` must stay in place.

### Going back to the vanilla animals
To restore the vanilla deer, remove `Template/WildAnimalDeer.rsc`. To restore vanilla cows, chickens or sheep in pastures, remove `Template/LivestockCow.rsc`, `Template/LivestockChicken.rsc` or `Template/LivestockSheep.rsc`, along with its line in `farmAnimalsResources.rsc`.

## Next Steps
- Unique materials for each animal.
- Sounds for the silent animals.
- Special meals and workstations.

## Changelog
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
