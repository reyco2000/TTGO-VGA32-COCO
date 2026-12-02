# Supervisor GUI Redesign — Implementation Plan

**Status:** design approved from the POC images in [`poc/`](poc/); not implemented yet.
**Visual spec:** [STYLE_GUIDE.md](STYLE_GUIDE.md). Read it first: it holds every colour, metric and component.
**Today's behaviour:** [`../supervisor.md`](../supervisor.md).

This document is written so a fresh session can implement the redesign without
the design conversation. Work phase by phase, build after each one, and keep
every phase shippable.

---

## 0. Ground rules

1. **No behaviour changes.**
   - The state machine (`SV_State`), key bindings, NVS keys and menu contents stay as they are.
   - Only drawing code changes, plus the optional extras in Phase 5.
2. **Keep incremental redraw.**
   - Screens repaint only what changed, as they do today (`s_tile_drawn`, `s_debug_drawn`, etc.).
   - Full-window paints happen only on screen entry.
3. **Exact palette.** Use only the RGB565 constants in STYLE_GUIDE §3.1. Anything else is truncated to RGB222 and looks different from the POC.
4. **Assets live in flash.** Icons are `const` 4 bpp data; no new heap or static RAM buffers.
5. **Pixel-match the POC.**
   - `tools/gui_poc/screens.py` holds every coordinate.
   - When in doubt, read the matching function (`main_menu`, `disk_manager`, `settings`, `reset_dialog`) and copy its numbers.
6. **Update the docs as you go.** `docs/supervisor.md` describes the look of each screen, so update it in the phase that changes that screen.
7. **Verify on the board when you can.**
   - Builds are checked with `tools/build_firmware.sh standalone` (or the Arduino build the repo uses).
   - Visual checks are done on hardware by the maintainer; take photos like `pictures/cocosupervisor.jpg`.

---

## 1. Inventory: what draws what today

| File | Draws | Redesign touch |
|---|---|---|
| `src/hal/osd_canvas.{h,cpp}` | Primitives over FabGL Canvas (RGB565 → RGB888 → RGB222) | Add `fillRoundRect`, `drawRoundRect`, `drawIcon`; scrim helper |
| `src/supervisor/sv_render.{h,cpp}` | Colours, wide frame, `sv_render_wide_row`, popups, joystick pad | Theme struct, new frame/header/footer, row, controls, dialog |
| `src/supervisor/sv_menu.cpp` | Main tile grid; `draw_icon()` (large, code-drawn); `draw_row_icon()` / `sv_menu_draw_row_icon()` (row icons, code-drawn); Settings / Keyboard / Multi-Pak / Machine / Debug lists; machine, CPU, RAM and HD popups | New tiles, icon blits, row controls, help text |
| `src/supervisor/sv_filebrowser.cpp` | Disk Manager: drive strip D0–D3 (+HD0/HD1 when `vhd_enabled()`), file list | New two-column layout |
| `src/supervisor/sv_cart.cpp`, `sv_wifi.cpp`, `sv_fujinet.cpp`, `sv_debug.cpp`, `sv_keymap.cpp`, `sv_joystick.cpp` | Their screens, mostly through `sv_render_wide_row` and popups | Inherit the new style; spot fixes |
| `src/supervisor/supervisor.cpp` | Open/close, `needs_redraw` dispatch | Scrim on open; theme load |

Find every call site with:
```
grep -rn "sv_render_\|draw_row_icon\|sv_menu_draw_row_icon\|SVW_" src/supervisor
```

---

## 2. Phases

### Phase 1 — Groundwork (no visual change)

1. **`SV_Theme`** in `sv_render.h`:
   - Fields: `win, head, line, card, card_hi, card_lo, sel, sel_ring, label_sel, text, dim, faint, accent, warn, chip_bg, chip_fg, foot, panel, icon_shadow` (uint16_t RGB565).
   - Constants `SV_THEME_MIDNIGHT` and `SV_THEME_PHOSPHOR` (values in STYLE_GUIDE §3.2).
   - Accessor `const SV_Theme* sv_theme()`.
   - Theme index in NVS `"sv"` / `"theme"` (default Midnight), loaded in `supervisor_init`.
2. **Primitives** in `OSDCanvas`:
   - `fillRoundRect(x,y,w,h,r,c)` and `drawRoundRect(...)` with the inset tables from STYLE_GUIDE §5.1.
   - `scrim(x,y,w,h)`: checker plus a channel step-down. Prefer raw scanline access through the VGA controller if `getPixel`/`setPixel` per pixel is too slow; measure it.
