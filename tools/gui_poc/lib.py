"""Mockup toolkit that mimics the TTGO VGA32 OSD: 640x200, RGB222 (64 colours),
FabGL bitmap fonts, tall pixels (shown at 4:3).

The FabGL font headers are not vendored: on first run they are downloaded from
the FabGL GitHub repository into tools/gui_poc/.fonts/ (git-ignored).
"""
import re, math, os, urllib.request
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
FONTDIR = os.environ.get('FABGL_FONTS', os.path.join(HERE, '.fonts'))
FONT_URL = 'https://raw.githubusercontent.com/fdivitto/FabGL/master/src/fonts/'


def _ensure_font(name):
    path = os.path.join(FONTDIR, name)
    if not os.path.exists(path):
        os.makedirs(FONTDIR, exist_ok=True)
        urllib.request.urlretrieve(FONT_URL + name, path)
    return path

def q(v):  # snap 0..255 to RGB222 level
    return min((0, 85, 170, 255), key=lambda l: abs(l - v))

def C(r, g, b):
    return (q(r), q(g), q(b))

def _load_font(name, w, h):
    src = open(_ensure_font(name)).read()
    body = src.split('_DATA[] = {', 1)[1].split('};', 1)[0]
    data = [int(x, 16) for x in re.findall(r'0x([0-9a-fA-F]{2})', body)]
    return {'w': w, 'h': h, 'data': data}

F14 = _load_font('font_8x14.h', 8, 14)
F8 = _load_font('font_8x8.h', 8, 8)
F6 = _load_font('font_6x8.h', 6, 8)

# Named palette (all exact RGB222 values)
K = (0, 0, 0); D = (85, 85, 85); G = (170, 170, 170); W = (255, 255, 255)
NAVY = (0, 0, 85); BLUE = (0, 0, 170); BBLUE = (0, 85, 255); SKY = (0, 170, 255)
CYAN = (85, 255, 255); TEAL = (0, 170, 170); DTEAL = (0, 85, 85)
SLATE = (85, 85, 170); LSLATE = (170, 170, 255); MIDN = (0, 0, 85); INK = (0, 85, 170)
RED = (255, 85, 85); DRED = (170, 0, 0); MRED = (255, 0, 0)
ORANGE = (255, 170, 0); DORANGE = (170, 85, 0); YELLOW = (255, 255, 85); GOLD = (255, 255, 0)
GREEN = (85, 255, 85); MGREEN = (0, 170, 0); DGREEN = (0, 85, 0); LIME = (170, 255, 85)
PURPLE = (170, 85, 255); DPURPLE = (85, 0, 170); PINK = (255, 85, 170)
BROWN = (170, 85, 0); DBROWN = (85, 0, 0); CREAM = (255, 255, 170)


