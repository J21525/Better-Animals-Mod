# Better Animals
**Better Animals** is a mod for Banished. It adds a new range of animals, reworks some of the vanilla ones and gives more weight to hunting and trading.

## Version and Info
Version 0.2.1

- New rigged and animated models for cows, chickens, goats, turkeys, ducks, horses and wild pigs. Each one has a walk and three idle animations.
- Goats, turkeys and ducks no longer use the Toolkit chicken as a placeholder, and they have their own icons.
- Horses can now be raised in pastures.
- Vanilla cows and chickens use the new models, both in pastures and in wild herds.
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
| Cows (vanilla) | New | Beef, leather |
| Chickens (vanilla) | New | Chicken meat, eggs |
| Pigs | Three variants | Beef, leather |
| Donkeys | Three variants | Leather |
| Rabbits | Placeholder | Chicken meat |
| Sheep (vanilla) | Vanilla | Vanilla |

### Wild herds
| Herd | Model |
| --- | --- |
| Pigs | New wild pig |
| Cows | New |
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
- `tools/generar_modelos.py`: Blender script that creates the new models.

### Changing the new models
- **Size:** edit `_scale` in the animal's `*Mesh.rsc`.
- **Colors:** edit `BA_*.png` in `MaterialInstance`.
- **Shape or animations:** edit the script and run `blender -b --python tools/generar_modelos.py` from the project folder. It overwrites the new `BA_*.fbx` files, their textures and their icons.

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
- More variants for each animal.
- Sounds for horses, donkeys, pigs, ducks and turkeys.
- Special meals and workstations.

## Changelog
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
