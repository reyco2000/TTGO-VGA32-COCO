"""Detailed icon set. Large: 34x28 logical (68x28 px on screen, looks square).
Small: 16x12 logical (32x12 px, same slot as today's row icons)."""
import math
from lib import *

LW, LH = 34, 28


def floppy():
    i = Icon(LW, LH)
    x0, y0, w, h = 5, 1, 24, 26
    i.rect(x0, y0, w, h, K)                      # outline
    i.rect(x0 + 1, y0 + 1, w - 2, h - 2, D)      # jacket
    i.rect(x0 + 1, y0 + 1, w - 2, 1, G)          # top bevel
    i.rect(x0 + 1, y0 + 1, 1, h - 2, G)          # left bevel
    i.rect(x0 + w - 2, y0 + 2, 1, h - 3, (0, 0, 0))
    i.rect(x0 + 2, y0 + h - 2, w - 3, 1, K)
    # label (top) with ruled lines and red header stripe
    i.rect(x0 + 3, y0 + 2, w - 6, 7, W)
    i.rect(x0 + 3, y0 + 2, w - 6, 2, RED)
    i.rect(x0 + 5, y0 + 5, w - 10, 1, SKY)
    i.rect(x0 + 5, y0 + 7, w - 13, 1, SKY)
    i.rect(x0 + 3, y0 + 8, w - 6, 1, G)
    # hub ring
    cx, cy = x0 + w // 2, y0 + 14
    i.ell(cx - 5, cy - 4, 11, 9, G, K)
    i.ell(cx - 3, cy - 2, 7, 5, D)
    i.ell(cx - 2, cy - 1, 5, 3, K)
    i.px(cx - 4, cy - 2, W)
    # index hole
    i.ell(x0 + 4, cy - 1, 3, 3, K)
    # head slot with media showing
    i.rect(cx - 2, y0 + 19, 5, 6, K)
    i.rect(cx - 1, y0 + 20, 3, 4, BROWN)
    i.rect(cx - 1, y0 + 20, 1, 4, ORANGE)
    # write-protect notch
    i.clear(x0 + w - 1, y0 + 4, 1, 3); i.px(x0 + w - 2, y0 + 4, K); i.px(x0 + w - 2, y0 + 6, K)
    i.shadow(NAVY, 1, 1)
    return i


def cartridge():
    i = Icon(LW, LH)
    x0, y0, w = 6, 1, 22
    # shell
    i.rect(x0, y0, w, 21, K)
    i.rect(x0 + 1, y0 + 1, w - 2, 19, D)
    i.rect(x0 + 1, y0 + 1, w - 2, 1, G)
    i.rect(x0 + 1, y0 + 1, 1, 19, G)
    # grip ribs
    for k in range(4):
        i.rect(x0 + 3, y0 + 3 + k * 2, w - 6, 1, K)
        i.rect(x0 + 3, y0 + 4 + k * 2, w - 6, 1, G)
    # label
    i.rect(x0 + 3, y0 + 11, w - 6, 8, CREAM)
    i.rect(x0 + 3, y0 + 11, w - 6, 3, MRED)
    i.rect(x0 + 5, y0 + 15, 6, 1, BLUE); i.rect(x0 + 5, y0 + 17, 9, 1, BLUE)
    i.ell(x0 + w - 9, y0 + 14, 5, 4, ORANGE, BROWN)
    # neck + gold edge connector
    i.rect(x0 + 3, y0 + 21, w - 6, 5, K)
    i.rect(x0 + 4, y0 + 21, w - 8, 4, DGREEN)
    for k in range(7):
        i.rect(x0 + 5 + k * 2, y0 + 22, 1, 4, GOLD)
    i.shadow(NAVY, 1, 1)
    return i


def gear():
    i = Icon(LW, LH)
    cx, cy = 16.5, 13.5
    def gear_pts(ro, ri, n=8, sx=1.2):
        pts = []
        for k in range(n * 4):
            a = 2 * math.pi * k / (n * 4)
            r = ro if (k % 4) in (0, 1) else ri
            pts.append((cx + math.cos(a + 0.2) * r * sx, cy + math.sin(a + 0.2) * r))
        return pts
    i.poly(gear_pts(12.5, 9.5), K)
    i.poly(gear_pts(11.5, 8.5), D)
    # highlight upper-left half via offset copy clipped by drawing lighter then darker rim
    hl = Icon(LW, LH); hl.poly(gear_pts(11.5, 8.5), G)
    mask = Icon(LW, LH); mask.poly([(0, 0), (LW, 0), (0, LH)], W)
    i.img.paste(hl.img, (0, 0), Image.composite(hl.img, Image.new('RGBA', hl.img.size), mask.img.split()[3]))
    i.d = ImageDraw.Draw(i.img)
    i.ell(cx - 7.2, cy - 6, 15, 12, D, K)
    i.ell(cx - 5, cy - 4, 11, 8, SKY)
    i.ell(cx - 3.5, cy - 2.6, 8, 5, K)
    i.px(int(cx - 3), int(cy - 4), CYAN); i.px(int(cx - 2), int(cy - 4), CYAN)
    i.shadow(NAVY, 1, 1)
    return i