3. **Icon pipeline**:
   - `tools/gen_icons.py` (spec in STYLE_GUIDE §6.4).
   - Export the masters from `tools/gui_poc/icons.py` into `tools/icons/{large,small}/*.png`.
   - Generate and commit `src/supervisor/sv_icons.h`.
   - Add `OSDCanvas::drawIcon(const SV_Icon*, x, y, shadow565)` with run merging.
4. **Render helpers** in `sv_render.cpp`, all theme-driven:
   - `sv_ui_window()`, `sv_ui_header(title, flags)`, `sv_ui_keybar(keys[], n, y)`, `sv_ui_card(x,y,w,h,selected)`
   - `sv_ui_chip`, `sv_ui_pill`, `sv_ui_toggle`, `sv_ui_segmented`, `sv_ui_levelbar`, `sv_ui_badge`, `sv_ui_status`, `sv_ui_help_panel`

**Done when:** it builds, `sv_icons.h` is generated and compiles, and nothing on screen has changed (the helpers are not called yet).

### Phase 2 — Main menu and dialogs

1. Main menu (`sv_menu.cpp`), as in `poc/01`:
   - New window, header with chips (machine name from `g_machine_type`, CPU, RAM) and SD/WiFi glyphs.
   - The 4x2 card grid with `drawIcon` large icons.
   - Badges (mounted-drive count, WiFi ON).
   - Description line: add a `desc` field to `SV_Tile`.
   - Status bar with drive LEDs.
   - Key bar.
2. Keep the incremental repaint. A selection change repaints the old and new tiles plus the description line.
3. Replace the code-drawn `draw_icon()` switch with `drawIcon(&ICON_xxx)`, then delete the old code.
4. Dialogs:
   - The Reset confirm, `sv_render_confirm_dialog`, `sv_render_popup*` and the machine/CPU/RAM/HD/cart popups move to the modal style (`poc/05`), with a scrim behind.
   - Destructive actions default to Cancel.
5. Scrim on supervisor open (`supervisor.cpp`).

**Done when:** the main menu matches `poc/01`; ESC, F3 and every tile action behave as before; the dialog matches `poc/05`.

### Phase 3 — All list screens

1. Restyle `sv_render_wide_row()` as specified in STYLE_GUIDE §5.3. This one change restyles Settings, Keyboard, Machine, Multi-Pak, Debug, WiFi, FujiNet and Cart.
2. Replace `draw_row_icon()` / `sv_menu_draw_row_icon()` with `drawIcon(&RICON_xxx)` and delete the code-drawn versions.
   - Keep the `ROW_ICON_*` enum as a lookup into an `SV_Icon*` table, so call sites don't change.
   - Add `ROW_ICON_FLOPPY`, `ROW_ICON_FLOPPY_EMPTY` and `ROW_ICON_HARDDISK_EMPTY`.
3. Inline controls per row (`poc/04`). Today each row has a value string, so map each row to a control type:

   | Control | Rows |
   |---|---|
   | toggle | ON/OFF rows: DriveWire, Orchestra-90, Speech/Sound, RS-232 Pak, Echo Log |
   | segmented | Cycling rows: Joy-Keyboard Emulation, PMODE 4 Artifacts, Monitor |
   | pill | Rows that open a submenu or popup |
   | level bar | Joy - Mouse Sensitivity |
   | status | WiFi |

4. Help panel: add one help string per row to the existing row tables (`{ "Machine", ROW_ICON_MACHINE }` becomes `{ "Machine", ROW_ICON_MACHINE, "help…" }`).
5. Check row counts: the help panel takes 25 rows. Lists that no longer fit (Settings has 7 rows plus the panel at pitch 17) must scroll or hide the panel; Settings fits exactly as in `poc/04`.

**Done when:** every list screen uses the new rows; values still update live; no screen overflows the window.

### Phase 4 — Disk Manager (`sv_filebrowser.cpp`)

Follow STYLE_GUIDE §7.2 and `poc/03`, `poc/03b` and `poc/07`.

1. **Left column:** drive cards.
   - VHD off: D0–D3 at 32/36 px.
   - VHD on: D0–D3, a "VHD" divider, then HD0/HD1, all at the compact 20/22 px.
   - The number of slots already comes from the existing `SV_DISK_MAX_DRIVES + (vhd_enabled() ? VHD_NUM_DRIVES : 0)`.
   - Image size: get it from the disk layer (`sv_disk`) and `vhd_get_path` / file size. If it isn't cheap, leave it blank.
