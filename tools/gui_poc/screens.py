import os
from icons import *

OUT = os.environ.get('GUI_POC_OUT', os.path.join(HERE, '..', '..', 'docs', 'gui-redesign', 'poc'))
os.makedirs(OUT, exist_ok=True)

MIDNIGHT = dict(
    name='Midnight', win=NAVY, head=K, line=SKY, card=SLATE, card_hi=LSLATE, card_lo=MIDN,
    sel=BBLUE, sel_ring=CYAN, text=W, dim=G, faint=LSLATE, accent=CYAN, warn=ORANGE,
    chip_bg=DTEAL, chip_fg=CYAN, foot=K, shadow=NAVY, label_sel=W, panel=(0, 0, 170),
)
PHOSPHOR = dict(
    name='Phosphor', win=K, head=DGREEN, line=GREEN, card=DGREEN, card_hi=MGREEN, card_lo=K,
    sel=GREEN, sel_ring=LIME, text=LIME, dim=MGREEN, faint=MGREEN, accent=GREEN, warn=ORANGE,
    chip_bg=K, chip_fg=LIME, foot=DGREEN, shadow=K, label_sel=K, panel=DGREEN,
)

WX, WY, WW, WH = 22, 2, 596, 196      # OSD window (fills the 640x200 frame, scrim at the sides)


def coco_background(s):
    """The paused CoCo screen underneath the OSD (CoCo 2 green text screen)."""
    s.rect(0, 0, 640, 200, K)
    s.rect(64, 4, 512, 192, GREEN)
    lines = ['DISK EXTENDED COLOR BASIC 2.1', 'COPR. 1982, 1986 BY TANDY',
             'UNDER LICENSE FROM MICROSOFT', 'AND MICROWARE SYSTEMS CORP.', '', 'OK',
             'LOADM"ZAXXON"', 'EXEC']
    for k, l in enumerate(lines):
        for i, ch in enumerate(l):
            tmp = Screen(8, 8); tmp.text(ch, 0, 0, W, F8)
            for yy in range(8):
                for xx in range(8):
                    if tmp.px[xx, yy] == W:
                        s.rect(64 + 8 + i * 16 + xx * 2, 10 + k * 18 + int(yy * 1.5), 2, 2, DGREEN)


def window(s, t):
    s.scrim(0, 0, 640, 200)
    s.rrect(WX + 2, WY + 2, WW, WH, K, 3)               # drop shadow
    s.rrect(WX, WY, WW, WH, t['line'], 3)               # 1-px accent rim
    s.rrect(WX + 1, WY + 1, WW - 2, WH - 2, t['win'], 3)


def header(s, t, title, icon=None, crumbs=None, chips=True):
    s.rect(WX + 4, WY + 1, WW - 8, 19, t['head'])
    s.rect(WX + 1, WY + 3, WW - 2, 17, t['head'])
    s.hline(WX + 1, WY + 20, WW - 2, t['line'])
    x = WX + 6
    if icon:
        s.blit(icon(), x, WY + 5, remap={NAVY: t['head']}); x += 38
    else:
        # CoCo wordmark: rainbow letters like the CoCo 3 badge
        for k, (ch, col) in enumerate(zip('CoCo', (MRED, GOLD, GREEN, SKY))):
            s.text(ch, x + k * 9, WY + 4, col, F14, bold=True)
        x += 44
    if crumbs:
        for k, c in enumerate(crumbs):
            s.text(c, x, WY + 4, t['dim'], F14); x += len(c) * 8 + 4
            s.text('\x10', x, WY + 4, t['faint'], F14); x += 12
    s.text(title, x, WY + 4, t['text'] if t['name'] != 'Midnight' else W, F14, bold=True)
    if chips:
        items = ['CoCo 3', '6309', '512K']
        widths = [len(i) * 8 + 10 for i in items]
        cx = WX + WW - 84 - sum(widths) - 4 * len(items)
        for it, w in zip(items, widths):
            s.rrect(cx, WY + 6, w, 11, t['chip_bg'], 1)
            s.text(it, cx + 5, WY + 8, t['chip_fg'], F8)
            cx += w + 4
        # status glyphs: SD + WiFi
        s.blit(SMALL['sd'](), WX + WW - 76, WY + 5)
        s.blit(SMALL['wifi'](), WX + WW - 42, WY + 5)