def wifi():
    i = Icon(LW, LH)
    cx, cy = 17, 22
    cols = [SKY, BBLUE, SKY]
    for k, r in enumerate((15, 10.5, 6)):
        box = [cx - r * 1.2, cy - r, cx + r * 1.2, cy + r]
        i.arc(box, 220, 320, K, 4)
        i.arc([box[0] + 1, box[1] + 1, box[2] - 1, box[3] - 1], 222, 318, CYAN if k != 1 else SKY, 2)
    i.ell(cx - 3, cy - 2, 7, 5, K)
    i.ell(cx - 2, cy - 1, 5, 3, CYAN)
    i.px(cx - 1, cy - 1, W)
    # tiny signal bars at bottom right
    for k in range(4):
        hgt = 2 + k * 2
        i.rect(24 + k * 2, 27 - hgt, 1, hgt, GREEN if k < 3 else D)
    i.shadow(NAVY, 1, 1)
    return i


def reset():
    i = Icon(LW, LH)
    cx, cy = 17, 15
    rx, ry = 12, 10
    box = [cx - rx, cy - ry, cx + rx, cy + ry]
    i.arc(box, 330, 268, K, 6)
    inner = [box[0] + 1, box[1] + 1, box[2] - 1, box[3] - 1]
    i.arc(inner, 332, 266, ORANGE, 4)
    i.arc(inner, 140, 266, YELLOW, 1)
    i.arc([box[0] + 4, box[1] + 4, box[2] - 4, box[3] - 4], 0, 110, DORANGE, 1)
    # arrow head at the top, pointing clockwise (right)
    ax, ay = cx, cy - ry + 2
    i.poly([(ax - 1, ay - 7), (ax + 8, ay), (ax - 1, ay + 7)], K)
    i.poly([(ax, ay - 5), (ax + 6, ay), (ax, ay + 5)], ORANGE)
    i.line([(ax, ay - 5), (ax + 5, ay - 1)], YELLOW)
    i.shadow(NAVY, 1, 1)
    return i


def debug():
    i = Icon(LW, LH)
    # bug
    bx, by = 4, 5
    for k in range(3):  # legs
        y = by + 7 + k * 4
        i.line([(bx + 2, y), (bx - 2, y + 2)], K); i.line([(bx + 14, y), (bx + 18, y + 2)], K)
    i.line([(bx + 6, by + 1), (bx + 3, by - 3)], K); i.line([(bx + 10, by + 1), (bx + 13, by - 3)], K)
    i.ell(bx + 4, by, 9, 5, K)
    i.ell(bx + 1, by + 3, 15, 17, K)
    i.ell(bx + 2, by + 4, 13, 15, MRED)
    i.ell(bx + 3, by + 5, 5, 5, RED)
    i.px(bx + 4, by + 6, W)
    i.rect(bx + 8, by + 4, 1, 15, K)
    for (sx, sy) in ((4, 11), (11, 9), (5, 15), (11, 14)):
        i.ell(bx + sx, by + sy, 3, 3, K)
    # magnifier over it
    mx, my = 15, 9
    i.line([(mx + 12, my + 11), (mx + 17, my + 17)], K, 4)
    i.line([(mx + 12, my + 11), (mx + 17, my + 17)], BROWN, 2)
    i.ell(mx, my - 1, 16, 14, K)
    i.ell(mx + 1, my, 14, 12, G)
    i.ell(mx + 3, my + 2, 10, 8, CYAN)
    i.ell(mx + 4, my + 3, 8, 6, SKY)
    i.px(mx + 5, my + 4, W); i.px(mx + 6, my + 4, W); i.px(mx + 5, my + 5, W)
    i.shadow(NAVY, 1, 1)
    return i


def about():
    i = Icon(LW, LH)
    i.ell(3, 0, 28, 25, K)
    i.ell(4, 1, 26, 23, BBLUE)
    i.ell(5, 2, 24, 18, SKY)
    i.ell(5, 6, 24, 17, BBLUE)
    i.arc([7, 2, 26, 16], 200, 260, CYAN, 1)
    i.rect(15, 5, 4, 3, W)
    i.rect(15, 10, 4, 10, W)
    i.rect(14, 10, 1, 2, W)
    i.rect(13, 19, 8, 1, W)
    i.rect(19, 6, 1, 2, G); i.rect(19, 11, 1, 8, G)
    i.shadow(NAVY, 1, 1)
    return i


