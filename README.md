# Picture This

Picture This is a teaching-oriented Blender add-on for turning Fountain screenplays into simple scene assets and layout ideas. The current workflow is deliberately file-first: draft in an external text editor, import the Fountain file into Blender, format it there, and then use the add-on to build scenes, cameras, and simple assets.

**Author**: Rocky Fierro, Zheng Yang, Mauritz Valk

## What this project is for

This add-on is meant to be both practical and educational. The code is written to be readable for new Python learners, with comments that explain the role of each major step in the workflow.

## Features

### 📄 Fountain workflow
Located in the **Text Editor > UI Sidebar > Picture This** panel:
*   **Import Fountain File**: Import a `.fountain` screenplay into Blender.
*   **Format Imported Fountain**: Apply Fountain-friendly visual indentation to the imported text.
*   **Save Fountain**: Save the current imported text back to its linked Fountain file.
*   **Export Fountain**: Export the active screenplay to a new `.fountain` file.

### 🎬 Scene and asset generation
*   **Sync to Scenes**: Create Blender scenes from screenplay headings.
*   **Spawn Script Assets**: Parse the imported Fountain text into simple character and prop objects, add a ground plane, a basic daylight setup, and a camera rig.
*   **Bridge to Whippet**: Create a Whippet-friendly collection hierarchy from the current Blender scenes, including a root "Whippet_Shots" collection and per-scene Whippet collections with matching Blender scenes.

## Installation

1. Download the add-on zip archive.
2. Open Blender.
3. Go to **Edit > Preferences > Add-ons**.
4. Click **Install...** and select the zip file.
5. Enable **Text Editor: Picture This**.

## Usage

1. Draft your screenplay in a normal text editor or any Fountain-friendly editor.
2. Import the `.fountain` file into Blender from the Picture This panel.
3. Use **Format Imported Fountain** if you want the imported text to be visually indented.
4. Use **Save Fountain** or **Export Fountain** to manage the file on disk.
5. Use **Sync to Scenes** and **Spawn Script Assets** to build a simple Blender scene from the screenplay.
6. When you are ready to feed the scene structure into a Whippet-style workflow, use **Bridge to Whippet** from the Picture This panel to create a collection and scene hierarchy that mirrors your Picture This scenes.

## Teaching focus

The add-on is intentionally structured so new Python programmers can follow the flow from text import, to parsing, to object creation. Each major module is designed to be understandable in isolation before being combined into the larger pipeline.

## Roadmap and TODO

See [TODO.md](TODO.md) for the next milestones, including Whippet 2.0 integration and a planned modular refactor of the asset manager.

## Notes for contributors

The bridge logic lives in [blender_screenwriter/modules/whippet_bridge.py](blender_screenwriter/modules/whippet_bridge.py). It is intentionally simple and readable so it can be extended to match a specific Whippet naming convention or metadata schema later.
