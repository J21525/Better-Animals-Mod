# Better Animals
**Better Animals** is a mod for Banished. It adds a new range of animals, reworks some of the vanilla ones and gives more weight to hunting and trading.

## Version and Info
Version 0.3.0

- New rigged and animated models for cows, chickens, goats, turkeys, ducks, horses and wild pigs. Each one has a walk and three idle animations.
- Goats, turkeys and ducks no longer use the Toolkit chicken as a placeholder, and they have their own icons.
- Horses can now be raised in pastures.
- Vanilla cows and chickens use the new models, both in pastures and in wild herds.
- Cows have five models: three cows and two bulls. Each animal gets one at random. They only differ in looks: products, prices, growth and behavior are the same for all of them.
- Cow models change quality with the camera distance.
- Wild pigs have their own model. Farm pigs keep the three pink variants.

Still based on Toolkit or vanilla content:

- Rabbits use the Toolkit chicken model and icon.
- Sounds are the vanilla ones. Goats use the sheep sound, ducks and turkeys use the chicken sound, and horses, donkeys and pigs are silent.
- Meats are vanilla ones. Only duck and turkey eggs are unique.

## Animals

### Livestock
| Animal | Model | Products |
| --- | --- | --- |
| Goats | New | Mutton, leather |
| Horses | New (livestock added in 0.2.0) | Venison, leather |
| Ducks | New | Chicken meat, duck eggs |
| Turkeys | New | Chicken meat, turkey eggs |
| Cows (vanilla) | Five variants | Beef, leather |
| Chickens (vanilla) | New | Chicken meat, eggs |
| Pigs | Three variants | Beef, leather |
| Donkeys | Three variants | Leather |
| Rabbits | Placeholder | Chicken meat |
| Sheep (vanilla) | Vanilla | Vanilla |

### Wild herds
| Herd | Model |
| --- | --- |
| Pigs | New wild pig |
| Cows | Five variants |
| Chickens | New |
| Horses | Three variants |
| Sheep | Vanilla |
| Deer | Vanilla |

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
- `tools/generar_modelos.py`: Blender script that creates the new models, except the cows.
- `tools/generar_vacas.py`: Blender script that creates the cows.
- `tools/cows_high_only`: alternative cow meshes with a single quality level.

### Changing the new models
- **Size:** edit `_scale` in the animal's `*Mesh.rsc`.
- **Colors:** edit `BA_*.png` in `MaterialInstance`.
- **Shape or animations:** edit the script and run `blender -b --python tools/generar_modelos.py` from the project folder. It overwrites the new `BA_*.fbx` files, their textures and their icons.

### Cows
| Model | Look |
| --- | --- |
| `BA_CowP1` | Red pied cow with small horns |
| `BA_CowP2` | Sturdy red and white cow |
| `BA_CowP3` | Black and white Holstein |
| `BA_CowP4` | Black bull with a chain and nose ring |
| `BA_CowP5` | Brown fighting bull with long horns |

Each `.fbx` has four versions of the model, and its `*Mesh.rsc` says up to which distance each one is used:

| Version | Object in the `.fbx` | Triangles | `_transitionDistance` |
| --- | --- | --- | --- |
| Ultra | `root` | About 21,000 to 26,000 | 20 |
| High | `root_high` | About 5,700 to 7,600 | 40 |
| Mid | `root_mid` | About 1,700 to 1,800 | 65 |
| Low | `root_low` | About 900 to 1,000 | Any farther distance |

- **If the game slows down:** lower the `_transitionDistance` values.
- **If the quality change does not work well:** copy the five files in `tools/cows_high_only` over the ones in `BetterAnimalsMod/Models`. All the cows will then use High at any distance.
- **To remove a model:** delete its line from `Template/LivestockCow.rsc` and `Template/WildAnimalCow.rsc`. Keep the `BA_CowP1` files, because the five models share its animations.
- **To change shapes, colors or spots:** edit the script and run `blender -b --python tools/generar_vacas.py -- --mod BetterAnimalsMod` from the project folder.

The new animations all use the same frames (24 fps):

| Animation | Frames |
| --- | --- |
| Walk | 10 to 42 |
| Idle0, look around | 50 to 130 |
| Idle1, graze or peck | 140 to 220 |
| Idle2, shake or flap | 230 to 310 |

The game moves an animal by the distance its `root` node travels during `Walk`. A model whose `root` stays still in that range will not move around the map. In the idle animations `root` must stay in place.

### Going back to the vanilla cows and chickens
To restore them in pastures, remove `Template/LivestockCow.rsc` and `Template/LivestockChicken.rsc`, along with their two lines in `farmAnimalsResources.rsc`.

## Next Steps
- Model and icon for rabbits.
- Unique meats.
- More variants for the other animals.
- Sounds for horses, donkeys, pigs, ducks and turkeys.
- Special meals and workstations.

## Changelog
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
