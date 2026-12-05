"""Draw a one-page newspaper front page for Saturday 5 December 2026.

Pure standard library: the picture is rasterised into an RGB buffer with a
small built-in 5x7 bitmap letterform set, then written as a PNG with zlib.
No network, no files read, no randomness: two runs write identical bytes.
"""
import os
import struct
import zlib

W = 1024
H = 1024
PAPER = (246, 241, 227)
INK = (17, 17, 17)
RED = (185, 28, 28)
NAVY = (30, 58, 95)
GREY = (90, 90, 88)
WHITE = (255, 255, 255)
CREAM = (255, 251, 235)

# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is clear.
GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
}

buf = bytearray(W * H * 3)


def fill(color):
    r, g, b = color
    for i in range(0, len(buf), 3):
        buf[i] = r
        buf[i + 1] = g
        buf[i + 2] = b


def rect(x, y, w, h, color):
    r, g, b = color
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            o = base + (xx - x0) * 3
            buf[o] = r
            buf[o + 1] = g
            buf[o + 2] = b


def disc(cx, cy, rad, color):
    r, g, b = color
    for yy in range(cy - rad, cy + rad + 1):
        for xx in range(cx - rad, cx + rad + 1):
            dx = xx - cx
            dy = yy - cy
            if dx * dx + dy * dy <= rad * rad and 0 <= xx < W and 0 <= yy < H:
                o = (yy * W + xx) * 3
                buf[o] = r
                buf[o + 1] = g
                buf[o + 2] = b


def hline(x, y, w, color, thick=1):
    rect(x, y, w, thick, color)


def png_bytes():
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw.extend(buf[yy * W * 3:(yy + 1) * W * 3])
    data = zlib.compress(bytes(raw), 6)

    def chunk(kind, payload):
        c = struct.pack(">I", len(payload)) + kind + payload
        return c + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    out = b"\x89PNG\r\n\x1a\n"
    out += chunk(b"IHDR", ihdr)
    out += chunk(b"IDAT", data)
    out += chunk(b"IEND", b"")
    return out

GLYPHS.update({
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
})


def text_width(text, scale):
    return len(text) * 6 * scale - scale if text else 0


def draw_text(x, y, text, scale, color):
    cx = x
    for ch in text.upper():
        glyph = GLYPHS.get(ch)
        if glyph is not None:
            for row, line in enumerate(glyph):
                for col, cell in enumerate(line):
                    if cell == "1":
                        rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale


