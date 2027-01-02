#!/usr/bin/env python3
"""
Build previews.dat: outlines of a few demo characters for every font in catalog.json, so the GUI can show any mix
before its fonts are downloaded. Only needed after the catalog or the merge engine changes:

    uv run --with fonttools python Build_Previews.py      (downloads every on-demand pack once)

The outlines come from the real merge engine (run on tiny subsets), so size, weight and baseline match a real build.
Format (gzip, UTF-8, tab separated): "@latin id capHeight capMiddle ratio" or "@ko|ja|zh id demoText", then one line
per glyph: weight (r/b), character, advance, path. Latin glyphs use 1000 units/em; script glyphs are normalised to
cap height x ratio = 1000 with the vertical middle at 0.
"""
import gzip
import os
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

from fontTools import subset
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

import Build_Merged_Fonts as B

LATIN = "".join(map(chr, range(0x20, 0x7F))) + "—·€₫₩" + (
    "ÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚÝàáâãèéêìíòóôõùúýĂăĐđĨĩŨũƠơƯư" + "".join(map(chr, range(0x1EA0, 0x1EFA))))
TEXT = {
    "ko": "새 폴더 만들기 | 수정된 날짜 | 유형 | 크기 — 2026년 8월 15일 오후 2:30 · 한국어 글꼴 설정, 맑은 다람쥐 읽기",
    "ja": "日本語 新しいフォルダー | 更新日時 | 種類 | サイズ — 漢字 ひらがな カタカナ 設定 東京",
    "SC": "中文 新建文件夹 | 修改日期 | 类型 | 大小 — 系统设置 网络 字体 清晰",
    "TC": "中文 新增資料夾 | 修改日期 | 類型 | 大小 — 系統設定 網路 字體 清晰",
}
ANCHORS = "한가글ㅣ漢永中字あア丨川十木丰"   # measured by the engine
REF = "Inter"


class PathPen(BasePen):
    """Compact relative path in WPF mini-language, y pointing down."""

    def __init__(self, glyphs, k, dy):
        super().__init__(glyphs)
        self.k, self.dy, self.out, self.at = k, dy, [], (0, 0)

    def _pt(self, p):
        return round(p[0] * self.k), round((self.dy - p[1]) * self.k)

    def _rel(self, *pts):
        x, y = self.at
        q = [self._pt(p) for p in pts]
        self.at = q[-1]
        return " ".join(f"{a - x} {b - y}" for a, b in q).replace(" -", "-")

    def _moveTo(self, p):
        self.at = self._pt(p)
        self.out.append("M%d %d" % self.at)

    def _lineTo(self, p):
        self.out.append("l" + self._rel(p))

    def _qCurveToOne(self, c, p):
        self.out.append("q" + self._rel(c, p))

    def _curveToOne(self, a, b, p):
        self.out.append("c" + self._rel(a, b, p))

    def _closePath(self):
        self.out.append("z")

    _endPath = _closePath


def demo_text(code, entry):
    return TEXT[code] if code != "zh" else TEXT["SC" if entry.get("variant") == "SC" else "TC"]


def make_subset(job):
    source, target, chars = job
    opt = subset.Options(hinting=False, layout_features=[], notdef_outline=True, glyph_names=False)
    font = TTFont(source)
    s = subset.Subsetter(opt)
    s.populate(text=chars)
    s.subset(font)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    font.save(target)


def dump(job):
    root, code, entry = job
    B.ROOT, B.OUT = root, os.path.join(root, "out")
    B.ensure_latin_downloaded = B.ensure_font_downloaded = lambda *_: None   # subsets look like broken downloads
    fid = entry["id"]
    name = f"{code}_{fid}"
    B.build_spec(name, fid if code == "latin" else REF, {} if code == "latin" else {code: fid})
    lines = []
    for key, style in (("r", "Regular"), ("b", "Bold")):
        font = TTFont(os.path.join(B.OUT, name, f"SFS-{name}-{style}.ttf"))
        upm, glyphs, cmap = font["head"].unitsPerEm, font.getGlyphSet(), font.getBestCmap()
        cap, ratio = B.bounds(font, "H"), B.compute_optical_ratio(font, 1.0)
        mid, height = (cap[1] + cap[3]) / 2, cap[3] - cap[1]
        if code == "latin":
            chars, k, dy = LATIN, 1000 / upm, 0
            if key == "r":
                lines.append(f"@latin\t{fid}\t{height * k:.0f}\t{mid * k:.0f}\t{ratio:.4f}")
        else:
            text = demo_text(code, entry)
            chars, k, dy = sorted({c for c in text if ord(c) > 0x2FFF}), 1000 / (height * ratio), mid
            if key == "r":
                lines.append(f"@{code}\t{fid}\t{text}")
        for c in chars:
            if ord(c) not in cmap:
                raise ValueError(f"{code}:{fid} has no '{c}'")
            gname = cmap[ord(c)]
            pen = PathPen(glyphs, k, dy)
            glyphs[gname].draw(pen)
            if not pen.out and c != " ":
                raise ValueError(f"{code}:{fid} draws nothing for '{c}'")
            lines.append(f"{key}\t{c}\t{font['hmtx'][gname][0] * k:.0f}\t{''.join(pen.out)}")
    return lines


def main():
    entries = [("latin", e) for e in B.CATALOG["latinFonts"]]
    entries += [(c, e) for c, pack in B.CATALOG["scriptPacks"].items() for e in pack if e["id"] != "None"]
    for code, e in entries:
        if code == "latin":
            B.ensure_latin_downloaded(e["id"])
        else:
            B.ensure_font_downloaded(code, e["id"])
    workers = max(1, min(6, (os.cpu_count() or 2) // 2))
    with tempfile.TemporaryDirectory() as tmp, ProcessPoolExecutor(workers) as pool:
        wanted = {}
        for code, e in entries:      # one folder can serve both Latin and Korean (Pretendard GOV)
            chars = LATIN if code == "latin" else demo_text(code, e) + ANCHORS + "H"
            wanted.setdefault(e["folder"], set()).update(chars)
        jobs = []
        for folder, chars in wanted.items():
            path = os.path.join(B.ROOT, *folder.split("/"))
            jobs += [(os.path.join(path, f), os.path.join(tmp, *folder.split("/"), f), "".join(sorted(chars)))
                     for f in os.listdir(path) if f.endswith(".ttf")]
        list(pool.map(make_subset, jobs))
        blocks = list(pool.map(dump, [(tmp, c, e) for c, e in entries]))
    data = "\n".join(line for block in blocks for line in block).encode("utf-8")
    target = os.path.join(B.BASE_DIR, "previews.dat")
    with open(target, "wb") as f:
        f.write(gzip.compress(data, 9, mtime=0))
    print(f"{len(blocks)} fonts, {len(data) / 1e6:.1f} MB text -> {os.path.getsize(target) / 1e6:.2f} MB")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
