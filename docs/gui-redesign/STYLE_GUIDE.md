# Supervisor GUI — Style Guide

The visual spec for the redesigned supervisor OSD. Every number here is in
**physical framebuffer pixels** at 640x200 unless it says "logical". The
reference renderer is `tools/gui_poc/` (Python); when this guide and the
renderer disagree, the renderer's PNGs in [`poc/`](poc/) are what was approved.

Companion documents: [REDESIGN_PLAN.md](REDESIGN_PLAN.md) (what to build, in
which order) and [`../supervisor.md`](../supervisor.md) (how the supervisor
works today).

---

## 1. Hardware constraints (do not design past these)

| Constraint | Value | Consequence |
|---|---|---|
| Resolution | **640x200 @ 60 Hz**. The OSD always runs in this mode (`hal_video.cpp` forces `LAYOUT_640x200`) | 200 rows only, so vertical space is precious |
| Colour | **RGB222, 64 colours**. OSD code passes RGB565, and `osd_canvas.cpp` keeps the top 2 bits per channel | Only levels 0/85/170/255 per channel. Use the tokens in §3 |
| Pixel shape | about **2.4x taller than wide** on a 4:3 monitor | Horizontal measures are doubled. Icons use 2-px-wide logical pixels, and round corners use asymmetric insets (§5.1) |
| Fonts | FabGL `FONT_6x8` (font 0), `FONT_8x8` (font 1), `FONT_8x14` (font 2), all CP437 | No proportional or anti-aliased text. CP437 glyphs give us ▲▼◄► and arrows (§4) |
| Memory | Assets in flash (PROGMEM), no new RAM buffers | Icons are 4 bpp indexed (§6.3) |

Every colour below is an exact RGB222 value, so the PNGs show exactly what the
DAC outputs (apart from monitor gamma).

---

## 2. Screen frame

```
x:0    22                                                    618  640
   ┌────┬───────────────────────────────────────────────────────┬────┐ y:0
   │scrim  ╭ window 596x196 at (22,2), radius 3, 1-px rim ─────╮ scrim│
   │       │ HEADER  20 rows (y 3..21), accent line at y 22     │      │
   │       │ BODY    y 28 ..                                    │      │
   │       │ ...                                                │      │
   │       │ FOOTER  key bar, separator 1 px above              │      │
   │       ╰────────────────────────────────────────────────────╯      │ y:199
```

| Element | Spec |
|---|---|
| Scrim | The paused CoCo screen stays visible, dimmed. **Odd** pixels (`(x+y)&1`) become black. **Even** pixels drop each channel by about two-thirds: level 3→1, 2→1, 1→0, 0→0. Painted once, when the OSD opens |
| Window | `WX,WY,WW,WH = 22,2,596,196`. Drop shadow: `K` round-rect r3 offset (+2,+2). Rim: `line` round-rect r3. Fill: `win` round-rect r3 inset 1 px |
| Body origin | `y = WY+26 = 28`, `x = WX+8 = 30`, usable width `WW-16 = 580` |
| Footer | Separator: 1-px `card` line at `WY+WH-22` (`WY+WH-36` on the main menu, which also has the status bar). Key bar baseline at `WY+WH-16 = 182` |

### 2.1 Header (all screens)

| Item | Spec |
|---|---|
| Band | `head` fill: rows `WY+1..WY+19`, inset 4 px on the first two rows, which follows the r3 window corner. 1-px `line` accent at `WY+20` |
| Wordmark | "CoCo" in FONT_8x14 **faux-bold**, 9-px letter pitch, colours `MRED, GOLD, GREEN, SKY`, at `(WX+6, WY+4)` |
| Title | FONT_8x14 faux-bold. `W` in Midnight, `text` in Phosphor. Starts at `WX+50` |
| Status chips (main menu, settings) | `CoCo 3` · `6309` · `512K`. FONT_8x8, chip = round-rect r1, height 11, padding 5, gap 4, `chip_bg`/`chip_fg`, top at `WY+6`. Right edge ends 84 px before the window edge |
| Status glyphs | SD row icon at `WX+WW-76`, WiFi row icon at `WX+WW-42`, y `WY+5` |
| Path chip (Disk Manager) | Round-rect r1, height 14, `chip_bg`. SD icon at +4, path in FONT_8x8 `chip_fg` at +38. Right-aligned to `WX+WW-8` |
| Hard-disk chip (Disk Manager, VHD on) | `HD: RS-DOS` or `HD: RGB-DOS`. FONT_8x8 `ORANGE` on `DBROWN` (`K` in Phosphor), height 12, 6 px left of the path chip |