def keycap(s, x, y, label, t):
    w = len(label) * 8 + 8
    s.rrect(x, y + 1, w, 11, D, 1)        # shadow / key side
    s.rrect(x, y, w, 10, G, 1)
    s.hline(x + 2, y, w - 4, W)
    s.text(label, x + 4, y + 1, K, F8)
    return w


def footer_keys(s, t, keys, y=None):
    y = y or (WY + WH - 16)
    # measure
    total = sum(len(k) * 8 + 8 + 4 + len(a) * 8 + 14 for k, a in keys) - 14
    x = WX + (WW - total) // 2
    for k, a in keys:
        x += keycap(s, x, y, k, t) + 4
        s.text(a, x, y + 1, t['dim'], F8)
        x += len(a) * 8 + 14


def card(s, x, y, w, h, t, selected=False):
    if selected:
        s.rframe(x - 2, y - 2, w + 4, h + 4, t['sel_ring'], 3)
        s.rrect(x, y, w, h, t['sel'], 2)
    else:
        s.rrect(x + 1, y + 2, w, h, t['card_lo'], 2)  # soft shadow
        s.rrect(x, y, w, h, t['card'], 2)
        s.hline(x + 4, y, w - 8, t['card_hi'])         # top highlight


# ------------------------------------------------------------------ main menu
TILES = ['Disks', 'Cart', 'Setup', 'WiFi', 'Reset', 'Debug', 'About', 'Resume']
DESC = {
    'Disks': 'Mount, eject and flush .DSK / .VDK images on drives 0-3',
    'Cart': 'Insert or remove a .CCC / .ROM program pak',
    'Setup': 'Machine, keyboard, joystick, DriveWire and Multi-Pak',
    'WiFi': 'Network, debug server and FujiNet',
    'Reset': 'Flush disks and cold-start the CoCo',
    'Debug': 'CPU / GIME status, hex dump, RAM dump to SD',
    'About': 'Version, credits and free memory',
    'Resume': 'Close the supervisor and continue',
}


def drive_bar(s, t, y):
    drives = [('D0', 'SQTLC-1.DSK', True, True), ('D1', 'ZAXXON.DSK', True, False),
              ('D2', None, False, False), ('D3', None, False, False)]
    w = (WW - 16) // 4
    for k, (d, name, mounted, busy) in enumerate(drives):
        x = WX + 8 + k * w
        led = GREEN if busy else (DGREEN if mounted else D)
        if t['name'] == 'Phosphor' and not mounted: led = K
        s.rrect(x, y + 1, 7, 6, K, 0); s.rect(x + 1, y + 2, 5, 4, led)
        if busy: s.pset(x + 2, y + 2, W)
        s.text(d, x + 10, y, t['accent'], F8)
        s.text(name if name else '- empty -', x + 30, y, t['text'] if name else t['faint'], F8)


