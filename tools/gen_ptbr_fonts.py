#!/usr/bin/env python3
import os
import struct
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c

def read_png(path):
    with open(path, "rb") as f:
        data = f.read()
    pos = 8
    idat = b""
    w = h = bd = ct = 0
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos+4])[0]
        ctype = data[pos+4:pos+8]
        chunk = data[pos+8:pos+8+length]
        if ctype == b"IHDR":
            w, h, bd, ct = struct.unpack(">IIBB", chunk[:10])
        elif ctype == b"IDAT":
            idat += chunk
        pos += 12 + length
    raw = zlib.decompress(idat)
    bpp = 2 if ct == 4 else 4
    stride = 1 + w * bpp
    prev = bytearray(w * bpp)
    rows = []
    for y in range(h):
        ft = raw[y * stride]
        cur = bytearray(raw[y * stride + 1:(y + 1) * stride])
        for i in range(len(cur)):
            a = cur[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            if ft == 1:
                cur[i] = (cur[i] + a) & 0xFF
            elif ft == 2:
                cur[i] = (cur[i] + b) & 0xFF
            elif ft == 3:
                cur[i] = (cur[i] + ((a + b) >> 1)) & 0xFF
            elif ft == 4:
                cur[i] = (cur[i] + paeth(a, b, c)) & 0xFF
        prev = cur
        rows.append([tuple(cur[x * bpp:(x + 1) * bpp]) for x in range(w)])
    return w, h, ct, rows

def write_png(path, w, h, ct, rows):
    def make_chunk(ctype, data):
        crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", crc)

    raw = bytearray()
    for y in range(h):
        raw.append(0)
        for x in range(w):
            raw.extend(rows[y][x])
    ihdr = struct.pack(">IIBBBBB", w, h, 8, ct, 0, 0, 0)
    idat = zlib.compress(bytes(raw), 9)
    png = b"\x89PNG\r\n\x1a\n" + make_chunk(b"IHDR", ihdr) + make_chunk(b"IDAT", idat) + make_chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)

FONT_BASES = {
    "A": "font_graphics.05B80.ia4.png",
    "C": "font_graphics.05C00.ia4.png",
    "E": "font_graphics.05C80.ia4.png",
    "I": "font_graphics.05D80.ia4.png",
    "O": "font_graphics.05F00.ia4.png",
    "U": "font_graphics.06080.ia4.png",
    "a": "font_graphics.06200.ia4.png",
    "c": "font_graphics.06280.ia4.png",
    "e": "font_graphics.06300.ia4.png",
    "i": "font_graphics.06400.ia4.png",
    "o": "font_graphics.06580.ia4.png",
    "u": "font_graphics.06700.ia4.png",
}

def to_screen_grid(rows):
    grid = [[(0, 0) for _ in range(8)] for _ in range(16)]
    for ty in range(8):
        for tx in range(16):
            grid[tx][7 - ty] = rows[ty][tx]
    return grid

def from_screen_grid(grid):
    rows = [[(0, 0) for _ in range(16)] for _ in range(8)]
    for sy in range(16):
        for sx in range(8):
            rows[7 - sx][sy] = grid[sy][sx]
    return rows

def set_pts(grid, pts, val=(255, 255)):
    for sx, sy in pts:
        if 0 <= sx < 8 and 0 <= sy < 16:
            grid[sy][sx] = val

def add_diacritic_16x8(base_key, kind, out_path):
    _, _, ct, rows = read_png(os.path.join(ROOT, "textures", "segment2", FONT_BASES[base_key]))
    grid = to_screen_grid(rows)
    is_upper = base_key.isupper()

    if base_key == "i":
        for sy in range(10, 13):
            for sx in range(8):
                grid[sy][sx] = (0, 0)

    if is_upper:
        shifted = [[(0, 0) for _ in range(8)] for _ in range(16)]
        for sy in range(1, 15):
            shifted[sy - 1] = list(grid[sy])
        grid = shifted
        cx = 2 if base_key == "I" else 3
        if kind == "acute":
            set_pts(grid, [(cx + 1, 14), (cx, 13)])
        elif kind == "grave":
            set_pts(grid, [(cx - 1, 14), (cx, 13)])
        elif kind == "circumflex":
            set_pts(grid, [(cx, 14), (cx - 1, 13), (cx + 1, 13)])
        elif kind == "tilde":
            set_pts(grid, [(cx - 1, 14), (cx, 14), (cx + 1, 13), (cx + 2, 13)])
        elif kind == "cedilla":
            _, _, _, orig_rows = read_png(os.path.join(ROOT, "textures", "segment2", FONT_BASES[base_key]))
            grid = to_screen_grid(orig_rows)
            set_pts(grid, [(3, 2), (4, 1), (3, 0), (2, 0)])
    else:
        cx = 1 if base_key == "i" else 2
        if kind == "acute":
            set_pts(grid, [(cx + 1, 11), (cx + 2, 12), (cx, 10)])
        elif kind == "grave":
            set_pts(grid, [(cx - 1, 12), (cx, 11), (cx + 1, 10)])
        elif kind == "circumflex":
            set_pts(grid, [(cx, 12), (cx - 1, 11), (cx + 1, 11), (cx - 2, 10), (cx + 2, 10)])
        elif kind == "tilde":
            set_pts(grid, [(cx - 2, 11), (cx - 1, 12), (cx, 12), (cx + 1, 11), (cx + 2, 11), (cx + 3, 12)])
        elif kind == "cedilla":
            set_pts(grid, [(2, 2), (3, 1), (2, 0), (1, 0)])

    write_png(out_path, 16, 8, ct, from_screen_grid(grid))