---

## 3. Colour tokens

### 3.1 Base palette (RGB222 → RGB565 to use in code)

| Name | RGB | RGB565 | | Name | RGB | RGB565 |
|---|---|---|---|---|---|---|
| K | 0,0,0 | `0x0000` | | RED | 255,85,85 | `0xFAAA` |
| D | 85,85,85 | `0x52AA` | | MRED | 255,0,0 | `0xF800` |
| G | 170,170,170 | `0xAD55` | | DRED | 170,0,0 | `0xA800` |
| W | 255,255,255 | `0xFFFF` | | DBROWN | 85,0,0 | `0x5000` |
| NAVY | 0,0,85 | `0x000A` | | BROWN | 170,85,0 | `0xAAA0` |
| BLUE | 0,0,170 | `0x0015` | | ORANGE | 255,170,0 | `0xFD40` |
| INK | 0,85,170 | `0x02B5` | | GOLD | 255,255,0 | `0xFFE0` |
| BBLUE | 0,85,255 | `0x02BF` | | YELLOW | 255,255,85 | `0xFFEA` |
| SKY | 0,170,255 | `0x055F` | | CREAM | 255,255,170 | `0xFFF5` |
| CYAN | 85,255,255 | `0x57FF` | | DGREEN | 0,85,0 | `0x02A0` |
| DTEAL | 0,85,85 | `0x02AA` | | MGREEN | 0,170,0 | `0x0540` |
| TEAL | 0,170,170 | `0x0555` | | GREEN | 85,255,85 | `0x57EA` |
| SLATE | 85,85,170 | `0x52B5` | | LIME | 170,255,85 | `0xAFEA` |
| LSLATE | 170,170,255 | `0xAD5F` | | PURPLE | 170,85,255 | `0xAABF` |

Note: GREEN here is `85,255,85`, not the existing `SVW_GREEN` (`0x07E0`, pure green).

### 3.2 Theme tokens (`SV_Theme`)

| Token | Use | Midnight (default) | Phosphor |
|---|---|---|---|
| `win` | Window fill | NAVY | K |
| `head` | Header band | K | DGREEN |
| `line` | Window rim, header accent line | SKY | GREEN |
| `card` | Card face, separators, scrollbar track | SLATE | DGREEN |
| `card_hi` | Card top highlight | LSLATE | MGREEN |
| `card_lo` | Card shadow, list-panel fill, zebra rows | NAVY | K |
| `sel` | Selected card/row fill | BBLUE | GREEN |
| `sel_ring` | Focus ring | CYAN | LIME |
| `label_sel` | Text on `sel` | W | K |
| `text` | Primary text | W | LIME |
| `dim` | Secondary text, key-bar actions, sizes | G | MGREEN |
| `faint` | Column headers, "- empty -", unmounted sizes | LSLATE | MGREEN |
| `accent` | Drive ids, scrollbar thumb, level bar, segment fill | CYAN | GREEN |
| `warn` | Dialog rim and warnings | ORANGE | ORANGE |
| `chip_bg` / `chip_fg` | Chips and pills | DTEAL / CYAN | K / LIME |
| `foot` | Main-menu status bar fill | K | DGREEN |
| `panel` | Help panel fill | BLUE | DGREEN |
| `icon_shadow` | Replaces NAVY in icon bitmaps | NAVY | K |

Fixed semantic colours, the same in every theme:

| Meaning | Colours |
|---|---|
| LED activity | GREEN |
| LED mounted but idle | DGREEN |
| LED empty | D |
| Floppy mount badge `D0`–`D3` | GREEN with K text |
| Hard-disk mount badge `HD0`/`HD1` | ORANGE with K text |
| `RW` tag | DTEAL with W text |
| `WP` tag | DRED with W text |
| Destructive button | MRED with a RED highlight line |
| Folder names (Midnight only) | YELLOW |

A possible third theme, "Classic", reproduces today's green box using the
existing `SVW_*` colours.

---

## 4. Typography

| Role | Font | Colour |
|---|---|---|
| Screen title, tile labels, list-row labels (Settings) | 8x14 | `text`, or `label_sel` when selected |
| Selected tile label (main menu only) | 8x14 faux-bold, drawn twice with x+1 | `label_sel` |
| Chips, pills, keycaps, file list, drive cards, status bar, description line, help text | 8x8 | Depends on context |
| Dense hints (dialog key hint, "VHD" divider, sheet captions) | 6x8 | `G` / ORANGE |

