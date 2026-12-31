"""
Build_Merged_Fonts.py (v2.1 Universal Optical Matching Multi-Script Engine)
Merges ANY base Latin/Vietnamese font with 0, 1, or more optional script packs (Korean, Japanese,
Chinese, Thai, ...) into unified TrueType (.ttf) + Variable (.ttc) files using neutral internal
family names ("SFSwitch") renamed to "Segoe UI" only at install time.

Universal Cross-Font Matching Pipeline:
  1. Exact Horizontal Ray-Intersection Stem Measurement: decomposes TrueType/quadratic/cubic contours
     and casts horizontal rays across Latin 'T' and script stem glyphs (e.g. Hangul 'ㅣ') to pick the
     visually matching stroke weight across any font family — even rounded or slab-serif designs.
  2. Blended CapHeight + xHeight Optical Scaling: harmonizes script height with both uppercase 'H'
     and lowercase 'x' while keeping H/한 strictly inside the balanced 1.27x-1.33x optical window.
  3. Multi-Glyph Vertical Midline Centering: aligns the average optical center of script anchor
     glyphs ('한', '가', '글') to the exact Latin cap-height midpoint (<= 1px error at 13px GDI).
  4. Proportional Horizontal Rhythm: adds subtle symmetric sidebearing breathing room when pairing
     wide airy Latin fonts (e.g. Lexend, Open Sans, Noto Sans) with compact Hangul packs.
  5. In-Place Script Override & 65,535 Glyph Budget Guard: safely replaces built-in Hangul (e.g.
     Pretendard GOV + custom Korean pack) without bloating the glyph table.

Usage:
    # Build all presets defined in catalog.json (or specific preset IDs):
    python Build_Merged_Fonts.py [InterSUIT ...]

    # Build any custom modular combination (Latin-Only or Latin + optional script packs):
    python Build_Merged_Fonts.py --latin IBMPlexSans --script ko:LINESeedKR --out-name Custom_IBMPlexSans_ko_LINESeedKR
    python Build_Merged_Fonts.py --latin Manrope --out-name Custom_Manrope_Only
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

# Candidate weights scanned in order when auto-matching stroke density across diverse font packs
WEIGHT_CANDIDATES = ("Thin", "Light", "Regular", "Medium", "SemiBold", "Bold", "ExtraBold", "Black")

# Default script profiles (overridden/extended by catalog.json)
DEFAULT_SCRIPT_PROFILES = {
    "ko": {
        "heightRatio": HANGUL_RATIO,
        "stemFactor": HANGUL_STEM,
        "heightGlyph": "한",
        "centerGlyphs": ["한", "한", "가", "글"],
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


def src(family, weight):
    p = os.path.join(ROOT, family, f"{family}-{weight}.ttf")
    if os.path.exists(p):
        return p
    # Graceful fallback chain if a third-party family omits an intermediate weight
    fallbacks = {
        "Medium": ("Regular", "SemiBold", "Bold"),
        "SemiBold": ("Bold", "Medium", "Regular"),
        "Light": ("Regular", "Thin"),
        "Bold": ("ExtraBold", "SemiBold", "Regular"),
    }
    for fb in fallbacks.get(weight, ("Regular",)):
        fp = os.path.join(ROOT, family, f"{family}-{fb}.ttf")
        if os.path.exists(fp):
            return fp
    return p


def closest_script_weight(latin_path, script_family, script_code="ko", min_stem_gt=None):
    """Select the script font weight whose scaled vertical stem best matches Latin 'T' stem."""
    if not script_family or script_family == "None":
        return None
    profile = SCRIPT_PROFILES.get(script_code, DEFAULT_SCRIPT_PROFILES["ko"])
    base_ratio = float(profile.get("heightRatio", HANGUL_RATIO))
    stem_factor = float(profile.get("stemFactor", HANGUL_STEM))
    h_glyph = profile.get("heightGlyph", "한")
    s_glyph = profile.get("stemGlyph", "ㅣ")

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
        path = os.path.join(ROOT, script_family, f"{script_family}-{w}.ttf")
        if not os.path.exists(path):
            continue
        sf = TTFont(path)
        su = sf["head"].unitsPerEm
        box = bounds(sf, h_glyph)
        if not box or (box[3] - box[1]) == 0:
            continue
        s_stem_em = measure_stem_em(sf, s_glyph, (0.40, 0.50, 0.60))
        if s_stem_em is None:
            sb = bounds(sf, s_glyph)
            if not sb:
                continue
            s_stem_em = (sb[2] - sb[0]) / su
        scale_em = ((cap_h / lu) * eff_ratio) / ((box[3] - box[1]) / su)
        measured_stem = s_stem_em * scale_em
        diff = abs(measured_stem - target_stem)
        cand = (diff, path, measured_stem)
        if best is None or diff < best[0]:
            best = cand
        if min_stem_gt is not None and measured_stem > min_stem_gt + 0.005:
            if best_heavier is None or diff < best_heavier[0]:
                best_heavier = cand
    # Bold-contrast guard: ensure Bold weight is visibly heavier than Regular when a heavier weight is close
    if best_heavier is not None and best_heavier[0] <= 0.045:
        chosen = best_heavier
    else:
        chosen = best
    return (chosen[1], target_stem, chosen[2]) if chosen else None


def closest_kr_weight(latin_path, kr_family):
    """Backward-compatible alias for Korean stem-weight matching."""
    return closest_script_weight(latin_path, kr_family, "ko")


def merge_multi(latin_path, script_layers):
    """
    Merge base Latin/Vietnamese font with an ordered list of (script_code, script_ttf_path) layers.
    Enforces TrueType's 65,535 glyph budget and applies universal optical scaling, centering,
    and horizontal rhythm harmonization.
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

    claimed_cps = set()
    for script_code, script_path in script_layers:
        if not script_path or os.path.abspath(script_path) == os.path.abspath(latin_path):
            # Same unified font (e.g. Pretendard GOV) already includes script glyphs
            profile = SCRIPT_PROFILES.get(script_code, {})
            if "codePageBit" in profile:
                os2.ulCodePageRange1 |= 1 << int(profile["codePageBit"])
            continue

        profile = SCRIPT_PROFILES.get(script_code, DEFAULT_SCRIPT_PROFILES["ko"])
        base_ratio = float(profile.get("heightRatio", HANGUL_RATIO))
        eff_ratio = compute_optical_ratio(font, base_ratio)
        h_glyph = profile.get("heightGlyph", "한")
        center_glyphs = profile.get("centerGlyphs", ["한", "한", "가", "글"] if script_code == "ko" else [h_glyph])
        ranges = [tuple(r) for r in profile.get("unicodeRanges", [])]

        sf = TTFont(script_path)
        box = bounds(sf, h_glyph)
        if not box or (box[3] - box[1]) == 0:
            continue
        scale = cap_h * eff_ratio / (box[3] - box[1])

        # Multi-glyph optical center alignment to Latin cap midpoint
        mids = []
        for cg in center_glyphs:
            cb = bounds(sf, cg)
            if cb:
                mids.append((cb[1] + cb[3]) / 2.0)
        script_mid = sum(mids) / len(mids) if mids else (box[1] + box[3]) / 2.0
        dy = cap_mid - scale * script_mid

        sf_cmap, sf_set, sf_hmtx = sf.getBestCmap(), sf.getGlyphSet(), sf["hmtx"]
        added, done = {}, {}
        for cp, gname in sorted(sf_cmap.items()):
            if not any(a <= cp <= b for a, b in ranges):
                continue
            # Higher-priority layer already claimed this codepoint (Han Unification safety)
            if cp in claimed_cps:
                continue
            is_hangul = (0xAC00 <= cp <= 0xD7A3) or (0x3130 <= cp <= 0x318F)
            # Preserve Latin punctuation unless explicitly overriding Hangul Jamo/Syllables
            if cp in latin_cmap and not is_hangul:
                continue

            if gname not in done:
                raw_adv = sf_hmtx[gname][0] * scale
                pad = round(raw_adv * pad_frac) if (is_hangul and pad_frac > 0) else 0
                tx = pad / 2.0

                rec = DecomposingRecordingPen(sf_set)
                sf_set[gname].draw(rec)
                pen = TTGlyphPen(None)
                rec.replay(TransformPen(pen, (scale, 0, 0, scale, tx, dy)))
                glyph = pen.glyph()

                # Reuse existing glyph slot when overriding Hangul in a unified base font (e.g. PretendardGOV)
                if cp in latin_cmap and is_hangul:
                    target_name = latin_cmap[cp]
                else:
                    if len(order) >= MAX_TRUETYPE_GLYPHS - 16:
                        raise RuntimeError(
                            f"Glyph budget exceeded ({len(order)} >= {MAX_TRUETYPE_GLYPHS}) while merging {script_code}"
                        )
                    target_name = f"{script_code}_{cp:04X}"
                    order.append(target_name)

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
        5: "Version 2.100",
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

    weight_order = [w for w in ("Regular", "Medium", "SemiBold", "Bold") if w in {v[0] for v in STATIC.values()}]
    medium_stems = {}
    for w in weight_order:
        lp = src(latin_family, w)
        layers = []
        layer_notes = []
        for scode, sfam in (scripts_dict or {}).items():
            if not sfam or sfam == "None":
                continue
            min_gt = medium_stems.get(scode) if w == "Bold" else None
            pick = closest_script_weight(lp, sfam, scode, min_stem_gt=min_gt)
            if pick:
                if w == "Medium":
                    medium_stems[scode] = pick[2]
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
    parser.add_argument("--latin", help="Base Latin/VN font folder ID (e.g. Inter, IBMPlexSans)")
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
