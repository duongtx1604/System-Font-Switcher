"""
Build_Merged_Fonts.py (v4.2 Universal Multilingual Optical Engine + On-Demand Pack Manager)
Merges ANY base Latin/Vietnamese font with 0, 1, or more optional script packs — Korean (ko),
Japanese (ja), Chinese SC/TC (zh), and future scripts — into unified TrueType (.ttf) + Variable
(.ttc) files using neutral internal family names ("SFSwitch") renamed to "Segoe UI" only at
install time.

v3.0 Capabilities:
  1. On-Demand Font Pack Downloader & Variable TTF Instancer: automatically downloads requested
     Japanese / Chinese OFL TrueType fonts from catalog.json (and instantiates Variable TTFs into
     cached static weights) so the Git repo stays lean while supporting 45+ open-source families.
  2. Universal Ray-Intersection Stem Matching + Bold-Contrast Guard: decomposes contours and casts
     horizontal rays across Latin 'T' and script stem glyphs ('ㅣ', '丨'/'川'/'中'/'十') to match
     stroke density across any Latin x KO/JA/ZH pairing.
  3. Blended CapHeight + xHeight Optical Scaling & Multi-Glyph Midline Alignment: keeps mixed lines
     within 1.27x-1.34x and <= 1px vertical alignment error in real Windows GDI ClearType.
  4. Han Unification Priority (--han-priority ja|zh) & Safe 65,535 Glyph Budget: seamlessly merges
     multi-script mixes (e.g. Latin + KO + JA, Latin + KO + ZH, or Latin + KO + JA + ZH) while
     guaranteeing TrueType's 65,535 glyph limit is never exceeded.
  5. Complete Coverage: missing or broken Hangul outlines are filled from Noto Sans KR, and letters or
     symbols the original Segoe UI has but the chosen Latin font lacks are filled from Inter / Noto Sans.
  6. No Clipped Diacritics: stacked Vietnamese capitals (Ấ Ẳ Ể ...) are kept inside Segoe UI's line box.

Usage:
    # Build all presets defined in catalog.json:
    python Build_Merged_Fonts.py [InterSUIT ...]

    # Build any custom modular combination (auto-downloads JA/ZH packs if not cached):
    python Build_Merged_Fonts.py --latin Inter --script ja:BIZUDPGothic --out-name Custom_Inter_ja_BIZUDPGothic
    python Build_Merged_Fonts.py --latin IBMPlexSans --script ko:IBMPlexSansKR --script ja:IBMPlexSansJP
    python Build_Merged_Fonts.py --latin NotoSans --script zh:NotoSansSC --out-name Custom_NotoSans_zh_NotoSansSC
    python Build_Merged_Fonts.py --latin Inter --script ja:NotoSansJP --script zh:NotoSansSC --han-priority zh

    # Pre-download a specific pack without building:
    python Build_Merged_Fonts.py --download ja:BIZUDPGothic
"""
import argparse
import io
import json
import math
import os
import shutil
import sys
import tempfile
import unicodedata
import urllib.error
import urllib.request
from concurrent.futures import ProcessPoolExecutor

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.ttCollection import TTCollection

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(BASE_DIR, "fonts")
OUT = os.path.join(ROOT, "Merged")
LIC_DIR = os.path.join(BASE_DIR, "licenses")
CATALOG_PATH = os.path.join(BASE_DIR, "catalog.json")

# Core typographic invariants (preserved for backward compatibility & regression tests)
HANGUL_RATIO = 1.30
HANGUL_STEM = 0.90
ASCENT, DESCENT = 1.079, 0.251
MAX_TRUETYPE_GLYPHS = 65535
HANGUL_TOTAL = 11172
# Segoe UI: OS/2 xAvgCharWidth = 1.11 x mean advance of "a-z + space". GDI apps size controls with this value.
AVG_CHAR_WIDTH_FACTOR = 1.11

# Letters & symbols present in the original Segoe UI (code points only). Anything the chosen Latin font lacks is
# filled, otherwise Windows substitutes another font at a different size.
SYMBOL_FILL_FONTS = ("Inter", "NotoSans")
SYMBOL_FILL_RANGES = [
    (0xA0, 0x2AF), (0x370, 0x3E1), (0x3F0, 0x52F), (0x1E00, 0x1FFF), (0x2010, 0x2022), (0x2026, 0x2026),
    (0x2030, 0x2030), (0x2032, 0x2034), (0x2039, 0x203A), (0x203C, 0x203E), (0x2044, 0x2044), (0x2070, 0x209C),
    (0x20A0, 0x20C0), (0x2105, 0x2105), (0x2113, 0x2113), (0x2116, 0x2117), (0x2122, 0x2122), (0x2126, 0x2126),
    (0x212E, 0x212E), (0x2150, 0x2189), (0x2190, 0x2194), (0x2197, 0x2197), (0x2199, 0x2199), (0x2202, 0x2202),
    (0x2206, 0x2206), (0x220F, 0x220F), (0x2211, 0x2212), (0x2215, 0x2215), (0x2219, 0x221A), (0x221E, 0x221F),
    (0x2229, 0x2229), (0x222B, 0x222B), (0x2234, 0x2234), (0x2236, 0x2236), (0x2248, 0x2248), (0x2260, 0x2261),
    (0x2264, 0x2265), (0x25A0, 0x25A1), (0x25AA, 0x25AC), (0x25B2, 0x25B2), (0x25BA, 0x25BA), (0x25BC, 0x25BC),
    (0x25C4, 0x25C4), (0x25CA, 0x25CC), (0x25CF, 0x25CF), (0x25D8, 0x25D9), (0x25E6, 0x25E6), (0x266F, 0x266F),
]

# Optical Synthetic Bold limits (for 1-weight fonts so Bold stays crisp & open at 13px 96 DPI)
SYNTH_BOLD_MIN_DELTA_EM = 0.016
SYNTH_BOLD_MAX_STRENGTH_EM = 0.038
SYNTH_BOLD_Y_RATIO = 0.68
SYNTH_BOLD_MITER_LIMIT = 1.85