def resume():
    i = Icon(LW, LH)
    i.ell(3, 0, 28, 25, K)
    i.ell(4, 1, 26, 23, MGREEN)
    i.ell(5, 2, 24, 14, GREEN)
    i.ell(5, 7, 24, 16, MGREEN)
    i.arc([7, 2, 26, 16], 200, 260, LIME, 1)
    i.poly([(13, 6), (13, 19), (24, 12)], K)
    i.poly([(14, 7), (14, 17), (22, 12)], W)
    i.line([(14, 17), (22, 12)], G)
    i.shadow(NAVY, 1, 1)
    return i


def warning():
    i = Icon(LW, LH)
    i.poly([(17, 0), (33, 26), (1, 26)], K)
    i.poly([(17, 2), (31, 25), (3, 25)], ORANGE)
    i.poly([(17, 4), (28, 23), (6, 23)], YELLOW)
    i.rect(16, 9, 3, 8, K); i.rect(16, 19, 3, 2, K)
    return i


BIG = {'Disks': floppy, 'Cart': cartridge, 'Setup': gear, 'WiFi': wifi,
       'Reset': reset, 'Debug': debug, 'About': about, 'Resume': resume}

# ------------------------------------------------------------ small 16x12
SW, SH = 16, 12

def s_folder(up=False):
    i = Icon(SW, SH)
    i.rect(1, 1, 6, 2, K); i.rect(2, 2, 4, 1, ORANGE)
    i.rect(1, 3, 14, 8, K); i.rect(2, 4, 12, 6, ORANGE); i.rect(2, 4, 12, 1, YELLOW)
    i.rect(2, 9, 12, 1, BROWN)
    if up:
        i.poly([(8, 5), (11, 8), (5, 8)], K)
    return i

def s_floppy(col=BLUE):
    """5.25" diskette, same design as the large Disks icon. col == D draws the
    dimmed 'empty drive' variant."""
    empty = col == D
    i = Icon(SW, SH)
    i.rect(1, 0, 14, 12, K)                        # outline
    i.rect(2, 1, 12, 10, D)                        # jacket
    i.rect(2, 1, 12, 1, G); i.rect(2, 1, 1, 10, G) # top / left bevel
    # label with red header stripe and a ruled line
    i.rect(4, 1, 8, 1, D if empty else MRED)
    i.rect(4, 2, 8, 2, G if empty else W)
    i.rect(5, 3, 5, 1, D if empty else SKY)
    # hub ring
    i.rect(6, 5, 4, 3, G); i.rect(7, 6, 2, 1, K); i.px(6, 5, W if not empty else G)
    i.px(4, 6, K)                                  # index hole
    # head slot with media showing
    i.rect(7, 9, 2, 2, K); i.px(7, 10, BROWN if not empty else D); i.px(8, 10, ORANGE if not empty else D)
    i.clear(14, 2, 1, 2); i.px(13, 2, K); i.px(13, 3, K)   # write-protect notch
    return i

def s_cart():
    i = Icon(SW, SH)
    i.rect(2, 0, 12, 9, K); i.rect(3, 1, 10, 7, D)
    i.rect(4, 4, 8, 3, CREAM); i.rect(4, 4, 8, 1, MRED)
    i.rect(4, 9, 8, 3, K); i.rect(5, 9, 1, 2, GOLD); i.rect(7, 9, 1, 2, GOLD); i.rect(9, 9, 1, 2, GOLD)
    return i

def s_monitor():
    i = Icon(SW, SH)
    i.rect(1, 0, 14, 9, K); i.rect(2, 1, 12, 7, D); i.rect(3, 2, 10, 5, MGREEN)
    i.rect(4, 3, 4, 1, LIME); i.rect(4, 5, 6, 1, LIME)
    i.rect(6, 9, 4, 1, K); i.rect(4, 10, 8, 2, K); i.rect(5, 10, 6, 1, G)
    return i

def s_keyboard():
    i = Icon(SW, SH)
    i.rect(0, 2, 16, 9, K); i.rect(1, 3, 14, 7, D)
    for r in range(3):
        for c in range(6 - (r == 2) * 0):
            i.px(2 + c * 2 + (r % 2), 4 + r * 2, W)
    i.rect(4, 8, 8, 1, W)
    return i

def s_joystick():
    i = Icon(SW, SH)
    i.rect(2, 8, 12, 4, K); i.rect(3, 9, 10, 2, D); i.px(11, 9, MRED)
    i.rect(7, 3, 2, 6, K)
    i.ell(5, 0, 6, 5, K); i.ell(6, 1, 4, 3, MRED); i.px(7, 1, RED)
    return i

