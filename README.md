
# Daggerfall parsers and dungeon viewer

## Requirements

Your own copy of Daggerfall :)
 
Python: pip modules PyQt5 and PyQt3D, tested on Python 3.10

## Setup 

* Add a copy of your own BLOCKS.BSA, ARCH3D.BSA and MAPS.bsa to folder [media/bsa](./media/bsa).
* Extract textures (as PNG) to [media/textures](./media/textures/) folder. 
  * I personnaly use [Daggerfall Imaging 2](https://www.dfworkshop.net/downloads/daggerfall-imaging/)
  * default export path should look like "./media/textures/TEXTURE Library/PNG/TEXTURE.000/0-0.PNG" (can be configured by modifying dagger.Consts.TEXTURE_LIB_PATH)
* Extract RDB (dungeons files) and meshs using setup.py

## Use

```
python daggertool_qt.py [RDB]
```

Camera :
* left-click: rotate
* arrows : pan
* Escape : center dungeon

Clicking on an object in the tree move camera to the selected object, double clicking on an object opens an info toolbox.

![](./img/daggertools3.PNG)

Doors are marked with a green sphere, actionable object with a red one, light sources are blue.

## Misc scripts:

* QBN_parser : old script (python 2.7) used to debug timers and quest format for DFU

## TODO (maybe): 

* editor (JSON + repacker to RDB)
* TESCS like features? (object directory and preview) ? Light preview ? 