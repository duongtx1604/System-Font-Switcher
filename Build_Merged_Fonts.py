"""
Build_Merged_Fonts.py (v3.0 Universal Multilingual Optical Engine + On-Demand Pack Manager)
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
import os
import sys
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


def ensure_font_downloaded(script_code, font_id):
    """Download on-demand Japanese/Chinese font pack from catalog.json and instantiate Variable TTFs if needed."""
    entry = get_script_entry(script_code, font_id)
    if not entry or not entry.get("folder"):
        return
    folder = os.path.join(ROOT, entry["folder"].replace("/", os.sep))
    preview = os.path.join(folder, entry.get("previewFile", f"{font_id}-Regular.ttf"))
    if os.path.exists(preview) and os.path.getsize(preview) > 20000:
        return

    dl = entry.get("download")
    if not dl or not dl.get("files"):
        return

    os.makedirs(folder, exist_ok=True)
    fmt = dl.get("format", "static")
    print(f"  [DOWNLOAD] Fetching {entry['name']} ({script_code}, {fmt})...", flush=True)

    if fmt == "variable":
        from fontTools.varLib import instancer
        _, url = next(iter(dl["files"].items()))
        var_bytes = _download_bytes(url)
        base_f = TTFont(io.BytesIO(var_bytes))
        axes = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in base_f["fvar"].axes}
        lo, _, hi = axes.get("wght", (100, 400, 900))
        for wname, wval in VAR_INST_WEIGHTS:
            wc = max(lo, min(hi, wval))
            f = TTFont(io.BytesIO(var_bytes))
            inst = instancer.instantiateVariableFont(
                f, {"wght": wc}, inplace=True, overlap=instancer.OverlapMode.KEEP_AND_SET_FLAGS
            )
            dst = os.path.join(folder, f"{font_id}-{wname}.ttf")
            inst.save(dst)
        print(f"  [CACHED] {font_id}: instantiated {len(VAR_INST_WEIGHTS)} static TTF weights", flush=True)
    else:
        for fname, url in dl["files"].items():
            dst = os.path.join(folder, fname)
            if not os.path.exists(dst) or os.path.getsize(dst) < 20000:
                data = _download_bytes(url)
                with open(dst, "wb") as out:
                    out.write(data)
                print(f"    Saved {fname} ({len(data)//1024} KB)", flush=True)

    # Fetch license into licenses/ if missing (kept lightweight)
    lic_url = dl.get("licenseUrl")
    if lic_url:
        os.makedirs(LIC_DIR, exist_ok=True)
        lic_dst = os.path.join(LIC_DIR, f"{font_id}-OFL.txt")
        if not os.path.exists(lic_dst):
            try:
                with open(lic_dst, "wb") as lf:
                    lf.write(_download_bytes(lic_url))
            except Exception:
                pass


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
        if min_stem_gt is not None and measured_stem > min_stem_gt + 0.005:
            if best_heavier is None or diff < best_heavier[0]:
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


def merge_multi(latin_path, script_layers, script_meta=None):
    """
    Merge base Latin/Vietnamese font with an ordered list of (script_code, script_ttf_path) layers.
    Enforces TrueType's 65,535 glyph budget and applies universal optical scaling, centering,
    and horizontal rhythm harmonization across KO / JA / ZH scripts.
    """
    font = TTFont(latin_path)
    upm = font["head"].unitsPerEm
    cap_b = bounds(font, "H")
    cap_y0 = cap_b[1] if cap_b else 0
    cap_y1 = cap_b[3] if cap_b else int(upm * 0.71)
    cap_h = cap_y1 - cap_y0
    cap_mid = (cap_y0 + cap_y1) / 2.0
    pad_frac = compute_sidebearing_pad_frac(font)

    latin_cmap = font.getBestCmap()
    glyf, hmtx = font["glyf"], font["hmtx"]
    order = list(font.getGlyphOrder())
    os2 = font["OS/2"]
    script_meta = script_meta or {}

    claimed_cps = set()
    budget_truncated = False

    for script_code, script_path in script_layers:
        if not script_path or os.path.abspath(script_path) == os.path.abspath(latin_path):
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

        mids = []
        for cg in center_glyphs:
            cb = bounds(sf, cg)
            if cb:
                mids.append((cb[1] + cb[3]) / 2.0)
        script_mid = sum(mids) / len(mids) if mids else (box[1] + box[3]) / 2.0
        dy = cap_mid - scale * script_mid

        sf_cmap, sf_set, sf_hmtx = sf.getBestCmap(), sf.getGlyphSet(), sf["hmtx"]

        # Prioritize Kana/Bopomofo/Hangul/Punctuation ahead of rare CJK ideographs if near 65,535 budget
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
            if cp in claimed_cps:
                continue
            is_core = _is_script_core_cp(cp, script_code)
            if cp in latin_cmap and not is_core:
                continue

            if gname not in done:
                raw_adv = sf_hmtx[gname][0] * scale
                pad = round(raw_adv * pad_frac) if (is_core and pad_frac > 0) else 0
                tx = pad / 2.0

                if cp in latin_cmap and is_core:
                    target_name = latin_cmap[cp]
                else:
                    if len(order) >= MAX_TRUETYPE_GLYPHS - 32:
                        budget_truncated = True
                        continue
                    target_name = f"{script_code}_{cp:04X}"
                    order.append(target_name)

                rec = DecomposingRecordingPen(sf_set)
                sf_set[gname].draw(rec)
                pen = TTGlyphPen(None)
                rec.replay(TransformPen(pen, (scale, 0, 0, scale, tx, dy)))
                glyph = pen.glyph()
                glyf.glyphs[target_name] = glyph
                glyph.recalcBounds(glyf)
                hmtx.metrics[target_name] = (round(raw_adv) + pad, getattr(glyph, "xMin", 0))
                done[gname] = target_name

            added[cp] = done[gname]
            claimed_cps.add(cp)

        font.setGlyphOrder(order)
        glyf.glyphOrder = order
        for sub in font["cmap"].tables:
            if sub.isUnicode() and sub.format != 14:
                sub.cmap.update(added)

        # Set Windows OS/2 codepage bit (supports zh Traditional bit 20 as well as Simplified bit 18)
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
        5: "Version 3.000",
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
    out = os.path.join(OUT, combo_id)
    os.makedirs(out, exist_ok=True)
    ordered_scripts = _order_scripts(scripts_dict, han_priority)
    script_meta = {sc: get_script_entry(sc, sf) for sc, sf in ordered_scripts}

    # Pre-ensure on-demand packs are downloaded before weight loop
    for sc, sf in ordered_scripts:
        ensure_font_downloaded(sc, sf)

    log = [f"[{combo_id}] Latin={latin_family} | Scripts={ordered_scripts or 'None (Latin Only)'} | HanPriority={han_priority}"]
    base = {}
    glyph_count = 0

    weight_order = [w for w in ("Regular", "Medium", "SemiBold", "Bold") if w in {v[0] for v in STATIC.values()}]
    medium_stems = {}
    for w in weight_order:
        lp = src(latin_family, w)
        layers = []
        layer_notes = []
        for scode, sfam in ordered_scripts:
            min_gt = medium_stems.get(scode) if w == "Bold" else None
            pick = closest_script_weight(lp, sfam, scode, min_stem_gt=min_gt)
            if pick:
                if w == "Medium":
                    medium_stems[scode] = pick[2]
                layers.append((scode, pick[0]))
                layer_notes.append(f"{scode}:{os.path.basename(pick[0])} (stem={pick[2]:.4f}/{pick[1]:.4f}em)")
        merged_bytes, gcount = merge_multi(lp, layers, script_meta=script_meta)
        base[w] = merged_bytes
        glyph_count = max(glyph_count, gcount)
        log.append(f"  {os.path.basename(lp)} + [{', '.join(layer_notes) or 'Latin-Only'}] -> {gcount}/{MAX_TRUETYPE_GLYPHS} glyphs")

    for name, (w, suffix, cls) in STATIC.items():
        rename(base[w], NEUTRAL_STATIC_FAMILY, suffix, cls).save(os.path.join(out, f"SFS-{combo_id}-{name}.ttf"))

    ttc = TTCollection()
    ttc.fonts = [
        rename(base[STATIC[n][0]], fam, STATIC[n][1], STATIC[n][2])
        for fam in VARIABLE_FAMILIES
        for n in ("Regular", "Semibold", "Bold")
    ]
    ttc.save(os.path.join(out, f"SFS-{combo_id}-Variable.ttc"), shareTables=True)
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
            if ":" in item:
                sc, fid = item.split(":", 1)
                ensure_font_downloaded(sc.strip(), fid.strip())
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
