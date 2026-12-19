# Human Anatomy Atlas

An interactive 3D human anatomy atlas that runs in your web browser. Created by **Vansh Muwal**.

Rotate and zoom a full human body, switch body systems on and off, search any structure (eye, heart, knee, brain, femur…) and fly in to see every part labelled, with a description of each one.

![Searching "eye" isolates the eye and labels every part](docs/screenshots/02-eye.jpg)

## What you can do

| | |
|---|---|
| ![Full body, muscles and skeleton](docs/screenshots/01-full-body.jpg) | ![Blood vessels and nerves with muscles in X-ray](docs/screenshots/07-systems.jpg) |
| **Explore the whole body.** 2,873 separate structures you can click. | **Layer body systems.** Show, X-ray or hide each one. |
| ![The heart with see-through walls](docs/screenshots/04-heart.jpg) | ![The brain with labelled gyri and deep structures](docs/screenshots/05-brain.jpg) |
| **See inside organs.** Outer layers turn see-through so valves and chambers show. | **Search anything.** The camera flies there and labels each part. |
| ![The knee joint ligaments and menisci](docs/screenshots/06-knee.jpg) | ![Clicking the iris opens its description](docs/screenshots/03-eye-info.jpg) |
| **Joints in detail.** Ligaments, menisci, cartilage. | **Click any part** for its name, side, location and description. |

**Body systems included:** skeletal, joints and ligaments, muscular, fasciae, cardiovascular (arteries and veins), lymphatic, nervous system and sense organs, visceral organs.

---

## How to install and run

The atlas is a simple website: no installation, no account, no build step. You only need to run a small local web server, because browsers block the 3D model from loading if you double-click `index.html`.

### Step 1: Download it

**Option A: no Git needed**
1. On this page, click the green **Code** button, then **Download ZIP**.
2. Unzip the file. You will get a folder called `human-anatomy-atlas-main`.

**Option B: with Git**
```bash
git clone https://github.com/Vanshmuwal/human-anatomy-atlas.git
```

### Step 2: Start a local server inside the folder

Pick **one** of these.

**Python (already on Mac and most Linux; on Windows install it from [python.org](https://www.python.org/downloads/))**
```bash
cd human-anatomy-atlas-main      # or human-anatomy-atlas if you used git
python3 -m http.server 8000      # on Windows: python -m http.server 8000
```

**Node.js**
```bash
cd human-anatomy-atlas-main
npx serve .
```

**VS Code**
Open the folder in VS Code, install the **Live Server** extension, right-click `index.html` and choose **Open with Live Server**.

### Step 3: Open it

Go to **http://localhost:8000** in Chrome, Edge, Firefox or Safari (with `npx serve`, use the address it prints).

The first load downloads about 15 MB and takes a few seconds. You need an internet connection, because the 3D engine (three.js) loads from a CDN.

To stop the server, press `Ctrl + C` in the terminal.

---

## How to use it

### Moving around

| Action | Mouse | Trackpad (Mac) | Touch screen |
|---|---|---|---|
| Rotate | Left-drag | One-finger drag | One-finger drag |
| Zoom | Scroll wheel | Two-finger scroll or pinch | Pinch |
| Pan (move) | Right-drag | Shift + drag | Two-finger drag |

Zoom follows your pointer, so point at the area you want to zoom into.

### Finding a structure

1. Type in the search box: `eye`, `heart`, `brain`, `knee`, `femur`, `vagus nerve`, `liver`…
2. Press **Enter**, or pick a result from the list. Results marked **group** show every part of that region.
3. The camera flies in, isolates the structure and labels each part.
4. Click any label or part to read about it.

### The bottom bar (focus mode)

| Button | What it does |
|---|---|
| **Right / Left / Both** | Choose which side of the body to show |
| **Isolate** | Show only the focused structure |
| **Context** | Keep the rest of the body visible but faint |
| **See-through** | Make outer layers transparent so inner parts show |
| **✕** (or `Esc`) | Leave focus mode without moving the camera |

### The top toolbar

| Control | What it does |
|---|---|
| **Reset** | Bring everything back and re-centre the body |
| **Front / Back / Side** | Snap the camera to that view |
| **Cut** | Slice the body front→back, left→right or top→down, then drag the slider |
| **Explode** | Pull parts apart to see how they fit together |
| **Labels** | Turn callout labels on or off |

### Left panel

- **Body systems:** set each system to **Show**, **X-ray** (faint) or **Off**.
- **All structures:** browse the full tree. Click a name to focus on it, or click the dot to hide or show it.

### Info panel

Click any part to see its name, side, body system, where it sits in the body (click a chip to focus that region) and a description. From there you can **Zoom to**, **Isolate**, **Hide** or show **Both sides**.

---

## Troubleshooting

- **Stuck on "Loading the body" or blank screen.** You opened `index.html` directly. Use a local server (Step 2).
- **The body moved off-screen.** Click **Front** or **Reset**.
- **Slow on an old laptop or phone.** Turn off systems you don't need. Fewer visible parts render faster.
- **Nothing happens when I search.** Check your internet connection, which is needed to load three.js.

---

## Project files

| File | What it is |
|---|---|
| `index.html` | The viewer (three.js) |
| `anatomy.glb` | All 3D meshes: about 3.2 million triangles, compressed with meshopt |
| `meta.json` | Name, side, system, group path and colour of every structure |
| `defs.json` | Descriptions for 1,303 structures |
| `tools/export_za.py` | Exports meshes and texts from the Z-Anatomy Blender file (needs the `bpy` Python package) |
| `tools/build_glb.py` | Simplifies meshes, assigns colours and writes the GLB (then run `gltfpack -cc -kn`) |

## Credits and licence

- **3D models and descriptions:** [Z-Anatomy](https://github.com/Z-Anatomy/Models-of-human-anatomy) by Gauthier Kervyn and Marcin Zielinski, CC BY-SA 4.0. They are derived from [BodyParts3D](https://lifesciencedb.jp/bp3d/) (© The Database Center for Life Science, CC BY-SA 2.1 Japan). Descriptions are based on Wikipedia (CC BY-SA).
- **Viewer code and processed data in this repository:** © Vansh Muwal, released under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), as the ShareAlike terms of the source models require.

This atlas is for learning and reference. It is not a medical tool.