def make_ordinal_16x8(kind, out_path):
    grid = [[(0, 0) for _ in range(8)] for _ in range(16)]
    if kind == "o":
        set_pts(grid, [(1, 11), (2, 11), (0, 10), (3, 10), (0, 9), (3, 9), (1, 8), (2, 8)])
        set_pts(grid, [(0, 6), (1, 6), (2, 6), (3, 6)])
    else:
        set_pts(grid, [(1, 11), (2, 11), (3, 11), (3, 10), (1, 9), (2, 9), (3, 9), (0, 8), (3, 8), (1, 7), (2, 7), (3, 7)])
        set_pts(grid, [(0, 5), (1, 5), (2, 5), (3, 5)])
    write_png(out_path, 16, 8, 4, from_screen_grid(grid))

MENU_BASES = {
    "A": "main_menu_seg7_us.0AEC0.ia8.png",
    "C": "main_menu_seg7_us.0AF40.ia8.png",
    "E": "main_menu_seg7_us.0AFC0.ia8.png",
    "I": "main_menu_seg7_us.0B0C0.ia8.png",
    "O": "main_menu_seg7_us.0B240.ia8.png",
    "U": "main_menu_seg7_us.0B3C0.ia8.png",
}

def make_menu_accent_8x8(base_key, kind, out_path):
    _, _, ct, rows = read_png(os.path.join(ROOT, "levels", "menu", MENU_BASES[base_key]))
    if kind == "cedilla":
        new_rows = [list(rows[y + 1]) for y in range(7)] + [[(0, 0) for _ in range(8)]]
        new_rows[6][2] = (255, 255)
        new_rows[7][3] = (255, 255)
        new_rows[7][2] = (255, 255)
        rows = new_rows
    else:
        new_rows = [[(0, 0) for _ in range(8)] for _ in range(8)]
        for y in range(6):
            src_y = y if y < 3 else (y + 2 if y >= 4 else 3)
            new_rows[y + 2] = list(rows[src_y])
        rows = new_rows
        cx = 2
        if kind == "acute":
            rows[0][cx + 1] = (255, 255)
            rows[1][cx] = (255, 255)
        elif kind == "grave":
            rows[0][cx - 1] = (255, 255)
            rows[1][cx] = (255, 255)
        elif kind == "circumflex":
            rows[0][cx] = (255, 255)
            rows[1][cx - 1] = (255, 255)
            rows[1][cx + 1] = (255, 255)
        elif kind == "tilde":
            rows[0][cx - 1] = (255, 255)
            rows[0][cx] = (255, 255)
            rows[1][cx + 1] = (255, 255)
            rows[1][cx + 2] = (255, 255)
    write_png(out_path, 8, 8, ct, rows)

HUD_BASES = {
    "A": "segment2.01400.rgba16.png",
    "C": "segment2.01800.rgba16.png",
    "E": "segment2.01C00.rgba16.png",
    "I": "segment2.02400.rgba16.png",
    "O": "segment2.03000.rgba16.png",
    "U": "segment2.03C00.rgba16.png",
    "S": "segment2.03800.rgba16.png",
    "W": "segment2.04000.rgba16.png",
    "Y": "segment2.04400.rgba16.png",
}