WEIGHT_CANDIDATES = ("Thin", "Light", "Regular", "Medium", "SemiBold", "Bold", "ExtraBold", "Black")
VAR_INST_WEIGHTS = [("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700)]
HTTP_HEADERS = {"User-Agent": "SystemFontSwitcher/3.0"}

DEFAULT_SCRIPT_PROFILES = {
    "ko": {
        "heightRatio": HANGUL_RATIO,
        "stemFactor": HANGUL_STEM,
        "heightGlyph": "한",
        "centerGlyphs": ["한", "한", "가", "글"],
        "stemGlyph": "ㅣ",
        "stemGlyphs": ["ㅣ", "ㅏ", "가"],
        "codePageBit": 19,
        "unicodeRanges": [(0x3000, 0x303F), (0x3130, 0x318F), (0x3200, 0x33FF), (0xAC00, 0xD7A3), (0xFF00, 0xFFEF)],
    },
    "ja": {
        "heightRatio": 1.31,
        "stemFactor": 0.88,
        "heightGlyph": "漢",
        "centerGlyphs": ["漢", "永", "あ", "ア"],
        "stemGlyph": "丨",
        "stemGlyphs": ["丨", "川", "十", "木"],
        "codePageBit": 17,
        "unicodeRanges": [(0x3000, 0x30FF), (0x31F0, 0x31FF), (0x4E00, 0x9FFF), (0xFF00, 0xFFEF)],
    },
    "zh": {
        "heightRatio": 1.31,
        "stemFactor": 0.88,
        "heightGlyph": "永",
        "centerGlyphs": ["永", "中", "字"],
        "stemGlyph": "丨",
        "stemGlyphs": ["丨", "中", "丰", "十"],
        "codePageBit": 18,
        "codePageBitTraditional": 20,
        "unicodeRanges": [(0x3000, 0x303F), (0x3100, 0x312F), (0x4E00, 0x9FFF), (0xFF00, 0xFFEF)],
    },
}

NEUTRAL_STATIC_FAMILY = "SFSwitch"
NEUTRAL_PS_PREFIX = "SFSwtch"
VARIABLE_FAMILIES = [
    "SFSwitch Variable",
    "SFSwitch Variable Text",
    "SFSwitch Variable Display",
    "SFSwitch Variable Small",
]

STATIC = {
    "Regular": ("Medium", "", 400),
    "Bold": ("Bold", "Bold", 700),
    "Semibold": ("SemiBold", "Semibold", 600),
    "Light": ("Regular", "Light", 300),
    "Semilight": ("Regular", "Semilight", 350),
    "Black": ("Bold", "Black", 900),
}


def load_catalog():
    if os.path.exists(CATALOG_PATH):
        with open(CATALOG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"scriptProfiles": DEFAULT_SCRIPT_PROFILES, "presets": [], "latinFonts": [], "scriptPacks": {}}


CATALOG = load_catalog()
SCRIPT_PROFILES = CATALOG.get("scriptProfiles", DEFAULT_SCRIPT_PROFILES)
COMBOS = {
    p["id"]: (p["latin"], p.get("scripts", {}).get("ko"))
    for p in CATALOG.get("presets", [])
} or {
    "InterSUIT": ("Inter", "SUIT"),
    "InterWanted": ("Inter", "WantedSans"),
    "InterMalgun": ("Inter", None),
    "PretendardGOV": ("PretendardGOV", "PretendardGOV"),
    "JakartaSUIT": ("PlusJakartaSans", "SUIT"),
    "LexendSUIT": ("Lexend", "SUIT"),
    "BeVietnamSUIT": ("BeVietnamPro", "SUIT"),
}


def get_script_entry(script_code, font_id):
    packs = CATALOG.get("scriptPacks", {}).get(script_code, [])
    for entry in packs:
        if entry.get("id") == font_id:
            return entry
    return None


def get_font_folder(family_id, script_code=None):
    """Resolve folder path from catalog.json (supports nested paths like fonts/ja/BIZUDPGothic)."""
    if script_code:
        entry = get_script_entry(script_code, family_id)
        if entry and entry.get("folder"):
            return os.path.join(ROOT, entry["folder"].replace("/", os.sep))
    for lf in CATALOG.get("latinFonts", []):
        if lf.get("id") == family_id and lf.get("folder"):
            return os.path.join(ROOT, lf["folder"].replace("/", os.sep))
    return os.path.join(ROOT, family_id)


def _download_bytes(url):
    req = urllib.request.Request(url, headers=HTTP_HEADERS)
    with urllib.request.urlopen(req, timeout=180) as r:
        data = r.read()
    if len(data) < 200:
        raise RuntimeError(f"Unexpectedly small download ({len(data)} bytes) from {url}")
    return data


def get_latin_entry(font_id):
    for lf in CATALOG.get("latinFonts", []):
        if lf.get("id") == font_id:
            return lf
    return None


def _ensure_entry_downloaded(entry, label_code):
    """Download on-demand Latin or script pack from catalog.json and instantiate Variable TTFs cleanly."""
    if not entry or not entry.get("folder"):
        return
    font_id = entry["id"]
    folder = os.path.join(ROOT, entry["folder"].replace("/", os.sep))
    dl = entry.get("download")
    if not dl or not dl.get("files"):
        return
    fmt = dl.get("format", "static")
    expected = [f"{font_id}-{w}.ttf" for w, _ in VAR_INST_WEIGHTS] if fmt == "variable" else list(dl["files"])

    def cached(fname):
        p = os.path.join(folder, fname)
        return os.path.exists(p) and os.path.getsize(p) > 15000

    # Check every weight: an interrupted download must not leave a pack without its Bold forever
    if all(cached(f) for f in expected):
        return

    print(f"  [DOWNLOAD] Fetching {entry['name']} ({label_code}, {fmt})...", flush=True)
    os.makedirs(folder, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix=".dl_", dir=folder)   # finished files are moved in one by one
    try:
        if fmt == "variable":
            from fontTools.varLib import instancer
            _, url = next(iter(dl["files"].items()))
            var_bytes = _download_bytes(url)
            base_f = TTFont(io.BytesIO(var_bytes))
            axes = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in base_f["fvar"].axes}
            lo, _, hi = axes.get("wght", (100, 400, 900))
            base_loc = {tag: vals[1] for tag, vals in axes.items() if tag != "wght"}
            for wname, wval in VAR_INST_WEIGHTS:
                loc = dict(base_loc)
                if "wght" in axes:
                    loc["wght"] = max(lo, min(hi, wval))
                inst = instancer.instantiateVariableFont(
                    TTFont(io.BytesIO(var_bytes)), loc, inplace=True, overlap=instancer.OverlapMode.KEEP_AND_SET_FLAGS
                )
                inst.save(os.path.join(tmp, f"{font_id}-{wname}.ttf"))
            print(f"  [CACHED] {font_id}: instantiated {len(VAR_INST_WEIGHTS)} static TTF weights", flush=True)
        else:
            for fname, url in dl["files"].items():
                if cached(fname):
                    continue
                data = _download_bytes(url)
                TTFont(io.BytesIO(data)).close()        # reject HTML error pages and truncated files
                with open(os.path.join(tmp, fname), "wb") as out:
                    out.write(data)
                print(f"    Saved {fname} ({len(data)//1024} KB)", flush=True)
        for f in os.listdir(tmp):
            os.replace(os.path.join(tmp, f), os.path.join(folder, f))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    lic_url = dl.get("licenseUrl")
    if lic_url:
        os.makedirs(LIC_DIR, exist_ok=True)
        lic_dst = os.path.join(LIC_DIR, f"{font_id}-OFL.txt")
        if not os.path.exists(lic_dst):
            try:
                with open(lic_dst, "wb") as lf:
                    lf.write(_download_bytes(lic_url))
            except (OSError, urllib.error.URLError) as exc:
                print(f"    [WARN] Could not fetch license {lic_url}: {exc}", flush=True)


def ensure_latin_downloaded(font_id):
    _ensure_entry_downloaded(get_latin_entry(font_id), "latin")


def ensure_font_downloaded(script_code, font_id):
    """Download on-demand Japanese/Chinese/Korean font pack from catalog.json and instantiate Variable TTFs if needed."""
    _ensure_entry_downloaded(get_script_entry(script_code, font_id), script_code)


def bounds(font, ch):
    gs = font.getGlyphSet()
    pen = BoundsPen(gs)
    cmap = font.getBestCmap()
    if not cmap or ord(ch) not in cmap:
        return None
    gs[cmap[ord(ch)]].draw(pen)
    return pen.bounds


def _flatten_glyph_segments(font, glyph_name, steps=10):
    """Decompose glyph (handling TrueType composites, quadratic & cubic splines) into line segments."""
    gs = font.getGlyphSet()
    rec = DecomposingRecordingPen(gs)
    gs[glyph_name].draw(rec)
    segs = []
    cur = None
    start = None

    def quad_pts(p0, p1, p2):
        out = []
        for i in range(1, steps + 1):
            t = i / steps
            mt = 1.0 - t
            out.append((
                mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0],
                mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1],
            ))
        return out

    def cubic_pts(p0, p1, p2, p3):
        out = []
        for i in range(1, steps + 1):
            t = i / steps
            mt = 1.0 - t
            out.append((
                mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0],
                mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1],
            ))
        return out

    for op, args in rec.value:
        if op == "moveTo":
            cur = start = args[0]
        elif op == "lineTo":
            p = args[0]
            if cur is not None:
                segs.append((cur, p))
            cur = p
        elif op == "qCurveTo":
            pts = list(args)
            if pts[-1] is None:
                on = ((pts[-2][0] + pts[0][0]) / 2, (pts[-2][1] + pts[0][1]) / 2)
                cur = start = on
                pts[-1] = on
            prev = cur
            for i in range(len(pts) - 1):
                c = pts[i]
                nxt = pts[i + 1]
                end = nxt if i == len(pts) - 2 else ((c[0] + nxt[0]) / 2, (c[1] + nxt[1]) / 2)
                for q in quad_pts(prev, c, end):
                    segs.append((prev, q))
                    prev = q
            cur = prev
        elif op == "curveTo":
            prev = cur
            for q in cubic_pts(prev, args[0], args[1], args[2]):
                segs.append((prev, q))
                prev = q
            cur = prev
        elif op in ("closePath", "endPath"):
            if cur is not None and start is not None and cur != start:
                segs.append((cur, start))
            cur = None
    return segs