def s_arrows():
    i = Icon(SW, SH)
    i.poly([(8, 0), (11, 3), (5, 3)], CYAN); i.poly([(8, 11), (11, 8), (5, 8)], CYAN)
    i.poly([(1, 6), (4, 3), (4, 8)], CYAN); i.poly([(15, 6), (12, 3), (12, 8)], CYAN)
    i.rect(7, 5, 2, 2, W)
    return i

def s_wifi():
    i = Icon(SW, SH)
    i.arc([1, 1, 15, 15], 215, 325, SKY, 2)
    i.arc([4, 4, 12, 12], 215, 325, CYAN, 2)
    i.rect(7, 9, 2, 2, W)
    return i

def s_drivewire():
    i = Icon(SW, SH)
    i.rect(0, 3, 6, 6, K); i.rect(1, 4, 4, 4, G); i.rect(2, 5, 2, 2, K)
    i.rect(10, 3, 6, 6, K); i.rect(11, 4, 4, 4, G); i.rect(12, 5, 2, 2, K)
    i.rect(6, 5, 4, 2, ORANGE)
    i.px(7, 2, GREEN); i.px(8, 9, GREEN)
    return i

def s_multipak():
    i = Icon(SW, SH)
    for k in range(4):
        i.rect(1 + k * 4, 0, 3, 9, K); i.rect(1 + k * 4, 1, 2, 7, (D, G, D, G)[k])
        i.rect(1 + k * 4, 2, 2, 2, (MRED, SKY, ORANGE, GREEN)[k])
    i.rect(0, 9, 16, 3, K); i.rect(1, 10, 14, 1, SLATE)
    return i

def s_chip():
    i = Icon(SW, SH)
    for k in range(5):
        i.rect(3 + k * 2, 0, 1, 12, G)
    i.rect(2, 2, 12, 8, K); i.rect(3, 3, 10, 6, D); i.px(4, 4, G)
    return i

def s_note():
    i = Icon(SW, SH)
    i.rect(6, 1, 8, 2, YELLOW); i.rect(6, 1, 1, 8, YELLOW); i.rect(13, 1, 1, 7, YELLOW)
    i.ell(3, 8, 4, 3, YELLOW); i.ell(10, 7, 4, 3, YELLOW)
    return i

def s_sd():
    i = Icon(SW, SH)
    i.poly([(3, 0), (12, 0), (12, 11), (3, 11), (3, 3)], K)
    i.poly([(4, 1), (11, 1), (11, 10), (4, 10), (4, 3)], SKY)
    for k in range(3): i.rect(6 + k * 2, 1, 1, 3, GOLD)
    i.rect(5, 6, 6, 3, W)
    return i

def s_page():
    i = Icon(SW, SH)
    i.poly([(3, 0), (10, 0), (13, 3), (13, 11), (3, 11)], W)
    i.poly([(10, 0), (13, 3), (10, 3)], G)
    for k in range(4): i.rect(5, 4 + k * 2, 6 - (k == 3) * 2, 1, D)
    return i

def s_bug():
    i = Icon(SW, SH)
    i.ell(5, 0, 6, 3, K)
    i.ell(3, 2, 10, 10, MRED); i.rect(8, 2, 1, 10, K); i.px(5, 5, K); i.px(10, 6, K); i.px(5, 8, K); i.px(11, 9, K)
    i.px(5, 3, RED)
    return i

def s_check():
    i = Icon(SW, SH)
    i.line([(3, 6), (6, 9), (13, 2)], GREEN, 2)
    return i

def s_harddisk(col=G):
    i = Icon(SW, SH)
    i.rect(0, 2, 16, 9, K)
    i.rect(1, 3, 14, 7, col)
    i.rect(1, 3, 14, 1, W if col == G else G)
    i.ell(2, 4, 8, 5, D); i.ell(4, 5, 4, 3, col); i.px(5, 6, K)
    i.line([(6, 6), (10, 8)], ORANGE)
    i.rect(12, 7, 2, 2, GREEN if col == G else K)
    i.rect(1, 10, 14, 1, D)
    return i

SMALL = {'folder': s_folder, 'up': lambda: s_folder(True), 'floppy': s_floppy,
         'cart': s_cart, 'monitor': s_monitor, 'keyboard': s_keyboard,
         'joystick': s_joystick, 'arrows': s_arrows, 'wifi': s_wifi,
         'drivewire': s_drivewire, 'multipak': s_multipak, 'chip': s_chip,
         'note': s_note, 'sd': s_sd, 'page': s_page, 'bug': s_bug, 'check': s_check, 'harddisk': s_harddisk}
