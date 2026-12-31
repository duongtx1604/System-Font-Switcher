"""
Build_Merged_Fonts.py - gop chu Latin/Viet + chu Han vao CUNG MOT file font, cung ty le va thang hang.

Vi sao phai gop: font khong co chu Han thi moi bo dung chu tu xu ly mot kieu. GDI lay Malgun Gothic roi thu nho
~12-17% cho vua dong; DirectWrite/Chromium tu chon font khac. Chu Han nam san trong file thi noi nao cung nhu nhau.

File xuat ra mang ten trung tinh "SFSwitch". Switch_System_Font.ps1 doi ten nay (cung do dai) thanh ten font
he thong ngay luc cai, chi tren may nguoi dung.

Them cap font moi: them 1 dong vao COMBOS, chay lai file nay, roi them 1 muc vao menu cua Switch_System_Font.ps1.

    pip install fonttools
    python Build_Merged_Fonts.py [TenCombo ...]
"""
import io
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.ttCollection import TTCollection

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
OUT = os.path.join(ROOT, "Merged")

# Chieu cao chu '한' / chieu cao chu hoa 'H'. Segoe UI + Malgun Gothic goc = 1.32, Malgun Gothic = 1.29.
HANGUL_RATIO = 1.30
# Chu Han nhieu net nen can net manh hon chu Latin ~10% de nhin dam deu nhau.
HANGUL_STEM = 0.90
# Metric dong cua Segoe UI that: giu bo cuc hop thoai va khong cat dau tieng Viet.
ASCENT, DESCENT = 1.079, 0.251

# ten combo: (ho Latin, ho Han hoac None neu de Windows dung Malgun Gothic goc)
COMBOS = {
    "InterSUIT": ("Inter", "SUIT"),
    "InterWanted": ("Inter", "WantedSans"),
    "InterMalgun": ("Inter", None),
    "PretendardGOV": ("PretendardGOV", "PretendardGOV"),
    "JakartaSUIT": ("PlusJakartaSans", "SUIT"),
    "LexendSUIT": ("Lexend", "SUIT"),
    "BeVietnamSUIT": ("BeVietnamPro", "SUIT"),
}

# file xuat: (trong luong Latin nguon, hau to ten, usWeightClass)
STATIC = {
    "Regular": ("Medium", "", 400),
    "Bold": ("Bold", "Bold", 700),
    "Semibold": ("SemiBold", "Semibold", 600),
    "Light": ("Regular", "Light", 300),
    "Semilight": ("Regular", "Semilight", 350),
    "Black": ("Bold", "Black", 900),
}
# PHAI dung do dai voi "Segoe UI" / "SegoeUI" vi script cai dat thay ten tai cho
FAMILY, PS_NAME = "SFSwitch", "SFSwtch"
VARIABLE_FAMILIES = [f"{FAMILY} Variable{x}" for x in ("", " Text", " Display", " Small")]

CJK_RANGES = [(0x3000, 0x303F), (0x3130, 0x318F), (0x3200, 0x33FF), (0xAC00, 0xD7A3), (0xFF00, 0xFFEF)]


def bounds(font, ch):
    gs, pen = font.getGlyphSet(), None
    pen = BoundsPen(gs)
    gs[font.getBestCmap()[ord(ch)]].draw(pen)
    return pen.bounds


def src(family, weight):
    return os.path.join(ROOT, family, f"{family}-{weight}.ttf")


def merge(latin_path, kr_path):
    """Tra ve bytes cua font Latin da duoc them chu Han dung ty le va dung tam."""
    font = TTFont(latin_path)
    upm = font["head"].unitsPerEm
    if kr_path:
        kr = TTFont(kr_path)
        cap = bounds(font, "H")[3]
        box = bounds(kr, "한")
        scale = cap * HANGUL_RATIO / (box[3] - box[1])
        dy = cap / 2 - scale * (box[1] + box[3]) / 2
        kr_cmap, kr_set, kr_hmtx = kr.getBestCmap(), kr.getGlyphSet(), kr["hmtx"]
        latin_cmap = font.getBestCmap()
        glyf, hmtx = font["glyf"], font["hmtx"]
        order = list(font.getGlyphOrder())
        added, done = {}, {}
        for cp, gname in sorted(kr_cmap.items()):
            if not any(a <= cp <= b for a, b in CJK_RANGES):
                continue
            if cp in latin_cmap and not 0xAC00 <= cp <= 0xD7A3 and not 0x3130 <= cp <= 0x318F:
                continue
            if gname not in done:
                rec = DecomposingRecordingPen(kr_set)
                kr_set[gname].draw(rec)
                pen = TTGlyphPen(None)
                rec.replay(TransformPen(pen, (scale, 0, 0, scale, 0, dy)))
                new = f"kr_{cp:04X}"
                glyph = pen.glyph()
                glyf.glyphs[new] = glyph
                glyph.recalcBounds(glyf)
                hmtx.metrics[new] = (round(kr_hmtx[gname][0] * scale), getattr(glyph, "xMin", 0))
                order.append(new)
                done[gname] = new
            added[cp] = done[gname]
        font.setGlyphOrder(order)
        glyf.glyphOrder = order
        for sub in font["cmap"].tables:
            if sub.isUnicode() and sub.format != 14:
                sub.cmap.update(added)
        credit = " / ".join(dict.fromkeys(f["name"].getDebugName(0) or "" for f in (font, kr)))
        font["name"].setName(credit, 0, 3, 1, 0x409)
        os2 = font["OS/2"]
        os2.recalcUnicodeRanges(font)
        os2.ulCodePageRange1 |= 1 << 19  # Korean Wansung
        os2.ulCodePageRange1 |= 1 << 8   # Vietnamese

    for tag in ("DSIG", "hdmx", "VDMX", "LTSH", "STAT", "meta", "vhea", "vmtx", "VORG"):
        if tag in font:
            del font[tag]
    asc, desc = round(ASCENT * upm), round(DESCENT * upm)
    hhea, os2 = font["hhea"], font["OS/2"]
    hhea.ascent, hhea.descent, hhea.lineGap = asc, -desc, 0
    os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = asc, -desc, 0
    os2.usWinAscent, os2.usWinDescent = asc, desc
    font["post"].formatType = 3.0
    buf = io.BytesIO()
    font.save(buf)
    return buf.getvalue()