def measure_stem_em(font, ch, rel_ys=(0.35, 0.45, 0.55)):
    """Measure true vertical stem width (in em) via horizontal ray intersections on decomposed outlines."""
    cmap = font.getBestCmap()
    if not cmap or ord(ch) not in cmap:
        return None
    gn = cmap[ord(ch)]
    box = bounds(font, ch)
    if not box or (box[3] - box[1]) <= 0:
        return None
    _, y0, _, y1 = box
    h = y1 - y0
    segs = _flatten_glyph_segments(font, gn)
    widths = []
    for ry in rel_ys:
        y = y0 + h * ry
        xs = []
        for (x1, py1), (x2, py2) in segs:
            if (py1 <= y < py2) or (py2 <= y < py1):
                t = (y - py1) / (py2 - py1)
                xs.append(x1 + t * (x2 - x1))
        xs.sort()
        if len(xs) >= 2:
            spans = [xs[i + 1] - xs[i] for i in range(0, len(xs) - 1, 2) if xs[i + 1] - xs[i] > 1.0]
            if spans:
                widths.append(min(spans))
    if not widths:
        return None
    widths.sort()
    return widths[len(widths) // 2] / font["head"].unitsPerEm


def compute_optical_ratio(latin_font, base_ratio):
    """
    Harmonize script height with both Latin CapHeight ('H') and xHeight ('x').
    Keeps the ratio strictly within [base_ratio - 0.03, base_ratio + 0.03] so mixed lines
    always remain balanced across tall-x (Inter/Noto) and compact-x (Nunito/BeVietnam) fonts.
    """
    hb = bounds(latin_font, "H")
    xb = bounds(latin_font, "x")
    if not hb or not xb:
        return base_ratio
    cap_h = hb[3] - hb[1]
    x_h = xb[3] - xb[1]
    if cap_h <= 0 or x_h <= 0:
        return base_ratio
    x_to_cap = x_h / cap_h
    eff = base_ratio * (0.75 + 0.25 * (x_to_cap / 0.74))
    return max(base_ratio - 0.03, min(base_ratio + 0.03, eff))


def compute_sidebearing_pad_frac(latin_font):
    """
    Compute subtle symmetric horizontal breathing room (0%..3.5%) for script glyphs
    when paired with extra-wide Latin fonts (e.g. Lexend, Noto Sans, Open Sans).
    """
    hb = bounds(latin_font, "H")
    cmap = latin_font.getBestCmap()
    if not hb or not cmap or ord("n") not in cmap:
        return 0.0
    cap_h = hb[3] - hb[1]
    if cap_h <= 0:
        return 0.0
    n_adv = latin_font["hmtx"][cmap[ord("n")]][0]
    lat_width_index = n_adv / cap_h
    if lat_width_index <= 0.84:
        return 0.0
    return min(0.035, (lat_width_index - 0.84) * 0.60)


def src(family, weight, script_code=None):
    folder = get_font_folder(family, script_code)
    p = os.path.join(folder, f"{family}-{weight}.ttf")
    if os.path.exists(p):
        return p
    fallbacks = {
        "Medium": ("Regular", "SemiBold", "Bold"),
        "SemiBold": ("Bold", "Medium", "Regular"),
        "Light": ("Regular", "Thin"),
        "Bold": ("ExtraBold", "SemiBold", "Regular"),
    }
    for fb in fallbacks.get(weight, ("Regular",)):
        fp = os.path.join(folder, f"{family}-{fb}.ttf")
        if os.path.exists(fp):
            return fp
    return p


def closest_script_weight(latin_path, script_family, script_code="ko", min_stem_gt=None):
    """Select the script font weight whose scaled vertical stem best matches Latin 'T' stem."""
    if not script_family or script_family == "None":
        return None
    ensure_font_downloaded(script_code, script_family)
    folder = get_font_folder(script_family, script_code)
    profile = SCRIPT_PROFILES.get(script_code, DEFAULT_SCRIPT_PROFILES.get(script_code, DEFAULT_SCRIPT_PROFILES["ko"]))
    base_ratio = float(profile.get("heightRatio", HANGUL_RATIO))
    stem_factor = float(profile.get("stemFactor", HANGUL_STEM))
    h_glyph = profile.get("heightGlyph", "한")
    stem_glyphs = profile.get("stemGlyphs") or [profile.get("stemGlyph", "ㅣ")]

    latin = TTFont(latin_path)
    lu = latin["head"].unitsPerEm
    cap_b = bounds(latin, "H")
    cap_h = (cap_b[3] - cap_b[1]) if cap_b else int(lu * 0.71)
    eff_ratio = compute_optical_ratio(latin, base_ratio)

    t_stem = measure_stem_em(latin, "T", (0.30, 0.40, 0.50))
    if t_stem is None or t_stem <= 0:
        t_stem = measure_stem_em(latin, "I", (0.35, 0.45, 0.55)) or 0.095
    target_stem = t_stem * stem_factor

    best = None
    best_heavier = None
    for w in WEIGHT_CANDIDATES:
        path = os.path.join(folder, f"{script_family}-{w}.ttf")
        if not os.path.exists(path):
            continue
        sf = TTFont(path)
        su = sf["head"].unitsPerEm
        box = bounds(sf, h_glyph)
        if not box or (box[3] - box[1]) == 0:
            # Fallback anchor glyph if heightGlyph missing
            for alt in ("永", "漢", "中", "한", "あ"):
                box = bounds(sf, alt)
                if box and (box[3] - box[1]) > 0:
                    break
        if not box or (box[3] - box[1]) == 0:
            continue

        s_stem_em = None
        for sg in stem_glyphs:
            s_stem_em = measure_stem_em(sf, sg, (0.35, 0.50, 0.65))
            if s_stem_em and s_stem_em > 0.015:
                break
        if s_stem_em is None:
            for sg in stem_glyphs:
                sb = bounds(sf, sg)
                if sb and (sb[2] - sb[0]) > 0:
                    s_stem_em = (sb[2] - sb[0]) / su
                    break
        if s_stem_em is None:
            s_stem_em = 0.085

        scale_em = ((cap_h / lu) * eff_ratio) / ((box[3] - box[1]) / su)
        measured_stem = s_stem_em * scale_em
        diff = abs(measured_stem - target_stem)
        cand = (diff, path, measured_stem)
        if best is None or diff < best[0]:
            best = cand
        if min_stem_gt is not None and measured_stem > min_stem_gt + 0.005 and (best_heavier is None or diff < best_heavier[0]):
            best_heavier = cand

    if best_heavier is not None and best_heavier[0] <= 0.045:
        chosen = best_heavier
    else:
        chosen = best
    return (chosen[1], target_stem, chosen[2]) if chosen else None


def closest_kr_weight(latin_path, kr_family):
    """Backward-compatible alias for Korean stem-weight matching."""
    return closest_script_weight(latin_path, kr_family, "ko")


def _is_script_core_cp(cp, script_code):
    if script_code == "ko":
        return (0xAC00 <= cp <= 0xD7A3) or (0x3130 <= cp <= 0x318F)
    if script_code == "ja":
        return (0x3040 <= cp <= 0x30FF) or (0x31F0 <= cp <= 0x31FF) or (0x4E00 <= cp <= 0x9FFF)
    if script_code == "zh":
        return (0x4E00 <= cp <= 0x9FFF) or (0x3100 <= cp <= 0x312F)
    return False


def _embolden_tt_glyph(glyph, strength_x, strength_y):
    """
    FreeType-style anisotropic contour-normal emboldening directly on TrueType (glyf) coordinates.
    Pushes outer clockwise contours outward and inner counter-clockwise holes inward with a
    clamped miter limit (<= 1.85) so complex Hangul/Hanzi strokes stay crisp without spikes.
    """
    if strength_x <= 0 or not hasattr(glyph, "coordinates") or glyph.numberOfContours <= 0:
        return
    coords = glyph.coordinates
    end_pts = glyph.endPtsOfContours

    # Verify winding orientation via total signed shoelace area (TrueType clockwise outer < 0)
    total_area = 0.0
    start = 0
    for end in end_pts:
        n = end - start + 1
        if n >= 3:
            for k in range(n):
                x1, y1 = coords[start + k]
                x2, y2 = coords[start + ((k + 1) % n)]
                total_area += x1 * y2 - x2 * y1
        start = end + 1
    orient = 1.0 if total_area <= 0 else -1.0

    hx = strength_x * 0.5
    hy = strength_y * 0.5
    min_d = 1.0 / SYNTH_BOLD_MITER_LIMIT
    new_coords = list(coords)

    start = 0
    for end in end_pts:
        n = end - start + 1
        if n < 3:
            start = end + 1
            continue
        pts = [coords[start + k] for k in range(n)]
        for k in range(n):
            px, py = pts[k]
            # Find previous distinct point
            prev_x, prev_y = px, py
            for step in range(1, n):
                cx, cy = pts[(k - step) % n]
                if cx != px or cy != py:
                    prev_x, prev_y = cx, cy
                    break
            # Find next distinct point
            next_x, next_y = px, py
            for step in range(1, n):
                cx, cy = pts[(k + step) % n]
                if cx != px or cy != py:
                    next_x, next_y = cx, cy
                    break

            dx_in, dy_in = px - prev_x, py - prev_y
            dx_out, dy_out = next_x - px, next_y - py
            len_in = math.hypot(dx_in, dy_in)
            len_out = math.hypot(dx_out, dy_out)
            if len_in < 1e-6 or len_out < 1e-6:
                continue

            # Outward unit normals for clockwise-outer TrueType contours: (-dy, dx) * orient
            nx_in, ny_in = (-dy_in / len_in) * orient, (dx_in / len_in) * orient
            nx_out, ny_out = (-dy_out / len_out) * orient, (dx_out / len_out) * orient

            bx, by = nx_in + nx_out, ny_in + ny_out
            dot = nx_in * nx_out + ny_in * ny_out
            denom = 1.0 + dot
            if denom < 0.25 or math.hypot(bx, by) < 1e-4:
                # Sharp hairpin turn: fall back to incoming normal with safe unit length
                ox, oy = nx_in, ny_in
            else:
                # Exact miter vector = (n_in + n_out) / (1 + dot), clamped to miter limit
                scale_m = 1.0 / max(denom, min_d)
                ox, oy = bx * scale_m, by * scale_m
                mag = math.hypot(ox, oy)
                if mag > SYNTH_BOLD_MITER_LIMIT:
                    f = SYNTH_BOLD_MITER_LIMIT / mag
                    ox *= f
                    oy *= f

            new_coords[start + k] = (round(px + ox * hx), round(py + oy * hy))
        start = end + 1

    glyph.coordinates = type(coords)(new_coords)


def _broken_core_cps(sf, script_code, ref_box):
    """
    Code points whose outline is blank or lies far outside the reference glyph's box. Some published fonts ship a few
    of these (SUIT: 8,504 blank syllables), or draw one placeholder box for everything they lack (Elice DX Neolli).
    """
    glyf, bad, shapes = sf["glyf"], set(), {}
    slack = 0.35 * (ref_box[3] - ref_box[1])
    for cp, gn in (sf.getBestCmap() or {}).items():
        if not _is_script_core_cp(cp, script_code):
            continue
        g = glyf[gn]
        if g.numberOfContours == 0:
            if cp != 0x3164:      # HANGUL FILLER is blank on purpose
                bad.add(cp)
        elif script_code == "ko" and 0xAC00 <= cp <= 0xD7A3 and (g.yMin < ref_box[1] - slack or g.yMax > ref_box[3] + slack):
            bad.add(cp)
        elif script_code == "ko" and 0xAC00 <= cp <= 0xD7A3 and not g.isComposite():
            shapes.setdefault(tuple(g.coordinates), []).append(cp)
    for cps in shapes.values():
        if len(cps) > 3:          # no two syllables look alike: this is the placeholder
            bad.update(cps)
    return bad


def _count_hangul_syllables(font_path):
    """Count usable Hangul syllables in U+AC00..U+D7A3 (blank or broken outlines do not count)."""
    sf = TTFont(font_path)
    cm = sf.getBestCmap() or {}
    box = bounds(sf, "한")
    bad = _broken_core_cps(sf, "ko", box) if box else set()
    return sum(1 for cp in cm if 0xAC00 <= cp <= 0xD7A3 and cp not in bad)


def _leaf_components(glyf, name, dx=0, dy=0, depth=0):
    """Yield (leaf glyph, dx, dy) of a composite, or None when a component is scaled/rotated or point-attached."""
    g = glyf[name]
    if not g.isComposite():
        return [(name, dx, dy)]
    out = []
    for c in g.components:
        if hasattr(c, "transform") or not hasattr(c, "x") or depth > 6:
            return None
        sub = _leaf_components(glyf, c.glyphName, dx + c.x, dy + c.y, depth + 1)
        if sub is None:
            return None
        out += sub
    return out


def fit_tall_glyphs(font, limit, cap_top, x_top):
    """
    GDI cuts everything above usWinAscent. Segoe UI's line box (1.079 em) must stay, so letters that rise above it get
    the part over the base letter squeezed to fit. The base letter stays a hinted component whenever possible.
    """
    glyf, hmtx, order = font["glyf"], font["hmtx"], list(font.getGlyphOrder())
    rev = {}
    for cp, gn in font.getBestCmap().items():
        rev.setdefault(gn, cp)
    gs, fixed = font.getGlyphSet(), 0
    todo = {}
    for gn in order:
        g = glyf[gn]
        if g.numberOfContours == 0 or getattr(g, "yMax", 0) <= limit:
            continue
        cp = rev.get(gn)
        if cp is not None and unicodedata.category(chr(cp))[0] != "L":
            continue
        if cp is None and not g.isComposite():
            continue
        lower = cp is not None and unicodedata.category(chr(cp)) == "Ll"
        todo[gn] = (x_top if lower else cap_top, g.yMax)
    drawn = {}
    for gn, (base_top, top) in todo.items():           # record before changing anything: glyphs reference each other
        leaves = _leaf_components(glyf, gn) if glyf[gn].isComposite() else None
        keep = [l for l in leaves or [] if glyf[l[0]].numberOfContours and glyf[l[0]].yMax + l[2] <= base_top * 1.12]
        recs = []
        if leaves and keep:
            for name, dx, dy in leaves:
                if (name, dx, dy) in keep or glyf[name].numberOfContours == 0:
                    continue
                rec = DecomposingRecordingPen(gs)
                gs[name].draw(TransformPen(rec, (1, 0, 0, 1, dx, dy)))
                recs.append(rec)
        else:
            keep = []
            rec = DecomposingRecordingPen(gs)
            gs[gn].draw(rec)
            recs.append(rec)
        drawn[gn] = (base_top, top, keep, recs)
    for gn, (base_top, top, keep, recs) in drawn.items():
        k = (limit - base_top) / (top - base_top)
        pen = TTGlyphPen(None)
        for rec in recs:
            for op, args in rec.value:
                getattr(pen, op)(*[pt if pt is None or pt[1] <= base_top else (pt[0], base_top + (pt[1] - base_top) * k) for pt in args])
        marks = pen.glyph()
        if keep:
            mname = f"{gn}.sfsfit"
            order.append(mname)
            glyf.glyphs[mname] = marks
            marks.recalcBounds(glyf)
            hmtx.metrics[mname] = (0, marks.xMin)
            cpen = TTGlyphPen(glyf.glyphs)
            for name, dx, dy in keep:
                cpen.addComponent(name, (1, 0, 0, 1, dx, dy))
            cpen.addComponent(mname, (1, 0, 0, 1, 0, 0))
            glyf.glyphs[gn] = cpen.glyph()
        else:
            glyf.glyphs[gn] = marks
        fixed += 1
    font.setGlyphOrder(order)
    glyf.glyphOrder = order
    for gn in drawn:
        glyf[gn].recalcBounds(glyf)
        hmtx.metrics[gn] = (hmtx.metrics[gn][0], glyf[gn].xMin)
    return fixed


def fit_low_glyphs(font, limit):
    """Same as above for letters under usWinDescent (the dot of "ỵ" in Onest, Inclusive Sans, Signika Negative)."""
    glyf, hmtx, gs, drawn = font["glyf"], font["hmtx"], font.getGlyphSet(), {}
    for cp, gn in font.getBestCmap().items():
        g = glyf[gn]
        if gn in drawn or g.numberOfContours == 0 or g.yMin >= -limit or unicodedata.category(chr(cp))[0] != "L" or cp > 0x1EFF:
            continue
        rec = DecomposingRecordingPen(gs)
        gs[gn].draw(rec)
        drawn[gn] = (rec, limit / -g.yMin)
    for gn, (rec, k) in drawn.items():
        pen = TTGlyphPen(None)
        for op, args in rec.value:
            getattr(pen, op)(*[pt if pt is None or pt[1] >= 0 else (pt[0], pt[1] * k) for pt in args])
        glyf.glyphs[gn] = pen.glyph()
    for gn in drawn:
        glyf[gn].recalcBounds(glyf)
        hmtx.metrics[gn] = (hmtx.metrics[gn][0], glyf[gn].xMin)


def fill_symbols(font, weight, latin_path):
    """Add letters/symbols that Segoe UI has but this Latin font lacks, scaled to the same cap height."""
    glyf, hmtx, order = font["glyf"], font["hmtx"], list(font.getGlyphOrder())
    upm, have, added = font["head"].unitsPerEm, font.getBestCmap(), {}
    cap = bounds(font, "H")
    for fam in SYMBOL_FILL_FONTS:
        path = src(fam, weight)
        if not cap or not os.path.exists(path) or os.path.abspath(path) == os.path.abspath(latin_path):
            continue
        sf = TTFont(path)
        cmap, gset, sh, sbox = sf.getBestCmap(), sf.getGlyphSet(), sf["hmtx"], bounds(sf, "H")
        scale = (cap[3] - cap[1]) / (sbox[3] - sbox[1])
        for a, b in SYMBOL_FILL_RANGES:
            for cp in range(a, b + 1):
                if cp not in cmap or cp in have or cp in added or len(order) >= MAX_TRUETYPE_GLYPHS - 32:
                    continue
                rec = DecomposingRecordingPen(gset)
                gset[cmap[cp]].draw(rec)
                if not rec.value and unicodedata.category(chr(cp)) != "Zs":
                    continue
                pen = TTGlyphPen(None)
                rec.replay(TransformPen(pen, (scale, 0, 0, scale, 0, 0)))
                name = f"sym_{cp:04X}"
                order.append(name)
                g = glyf.glyphs[name] = pen.glyph()
                g.recalcBounds(glyf)
                hmtx.metrics[name] = (round(sh[cmap[cp]][0] * scale), getattr(g, "xMin", 0))
                added[cp] = name
    font.setGlyphOrder(order)
    glyf.glyphOrder = order
    for sub in font["cmap"].tables:
        if sub.isUnicode() and sub.format != 14:
            sub.cmap.update(added)
    return len(added)


def merge_multi(latin_path, script_layers, script_meta=None, latin_synth_bold_em=0.0, weight="Medium"):
    """
    Merge base Latin/Vietnamese font with an ordered list of (script_code, script_ttf_path[, synth_bold_em]) layers.
    Enforces TrueType's 65,535 glyph budget and applies universal optical scaling, centering,
    optical synthetic bold (when a 1-weight Latin or CJK font needs Bold contrast), and horizontal rhythm.
    """
    font = TTFont(latin_path)
    upm = font["head"].unitsPerEm
    glyf, hmtx = font["glyf"], font["hmtx"]

    # Optional Optical Synthetic Bold for 1-weight Latin fonts (e.g. Varela Round, Itim, Patrick Hand)
    if latin_synth_bold_em > 0:
        lb_x = latin_synth_bold_em * upm
        lb_y = lb_x * SYNTH_BOLD_Y_RATIO
        lb_adv = round(lb_x * 0.85)
        lat_set = font.getGlyphSet()
        for gname in list(font.getGlyphOrder()):
            if gname == ".notdef":
                continue
            if gname not in glyf:
                continue
            g = glyf[gname]
            if not g or g.numberOfContours == 0:
                continue
            if g.isComposite():
                rec = DecomposingRecordingPen(lat_set)
                lat_set[gname].draw(rec)
                if not rec.value:
                    continue
                pen = TTGlyphPen(None)
                rec.replay(pen)
                g = pen.glyph()
                glyf.glyphs[gname] = g
            _embolden_tt_glyph(g, lb_x, lb_y)
            g.recalcBounds(glyf)
            adv, lsb = hmtx.metrics[gname]
            hmtx.metrics[gname] = (adv + lb_adv, getattr(g, "xMin", lsb))

    cap_b = bounds(font, "H")
    cap_y0 = cap_b[1] if cap_b else 0
    cap_y1 = cap_b[3] if cap_b else int(upm * 0.71)
    cap_h = cap_y1 - cap_y0
    cap_mid = (cap_y0 + cap_y1) / 2.0
    pad_frac = compute_sidebearing_pad_frac(font)
    x_b = bounds(font, "x")
    lower_adv = [hmtx[font.getBestCmap()[ord(c)]][0] for c in "abcdefghijklmnopqrstuvwxyz "]
    avg_width = round(AVG_CHAR_WIDTH_FACTOR * sum(lower_adv) / len(lower_adv))
    fill_symbols(font, weight, latin_path)

    latin_cmap = font.getBestCmap()
    order = list(font.getGlyphOrder())
    os2 = font["OS/2"]
    script_meta = script_meta or {}

    claimed_cps = set()
    budget_truncated = False

    for layer in script_layers:
        if len(layer) >= 3:
            script_code, script_path, synth_bold_em = layer[0], layer[1], float(layer[2] or 0.0)
        else:
            script_code, script_path, synth_bold_em = layer[0], layer[1], 0.0
        if not script_path:
            profile = SCRIPT_PROFILES.get(script_code, {})
            if "codePageBit" in profile:
                os2.ulCodePageRange1 |= 1 << int(profile["codePageBit"])
            continue

        profile = SCRIPT_PROFILES.get(script_code, DEFAULT_SCRIPT_PROFILES.get(script_code, DEFAULT_SCRIPT_PROFILES["ko"]))
        base_ratio = float(profile.get("heightRatio", HANGUL_RATIO))
        eff_ratio = compute_optical_ratio(font, base_ratio)
        h_glyph = profile.get("heightGlyph", "한")
        center_glyphs = profile.get("centerGlyphs") or [h_glyph]
        ranges = [tuple(r) for r in profile.get("unicodeRanges", [])]

        sf = TTFont(script_path)
        box = bounds(sf, h_glyph)
        if not box or (box[3] - box[1]) == 0:
            for alt in ("永", "漢", "中", "한", "あ"):
                box = bounds(sf, alt)
                if box and (box[3] - box[1]) > 0:
                    break
        if not box or (box[3] - box[1]) == 0:
            continue
        scale = cap_h * eff_ratio / (box[3] - box[1])
        broken = _broken_core_cps(sf, script_code, box)

        # Aspect-aware clamp for ultra-condensed fonts (e.g. WD-XL Lubrifont SC) so dense strokes never clog
        sf_cmap, sf_set, sf_hmtx = sf.getBestCmap(), sf.getGlyphSet(), sf["hmtx"]
        sb_x = synth_bold_em * upm
        if sb_x > 0 and ord(h_glyph) in sf_cmap:
            h_adv = sf_hmtx[sf_cmap[ord(h_glyph)]][0]
            h_aspect = h_adv / max(1.0, (box[3] - box[1]))
            if h_aspect < 0.92:
                sb_x *= max(0.50, h_aspect / 0.92)
        sb_y = sb_x * SYNTH_BOLD_Y_RATIO
        # Preserve exact visual height (Reg vs Bold) by compensating vertical embolden expansion
        if sb_y > 0 and cap_h * eff_ratio > sb_y:
            scale *= (cap_h * eff_ratio - sb_y) / (cap_h * eff_ratio)

        mids = []
        for cg in center_glyphs:
            cb = bounds(sf, cg)
            if cb:
                mids.append((cb[1] + cb[3]) / 2.0)
        script_mid = sum(mids) / len(mids) if mids else (box[1] + box[3]) / 2.0
        dy = cap_mid - scale * script_mid
        sb_adv_pad = round(sb_x * 0.85) if sb_x > 0 else 0

        def cp_priority(item):
            cp = item[0]
            if 0x3040 <= cp <= 0x31FF:
                return (0, cp)
            if 0xAC00 <= cp <= 0xD7A3:
                return (1, cp)
            if 0x3000 <= cp <= 0x303F or 0xFF00 <= cp <= 0xFFEF:
                return (2, cp)
            return (3, cp)

        added, done = {}, {}
        for cp, gname in sorted(sf_cmap.items(), key=cp_priority):
            if not any(a <= cp <= b for a, b in ranges):
                continue
            if cp in claimed_cps or cp in broken:
                continue
            is_core = _is_script_core_cp(cp, script_code)
            if cp in latin_cmap and not is_core:
                continue

            if gname not in done:
                rec = DecomposingRecordingPen(sf_set)
                sf_set[gname].draw(rec)
                raw_adv = sf_hmtx[gname][0] * scale
                pad = round(raw_adv * pad_frac) if (is_core and pad_frac > 0) else 0
                tx = (pad + sb_adv_pad) / 2.0

                if cp in latin_cmap and is_core:
                    target_name = latin_cmap[cp]
                else:
                    if len(order) >= MAX_TRUETYPE_GLYPHS - 32:
                        budget_truncated = True
                        continue
                    target_name = f"{script_code}_{cp:04X}"
                    if target_name in glyf.glyphs:
                        target_name = f"{script_code}_{cp:04X}_{len(order)}"
                    order.append(target_name)

                pen = TTGlyphPen(None)
                rec.replay(TransformPen(pen, (scale, 0, 0, scale, tx, dy)))
                glyph = pen.glyph()
                if sb_x > 0 and is_core:
                    _embolden_tt_glyph(glyph, sb_x, sb_y)
                glyf.glyphs[target_name] = glyph
                glyph.recalcBounds(glyf)
                hmtx.metrics[target_name] = (round(raw_adv) + pad + (sb_adv_pad if is_core else 0), getattr(glyph, "xMin", 0))
                done[gname] = target_name

            added[cp] = done[gname]
            claimed_cps.add(cp)

        font.setGlyphOrder(order)
        glyf.glyphOrder = order
        for sub in font["cmap"].tables:
            if sub.isUnicode() and sub.format != 14:
                sub.cmap.update(added)

        meta = script_meta.get(script_code) or {}
        if script_code == "zh" and meta.get("variant") in ("TC", "HK"):
            os2.ulCodePageRange1 |= 1 << int(profile.get("codePageBitTraditional", 20))
        elif "codePageBit" in profile:
            os2.ulCodePageRange1 |= 1 << int(profile["codePageBit"])

    os2.recalcUnicodeRanges(font)
    os2.ulCodePageRange1 |= 1 << 8  # Vietnamese

    for tag in ("DSIG", "hdmx", "VDMX", "LTSH", "STAT", "meta", "vhea", "vmtx", "VORG"):
        if tag in font:
            del font[tag]

    asc, desc = round(ASCENT * upm), round(DESCENT * upm)
    hhea = font["hhea"]
    hhea.ascent, hhea.descent, hhea.lineGap = asc, -desc, 0
    os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = asc, -desc, 0
    os2.usWinAscent, os2.usWinDescent = asc, desc
    os2.xAvgCharWidth = avg_width
    fit_tall_glyphs(font, asc, cap_y1, x_b[3] if x_b else cap_y1)
    fit_low_glyphs(font, desc)
    order = font.getGlyphOrder()
    font["post"].formatType = 3.0
    buf = io.BytesIO()
    font.save(buf)
    if budget_truncated:
        print(f"  [NOTE] Glyph budget cap ({MAX_TRUETYPE_GLYPHS}) reached; prioritized core glyphs cleanly.", flush=True)
    return buf.getvalue(), len(order)


def merge(latin_path, kr_path):
    """Backward-compatible helper for 2-font (Latin + Korean) merge."""
    layers = [("ko", kr_path)] if kr_path else []
    data, _ = merge_multi(latin_path, layers)
    return data


def rename(data, family, suffix, weight):
    font = TTFont(io.BytesIO(data))
    ribbi = suffix in ("", "Bold")
    sub = suffix or "Regular"
    full = f"{family} {suffix}".strip()
    ps = full.replace("SFSwitch", NEUTRAL_PS_PREFIX).replace(" ", "") or NEUTRAL_PS_PREFIX
    names = {
        1: family if ribbi else full[:31].rstrip(),
        2: sub if ribbi else "Regular",
        3: f"SystemFontSwitcher;{full}",
        4: full,
        5: "Version 4.200",
        6: ps,
    }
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


def _order_scripts(scripts_dict, han_priority="ja"):
    """Order script layers deterministically: ko -> primary Han (ja/zh) -> secondary Han -> others."""
    active = {k: v for k, v in (scripts_dict or {}).items() if v and v != "None"}
    ordered = []
    if "ko" in active:
        ordered.append(("ko", active["ko"]))
    han_order = ("zh", "ja") if han_priority == "zh" else ("ja", "zh")
    for h in han_order:
        if h in active:
            ordered.append((h, active[h]))
    for k, v in active.items():
        if k not in ("ko", "ja", "zh"):
            ordered.append((k, v))
    return ordered


def build_spec(combo_id, latin_family, scripts_dict, han_priority="ja"):
    """Build all 6 static .ttf weights + Variable.ttc for any (latin, scripts) specification."""
    ordered_scripts = _order_scripts(scripts_dict, han_priority)
    script_meta = {sc: get_script_entry(sc, sf) for sc, sf in ordered_scripts}

    # Pre-ensure on-demand Latin + script packs are downloaded before creating output dir or weight loop
    ensure_latin_downloaded(latin_family)
    latin_reg = src(latin_family, "Regular")
    if not os.path.exists(latin_reg):
        raise FileNotFoundError(f"Unknown or missing Latin font family '{latin_family}' (expected: {latin_reg})")

    for sc, sf in ordered_scripts:
        ensure_font_downloaded(sc, sf)
        sfolder = get_font_folder(sf, sc)
        if not any(os.path.exists(os.path.join(sfolder, f"{sf}-{w}.ttf")) for w in WEIGHT_CANDIDATES):
            raise ValueError(f"Unknown or missing script pack '{sc}:{sf}' (not found in catalog or fonts folder)")

    out = os.path.join(OUT, combo_id)
    os.makedirs(out, exist_ok=True)
    stamp = os.path.join(out, "engine.txt")
    if os.path.exists(stamp):
        os.remove(stamp)

    log = [f"[{combo_id}] Latin={latin_family} | Scripts={ordered_scripts or 'None (Latin Only)'} | HanPriority={han_priority}"]
    base = {}
    glyph_count = 0

    weight_order = [w for w in ("Regular", "Medium", "SemiBold", "Bold") if w in {v[0] for v in STATIC.values()}]
    medium_stems = {}
    medium_paths = {}
    # Korean packs with missing, blank or broken syllables (SUIT has 2,668 of 11,172) are completed from Noto Sans KR.
    ko_fallback_fam = None
    for sc, sf in ordered_scripts:
        if sc == "ko" and sf != "NotoSansKR":
            counts = [_count_hangul_syllables(src(sf, w, "ko")) for w in ("Regular", "Bold") if os.path.exists(src(sf, w, "ko"))]
            if counts and min(counts) < HANGUL_TOTAL:
                ko_fallback_fam = next((f for f in ("NotoSansKR", "WantedSans") if os.path.exists(src(f, "Regular", "ko"))), None)

    medium_latin_path = None
    for w in weight_order:
        lp = src(latin_family, w)
        if w == "Medium":
            medium_latin_path = lp
        latin_sb = 0.0
        if w in ("SemiBold", "Bold") and medium_latin_path and os.path.abspath(lp) == os.path.abspath(medium_latin_path):
            latin_sb = 0.020 if w == "SemiBold" else 0.032

        layers = []
        layer_notes = []
        for scode, sfam in ordered_scripts:
            min_gt = medium_stems.get(scode) if w == "Bold" else None
            pick = closest_script_weight(lp, sfam, scode, min_stem_gt=min_gt)
            if pick:
                picked_path, target_stem, measured_stem = pick
                if latin_sb > 0:
                    target_stem += latin_sb * 0.90
                if w == "Medium":
                    medium_stems[scode] = measured_stem
                    medium_paths[scode] = picked_path

                synth_em = 0.0
                if w in ("SemiBold", "Bold") and picked_path == medium_paths.get(scode):
                    delta = target_stem - measured_stem
                    if delta >= SYNTH_BOLD_MIN_DELTA_EM:
                        cap_em = SYNTH_BOLD_MAX_STRENGTH_EM * (0.65 if w == "SemiBold" else 1.0)
                        synth_em = min(cap_em, delta * 0.85)
                    elif w == "Bold" and delta > 0.004:
                        synth_em = min(0.020, max(0.014, delta * 0.85))

                layers.append((scode, picked_path, synth_em))
                sb_tag = f" +synthBold({synth_em:.3f}em)" if synth_em > 0 else ""
                layer_notes.append(f"{scode}:{os.path.basename(picked_path)} (stem={measured_stem:.4f}/{target_stem:.4f}em{sb_tag})")

                if scode == "ko" and ko_fallback_fam and ko_fallback_fam != sfam:
                    fb_pick = closest_script_weight(lp, ko_fallback_fam, "ko", min_stem_gt=min_gt)
                    if fb_pick:
                        layers.append(("ko", fb_pick[0], 0.0))
                        layer_notes.append(f"ko-fill:{os.path.basename(fb_pick[0])}")

        # The first layer that has a code point wins. Chinese/Japanese go first so 。、「」 keep their native shape and
        # position; Korean text uses ASCII punctuation and only needs its own Hangul.
        layers.sort(key=lambda layer: layer[0] == "ko")
        merged_bytes, gcount = merge_multi(lp, layers, script_meta=script_meta, latin_synth_bold_em=latin_sb, weight=w)
        base[w] = merged_bytes
        glyph_count = max(glyph_count, gcount)
        lat_tag = f" +latBold({latin_sb:.3f}em)" if latin_sb > 0 else ""
        log.append(f"  {os.path.basename(lp)}{lat_tag} + [{', '.join(layer_notes) or 'Latin-Only'}] -> {gcount}/{MAX_TRUETYPE_GLYPHS} glyphs")

    for name, (w, suffix, cls) in STATIC.items():
        rename(base[w], NEUTRAL_STATIC_FAMILY, suffix, cls).save(os.path.join(out, f"SFS-{combo_id}-{name}.ttf"))

    ttc = TTCollection()
    ttc.fonts = [
        rename(base[STATIC[n][0]], fam, STATIC[n][1], STATIC[n][2])
        for fam in VARIABLE_FAMILIES
        for n in ("Regular", "Semibold", "Bold")
    ]
    ttc.save(os.path.join(out, f"SFS-{combo_id}-Variable.ttc"), shareTables=True)
    with open(os.path.join(out, "engine.txt"), "w", encoding="ascii") as f:
        f.write(str(CATALOG.get("engineVersion", "")))   # lets the GUI rebuild mixes made by an older engine
    log.append(f"  [DONE] Output: {out} (Max glyphs: {glyph_count}/{MAX_TRUETYPE_GLYPHS})")
    return "\n".join(log)


def build(combo):
    preset = next((p for p in CATALOG.get("presets", []) if p["id"] == combo), None)
    if preset:
        return build_spec(combo, preset["latin"], preset.get("scripts", {}))
    latin, kr = COMBOS[combo]
    return build_spec(combo, latin, {"ko": kr} if kr else {})


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Modular Multi-Script Windows Font Merger (EN/VI + KO + JA + ZH)")
    parser.add_argument("presets", nargs="*", help="Preset IDs from catalog.json to build")
    parser.add_argument("--latin", help="Base Latin/VN font folder ID (e.g. Inter, IBMPlexSans)")
    parser.add_argument("--script", action="append", default=[], help="Optional script layer as code:FontId (e.g. ko:SUIT, ja:BIZUDPGothic, zh:NotoSansSC)")
    parser.add_argument("--han-priority", choices=("ja", "zh"), default="ja", help="Hanzi/Kanji priority when combining both Japanese and Chinese")
    parser.add_argument("--out-name", help="Output combo folder ID for custom mix")
    parser.add_argument("--download", action="append", default=[], help="Download on-demand font pack(s) as code:FontId without building")
    args = parser.parse_args()

    if args.download:
        for item in args.download:
            if ":" not in item:
                raise ValueError(f"Invalid --download format '{item}' (expected code:FontId)")
            sc, fid = item.split(":", 1)
            sc, fid = sc.strip(), fid.strip()
            if sc == "latin":
                if not get_latin_entry(fid):
                    raise ValueError(f"Unknown Latin font ID for --download: '{fid}'")
                ensure_latin_downloaded(fid)
            else:
                if not get_script_entry(sc, fid):
                    raise ValueError(f"Unknown script pack for --download: '{sc}:{fid}'")
                ensure_font_downloaded(sc, fid)
        return

    if args.latin:
        scripts = {}
        for s in args.script:
            if ":" in s:
                k, v = s.split(":", 1)
                if v and v != "None":
                    scripts[k.strip()] = v.strip()
        ordered = _order_scripts(scripts, args.han_priority)
        suffix = "_".join(f"{k}_{v}" for k, v in ordered) if ordered else "Only"
        combo_id = args.out_name or f"Custom_{args.latin}_{suffix}"
        print(build_spec(combo_id, args.latin, scripts, han_priority=args.han_priority), flush=True)
        return

    wanted = args.presets or list(COMBOS)
    with ProcessPoolExecutor(max_workers=min(4, len(wanted))) as ex:
        for line in ex.map(build, wanted):
            print(line, flush=True)


if __name__ == "__main__":
    main()