def make_hud_from_mask(mask_rows, palette_file, out_path):
    _, _, _, pal_rows = read_png(os.path.join(ROOT, "textures", "segment2", palette_file))
    grad = []
    for y in range(16):
        row_cols = [px for px in pal_rows[y] if px[3] > 0]
        if row_cols:
            grad.append(sorted(row_cols, key=lambda p: p[0] + p[1] + p[2])[-1])
        else:
            grad.append((255, 220, 40, 255))

    rows = [[(0, 0, 0, 0) for _ in range(16)] for _ in range(16)]
    for y in range(16):
        for x in range(16):
            if mask_rows[y][x] == "#":
                c = grad[y]
                is_edge = (x + 1 < 16 and mask_rows[y][x + 1] != "#") or (y + 1 < 16 and mask_rows[y + 1][x] != "#")
                if is_edge:
                    rows[y][x] = (max(0, c[0] // 2), max(0, c[1] // 2), max(0, c[2] // 2), 255)
                else:
                    rows[y][x] = c
    write_png(out_path, 16, 16, 6, rows)

MASK_J = [
    "                ", "                ", "        ######  ", "        ######  ",
    "          ####  ", "          ####  ", "          ####  ", "          ####  ",
    "  ####    ####  ", "  ####    ####  ", "  ####    ####  ", "  ############  ",
    "   ##########   ", "    ########    ", "                ", "                ",
]
MASK_Q = [
    "                ", "    ########    ", "   ##########   ", "  ############  ",
    "  ####    ####  ", "  ####    ####  ", "  ####    ####  ", "  ####    ####  ",
    "  ####    ####  ", "  ####  ######  ", "  ############  ", "   ###########  ",
    "    ##########  ", "           ###  ", "                ", "                ",
]
MASK_V = [
    "                ", "                ", " ####      #### ", " ####      #### ",
    "  ####    ####  ", "  ####    ####  ", "  ####    ####  ", "   ####  ####   ",
    "   ####  ####   ", "    ########    ", "    ########    ", "     ######     ",
    "     ######     ", "      ####      ", "                ", "                ",
]
MASK_X = [
    "                ", "                ", " ####      #### ", "  ####    ####  ",
    "   ####  ####   ", "    ########    ", "     ######     ", "     ######     ",
    "    ########    ", "   ####  ####   ", "  ####    ####  ", " ####      #### ",
    " ####      #### ", "                ", "                ", "                ",
]
MASK_Z = [
    "                ", "                ", " #############  ", " #############  ",
    "        #####   ", "       #####    ", "      #####     ", "     #####      ",
    "    #####       ", "   #####        ", "  #####         ", " #############  ",
    " #############  ", "                ", "                ", "                ",
]

def make_hud_accent(base_key, kind, out_path):
    _, _, ct, rows = read_png(os.path.join(ROOT, "textures", "segment2", HUD_BASES[base_key]))
    col = (255, 255, 255, 255)
    for y in range(2, 8):
        cands = [px for px in rows[y] if px[3] > 0]
        if cands:
            col = sorted(cands, key=lambda p: p[0] + p[1] + p[2])[-1]
            break

    if kind == "cedilla":
        new_rows = [list(rows[y + 1]) for y in range(14)] + [[(0, 0, 0, 0) for _ in range(16)] for _ in range(2)]
        for py, px_list in [(13, [7, 8, 9]), (14, [8, 9, 10]), (15, [6, 7, 8, 9])]:
            for px in px_list:
                new_rows[py][px] = col
        rows = new_rows
    else:
        new_rows = [[(0, 0, 0, 0) for _ in range(16)] for _ in range(16)]
        src_indices = [2, 3, 4, 5, 6, 7, 9, 10, 11, 13, 14, 15]
        for dst_y, src_y in enumerate(src_indices, start=4):
            new_rows[dst_y] = list(rows[src_y])
        rows = new_rows
        if kind == "acute":
            pts = [(1, 8), (1, 9), (1, 10), (2, 7), (2, 8), (2, 9), (3, 6), (3, 7)]
        elif kind == "grave":
            pts = [(1, 5), (1, 6), (1, 7), (2, 6), (2, 7), (2, 8), (3, 8), (3, 9)]
        elif kind == "circumflex":
            pts = [(1, 7), (1, 8), (2, 5), (2, 6), (2, 9), (2, 10), (3, 4), (3, 5), (3, 10), (3, 11)]
        elif kind == "tilde":
            pts = [(1, 5), (1, 6), (1, 7), (2, 4), (2, 7), (2, 8), (2, 9), (2, 11), (1, 10), (1, 11)]
        for py, px in pts:
            rows[py][px] = col
    write_png(out_path, 16, 16, ct, rows)

def main():
    font_specs = [
        ("a", "grave", "ptbr_font_060.ia4.png"),
        ("a", "circumflex", "ptbr_font_061.ia4.png"),
        ("a", "acute", "ptbr_font_063.ia4.png"),
        ("A", "grave", "ptbr_font_064.ia4.png"),
        ("A", "circumflex", "ptbr_font_065.ia4.png"),
        ("a", "tilde", "ptbr_font_067.ia4.png"),
        ("A", "acute", "ptbr_font_068.ia4.png"),
        ("A", "tilde", "ptbr_font_069.ia4.png"),
        ("e", "circumflex", "ptbr_font_071.ia4.png"),
        ("e", "acute", "ptbr_font_073.ia4.png"),
        ("E", "circumflex", "ptbr_font_075.ia4.png"),
        ("E", "acute", "ptbr_font_077.ia4.png"),
        ("u", "acute", "ptbr_font_083.ia4.png"),
        ("U", "acute", "ptbr_font_087.ia4.png"),
        ("o", "acute", "ptbr_font_090.ia4.png"),
        ("o", "circumflex", "ptbr_font_091.ia4.png"),
        ("o", "tilde", "ptbr_font_093.ia4.png"),
        ("O", "acute", "ptbr_font_094.ia4.png"),
        ("O", "circumflex", "ptbr_font_095.ia4.png"),
        ("O", "tilde", "ptbr_font_097.ia4.png"),
        ("i", "acute", "ptbr_font_0A3.ia4.png"),
        ("I", "acute", "ptbr_font_0A4.ia4.png"),
        ("C", "cedilla", "ptbr_font_0ED.ia4.png"),
        ("c", "cedilla", "ptbr_font_0EE.ia4.png"),
    ]
    menu_specs = [
        ("A", "grave", "ptbr_menu_064.ia8.png"),
        ("A", "circumflex", "ptbr_menu_065.ia8.png"),
        ("A", "acute", "ptbr_menu_068.ia8.png"),
        ("A", "tilde", "ptbr_menu_069.ia8.png"),
        ("E", "circumflex", "ptbr_menu_075.ia8.png"),
        ("E", "acute", "ptbr_menu_077.ia8.png"),
        ("U", "acute", "ptbr_menu_087.ia8.png"),
        ("O", "acute", "ptbr_menu_094.ia8.png"),
        ("O", "circumflex", "ptbr_menu_095.ia8.png"),
        ("O", "tilde", "ptbr_menu_097.ia8.png"),
        ("I", "acute", "ptbr_menu_0A4.ia8.png"),
        ("C", "cedilla", "ptbr_menu_0ED.ia8.png"),
    ]
    hud_accent_specs = [
        ("A", "grave", "ptbr_hud_064.rgba16.png"),
        ("A", "circumflex", "ptbr_hud_065.rgba16.png"),
        ("A", "acute", "ptbr_hud_068.rgba16.png"),
        ("A", "tilde", "ptbr_hud_069.rgba16.png"),
        ("E", "circumflex", "ptbr_hud_075.rgba16.png"),
        ("E", "acute", "ptbr_hud_077.rgba16.png"),
        ("U", "acute", "ptbr_hud_087.rgba16.png"),
        ("O", "acute", "ptbr_hud_094.rgba16.png"),
        ("O", "circumflex", "ptbr_hud_095.rgba16.png"),
        ("O", "tilde", "ptbr_hud_097.rgba16.png"),
        ("I", "acute", "ptbr_hud_0A4.rgba16.png"),
        ("C", "cedilla", "ptbr_hud_0ED.rgba16.png"),
    ]
    hud_masks = [
        (MASK_J, HUD_BASES["U"], "ptbr_hud_J.rgba16.png"),
        (MASK_Q, HUD_BASES["O"], "ptbr_hud_Q.rgba16.png"),
        (MASK_V, HUD_BASES["W"], "ptbr_hud_V.rgba16.png"),
        (MASK_X, HUD_BASES["Y"], "ptbr_hud_X.rgba16.png"),
        (MASK_Z, HUD_BASES["S"], "ptbr_hud_Z.rgba16.png"),
    ]

    for b, k, fn in font_specs:
        out = os.path.join(ROOT, "textures", "segment2", fn)
        if not os.path.isfile(out):
            add_diacritic_16x8(b, k, out)

    for kind, fn in [("o", "ptbr_font_0A5.ia4.png"), ("a", "ptbr_font_0A6.ia4.png")]:
        out = os.path.join(ROOT, "textures", "segment2", fn)
        if not os.path.isfile(out):
            make_ordinal_16x8(kind, out)

    for b, k, fn in menu_specs:
        out = os.path.join(ROOT, "levels", "menu", fn)
        if not os.path.isfile(out):
            make_menu_accent_8x8(b, k, out)

    for mask, pal, fn in hud_masks:
        out = os.path.join(ROOT, "textures", "segment2", fn)
        if not os.path.isfile(out):
            make_hud_from_mask(mask, pal, out)

    for b, k, fn in hud_accent_specs:
        out = os.path.join(ROOT, "textures", "segment2", fn)
        if not os.path.isfile(out):
            make_hud_accent(b, k, out)

if __name__ == "__main__":
    main()
