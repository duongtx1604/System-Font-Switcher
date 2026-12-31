"""
Build_Merged_Fonts.py (v2.0 Modular Multi-Script Engine)
Merges a base Latin/Vietnamese font with 0, 1, or more optional script packs (Korean, Japanese,
Chinese, Thai, ...) into unified TrueType (.ttf) + Variable (.ttc) files using neutral internal
family names ("SFSwitch") renamed to "Segoe UI" only at install time.

Usage:
    # Build all presets defined in catalog.json (or specific preset IDs):
    python Build_Merged_Fonts.py [InterSUIT ...]

    # Build a custom modular combination (Latin-Only or Latin + optional script packs):
    python Build_Merged_Fonts.py --latin Lexend --script ko:WantedSans --out-name Custom_Lexend_WantedSans
    python Build_Merged_Fonts.py --latin PlusJakartaSans --out-name Custom_PlusJakartaSans_Only
"""
import argparse
import io
import json
import os
import sys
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
CATALOG_PATH = os.path.join(BASE_DIR, "catalog.json")

# Core typographic invariants (preserved for backward compatibility & regression tests)
HANGUL_RATIO = 1.30
HANGUL_STEM = 0.90
ASCENT, DESCENT = 1.079, 0.251
MAX_TRUETYPE_GLYPHS = 65535

# Default script profiles (overridden/extended by catalog.json)
DEFAULT_SCRIPT_PROFILES = {
    "ko": {
        "heightRatio": HANGUL_RATIO,
        "stemFactor": HANGUL_STEM,
        "heightGlyph": "한",
        "stemGlyph": "ㅣ",
        "codePageBit": 19,
        "unicodeRanges": [(0x3000, 0x303F), (0x3130, 0x318F), (0x3200, 0x33FF), (0xAC00, 0xD7A3), (0xFF00, 0xFFEF)],
    }
}

# Neutral release names (same byte length as "Segoe UI" / "SegoeUI" for safe install-time rename)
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
    return {"scriptProfiles": DEFAULT_SCRIPT_PROFILES, "presets": []}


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


def bounds(font, ch):
    gs = font.getGlyphSet()
    pen = BoundsPen(gs)
    cmap = font.getBestCmap()
    if ord(ch) not in cmap:
        return None
    gs[cmap[ord(ch)]].draw(pen)
    return pen.bounds


def src(family, weight):
    p = os.path.join(ROOT, family, f"{family}-{weight}.ttf")
    if os.path.exists(p):
        return p
    # Fallback to Regular if specific weight is unavailable in a third-party pack
    reg = os.path.join(ROOT, family, f"{family}-Regular.ttf")
    return reg if os.path.exists(reg) else p


def closest_script_weight(latin_path, script_family, script_code="ko"):
    """Select the script font weight whose stroke width matches the Latin 'T' stem after scaling."""
    if not script_family or script_family == "None":
        return None
    profile = SCRIPT_PROFILES.get(script_code, DEFAULT_SCRIPT_PROFILES["ko"])
    h_ratio = float(profile.get("heightRatio", HANGUL_RATIO))
    stem_factor = float(profile.get("stemFactor", HANGUL_STEM))
    h_glyph = profile.get("heightGlyph", "한")
    s_glyph = profile.get("stemGlyph", "ㅣ")

    latin = TTFont(latin_path)
    lu = latin["head"].unitsPerEm
    cap_b = bounds(latin, "H")
    cap = cap_b[3] if cap_b else int(lu * 0.71)
    t_cmap = latin.getBestCmap().get(ord("T"))
    pts = latin["glyf"][t_cmap].getCoordinates(latin["glyf"])[0]
    foot = [x for x, y in pts if y == 0]
    stem = (max(foot) - min(foot)) / lu * stem_factor if foot else 0.085

    best = None
    for w in ("Regular", "Medium", "SemiBold", "Bold", "ExtraBold"):
        path = os.path.join(ROOT, script_family, f"{script_family}-{w}.ttf")
        if not os.path.exists(path):
            continue
        sf = TTFont(path)
        box = bounds(sf, h_glyph)
        sb = bounds(sf, s_glyph)
        if not box or not sb or (box[3] - box[1]) == 0:
            continue
        s = (cap / lu) * h_ratio / (box[3] - box[1])
        measured_stem = (sb[2] - sb[0]) * s
        diff = abs(measured_stem - stem)
        if best is None or diff < best[0]:
            best = (diff, path, measured_stem)
    return (best[1], stem, best[2]) if best else None


def closest_kr_weight(latin_path, kr_family):
    """Backward-compatible alias for Korean stem-weight matching."""
    return closest_script_weight(latin_path, kr_family, "ko")


