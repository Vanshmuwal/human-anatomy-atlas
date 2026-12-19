# Human Anatomy Atlas

An interactive 3D human anatomy atlas that runs in the browser. Created by **Vansh Muwal**.

Rotate and zoom a full human body, switch body systems on or off, search any structure (eye, heart, knee, brain, femur…) and fly in to see every part labelled with leader-line callouts and descriptions.

## Features

- 2,873 individually selectable structures across 8 systems: skeletal, joints and ligaments, muscular, fasciae, cardiovascular, lymphatic, nervous and sense organs, visceral organs
- Show / X-ray / Off per body system
- Search with instant focus: isolates the structure or group, frames the camera, adds callout labels
- Click any part for its name, side, location in the body and a description
- Isolate or Context mode, right / left / both sides, see-through outer layers
- Cross-section cut (front→back, left→right, top→down) and explode slider
- Full structure tree with show/hide per group or part

## Run it

It is a static site: no build step.

```bash
python3 -m http.server 8000
# open http://localhost:8000
```

Opening `index.html` directly from disk will not work, because the page fetches `anatomy.glb`, `meta.json` and `defs.json`. It also works on GitHub Pages (Settings → Pages → deploy from the `main` branch).

## Files

| File | What it is |
|---|---|
| `index.html` | The viewer (three.js, loaded from jsDelivr) |
| `anatomy.glb` | All meshes, simplified to ~3.2M triangles and compressed with meshopt |
| `meta.json` | Name, side, system, group path and colour for each structure |
| `defs.json` | Short descriptions for 1,303 structures |
| `tools/export_za.py` | Exports meshes and texts from the Z-Anatomy `.blend` (run with the `bpy` Python package) |
| `tools/build_glb.py` | Simplifies meshes, assigns colours and writes the GLB (then run `gltfpack -cc -kn`) |

## Credits and licence

- 3D models and descriptions: [Z-Anatomy](https://github.com/Z-Anatomy/Models-of-human-anatomy) by Gauthier Kervyn and Marcin Zielinski, CC BY-SA 4.0, derived from [BodyParts3D](https://lifesciencedb.jp/bp3d/) (© The Database Center for Life Science, CC BY-SA 2.1 Japan). Descriptions are based on Wikipedia (CC BY-SA).
- Viewer code and processed data in this repository: © Vansh Muwal, released under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), as the ShareAlike terms of the source models require.