def main_menu(t, sel=0, fname=None, dialog=False):
    s = Screen(); coco_background(s); window(s, t)
    header(s, t, 'SUPERVISOR')
    TW, TH, GX, GY = 136, 56, 8, 6
    x0 = WX + (WW - (4 * TW + 3 * GX)) // 2
    y0 = WY + 26
    for k, name in enumerate(TILES):
        x = x0 + (k % 4) * (TW + GX); y = y0 + (k // 4) * (TH + GY)
        on = (k == sel) and not dialog
        card(s, x, y, TW, TH, t, on)
        s.blit(BIG[name](), x + (TW - 68) // 2, y + 4, remap={NAVY: t['shadow'] if not on else K})
        s.text(name, x + TW // 2, y + 37, t['label_sel'] if on else t['text'], F14, 'c', bold=on)
        if k == 0:  # badge: 2 disks mounted
            s.rrect(x + TW - 26, y + 4, 20, 10, GREEN if t['name'] == 'Midnight' else LIME, 1)
            s.text('2', x + TW - 20, y + 5, K, F8)
        if k == 3:
            s.rrect(x + TW - 30, y + 4, 24, 10, DGREEN if t['name'] == 'Midnight' else K, 1)
            s.text('ON', x + TW - 26, y + 5, GREEN, F8)
    ydesc = y0 + 2 * TH + GY + 6
    s.text('\x10 ' + DESC[TILES[sel]], WX + WW // 2, ydesc, t['dim'], F8, 'c')
    # status / key bar
    s.rect(WX + 1, WY + WH - 36, WW - 2, 1, t['card'])
    s.rect(WX + 4, WY + WH - 35, WW - 8, 32, t['foot'])
    drive_bar(s, t, WY + WH - 31)
    footer_keys(s, t, [('\x18\x19\x1b\x1a', 'Move'), ('ENTER', 'Open'), ('ESC', 'Close'), ('F3', 'Resume')])
    if fname: s.save(os.path.join(OUT, fname))
    return s


# ------------------------------------------------------------------ disk manager
def disk_manager(t, fname, vhd=True):
    s = Screen(); coco_background(s); window(s, t)
    header(s, t, 'Disk Manager', icon=None, crumbs=None, chips=False)
    mid = t['name'] == 'Midnight'
    # path chip on the right
    path = 'SD:/GAMES/ARCADE' if not vhd else 'SD:/VHD'
    w = len(path) * 8 + 44
    s.rrect(WX + WW - 8 - w, WY + 4, w, 14, t['chip_bg'], 1)
    s.blit(SMALL['sd'](), WX + WW - 8 - w + 4, WY + 5)
    s.text(path, WX + WW - 8 - w + 38, WY + 7, t['chip_fg'], F8)
    if vhd:   # hard disk mode chip, left of the path
        hm = 'HD: RS-DOS'
        hw = len(hm) * 8 + 10
        hx = WX + WW - 8 - w - 6 - hw
        s.rrect(hx, WY + 5, hw, 12, DBROWN if mid else K, 1)
        s.text(hm, hx + 5, WY + 7, ORANGE, F8)

    TOP, BOT = WY + 26, WY + WH - 26          # body area (no details line any more)
    LX, LW_ = WX + 8, 196
    floppies = [('DRIVE 0', 'SQTLC-1.DSK', '360K', 'RW', True),
                ('DRIVE 1', 'ZAXXON.DSK', '160K', 'WP', False),
                ('DRIVE 2', None, '', '', False),
                ('DRIVE 3', None, '', '', False)]
    hards = [('HARD DISK 0', 'EOU63SDC.VHD', '128M', 'RW', True),
             ('HARD DISK 1', None, '', '', False)]
    empty_fg = LSLATE if mid else t['faint']

    def drive_card(x, y, h, lab, name, size, mode, busy, on, hd):
        card(s, x, y, LW_, h, t, on)
        fg = t['label_sel'] if on else t['text']
        lab_fg = (W if on else t['dim']) if mid else (K if on else t['dim'])
        if hd:
            ic = SMALL['harddisk'](G if name else D)
        else:
            ic = SMALL['floppy'](SKY if name else D)
        compact = h < 26
        l1, l2 = (y + 2, y + 11) if compact else (y + 4, y + 16)
        s.blit(ic, x + 4, y + (h - 12) // 2)
        s.text(lab, x + 40, l1, lab_fg, F8)
        s.text(name if name else '- empty -', x + 40, l2, fg if name else empty_fg, F8)
        if name:
            s.text(size, x + LW_ - 22, l1, fg if on else t['faint'], F8, 'r')
            s.rect(x + LW_ - 14, l1 + 2, 6, 4, GREEN if busy else DGREEN)
            tag_bg = DRED if mode == 'WP' else DTEAL
            s.rrect(x + LW_ - 32, l2 - 1, 24, 10, tag_bg, 1)
            s.text(mode, x + LW_ - 28, l2, W, F8)

    if vhd:
        CH, P = 20, 22
        sel_drive = 4                       # HD0 focused in this POC
        for k, d in enumerate(floppies):
            drive_card(LX, TOP + k * P, CH, *d, on=(k == sel_drive), hd=False)
        dy = TOP + 4 * P
        s.text('VHD', LX + 2, dy, ORANGE, F6)
        s.hline(LX + 22, dy + 4, LW_ - 22, t['card'])
        for k, d in enumerate(hards):
            drive_card(LX, dy + 10 + k * P, CH, *d, on=(4 + k == sel_drive), hd=True)
    else:
        CH, P = 32, 36
        for k, d in enumerate(floppies):
            drive_card(LX, TOP + k * P, CH, *d, on=(k == 1), hd=False)

    # list panel
    PX = LX + LW_ + 10; PW = WX + WW - 8 - PX; PY = TOP; PH = BOT - TOP
    s.rrect(PX, PY, PW, PH, t['card_lo'] if mid else K, 2)
    s.rframe(PX, PY, PW, PH, t['card'], 2)
    s.text('NAME', PX + 40, PY + 4, t['faint'], F8)
    s.text('SIZE', PX + PW - 14, PY + 4, t['faint'], F8, 'r')
    s.hline(PX + 4, PY + 13, PW - 8, t['card'])
    if vhd:
        rows = [('up', '..', '', None), ('folder', 'BACKUP', '<DIR>', None),
                ('harddisk', 'EOU63SDC.VHD', '128M', 'HD0'), ('harddisk', 'NITROS9.VHD', '64M', None),
                ('harddisk', 'RGBDOS.VHD', '32M', None), ('floppy', '63EMU.DSK', '360K', None),
                ('floppy', 'SQTLC-1.DSK', '360K', 'D0'), ('floppy', 'ZAXXON.DSK', '160K', 'D1'),
                ('floppy', 'TOOLS.DSK', '160K', None)]
        sel = 2
    else:
        rows = [('up', '..', '', None), ('folder', 'SHOOTERS', '<DIR>', None),
                ('folder', 'PUZZLE', '<DIR>', None), ('floppy', 'SQTLC-1.DSK', '360K', 'D0'),
                ('floppy', 'ZAXXON.DSK', '160K', 'D1'), ('floppy', 'DONKEYKG.DSK', '160K', None),
                ('floppy', 'MEGABUG.DSK', '160K', None), ('cart', 'POLARIS.CCC', '8K', None),
                ('floppy', 'POPCORN.DSK', '160K', None)]
        sel = 5
    nrows = (PH - 18) // 14
    for k, (ic, name, size, badge) in enumerate(rows[:nrows]):
        y = PY + 16 + k * 14
        on = k == sel
        if on:
            s.rrect(PX + 3, y - 1, PW - 12, 14, t['sel'], 1)
        icon = SMALL['floppy'](SKY) if ic == 'floppy' else SMALL[ic]()
        s.blit(icon, PX + 6, y)
        fg = t['label_sel'] if on else (YELLOW if ic in ('folder', 'up') and mid else t['text'])
        s.text(name, PX + 40, y + 2, fg, F8)
        if badge:
            bw = len(badge) * 8 + 4
            bx = PX + 40 + len(name) * 8 + 6
            s.rrect(bx, y + 1, bw, 10, ORANGE if badge.startswith('HD') else GREEN, 1)
            s.text(badge, bx + 2, y + 2, K, F8)
        s.text(size, PX + PW - 14, y + 2, fg if on else t['dim'], F8, 'r')
    # scrollbar
    s.rect(PX + PW - 7, PY + 16, 3, PH - 20, t['card'])
    s.rect(PX + PW - 7, PY + 18, 3, 50, t['accent'])
    # footer
    s.rect(WX + 1, WY + WH - 22, WW - 2, 1, t['card'])
    footer_keys(s, t, [('\x18\x19\x1b\x1a', 'Drive/File'), ('ENTER', 'Mount'), ('U', 'Eject'), ('F', 'Flush'),
                       ('W', 'Protect'), ('ESC', 'Back')])
    s.save(os.path.join(OUT, fname))


# ------------------------------------------------------------------ settings
def toggle(s, x, y, on):
    s.rrect(x, y, 26, 10, MGREEN if on else D, 1)
    s.rrect(x + (14 if on else 2), y + 1, 10, 8, W, 1)
    s.text('', x, y, W)


def settings(t, fname):
    s = Screen(); coco_background(s); window(s, t)
    header(s, t, 'Settings', crumbs=None)
    rows = [('monitor', 'Machine', ('pill', 'CoCo 3')),
            ('keyboard', 'Keyboard', ('pill', 'US English')),
            ('joystick', 'Joy - Mouse Sensitivity', ('slider', 6)),
            ('arrows', 'Joy-Keyboard Emulation', ('seg', ['OFF', 'RIGHT', 'LEFT'], 1)),
            ('wifi', 'WiFi / Debug', ('status', 'Connected')),
            ('drivewire', 'DriveWire', ('toggle', True)),
            ('multipak', 'Multi-Pak - Cartridges', ('pill', '2 active'))]
    sel = 3
    RX, RW, RH = WX + 8, WW - 16, 17
    for k, (ic, label, ctl) in enumerate(rows):
        y = WY + 25 + k * RH
        on = k == sel
        if on:
            s.rframe(RX - 1, y - 1, RW + 2, RH, t['sel_ring'], 2)
            s.rrect(RX, y, RW, RH - 2, t['sel'], 2)
        elif k % 2 == 0:
            s.rrect(RX, y, RW, RH - 2, t['card_lo'] if t['name'] == 'Midnight' else (0, 0, 0), 1)
        s.blit(SMALL[ic](), RX + 6, y + 2)
        s.text(label, RX + 44, y + 1, t['label_sel'] if on else t['text'], F14)
        rx = RX + RW - 8
        kind = ctl[0]
        if kind == 'pill':
            txt = ctl[1] + ' \x10'
            w = len(txt) * 8 + 10
            s.rrect(rx - w, y + 2, w, 11, t['chip_bg'], 1)
            s.text(txt, rx - w + 5, y + 4, t['chip_fg'], F8)
        elif kind == 'slider':
            lv = ctl[1]
            for j in range(10):
                c = (t['accent'] if j < lv else (D if t['name'] == 'Midnight' else DGREEN))
                s.rect(rx - 120 + j * 10, y + 9 - j // 2, 8, 3 + j // 2, c)
            s.text(str(lv), rx - 130, y + 4, t['dim'], F8, 'r')
        elif kind == 'seg':
            opts, cur = ctl[1], ctl[2]
            widths = [len(o) * 8 + 12 for o in opts]
            x = rx - sum(widths)
            s.rrect(x - 1, y + 1, sum(widths) + 2, 13, K, 1)
            for j, (o, w) in enumerate(zip(opts, widths)):
                if j == cur:
                    s.rrect(x, y + 2, w, 11, YELLOW if on else t['accent'], 1)
                    s.text(o, x + 6, y + 4, K, F8)
                else:
                    s.text(o, x + 6, y + 4, G, F8)
                x += w
        elif kind == 'status':
            s.rect(rx - 104, y + 6, 6, 4, GREEN)
            s.text(ctl[1], rx - 94, y + 4, GREEN, F8)
            s.text('\x10', rx - 8, y + 4, t['dim'], F8)
        elif kind == 'toggle':
            toggle(s, rx - 26, y + 3, ctl[1])
    # help panel for the selected row
    hy = WY + 25 + len(rows) * RH + 3
    s.rrect(RX, hy, RW, 22, t['panel'] if t['name'] == 'Midnight' else K, 2)
    s.text('i', RX + 8, hy + 3, CYAN, F14, bold=True)
    s.text('Right joystick drives the arrow keys; fire = SPACE.', RX + 24, hy + 3, t['text'], F8)
    s.text('Applies immediately and is remembered after a restart.', RX + 24, hy + 12, t['dim'], F8)
    s.rect(WX + 1, WY + WH - 22, WW - 2, 1, t['card'])
    footer_keys(s, t, [('\x18\x19', 'Select'), ('\x1b\x1a', 'Change'), ('ENTER', 'Open'), ('ESC', 'Back')])
    s.save(os.path.join(OUT, fname))


# ------------------------------------------------------------------ reset dialog
def reset_dialog(t, fname):
    s = main_menu(t, sel=4, dialog=True)
    s.scrim(WX, WY, WW, WH)
    DW, DH = 340, 112
    x, y = (640 - DW) // 2, (200 - DH) // 2
    s.rrect(x + 3, y + 3, DW, DH, K, 3)
    s.rrect(x, y, DW, DH, ORANGE, 3)
    s.rrect(x + 1, y + 1, DW - 2, DH - 2, t['win'] if t['name'] == 'Midnight' else K, 3)
    s.rect(x + 4, y + 1, DW - 8, 3, ORANGE)
    s.blit(warning(), x + 10, y + 12)
    s.text('Reset the CoCo?', x + 80, y + 12, W, F14, bold=True)
    s.text('Pending disk writes are flushed', x + 80, y + 32, G, F8)
    s.text('to the SD card first, then the', x + 80, y + 42, G, F8)
    s.text('machine cold-starts from ROM.', x + 80, y + 52, G, F8)
    # buttons
    by = y + DH - 34
    s.rrect(x + DW - 196, by, 84, 16, D, 2)
    s.rframe(x + DW - 196, by, 84, 16, G, 2)
    s.text('Cancel', x + DW - 154, by + 4, W, F8, 'c')
    s.rframe(x + DW - 102, by - 2, 92, 20, W, 3)
    s.rrect(x + DW - 100, by, 88, 16, MRED, 2)
    s.hline(x + DW - 96, by + 1, 80, RED)
    s.text('Reset', x + DW - 56, by + 4, W, F8, 'c', bold=True)
    s.text('\x1b\x1a choose  ENTER confirm  ESC cancel', x + DW // 2, y + DH - 10, G, F6, 'c')
    s.save(os.path.join(OUT, fname))


# ------------------------------------------------------------------ icon sheet
def icon_sheet(fname):
    s = Screen(); s.rect(0, 0, 640, 200, NAVY)
    s.text('Icon set  -  34x28 logical px (68x28 on screen), 64-colour palette', 320, 2, W, F8, 'c')
    for k, name in enumerate(TILES):
        x = 8 + (k % 8) * 78; y = 14
        s.rrect(x, y, 74, 44, SLATE, 2); s.hline(x + 4, y, 66, LSLATE)
        s.blit(BIG[name](), x + 3, y + 3)
        s.text(name, x + 37, y + 34, W, F8, 'c')
    s.text('Row icons  -  16x12 logical (32x12, same slot as today)', 320, 64, W, F8, 'c')
    items = list(SMALL.items())
    items.insert(3, ('floppy off', lambda: SMALL['floppy'](D)))
    for k, (n, f) in enumerate(items):
        x = 8 + (k % 6) * 104; y = 78 + (k // 6) * 18
        s.rrect(x, y, 36, 14, SLATE, 1)
        s.blit(f(), x + 2, y + 1)
        s.text(n, x + 40, y + 3, G, F6)
    s.text('Dialog', 8, 152, W, F6)
    s.rrect(8, 161, 74, 32, SLATE, 2); s.blit(warning(), 11, 163)
    s.text('The 64-colour (RGB222) palette everything is limited to:', 100, 152, W, F6)
    lv = (0, 85, 170, 255)
    k = 0
    for r in lv:
        for g in lv:
            for b in lv:
                s.rect(100 + (k % 32) * 16, 162 + (k // 32) * 15, 14, 13, (r, g, b)); k += 1
    s.save(os.path.join(OUT, fname))


if __name__ == '__main__':
    main_menu(MIDNIGHT, 0, '01_main_menu_midnight.png')
    main_menu(PHOSPHOR, 0, '02_main_menu_phosphor.png')
    disk_manager(MIDNIGHT, '03_disk_manager.png', vhd=True)
    disk_manager(MIDNIGHT, '03b_disk_manager_no_vhd.png', vhd=False)
    settings(MIDNIGHT, '04_settings.png')
    reset_dialog(MIDNIGHT, '05_reset_dialog.png')
    icon_sheet('06_icon_sheet.png')
    disk_manager(PHOSPHOR, '07_disk_manager_phosphor.png', vhd=True)
    print('done')