class Screen:
    def __init__(self, w=640, h=200):
        self.img = Image.new('RGB', (w, h), K)
        self.px = self.img.load()
        self.w, self.h = w, h

    def pset(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def rect(self, x, y, w, h, c):
        for yy in range(max(0, y), min(self.h, y + h)):
            for xx in range(max(0, x), min(self.w, x + w)):
                self.px[xx, yy] = c

    def hline(self, x, y, w, c): self.rect(x, y, w, 1, c)
    def vline(self, x, y, h, c): self.rect(x, y, 1, h, c)

    def frame(self, x, y, w, h, c):
        self.hline(x, y, w, c); self.hline(x, y + h - 1, w, c)
        self.vline(x, y, h, c); self.vline(x + w - 1, y, h, c)

    # Rounded corners tuned for tall pixels: 1 row ~ 2.4 columns.
    INSETS = {0: [], 1: [2], 2: [4, 1], 3: [6, 2, 1]}

    def rrect(self, x, y, w, h, c, r=2):
        ins = self.INSETS[r]
        for i in range(h):
            k = ins[i] if i < len(ins) else (ins[h - 1 - i] if h - 1 - i < len(ins) else 0)
            self.hline(x + k, y + i, w - 2 * k, c)

    def rframe(self, x, y, w, h, c, r=2):
        ins = self.INSETS[r]
        def inset(i):
            if i < len(ins): return ins[i]
            if h - 1 - i < len(ins): return ins[h - 1 - i]
            return 0
        for i in range(h):
            k = inset(i)
            if i == 0 or i == h - 1:
                self.hline(x + k, y + i, w - 2 * k, c)
            else:
                kp = inset(i - 1) if i > 0 else k
                kn = inset(i + 1) if i < h - 1 else k
                # left edge span joins corners
                span = max(1, max(kp, kn) - k) if (kp != k or kn != k) else 1
                self.hline(x + k, y + i, span, c)
                self.hline(x + w - k - span, y + i, span, c)

    def dither(self, x, y, w, h, c, phase=0):
        for yy in range(max(0, y), min(self.h, y + h)):
            for xx in range(max(0, x), min(self.w, x + w)):
                if (xx + yy + phase) & 1:
                    self.px[xx, yy] = c

    def scrim(self, x, y, w, h):
        """Darken what is underneath: 50% black checker + halve levels."""
        for yy in range(max(0, y), min(self.h, y + h)):
            for xx in range(max(0, x), min(self.w, x + w)):
                r, g, b = self.px[xx, yy]
                if (xx + yy) & 1:
                    self.px[xx, yy] = K
                else:
                    self.px[xx, yy] = (q(r // 3), q(g // 3), q(b // 3))

    def text(self, s, x, y, c, font=F14, align='l', bg=None, bold=False):
        fw, fh, data = font['w'], font['h'], font['data']
        tw = len(s) * fw
        if align == 'c': x -= tw // 2
        elif align == 'r': x -= tw
        if bg is not None:
            self.rect(x, y, tw, fh, bg)
        for i, ch in enumerate(s):
            code = ch if isinstance(ch, int) else ord(ch)
            if code > 255: code = ord('?')
            for row in range(fh):
                bits = data[code * fh + row]
                for col in range(fw):
                    if bits & (0x80 >> col):
                        self.pset(x + i * fw + col, y + row, c)
                        if bold: self.pset(x + i * fw + col + 1, y + row, c)
        return tw

    def blit(self, icon, x, y, sx=2, sy=1, remap=None):
        """Blit an RGBA logical icon, each logical pixel sx x sy physical."""
        im = icon.img if hasattr(icon, 'img') else icon
        p = im.load()
        for j in range(im.height):
            for i in range(im.width):
                r, g, b, a = p[i, j]
                if a > 0:
                    c = (q(r), q(g), q(b))
                    if remap and c in remap: c = remap[c]
                    self.rect(x + i * sx, y + j * sy, sx, sy, c)

    def save(self, path, scale_w=1280, scale_h=960):
        # Monitor view: 640x200 stretched to 4:3 with nearest neighbour.
        big = self.img.resize((scale_w, scale_h), Image.NEAREST)
        big.save(path)


class Icon:
    """Logical-pixel canvas for icon authoring (RGBA)."""
    def __init__(self, w, h):
        self.img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)
        self.w, self.h = w, h

    def c(self, col): return col + (255,)
    def rect(self, x, y, w, h, col): self.d.rectangle([x, y, x + w - 1, y + h - 1], fill=self.c(col))
    def frame(self, x, y, w, h, col): self.d.rectangle([x, y, x + w - 1, y + h - 1], outline=self.c(col))
    def px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h: self.img.putpixel((x, y), self.c(col))
    def line(self, pts, col, w=1): self.d.line(pts, fill=self.c(col), width=w)
    def ell(self, x, y, w, h, col, outline=None):
        self.d.ellipse([x, y, x + w - 1, y + h - 1], fill=self.c(col) if col else None,
                       outline=self.c(outline) if outline else None)
    def poly(self, pts, col, outline=None):
        self.d.polygon(pts, fill=self.c(col) if col else None, outline=self.c(outline) if outline else None)
    def arc(self, box, a0, a1, col, w=1): self.d.arc(box, a0, a1, fill=self.c(col), width=w)
    def pie(self, box, a0, a1, col): self.d.pieslice(box, a0, a1, fill=self.c(col))
    def clear(self, x, y, w, h): self.d.rectangle([x, y, x + w - 1, y + h - 1], fill=(0, 0, 0, 0))

    def outline(self, col=K):
        """Add a 1-px outline around opaque pixels (sticker look)."""
        src = self.img.copy(); p = src.load()
        for y in range(self.h):
            for x in range(self.w):
                if p[x, y][3] == 0:
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        xx, yy = x + dx, y + dy
                        if 0 <= xx < self.w and 0 <= yy < self.h and p[xx, yy][3] and p[xx, yy][:3] != col:
                            self.img.putpixel((x, y), col + (255,)); break

    def shadow(self, col=K, dx=1, dy=1):
        """Drop shadow behind the opaque pixels."""
        base = self.img.copy(); p = base.load()
        out = Image.new('RGBA', base.size, (0, 0, 0, 0)); o = out.load()
        for y in range(self.h):
            for x in range(self.w):
                if p[x, y][3] and 0 <= x + dx < self.w and 0 <= y + dy < self.h:
                    o[x + dx, y + dy] = col + (255,)
        out.alpha_composite(base)
        self.img = out; self.d = ImageDraw.Draw(self.img)