def centre_text(y, text, scale, color):
    draw_text((W - text_width(text, scale)) // 2, y, text, scale, color)


def left_text(x, y, text, scale, color):
    draw_text(x, y, text, scale, color)

def story(x, y, kicker, bar, head1, head2, deck):
    rect(x, y, 472, 104, CREAM)
    rect(x, y, 472, 26, bar)
    left_text(x + 10, y + 6, kicker, 2, WHITE)
    left_text(x + 10, y + 34, head1, 3, INK)
    left_text(x + 10, y + 58, head2, 3, INK)
    left_text(x + 10, y + 84, deck, 2, GREY)
    rect(x, y, 472, 2, INK)
    rect(x, y + 102, 472, 2, INK)
    rect(x, y, 2, 104, INK)
    rect(x + 470, y, 2, 104, INK)


def scene(x, y, w, h):
    sky = (26, 38, 64)
    rect(x, y, w, h, sky)
    for sx in range(x + 40, x + w - 20, 90):
        rect(sx, y + 18, 3, 3, WHITE)
        rect(sx + 44, y + 42, 3, 3, WHITE)
    buildings = [(0, 110, 92), (122, 90, 132), (224, 120, 76),
                 (356, 80, 152), (448, 130, 96), (590, 90, 122),
                 (692, 110, 82), (814, 110, 142)]
    for bx, bw, bh in buildings:
        rect(x + bx, y + h - bh, bw, bh, (12, 12, 14))
        for wy in range(y + h - bh + 12, y + h - 12, 22):
            for wx in range(x + bx + 10, x + bx + bw - 10, 20):
                if ((wx // 20) + (wy // 22)) % 2 == 0:
                    rect(wx, wy, 8, 10, (255, 214, 130))
    disc(x + 748, y + 62, 52, (230, 90, 20))
    disc(x + 748, y + 62, 32, (255, 176, 32))
    disc(x + 748, y + 62, 14, (255, 232, 160))
    disc(x + 700, y + 34, 16, (120, 120, 122))
    disc(x + 790, y + 28, 20, (140, 140, 142))
    rect(x, y + h - 14, w, 14, (12, 12, 14))
    rect(x, y, w, 3, INK)
    rect(x, y + h - 3, w, 3, INK)
    rect(x, y, 3, h, INK)
    rect(x + w - 3, y, 3, h, INK)


def draw_page():
    fill(PAPER)
    rect(0, 0, W, 10, INK)
    centre_text(22, "THE WORLD TODAY", 9, INK)
    hline(32, 94, 960, INK, 4)
    hline(32, 102, 960, INK, 1)
    left_text(32, 112, "WORLD EDITION", 2, GREY)
    centre_text(110, "SATURDAY 5 DECEMBER 2026", 3, INK)
    right = "ONE DAY, ONE PAGE"
    draw_text(992 - text_width(right, 2), 112, right, 2, GREY)
    rect(32, 142, 960, 38, RED)
    centre_text(149, "LEAD STORY: KYIV UNDER FIRE", 3, WHITE)
    centre_text(196, "MISSILES HIT HOMES", 6, INK)
    centre_text(244, "IN KYIV OVERNIGHT:", 6, INK)
    centre_text(292, "2 DEAD, 12 INJURED", 6, INK)
    centre_text(348, "RUSSIAN BALLISTIC MISSILES AND DRONES STRUCK HOMES IN KYIV OVERNIGHT,", 2, INK)
    centre_text(372, "HITTING SIX RESIDENTIAL BUILDINGS IN THE DNIPROVSKYI DISTRICT, THE", 2, INK)
    centre_text(396, "MAYOR AND EMERGENCY SERVICES SAID. CHILDREN MAY BE TRAPPED IN RUBBLE.", 2, INK)
    scene(32, 424, 960, 186)
    story(32, 626, "STRAIT OF HORMUZ", NAVY, "IRAN SAYS 3 TANKERS", "HIT MINES AT NIGHT", "US DESTROYED 2ND MINE DRONE")
    story(520, 626, "MARKETS", (120, 20, 20), "BITCOIN BELOW $50,000", "FIRST SINCE AUG 2024", "ENCRYPTION FEARS AFTER NSA WARNING")
    story(32, 738, "RUSSIA", (70, 40, 20), "5 DEAD AT SAROV CENTRE", "BLAST AT MUNITIONS SHOP", "NO RADIATION RISK, OFFICIALS SAY")
    story(520, 738, "INDONESIA", (20, 80, 60), "62 KILLED IN PAPUA UNREST", "POLICE TOLL ON FRIDAY", "69 HURT; 11,000 DISPLACED")
    story(32, 850, "THE GAMBIA", (90, 60, 10), "GAMBIA VOTES TODAY", "BARROW SEEKS 3RD TERM", "1.1M VOTERS; MARBLE BALLOTS")
    story(520, 850, "ECONOMY", (40, 40, 90), "LAGARDE TO LEAD WEF", "FROM MARCH, WEF SAYS", "OECD: GROWTH 3.2% IN 2026")
    hline(32, 966, 960, INK, 3)
    centre_text(976, "ALSO: INDIA LIFTS RATE TO 6% * US FLU SURGING * EBOLA CASES TOP 12,500", 2, INK)
    centre_text(1000, "SOURCES: KYIV INDEPENDENT, REUTERS, AP, AFP, XINHUA. REPORTED 4-5 DEC 2026.", 2, GREY)


def main():
    draw_page()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(png_bytes())


if __name__ == "__main__":
    main()
