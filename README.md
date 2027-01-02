<div align="center">

# System Font Switcher for Windows 10/11

**Make Windows system fonts sharper, cleaner, and easier on the eyes — with unified English, Vietnamese, Korean, Japanese, and Chinese typography.**
79 Open-Source Families (30 Latin/VN · 22 Korean · 14 Japanese · 13 Chinese SC/TC) · Native Desktop GUI · Zero DLL Injection · 100% Reversible

[![Latest release](https://img.shields.io/github/v/release/duongtx1604/System-Font-Switcher?sort=semver&label=download)](https://github.com/duongtx1604/System-Font-Switcher/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/duongtx1604/System-Font-Switcher/total)](https://github.com/duongtx1604/System-Font-Switcher/releases)
![Windows 10/11](https://img.shields.io/badge/Windows-10%20%2F%2011-0078d4)
![Zero DLL Injection](https://img.shields.io/badge/DLL%20injection-none-success)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[**⬇ Download the portable zip**](https://github.com/duongtx1604/System-Font-Switcher/releases/latest) · [All releases](https://github.com/duongtx1604/System-Font-Switcher/releases) · [Tiếng Việt](README.vi.md)

</div>

---

## Desktop GUI v4.3 — 12 Quick Presets & 79 Open-Source Font Families

Launch **`SystemFontSwitcher.exe`** (a lightweight **~70 KB** native .NET 4.8 WPF app — zero runtime install on Windows 10/11, Dark & Light themes) or the **English-default CLI (`Switch_System_Font.bat`)** to apply **12 pre-built Quick Presets** in one click (covering Sharp UI, Pro Tech, Cute Rounded, Soft Cozy, Japanese UD, and Chinese Cute), or freely mix **79 open-source font families** (**30 Latin/VN · 22 Korean · 14 Japanese · 13 Chinese SC/TC**) — all optically matched in height, stroke density, and baseline! **See any font before downloading it:** every family has a built-in demo, in the font lists and in the preview panel. On-demand packs download automatically from official upstream Google Fonts / GitHub sources so the repository stays lean and fast.

![Custom Mix showing a demo of four fonts that are not downloaded yet](docs/gui-demo.png)

<details>
<summary><strong>View Quick Presets GUI screenshot</strong></summary>

![System Font Switcher Quick Presets GUI with Live DirectWrite Preview](docs/gui-presets.png)

</details>

---

## Real Windows GDI Proof: Every Language & Style Stays Matched

### All 12 Quick Presets, drawn by Windows GDI

![All 12 v4.2 Quick Presets drawn by Windows GDI at 13 px and 20 px, Regular and Bold](docs/presets-v42.png)

### Single-Weight Fonts & Missing Glyphs

For the few families with one weight (`Gowun Dodum`, `Kosugi Maru`, `LXGW Neo XiHei`, `LXGW Marker Gothic`), the builder draws `SemiBold`/`Bold` with height-compensated contour emboldening. Missing, blank or broken Hangul is completed to **11,172 real syllables** from `Noto Sans KR`, and symbols the Latin font lacks (`₩ → ■ ▲ ≠`, Greek, Cyrillic) come from `Inter` and `Noto Sans`.

### Visual Comparison: Before & After

![Before and after comparison showing balanced English, Korean, and Vietnamese typography on Windows](docs/before-after.png)

---

## Why System Font Switcher?

Windows 10 and Windows 11 ship with legacy UI font defaults (`Segoe UI` + `Malgun Gothic` + `Yu Gothic UI` + `Microsoft YaHei`) that often look cramped, mismatched across scripts, or blurry—especially on **1080p monitors at 100% scaling (96 DPI)** and in **Dark Mode**.

- **79 Interface-Grade Typefaces:** Mix freely across **30 Latin/VN** + **22 Korean** + **14 Japanese** + **13 Chinese (6 SC + 7 TC/HK)**: neo-grotesque, geometric, humanist, technical, universal design, rounded, semi-Kai and a few screen serifs.
- **Single-Script & Multi-Script Merging:** Build pure Latin, `Latin + KO`, `Latin + JA`, `Latin + ZH`, or **multi-script combos** like `IBM Plex Sans + KR + JP` (19,591 / 65,535 glyphs) with configurable **Hanzi/Kanji Priority (`JP > ZH` or `ZH > JP`)** and automatic TrueType `65,535` glyph-budget protection.
- **Zero DLL Injection & 0 MB Background RAM:** Unlike hook-based renderers (`MacType`, `Windhawk`, `FontMod`), this tool runs no resident service and injects no DLLs. Safe for corporate/work laptops running enterprise EDR/DLP/DRM suites (ESET, Fasoo, MarkAny) and industrial Win32/WPF software.
- **Measured on Live Windows, Not Just Claimed:** Includes an automated **25-case verification & live GDI pixel-measurement suite** (`Test_Font_Switcher.ps1`) verifying Vietnamese/Korean/Japanese glyph coverage, OFL licenses, protected Windows 11 icons, live OS rendering, Optical Synthetic Bold, and on-the-fly Custom Mix GDI balance.

| Metric (Measured on Windows 11, 1080p @ 100%) | Naive Registry Swap | System Font Switcher v4.2 |
| :--- | :---: | :---: |
| **CJK / Latin Cap-Height Ratio (`한/漢/永 ÷ H`)** | ~1.06–1.18x (visibly shrunk) | **1.28–1.33x** across KO, JA & ZH mixes |
| **Vertical Baseline Alignment Error (`13 px` GDI)** | 2–3 px off-center | **≤ 0.5–1 px** |
| **Background RAM / Resident Process** | 0 MB | **0 MB** |
| **DLL Injection / EDR-DRM Conflicts** | None | **None (100% native Windows)** |
| **Windows 11 Icons & Emoji (`Segoe Fluent Icons`)** | Often broken if misconfigured | **100% untouched & verified** |
| **Notepad / Store App Korean (`Malgun Gothic`)** | Can show `▯▯▯` boxes | **100% preserved & verified** |
| **One-Click Full Rollback** | Manual | **Built-in (`Restore Default` / `[R]`)** |

---

## Modular Font Catalog (**79 Open-Source Families**)

Every family is chosen for interface text: readable at 13 px, complete for its language, and licensed for modification. v4.2 removed handwriting, brush and display faces (for example `Sriracha`, `Dongle`, `Hachi Maru Pop`, `ZCOOL KuaiLe`), `Murecho` (797 everyday Kanji missing) and `Tmoney RoundWind` (its license forbids redistributing modified copies).

- **30 Latin & Vietnamese** — bundled: `Inter`, `Plus Jakarta Sans`, `Lexend`, `Be Vietnam Pro`, `Pretendard GOV`, `IBM Plex Sans`, `Roboto`, `Noto Sans`, `Manrope`, `Nunito Sans`, `Open Sans`, `Source Sans 3`. On demand: `Quicksand`, `Nunito`, `Baloo 2`, `Montserrat`, `Signika Negative`, `Bitter`, `Space Grotesk`, `Work Sans`, `Public Sans`, `Mulish`, `Onest`, `Hanken Grotesk`, `Geist`, `Reddit Sans`, `Wix Madefor Text`, `Inclusive Sans`, `Fira Sans`, `Barlow`.
- **22 Korean** (all completed to 11,172 Hangul) — bundled: `SUIT`, `Wanted Sans`, `Pretendard GOV`, `IBM Plex Sans KR`, `Spoqa Han Sans Neo`, `LINE Seed KR`, `NanumSquare Neo`, `Noto Sans KR`. On demand: `NanumSquare Round`, `Gowun Dodum`, `SUITE`, `Gothic A1`, `Asta Sans`, `Nanum Gothic`, `Nanum Barun Gothic`, `NanumSquare`, `Goorm Sans`, `Freesentation`, `Paperlogy`, `Elice DX Neolli`, `Gmarket Sans`, `Happiness Sans`.
- **14 Japanese** (on demand) — `BIZ UDPGothic`, `LINE Seed JP`, `IBM Plex Sans JP`, `Noto Sans JP`, `M PLUS 1`, `M PLUS 2`, `M PLUS Rounded 1c`, `Zen Kaku Gothic New`, `Zen Maru Gothic`, `BIZ UDPMincho`, `Kosugi Maru`, `Noto Serif JP`, `Pretendard JP`, `Zen Kaku Gothic Antique`.
- **13 Chinese** (on demand) — Simplified: `Noto Sans SC`, `LXGW WenKai (Lite)`, `LXGW Neo XiHei`, `LXGW Marker Gothic`, `Noto Serif SC`, `IBM Plex Sans SC`. Traditional: `Noto Sans TC`, `Noto Sans HK`, `Chiron Hei HK`, `Chiron GoRound TC`, `LXGW WenKai TC`, `Noto Serif TC`, `IBM Plex Sans TC`.

*(Styles and download sources are in [`catalog.json`](catalog.json); licenses are in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).)*

---

## 12 Pre-Built Quick Presets

All **12 standout curated presets** are pre-merged in the [portable release zip](https://github.com/duongtx1604/System-Font-Switcher/releases/latest) — ready to apply in one click via GUI or the English-default CLI (`Switch_System_Font.bat`), with no Python required:

| Key | Preset | Style & Best For |
| :---: | :--- | :--- |
| **`1`** | **Inter + SUIT** *(Recommended)* | Sharp Figma/Linear-style Latin/VN paired with Korea's cleanest rounded UI Hangul |
| **`2`** | **Inter + Wanted Sans** | Crisp `Inter` paired with sleek, wide modern Korean Hangul |
| **`3`** | **Inter Only (Windows Korean)** | Pure `Inter` for English/Vietnamese; keeps Windows' native `Malgun Gothic` for Korean |
| **`4`** | **Pretendard GOV** | Single unified Korean government UI font with clear `I/l/1` and `0/O` |
| **`5`** | **Plus Jakarta Sans + SUIT** | Friendly rounded geometric Latin/VN harmonized with `SUIT` Hangul |
| **`6`** | **Lexend + SUIT** | Extra-wide spacing engineered for low-fatigue 1080p reading |
| **`7`** | **Be Vietnam Pro + SUIT** | Purpose-built Vietnamese typography paired with `SUIT` Hangul |
| **`8`** | **IBM Plex Sans + IBM Plex Sans KR** *(Pro Tech)* | Unified IBM engineering typography — crisp Latin/VN & Korean sharing identical geometric DNA |
| **`9`** | **Quicksand + NanumSquare Round** *(Cute Rounded)* | Playful, soft-rounded daily driver with crystal-clear 13px readability & full 11,172 Hangul |
| **`10`** | **Nunito + SUITE** *(Soft Cozy)* | Warm, friendly rounded Latin/VN harmonized with soft, even Korean Hangul |
| **`11`** | **Inter + BIZ UDPGothic** *(Japanese UD)* | Sharp `Inter` paired with Morisawa Universal Design Japanese Kana & Kanji (`SUIT` for Korean) |
| **`12`** | **Nunito + LXGW Marker Gothic** *(Chinese Cute)* | Friendly rounded Latin/VN paired with cute, crisp Simplified & Traditional Chinese Hanzi (`SUITE` for Korean) |

![Preview of the core English, Vietnamese, and Korean presets](docs/preview.png)

---

## Quick Start (GUI or English CLI)

1. Download **`System-Font-Switcher-v*.zip`** from [Releases](https://github.com/duongtx1604/System-Font-Switcher/releases/latest) and **extract the entire folder**.
2. Double-click **`SystemFontSwitcher.exe`** (or **`Switch_System_Font.bat`** for the English-default console menu).
3. Pick any of the **12 Quick Presets**, or open **Custom Mix** to combine any **Latin/VN + Korean + Japanese + Chinese** packs (click **Download, Build & Preview** to fetch on-demand packs and inspect the exact optically merged font live).
4. Click **Apply Font** and **Restart** Windows.
5. *(Optional)* Open **Verify & Tests** (or press **`T`** in CLI) to run all **25 automated checks & live GDI pixel measurements**.

**Want to revert to stock Windows?** Click **Restore Default** in the GUI (or press **`R`** in CLI) and restart.

---

## How the Universal Optical Matching Engine Works (`Build_Merged_Fonts.py` v4.2)

- **On-Demand Downloader & Variable TTF Instancer (`ensure_font_downloaded`):** Downloads requested Japanese/Chinese TTFs on first use into local cache (`fonts/ja/`, `fonts/zh/`) and automatically instantiates Variable TTFs (`Noto Sans JP/SC/TC/HK`, `M PLUS 1/2`, `Chiron Hei/GoRound`, `Noto Serif SC/TC`) into static TrueType weights.
- **Exact Horizontal Ray-Intersection Stem Measurement (`measure_stem_em`):** Casts horizontal rays across Latin `'T'` and script stem anchors (`'ㅣ'` for Korean, `'丨'/'川'/'十'/'木'` for Japanese, `'丨'/'中'/'丰'/'十'` for Chinese) to select the closest matching weight across any font family, backed by a **Bold-Contrast Guard** and **Optical Synthetic Bold** (`_embolden_tt_glyph` — anisotropic FreeType-style contour offset with miter limit `≤ 1.85`, aspect-ratio guard for condensed fonts, and vertical height compensation) so even single-weight fonts get crisp, artifact-free `Bold` weights.
- **11,172/11,172 Real Hangul Auto-Completion (`_count_hangul_syllables`):** Automatically detects partial, blank or broken Hangul (`SUIT`, `SUITE`, `NanumSquare`, `NanumSquare Round`, `Paperlogy`, `Happiness Sans`) and fills rare missing syllables seamlessly from bundled 6-weight `Noto Sans KR` at matched optical scale and weight.
- **Blended `CapHeight` + `xHeight` Optical Scaling & Multi-Glyph Midline Alignment:** Scales Hangul (`1.30×`), Japanese (`1.31×`), and Chinese (`1.31×`) while aligning script optical midpoints (`'한/가/글'`, `'漢/永/あ/ア'`, `'永/中/字'`) directly to Latin `'H'` (`≤ 0.5–1 px` GDI error).
- **Han Unification Priority & `65,535` Glyph Budget Guard:** Configures `U+4E00–U+9FFF` priority (`--han-priority ja|zh`) when combining Japanese + Chinese, prioritizes Kana/Hangul/Bopomofo ahead of rare ideographs, sets proper `OS/2` Windows codepage bits (`8` VN, `19` KO, `17` JA, `18` ZH-SC, `20` ZH-TC), and packages 6 static weights + `Variable.ttc` under neutral `SFSwitch` names renamed to `Segoe UI` at install time.

---

## Building From Source & CLI Examples

The GUI automatically detects either `python` (`fonttools`) or **`uv`** (`uv run --with fonttools`).

```bash
pip install fonttools   # or: uv run --with fonttools python ...

# Build all 12 Quick Presets:
python Build_Merged_Fonts.py

# Single-script Custom Mix (auto-downloads JA/ZH on demand):
python Build_Merged_Fonts.py --latin Inter --script ja:BIZUDPGothic
python Build_Merged_Fonts.py --latin Roboto --script zh:NotoSansSC
python Build_Merged_Fonts.py --latin Manrope --script zh:LXGWWenKaiTC

# Multi-script Custom Mix (EN/VI + Korean + Japanese in ONE unified .ttf):
python Build_Merged_Fonts.py --latin IBMPlexSans --script ko:IBMPlexSansKR --script ja:IBMPlexSansJP

# Tri-script with explicit Hanzi/Kanji priority:
python Build_Merged_Fonts.py --latin Inter --script ko:SUIT --script ja:NotoSansJP --script zh:NotoSansSC --han-priority zh

# Run all 25 automated checks & live GDI verification:
powershell -ExecutionPolicy Bypass -File Test_Font_Switcher.ps1
```

---

## What Changes & One-Click Rollback

| Location | Change Applied |
| :--- | :--- |
| `C:\Windows\Fonts` | Adds `SFS-*` merged font files. **Never deletes or overwrites stock Windows fonts.** |
| `HKLM\...\Fonts` & `FontSubstitutes` | Maps `Segoe UI` / dialog fonts to the selected merged combo. Keeps `Segoe Fluent Icons`, `Segoe UI Emoji`, and `Malgun Gothic` intact. |
| `HKCU\Control Panel\Desktop` & `Avalon.Graphics` | Tunes ClearType (`FontSmoothingGamma = 1800`, `EnhancedContrastLevel = 150`, `GammaLevel = 2000`), `13px` window metrics, and airy icon spacing. |
| `HKCU\Software\Microsoft\Accessibility` | Sets text size to `108%` while preserving **Display Scale at 100%**. |

Original machine state is snapshotted to `C:\ProgramData\SystemFontSwitcher\state.json` before first apply; clicking **Restore Default** (`[R]`) restores it completely.

> [!WARNING]
> This utility modifies Windows Registry font keys. Create a System Restore Point before first use. Primarily verified on Windows 11 (1080p @ 100% scale).

---

## Related Projects

More fast, native, privacy-first tools by **Duong Truong** (`duongtx1604`):

- **[Modern Ditto](https://github.com/duongtx1604/modern-ditto)** ([Website](https://ditto.kapydo.me/)) — Modern, portable clipboard manager for Windows 11 with searchable history, 34 themes, dark mode, and Vietnamese support (~7 MB RAM, no Electron, no cloud).
- **[Jboard](https://github.com/duongtx1604/Jboard)** ([Website](https://jboard.kapydo.me/)) — Fast, 100% offline Android keyboard for English, Vietnamese (Telex/VNI), and Korean with an iOS-inspired look and Rust typing engine.

---

## Licenses & Credits

- Scripts, GUI, and documentation: [MIT License](LICENSE).
- All 79 open-source font families (bundled & on-demand) and companion utilities (`BetterClearTypeTuner`, `noMeiryoUI`) retain their respective original licenses — see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and [`licenses/`](licenses/).

*Independent open-source project, not affiliated with Microsoft. Segoe UI is a trademark of Microsoft Corporation.*