2. **Right column:** the file list across the full body height. Type icons: folder, up, floppy, harddisk for `.vhd`, cart for `.ccc/.rom`.
3. **Mount badges:**
   - `D0`–`D3` (GREEN) and `HD0`/`HD1` (ORANGE) after names that are mounted.
   - Compare the paths with the existing mounted-path lookup (the `vhd_is_mounted(hd) ? vhd_get_path(hd)` logic and its floppy equivalent).
4. **Header:** path chip, plus an `HD: RS-DOS` / `HD: RGB-DOS` chip when VHD is on (mode from the `vhd_en` NVS value).
5. **No file-details line** under the list (removed on purpose).
6. **Navigation is unchanged:**
   - Left/Right still selects the drive and Up/Down the file, unless the maintainer asks for Up/Down in the drive column.
   - ENTER mount popup, U, F, ESC as today. The HD0/HD1 vs D0–D3 offer logic is untouched.
7. **Redraw:**
   - Moving the drive selection repaints 2 cards.
   - Moving the file cursor repaints 2 rows and the scrollbar.
   - Mount/eject repaints the affected card and the list badges.

**Done when:** it matches `poc/03` with the Hard Disk pak on and `poc/03b` with it off. Mounting a `.vhd` still offers only HD0/HD1; other images offer only D0–D3.

### Phase 5 — Themes and extras

1. Add a "Theme" row in Settings: a segmented control, Midnight | Phosphor (and Classic if wanted). Store it in NVS `"sv"`/`"theme"` and apply it live with a full repaint.
2. Restyle-only screens: About, Joy-Mouse Sensitivity pad, Key Mapper frame (keep its keyboard art), debug screens (keep their dense layouts, change only the frame and colours).
3. Optional, confirm with the maintainer first: the `W` key to toggle write-protect per drive (needs `sv_disk` support).
4. Update `docs/supervisor.md`, plus `README.md` screenshots if the maintainer supplies photos.

---

## 3. Risks and how to check them

| Risk | Check / mitigation |
|---|---|
| Scrim pass over 640x200 is slow | Time it on open. If over ~30 ms, fill the margins K and skip dimming |
| Too many `fillRect` calls per icon | Run merging; if still slow, write raw RGB222 bytes to the scanline via the VGA controller |
| Flicker on selection change | Never clear the whole window after entry; repaint only the changed cards and rows |
| Text overflow | Truncate names to the column width (8x8: 13 characters in compact drive cards); never let text cross card edges |
| Flash size | About +6 KB of icons, about −several KB of code-drawn icon routines. Compare build sizes before and after Phase 2 |
| RGB565 mismatch | Use only the STYLE_GUIDE constants; the existing `SVW_GREEN` is pure green, while the new GREEN is `0x57EA` |

---

## 4. Regenerating the POC images

```bash
pip install pillow
python3 tools/gui_poc/screens.py          # writes docs/gui-redesign/poc/*.png
```

The FabGL fonts are downloaded on first run into `tools/gui_poc/.fonts/`
(git-ignored). Set `GUI_POC_OUT=/some/dir` to write the images somewhere else.

| Image | Content |
|---|---|
| `00_before_after.png` | Old photo next to the new main menu |
| `01_main_menu_midnight.png` | Main menu, Midnight theme |
| `02_main_menu_phosphor.png` | Main menu, Phosphor theme |
| `03_disk_manager.png` | Disk Manager with the Hard Disk pak on (HD0/HD1) |
| `03b_disk_manager_no_vhd.png` | Disk Manager with the Hard Disk pak off |
| `04_settings.png` | Settings with inline controls and the help panel |
| `05_reset_dialog.png` | Modal confirmation |
| `06_icon_sheet.png` | All icons and the 64-colour palette |
| `07_disk_manager_phosphor.png` | Disk Manager, Phosphor theme |

---

## 5. Starting the work in a new session

Suggested prompt:

> Implement the supervisor GUI redesign described in
> `docs/gui-redesign/REDESIGN_PLAN.md`, following
> `docs/gui-redesign/STYLE_GUIDE.md` and matching the images in
> `docs/gui-redesign/poc/`. Start with Phase 1 (groundwork) and Phase 2
> (main menu + dialogs). Keep behaviour and key bindings unchanged, build
> after each phase, update `docs/supervisor.md`, and commit each phase
> separately.

Later sessions continue with "Phase 3", "Phase 4", and so on.

### Open decisions (defaults in bold)

1. Theme: **Midnight default + Phosphor selectable**.
2. Window size: **near-fullscreen 596x196**.
3. Header chips and main-menu drive status bar: **keep**.
4. Disk Manager: **two-column layout with HD0/HD1 when VHD is on**.
5. `W` write-protect key: **ask the maintainer before adding**.