def rename(data, family, suffix, weight):
    font = TTFont(io.BytesIO(data))
    ribbi = suffix in ("", "Bold")
    sub = suffix or "Regular"
    full = f"{family} {suffix}".strip()
    names = {1: family if ribbi else full[:31].rstrip(), 2: sub if ribbi else "Regular",
             3: f"SystemFontSwitcher;{full}", 4: full, 5: "Version 3.000", 6: full.replace(FAMILY, PS_NAME).replace(" ", "")}
    if not ribbi:
        names.update({16: family, 17: sub})
    table = font["name"]
    table.names = [r for r in table.names if r.nameID in (0, 13, 14) and r.platformID == 3]
    for nid, text in names.items():
        table.setName(text, nid, 3, 1, 0x409)
    bold = suffix == "Bold"
    os2 = font["OS/2"]
    os2.usWeightClass, os2.usWidthClass = weight, 5
    os2.fsSelection = 0x20 if bold else 0x40
    font["head"].macStyle = 1 if bold else 0
    return font


def closest_kr_weight(latin_path, kr_family):
    """Chon do dam chu Han co be day net doc (ㅣ) gan net doc cua 'T' nhat sau khi phong."""
    if not kr_family:
        return None
    latin = TTFont(latin_path)
    lu, cap = latin["head"].unitsPerEm, bounds(latin, "H")[3]
    # Do than chu 'T' o chan chu (chu 'I'/'l' co chan ngang hoac duoi o vai font nen khong dung duoc)
    pts = latin["glyf"][latin.getBestCmap()[ord("T")]].getCoordinates(latin["glyf"])[0]
    foot = [x for x, y in pts if y == 0]
    stem = (max(foot) - min(foot)) / lu * HANGUL_STEM
    best = None
    for w in ("Regular", "Medium", "SemiBold", "Bold", "ExtraBold"):
        path = src(kr_family, w)
        if not os.path.exists(path):
            continue
        kr = TTFont(path)
        box, i = bounds(kr, "한"), bounds(kr, "ㅣ")
        s = cap / lu * HANGUL_RATIO / (box[3] - box[1])
        diff = abs((i[2] - i[0]) * s - stem)
        if best is None or diff < best[0]:
            best = (diff, path, (i[2] - i[0]) * s)
    return best[1], stem, best[2]


def build(combo):
    latin, kr = COMBOS[combo]
    out = os.path.join(OUT, combo)
    os.makedirs(out, exist_ok=True)
    log, base = [f"[{combo}]"], {}
    for w in sorted({v[0] for v in STATIC.values()}):
        lp = src(latin, w)
        pick = closest_kr_weight(lp, kr)
        base[w] = merge(lp, pick[0] if pick else None)
        if pick:
            log.append(f"  {os.path.basename(lp)} + {os.path.basename(pick[0])}"
                       f" | net can={pick[1]:.4f}em, net Han={pick[2]:.4f}em")
    for name, (w, suffix, cls) in STATIC.items():
        rename(base[w], FAMILY, suffix, cls).save(os.path.join(out, f"SFS-{combo}-{name}.ttf"))
    ttc = TTCollection()
    ttc.fonts = [rename(base[STATIC[n][0]], fam, STATIC[n][1], STATIC[n][2])
                 for fam in VARIABLE_FAMILIES for n in ("Regular", "Semibold", "Bold")]
    ttc.save(os.path.join(out, f"SFS-{combo}-Variable.ttc"), shareTables=True)
    return "\n".join(log)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    wanted = sys.argv[1:] or list(COMBOS)
    with ProcessPoolExecutor(max_workers=min(4, len(wanted))) as ex:
        for line in ex.map(build, wanted):
            print(line, flush=True)
