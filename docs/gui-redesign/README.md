# Supervisor GUI Redesign

Design package for a modern supervisor (F3) OSD with detailed icons.
Nothing in `src/` has been changed yet.

| File | What it is |
|---|---|
| [REDESIGN_PLAN.md](REDESIGN_PLAN.md) | Implementation plan in phases, with file touch-points, acceptance criteria and a starter prompt for a new session |
| [STYLE_GUIDE.md](STYLE_GUIDE.md) | Visual spec: hardware limits, colour tokens with RGB565 values, typography, components, icon rules and pipeline, per-screen layouts |
| [poc/](poc/) | Approved mockups, rendered at native 640x200 with the 64-colour palette and the FabGL fonts, shown at 4:3 |
| [`../../tools/gui_poc/`](../../tools/gui_poc/) | Python renderer that produced the mockups, also the pixel reference for the icons |

![Main menu](poc/01_main_menu_midnight.png)
![Disk Manager with VHD](poc/03_disk_manager.png)