def merge_multi(latin_path, script_layers):
    """
    Merge base Latin/Vietnamese font with an ordered list of (script_code, script_ttf_path) layers.
    Enforces TrueType's 65,535 glyph budget and applies per-script optical scaling + centering.
    """
    font = TTFont(latin_path)
    upm = font["head"].unitsPerEm
    cap_b = bounds(font, "H")
    cap = cap_b[3] if cap_b else int(upm * 0.71)
    latin_cmap = font.getBestCmap()
    glyf, hmtx = font["glyf"], font["hmtx"]
    order = list(font.getGlyphOrder())
    os2 = font["OS/2"]

    claimed_cps = set()
    for script_code, script_path in script_layers:
        if not script_path or os.path.abspath(script_path) == os.path.abspath(latin_path):
            # Same unified font (e.g. Pretendard GOV) already includes script glyphs
            profile = SCRIPT_PROFILES.get(script_code, {})
            if "codePageBit" in profile:
                os2.ulCodePageRange1 |= 1 << int(profile["codePageBit"])
            continue

        profile = SCRIPT_PROFILES.get(script_code, DEFAULT_SCRIPT_PROFILES["ko"])
        h_ratio = float(profile.get("heightRatio", HANGUL_RATIO))
        h_glyph = profile.get("heightGlyph", "한")
        ranges = [tuple(r) for r in profile.get("unicodeRanges", [])]

        sf = TTFont(script_path)
        box = bounds(sf, h_glyph)
        if not box or (box[3] - box[1]) == 0:
            continue
        scale = cap * h_ratio / (box[3] - box[1])
        dy = cap / 2 - scale * (box[1] + box[3]) / 2

        sf_cmap, sf_set, sf_hmtx = sf.getBestCmap(), sf.getGlyphSet(), sf["hmtx"]
        added, done = {}, {}
        for cp, gname in sorted(sf_cmap.items()):
            if not any(a <= cp <= b for a, b in ranges):
                continue
            # Higher-priority layer already claimed this codepoint (Han Unification safety)
            if cp in claimed_cps:
                continue
            # Preserve Latin punctuation unless explicitly Hangul Jamo/Syllables
            if cp in latin_cmap and not (0xAC00 <= cp <= 0xD7A3 or 0x3130 <= cp <= 0x318F):
                continue
            if gname not in done:
                if len(order) >= MAX_TRUETYPE_GLYPHS - 16:
                    raise RuntimeError(
                        f"Glyph budget exceeded ({len(order)} >= {MAX_TRUETYPE_GLYPHS}) while merging {script_code}"
                    )
                rec = DecomposingRecordingPen(sf_set)
                sf_set[gname].draw(rec)
                pen = TTGlyphPen(None)
                rec.replay(TransformPen(pen, (scale, 0, 0, scale, 0, dy)))
                new = f"{script_code}_{cp:04X}"
                glyph = pen.glyph()
                glyf.glyphs[new] = glyph
                glyph.recalcBounds(glyf)
                hmtx.metrics[new] = (round(sf_hmtx[gname][0] * scale), getattr(glyph, "xMin", 0))
                order.append(new)
                done[gname] = new
            added[cp] = done[gname]
            claimed_cps.add(cp)

        font.setGlyphOrder(order)
        glyf.glyphOrder = order
        for sub in font["cmap"].tables:
            if sub.isUnicode() and sub.format != 14:
                sub.cmap.update(added)
        if "codePageBit" in profile:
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
        5: "Version 2.000",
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


def build_spec(combo_id, latin_family, scripts_dict):
    """Build all 6 static .ttf weights + Variable.ttc for any (latin, scripts) specification."""
    out = os.path.join(OUT, combo_id)
    os.makedirs(out, exist_ok=True)
    log, base = [f"[{combo_id}] Latin={latin_family} | Scripts={scripts_dict or 'None (Latin Only)'}"], {}
    glyph_count = 0

    for w in sorted({v[0] for v in STATIC.values()}):
        lp = src(latin_family, w)
        layers = []
        layer_notes = []
        for scode, sfam in (scripts_dict or {}).items():
            if not sfam or sfam == "None":
                continue
            pick = closest_script_weight(lp, sfam, scode)
            if pick:
                layers.append((scode, pick[0]))
                layer_notes.append(f"{scode}:{os.path.basename(pick[0])} (stem={pick[2]:.4f}/{pick[1]:.4f}em)")
        merged_bytes, gcount = merge_multi(lp, layers)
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
    parser = argparse.ArgumentParser(description="Modular Multi-Script Windows Font Merger")
    parser.add_argument("presets", nargs="*", help="Preset IDs from catalog.json to build")
    parser.add_argument("--latin", help="Base Latin/VN font folder ID (e.g. Inter, Lexend)")
    parser.add_argument("--script", action="append", default=[], help="Optional script layer as code:FontId (e.g. ko:SUIT)")
    parser.add_argument("--out-name", help="Output combo folder ID for custom mix")
    args = parser.parse_args()

    if args.latin:
        scripts = {}
        for s in args.script:
            if ":" in s:
                k, v = s.split(":", 1)
                if v and v != "None":
                    scripts[k.strip()] = v.strip()
        suffix = "_".join(f"{k}_{v}" for k, v in scripts.items()) if scripts else "Only"
        combo_id = args.out_name or f"Custom_{args.latin}_{suffix}"
        print(build_spec(combo_id, args.latin, scripts), flush=True)
        return

    wanted = args.presets or list(COMBOS)
    with ProcessPoolExecutor(max_workers=min(4, len(wanted))) as ex:
        for line in ex.map(build, wanted):
            print(line, flush=True)


if __name__ == "__main__":
    main()