**Rules:**
- No faux-bold inside lists: it smears at 8 px.
- Maximum 74 columns of 8x8 across the body.
- Drive cards fit about 13 characters of filename (`8.3` names fit).
- Do not uppercase file names that come from the SD card.

**CP437 glyphs used:**

| Code | Glyph | Used for |
|---|---|---|
| `0x10` | ► | Pills, description prefix |
| `0x18` `0x19` | ↑ ↓ | Keycaps |
| `0x1A` `0x1B` | → ← | Keycaps |

---

## 5. Components

### 5.1 Rounded corners (tall-pixel aware)

Corners are made from per-row horizontal insets, not circles:

| Radius | Insets for top rows (mirrored at the bottom) |
|---|---|
| r1 | `{2}` |
| r2 | `{4,1}` |
| r3 | `{6,2,1}` |

`fillRoundRect` fills each row with the inset applied. `drawRoundRect` draws
the top and bottom rows, then for each side row a span long enough to join
the inset steps. This costs a few `fillRect` calls per shape.

### 5.2 Card (tiles, drive cards)

| State | Drawing |
|---|---|
| Normal | Shadow: `card_lo` r2 offset (+1,+2). Face: `card` r2. Highlight: 1-px `card_hi` line on row 0, inset 4 px |
| Selected | Ring: `sel_ring` r3 outline 2 px outside the card. Face: `sel` r2. No shadow |

### 5.3 List row (Settings, Keyboard, Multi-Pak, Debug, WiFi, Cart…)

| Item | Spec |
|---|---|
| Row | Pitch 17, height 15, x `WX+8`, width `WW-16`. Even rows get a `card_lo` r1 zebra band (Midnight) |
| Selected | `sel` r2 fill and a `sel_ring` r2 ring 1 px outside |
| Icon | Row icon (16x12 logical) at `(x+6, y+2)` |
| Label | 8x14 at `(x+44, y+1)` |
| Control | Right-aligned to `x+width-8` (§5.4) |
| Help panel | Below the last row: `panel` r2, height 22. A FONT_8x14 faux-bold CYAN `i`, then two 8x8 lines (`text`, then `dim`). Describes the selected row |

### 5.4 Inline controls

| Control | Spec |
|---|---|
| **Pill** (opens a submenu or popup) | `"value ►"`, 8x8 `chip_fg` on `chip_bg` r1, height 11, padding 5 |
| **Toggle** (ON/OFF) | Track 26x10 r1: MGREEN (on) or D (off). Knob 10x8 W r1 at x+14 (on) or x+2 (off) |
| **Segmented** (OFF / RIGHT / LEFT) | Black r1 tray, height 13. Each segment is `len*8+12` wide. Active segment: YELLOW when the row is focused, otherwise `accent`, with K text. Inactive: G text |
| **Level bar** (1..10) | Ten bars 8 px wide at pitch 10, height `3 + i/2`, bottom-aligned. Filled bars `accent`, empty bars D. Value in 8x8 `dim` to the left |
| **Status** | 6x4 GREEN dot, label in GREEN 8x8, then `►` in `dim` |
| **Badge** | r1, height 10, 8x8 K text: count badge (GREEN), `ON` (DGREEN background, GREEN text), mount badges (§3.2) |

### 5.5 Keycap and key bar

| Item | Spec |
|---|---|
| Keycap | Width `len*8+8`. Face G r1 height 10. Top highlight 1 px W inset 2. Side D r1 height 11 (1 px lower). Label 8x8 K at (+4,+1) |
| Key bar | Pairs of keycap + action word (8x8 `dim`, 4 px after the cap), 14 px between pairs, centred in the window |
| Standard sets | Main menu: `↑↓←→ Move · ENTER Open · ESC Close · F3 Resume`<br>Lists: `↑↓ Select · ←→ Change · ENTER Open · ESC Back`<br>Disk Manager: `↑↓←→ Drive/File · ENTER Mount · U Eject · F Flush · W Protect · ESC Back` |

### 5.6 Modal dialog

| Item | Spec |
|---|---|
| Scrim | Applied to the whole window behind the dialog (§2) |
| Box | 340x112, centred (150,44). Shadow K r3 offset (+3,+3). Rim `warn` r3. Fill `win` (Midnight) or K. A 3-px `warn` band across the top |
| Glyph | The 34x28 dialog glyph (warning or info) at (+10,+12) |
| Title | 8x14 faux-bold W at (+80,+12) |
| Message | Up to 3 lines of 8x8 G at +32/+42/+52, at most 31 characters each |
| Buttons | Bottom row at `y+DH-34`, height 16. Secondary: D fill + G r2 outline, 84 wide. Primary: 88 wide; destructive actions use MRED with a RED highlight line. The focused button gets a W r3 ring 2 px outside |
| Hint | 6x8 G centred at `y+DH-10`: `←→ choose  ENTER confirm  ESC cancel` |
| Default focus | **Cancel** for destructive actions |

---

## 6. Icons

### 6.1 Sizes

| Set | Logical | On screen | Looks like | Slot |
|---|---|---|---|---|
| Large (main tiles, dialog glyphs) | **34x28** | 68x28 | Square on 4:3 | Tile icon at (tile.x+34, tile.y+4) |
| Row | **16x12** | 32x12 | Square | Same as today's `SVW_ICON_X`, `y+2` |

One logical pixel is drawn as **2x1** physical pixels. For a shape to look
round, make it about **1.2x wider than tall** in logical pixels.

### 6.2 Drawing rules

- **Light comes from the top-left.**
  - Top and left edges get a lighter step (`G` on a `D` body, or a lighter hue).
  - Right and bottom edges get a darker step or `K`.
- **1-px K outline** around every icon.
- **1-px drop shadow** at (+1,+1), painted in `NAVY`. It is the only NAVY in
  any icon, so the blitter remaps it to `icon_shadow`. On a selected (blue)
  tile, the shadow becomes K.
- **Colour budget:** at most 16 colours per icon, including transparent.
- **Specular glint:** one or two W pixels on glossy round shapes (About, Resume, hub ring, lens).

### 6.3 Catalogue

**Large icons**

| Name | Design |
|---|---|
| Disks | **5.25" diskette**: D jacket with G bevel, white label with an MRED header stripe and two SKY ruled lines, G hub ring with a D/K centre and a W glint, index hole, head slot showing BROWN/ORANGE media, write-protect notch on the right edge |
| Cart | Program pak: D shell with G bevel, four K/G grip ribs, CREAM label with an MRED band, BLUE text lines and an ORANGE logo dot, DGREEN PCB neck with 7 GOLD edge fingers |
| Setup | 8-tooth gear, D body with a G upper-left half, SKY/K bearing with a CYAN glint |
| WiFi | Three arcs (K outline, CYAN/SKY/CYAN core), CYAN dot, and a 4-bar signal meter (3 GREEN + 1 D) |
| Reset | Clockwise circular arrow: ORANGE ring with a YELLOW outer highlight and a DORANGE inner shade, arrowhead at 12 o'clock pointing right |
| Debug | Ladybird (MRED, RED highlight, K spots, legs and antennae) under a magnifier (G ring, CYAN/SKY lens with a W glint, BROWN handle) |
| About | Glossy BBLUE disc with a SKY upper half, CYAN gloss arc, white serif `i` with a G right shade |
| Resume | Glossy MGREEN disc with a GREEN upper half, LIME gloss arc, W play triangle with a G lower edge |
| Warning (dialog) | YELLOW triangle with an ORANGE inner rim, K outline, K `!` |

**Row icons**

| Name | Design |
|---|---|
| floppy | The 5.25" diskette above, reduced: jacket, MRED label stripe, W label with a SKY line, G hub with a K centre, index hole, head slot, notch. **Empty variant:** label in G/D, no media colour |
| harddisk | G drive body with a W top edge, D platter with a G hub, ORANGE head arm, GREEN LED. **Empty variant:** D body, K LED |
| folder / up | ORANGE folder with a YELLOW top lip and a BROWN base; `up` adds a K ▲ |
| cart | Mini program pak with GOLD fingers |
| monitor | D bezel, MGREEN screen with LIME lines, stand |
| keyboard | D keyboard with W key dots and a space bar |
| joystick | D base with an MRED button, K stick, MRED ball top |
| arrows | Four CYAN triangles around a W centre |
| wifi | SKY/CYAN arcs with a W dot |
| drivewire | Two G connectors joined by an ORANGE cable, GREEN activity pixels |
| multipak | Four slots with coloured labels on a SLATE base |
| chip | DIP package with G pins |
| note | YELLOW eighth notes |
| sd | SKY SD card with GOLD contacts and a W label |
| page | W page with a folded corner and D text lines |
| bug | Small ladybird |
| check | GREEN tick |

Pixel-exact sources are in `tools/gui_poc/icons.py`. Use them as the drawing
reference when authoring the PNG masters (§6.4).

### 6.4 Asset format and pipeline

1. **Masters.**
   - Save as `tools/icons/large/<name>.png` (34x28) and `tools/icons/small/<name>.png` (16x12).
   - Use logical size, RGBA, with alpha 0 for transparent pixels.
   - Seed them by exporting from `tools/gui_poc/icons.py` (each function returns an `Icon` whose `.img` is that PNG).
2. **Generator** (`tools/gen_icons.py`, to be written):
   - Snaps each master to RGB222.
   - Builds a per-icon palette of at most 15 colours, with index 0 = transparent.
   - Packs 4 bpp, two pixels per byte, high nibble first.
   - Emits `src/supervisor/sv_icons.h`:
     ```c
     typedef struct { uint8_t w, h, ncolors; const uint16_t* pal565; const uint8_t* px; } SV_Icon;
     extern const SV_Icon ICON_DISKS, ICON_CART, ...;   // large
     extern const SV_Icon RICON_FLOPPY, RICON_FLOPPY_EMPTY, RICON_HARDDISK, ...;  // row
     ```
   - The generated header is committed, so a build never needs Python.
3. **Blit:** `OSDCanvas::drawIcon(const SV_Icon*, int x, int y, uint16_t shadow565)`.
   - Draws each logical pixel as a 2x1 run.
   - Merges same-colour runs on a row into one `fillRect`.
   - Swaps the NAVY palette entry for `shadow565`.
4. **Budget:** large icon 476 B + palette, row icon 96 B + palette, about **6 KB** in total.

---

## 7. Screen specs

Pixel positions are taken from `tools/gui_poc/screens.py`.

### 7.1 Main menu — `poc/01`, `poc/02`

| Item | Spec |
|---|---|
| Tiles | 4x2 grid. Tile 136x56, gap 8 horizontal and 6 vertical, origin (36,28) |
| Tile content | Icon at (+34,+4); label 8x14 centred at +37 |
| Badges | Top-right of a tile, 4 px in. Disks shows the mounted-drive count (GREEN); WiFi shows `ON` when connected |
| Description line | 8x8 `dim`, centred at y 152, prefixed `► `. One string per tile |
| Status bar | Separator at y 162, `foot` fill y 163..194. Drive strip at y 167: four columns of `(WW-16)/4`, each a 7x6 LED, the drive id in `accent`, then the image name or `- empty -` in `faint`. With VHD on, HD0/HD1 are appended when there is room, or the strip shows `D0-D3 · HD0-HD1` |
| Key bar | y 182 |

### 7.2 Disk Manager — `poc/03` (VHD on), `poc/03b` (VHD off), `poc/07`

**Drive column** (x 30, width 196)

| | VHD **off** | VHD **on** (`vhd_enabled()`) |
|---|---|---|
| Cards | D0–D3 | D0–D3, then a `VHD` divider (6x8 ORANGE label and a `card` hairline), then HD0–HD1 |
| Card height / pitch | 32 / 36 | 20 / 22, compact (two 8x8 lines at +2 and +11) |
| Icon | floppy | floppy for D0–D3, harddisk for HD0/HD1 |

Each card holds:
- Line 1: `DRIVE n` / `HARD DISK n`, with the image size right-aligned and a status LED.
- Line 2: the image name or `- empty -`, with an `RW`/`WP` tag on the right.
- Empty drives use the dimmed icon variant.

**File list** (x 236 to 610, full body height y 28..172)
- Header row: `NAME` and `SIZE` (8x8 `faint`), with a hairline at +13.
- Rows: pitch 14, starting at +16. Icon at +6; name at +40; size right-aligned at width-14.
- Mount badges follow the name.
- Selection bar: `sel` r1, height 14.
- Scrollbar: track 3 px `card`, thumb `accent`.

**No details line under the list** (removed on purpose).

**Behaviour, unchanged from today:**
- ENTER on `.vhd` offers HD0/HD1; ENTER on other images offers D0–D3.
- `U` ejects, `F` flushes.
- `W` (new, optional) toggles write-protect.

### 7.3 Settings and all icon lists — `poc/04`

Rows as in §5.3, with the inline controls from §5.4 and the help panel.

| Row | Control |
|---|---|
| Machine | pill |
| Keyboard | pill |
| Joy - Mouse Sensitivity | level bar |
| Joy-Keyboard Emulation | segmented |
| WiFi / Debug | status |
| DriveWire | toggle |
| Multi-Pak | pill ("n active") |

### 7.4 Dialogs and popups — `poc/05`

§5.6. Use the same frame for the machine-select, CPU, RAM, Hard Disk mode and
cartridge popups. Their option rows use the list-row style (§5.3) at pitch 16.
