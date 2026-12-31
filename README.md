<div align="center">

# System Font Switcher for Windows 10/11

**Make Windows system fonts sharper, cleaner, and easier on the eyes — with unified English, Vietnamese, Korean, Japanese, and Chinese typography.**
100 Open-Source Families (30 Latin/VN · 28 Korean · 22 Japanese · 20 Chinese SC/TC) · Native Desktop GUI · Zero DLL Injection · 100% Reversible

[![Latest release](https://img.shields.io/github/v/release/duongtx1604/System-Font-Switcher?sort=semver&label=download)](https://github.com/duongtx1604/System-Font-Switcher/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/duongtx1604/System-Font-Switcher/total)](https://github.com/duongtx1604/System-Font-Switcher/releases)
![Windows 10/11](https://img.shields.io/badge/Windows-10%20%2F%2011-0078d4)
![Zero DLL Injection](https://img.shields.io/badge/DLL%20injection-none-success)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[**⬇ Download the portable zip**](https://github.com/duongtx1604/System-Font-Switcher/releases/latest) · [All releases](https://github.com/duongtx1604/System-Font-Switcher/releases) · [Tiếng Việt](README.vi.md)

</div>

---

## Desktop GUI v4.1 — 12 Standout Quick Presets & 100 Open-Source Font Families

Launch **`SystemFontSwitcher.exe`** (a lightweight **~70 KB** native .NET 4.8 WPF app — zero runtime install on Windows 10/11, Dark & Light themes) or the **English-default CLI (`Switch_System_Font.bat`)** to apply **12 pre-built Quick Presets** in one click (covering Sharp UI, Pro Tech, Cute Rounded, Soft Cozy, Japanese UD, and Chinese Cute), or freely mix **100 open-source font families** (**30 Latin/VN · 28 Korean · 22 Japanese · 20 Chinese SC/TC**) — all optically matched in height, stroke density, and baseline! On-demand packs download automatically from official upstream Google Fonts / GitHub sources so the repository stays lean and fast.

![System Font Switcher v4.0 Multi-Script Custom Mix GUI with 100 Open-Source Families](docs/gui-custom-mix.png)

<details>
<summary><strong>View Quick Presets GUI screenshot</strong></summary>

![System Font Switcher Quick Presets GUI with Live DirectWrite Preview](docs/gui-presets.png)

</details>

---

## Real Windows GDI Proof: Every Language & Style Stays Matched

### 100-Font Showcase (v4.0): Cute, Rounded, Bouncy & Warm Mixes Across EN/VI, KO, JA & ZH

![Real Windows GDI ClearType showcase across 8 diverse cute v4.0 mixes in English, Vietnamese, Korean, Japanese, and Chinese](docs/v4-cute-100-matrix.png)

### Japanese (Gothic, Variable & Mincho), Chinese (SC/TC, Heiti & Kai) & Dual-CJK (`EN/VI + KR + JP`)

Verified live with Windows GDI ClearType pixel measurements (`96 px` & `13 px`, Regular `400` & Bold `700`):

![Real Windows GDI ClearType verification matrix across Japanese, Chinese SC/TC, and Dual-CJK mixes](docs/ja-zh-matrix.png)

### 10 Cute & Cheerful Korean Font Mixes (Rounded, Bubbly, Sunny & Playful — All Matched!)

![Real Windows GDI ClearType verification matrix across 10 cute and cheerful Korean font mixes](docs/korean-cute-matrix.png)

### Pixel-Level Proof: Optical Synthetic Bold & 11,172 Hangul Completion for Single-Weight Fonts

Even when an upstream font ships with only a single `Regular` file (such as `Gowun Dodum`, `Cafe24 Ssurround Air`, `Orbit`, `Stylish`, `Jua`, `LXGW Neo XiHei`, `LXGW Marker Gothic`, or `WD-XL Lubrifont SC`), `Build_Merged_Fonts.py` applies **height-compensated, miter-clamped anisotropic contour emboldening** for `SemiBold`/`Bold` and automatically completes all **11,172/11,172 real Hangul syllables** (zero blank placeholder glyphs):

![Pixel-level GDI audit at 15px UI and 34px zoom comparing Regular vs Optical Synthetic Bold across all 8 one-weight fonts](docs/synthetic-bold-audit.png)

### Latin × Korean Cross-Mix Matrix (8 Diverse Families)

![Real Windows GDI ClearType verification matrix across 8 diverse Latin x Korean custom mixes](docs/custom-mix-matrix.png)

### Visual Comparison: Before & After

![Before and after comparison showing balanced English, Korean, and Vietnamese typography on Windows](docs/before-after.png)

---

## Why System Font Switcher?

Windows 10 and Windows 11 ship with legacy UI font defaults (`Segoe UI` + `Malgun Gothic` + `Yu Gothic UI` + `Microsoft YaHei`) that often look cramped, mismatched across scripts, or blurry—especially on **1080p monitors at 100% scaling (96 DPI)** and in **Dark Mode**.

- **100 Modular Open-Source Typefaces:** Mix and match freely across **30 Latin/VN** + **28 Korean** + **22 Japanese** + **20 Chinese (10 SC + 10 TC/HK)**, spanning Neo-Grotesque, Geometric, Humanist, Technical/Corporate, Universal Design, Cute Rounded, Playful Hand, Semi-Kai, and Mincho/Song Serif styles.
- **Single-Script & Multi-Script Merging:** Build pure Latin, `Latin + KO`, `Latin + JA`, `Latin + ZH`, or **multi-script combos** like `IBM Plex Sans + KR + JP` (19,591 / 65,535 glyphs) with configurable **Hanzi/Kanji Priority (`JP > ZH` or `ZH > JP`)** and automatic TrueType `65,535` glyph-budget protection.
- **Zero DLL Injection & 0 MB Background RAM:** Unlike hook-based renderers (`MacType`, `Windhawk`, `FontMod`), this tool runs no resident service and injects no DLLs. Safe for corporate/work laptops running enterprise EDR/DLP/DRM suites (ESET, Fasoo, MarkAny) and industrial Win32/WPF software.
- **Measured on Live Windows, Not Just Claimed:** Includes an automated **23-case verification & live GDI pixel-measurement suite** (`Test_Font_Switcher.ps1`) verifying Vietnamese/Korean/Japanese glyph coverage, OFL licenses, protected Windows 11 icons, live OS rendering, Optical Synthetic Bold, and on-the-fly Custom Mix GDI balance.

| Metric (Measured on Windows 11, 1080p @ 100%) | Naive Registry Swap | System Font Switcher v4.1 |
| :--- | :---: | :---: |
| **CJK / Latin Cap-Height Ratio (`한/漢/永 ÷ H`)** | ~1.06–1.18x (visibly shrunk) | **1.28–1.33x** across KO, JA & ZH mixes |
| **Vertical Baseline Alignment Error (`13 px` GDI)** | 2–3 px off-center | **≤ 0.5–1 px** |
| **Background RAM / Resident Process** | 0 MB | **0 MB** |
| **DLL Injection / EDR-DRM Conflicts** | None | **None (100% native Windows)** |
| **Windows 11 Icons & Emoji (`Segoe Fluent Icons`)** | Often broken if misconfigured | **100% untouched & verified** |
| **Notepad / Store App Korean (`Malgun Gothic`)** | Can show `▯▯▯` boxes | **100% preserved & verified** |
| **One-Click Full Rollback** | Manual | **Built-in (`Restore Default` / `[R]`)** |

---

## Modular Font Catalog (**100 Open-Source Families**)

- **30 Base Latin & Vietnamese Families** *(100% Vietnamese compound diacritics verified — 12 bundled + 18 on-demand)*:
  - *Bundled Clean UI (12):* `Inter`, `Plus Jakarta Sans`, `Lexend`, `Be Vietnam Pro`, `Pretendard GOV`, `IBM Plex Sans`, `Roboto`, `Noto Sans`, `Manrope`, `Nunito Sans`, `Open Sans`, `Source Sans 3`.
  - *On-Demand Cute, Rounded, Playful & Warm Serif (18):* `Quicksand`, `Nunito`, `Varela Round`, `Comfortaa`, `Baloo 2`, `Mali`, `Patrick Hand`, `Itim`, `Playpen Sans`, `Shantell Sans`, `Montserrat`, `Signika Negative`, `Bitter`, `Lora`, `Merriweather`, `Pangolin`, `Sriracha`, `Space Grotesk`.
- **28 Korean Hangul Families** *(all 11,172/11,172 real Hangul auto-completed — 8 bundled + 20 on-demand)*:
  - *Bundled UI & Editorial (8):* `SUIT`, `Wanted Sans`, `Pretendard GOV`, `IBM Plex Sans KR`, `Spoqa Han Sans Neo`, `LINE Seed KR`, `NanumSquare Neo`, `Noto Sans KR`.
  - *On-Demand Cute, Rounded, Cheerful & Serif (20):* `NanumSquare Round`, `Tmoney RoundWind`, `Cafe24 Ssurround Air`, `Gowun Dodum`, `Dongle`, `Jua (Baemin)`, `Sunflower`, `Orbit`, `Stylish`, `Gaegu`, `Do Hyeon (Baemin)`, `Gamja Flower`, `Poor Story`, `Single Day`, `Hi Melody`, `Cute Font`, `Gugi`, `Gowun Batang`, `Hahmlet`, `Yeon Sung`.
- **22 Japanese Families** *(on-demand — Gothic, UD, Maru, Cute Pop/Hand, Mincho & Kai)*:
  - *UI & Editorial (13):* `BIZ UDPGothic`, `LINE Seed JP`, `IBM Plex Sans JP`, `Noto Sans JP`, `M PLUS 1`, `M PLUS 2`, `M PLUS Rounded 1c`, `Zen Kaku Gothic New`, `Zen Maru Gothic`, `Murecho`, `BIZ UDPMincho`, `Shippori Mincho`, `Klee One`.
  - *Cute, Maru, Cozy & Decorative Serif (9):* `Kiwi Maru`, `Kosugi Maru`, `Yomogi`, `Hachi Maru Pop`, `Yusei Magic`, `Kaisei Decol`, `Kaisei Opti`, `Shippori Antique`, `Noto Serif JP`.
- **20 Chinese Families** *(on-demand — balanced **10 Simplified SC + 10 Traditional TC/HK**)*:
  - *Simplified SC (10):* `Noto Sans SC`, `LXGW WenKai (Lite)`, `LXGW Neo XiHei`, `LXGW Marker Gothic`, `WD-XL Lubrifont SC`, `Noto Serif SC`, `ZCOOL KuaiLe`, `ZCOOL HuangYou`, `ZCOOL XiaoWei`, `LXGW XiHei`.
  - *Traditional TC/HK (10):* `Noto Sans TC`, `Noto Sans HK`, `Chiron Hei HK`, `Chiron GoRound TC`, `LXGW WenKai TC`, `Noto Serif TC`, `Open Huninn`, `Iansui`, `Chocolate Classical`, `Chiron Sung HK`.

*(Full per-family metadata, upstream repositories, and OFL/Apache/IPA licenses are defined in [`catalog.json`](catalog.json) and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).)*

<details>
<summary><strong>Expand detailed tables of core bundled & featured packs</strong></summary>

### 1. Base Latin & Vietnamese Fonts (12 Bundled — 100% Vietnamese Verified)

| Font Family | Category | Character & Best For |
| :--- | :--- | :--- |
| **Inter** | Neo-Grotesque UI | Crisp modern UI (Figma / Linear style), high clarity at small sizes |
| **Plus Jakarta Sans** | Rounded Geometric | Warm, friendly geometric curves for modern desktops |
| **Lexend** | Wide / Accessible | Generous letter spacing engineered for low-fatigue 1080p reading |
| **Be Vietnam Pro** | Vietnamese Geometric | Crafted specifically for clean Vietnamese compound diacritics |
| **Pretendard GOV** | Unified Korean Gov UI | All-in-one Latin + Hangul with distinct `I/l/1` and `0/O` |
| **IBM Plex Sans** | Technical Corporate | Sharp, structured engineering aesthetic with crisp punctuation |
| **Roboto** | Material Neo-Grotesque | Neutral, compact Android/Material classic |
| **Noto Sans** | Universal Humanist | Wide open counters for effortless multilingual readability |
| **Manrope** | Semi-Geometric Modern | Refined, airy contemporary sans with clean proportions |
| **Nunito Sans** | Soft Humanist | Gentle, approachable UI proportions for comfortable reading |
| **Open Sans** | Classic Humanist | Proven high-legibility workhorse for long coding/office sessions |
| **Source Sans 3** | Technical Humanist | Adobe's clean, compact UI typeface with tight vertical rhythm |

### 2. Korean Hangul Packs (18 Families: 8 Bundled UI + 10 On-Demand Cute & Cheerful)

#### Bundled Clean UI & Editorial Korean (8 Families)

| Script Pack | Style | Character & Pairing Notes |
| :--- | :--- | :--- |
| **SUIT** | Rounded UI | Korea's #1 open, friendly rounded UI Hangul |
| **Wanted Sans** | Wide Geometric | Sleek modern Hangul with generous horizontal presence |
| **Pretendard GOV** | Korean Gov Standard | Clean Source Han Sans-derived UI Hangul |
| **IBM Plex Sans KR** | Technical Corporate | Structured corporate Hangul — matches `IBM Plex Sans` |
| **Spoqa Han Sans Neo** | Neo-Grotesque UI | High-density dashboard & UI Hangul |
| **LINE Seed KR** | Geometric Rounded | LINE's distinctive friendly rounded-square Hangul |
| **NanumSquare Neo** | Square Editorial | Naver's crisp square-geometric Hangul |
| **Noto Sans KR** | Universal Standard | Google & Adobe's balanced, neutral Korean standard |

#### On-Demand Cute, Rounded & Cheerful Korean (10 Families)

Playful, friendly, and uplifting Hangul styles—carefully selected to remain **crisp and legible on 1080p Windows UI** and automatically matched in height & baseline with rounded/friendly Latin fonts (`Plus Jakarta Sans`, `Nunito Sans`, `Lexend`, `Manrope`, `Inter`):

| Script Pack | Vibe & Weights | Character & Best Pairing |
| :--- | :--- | :--- |
| **NanumSquare Round** | `[Cute · Rounded]` (4 weights) | Naver's #1 soft rounded-square UI Hangul — pairs great with `Plus Jakarta Sans` |
| **Tmoney RoundWind** | `[Cute · Breezy]` (2 weights) | Joyful soft-rounded geometric Hangul — pairs great with `Nunito Sans` |
| **Cafe24 Ssurround Air** | `[Cute · Bubbly]` | Airy, bouncy rounded Korean loved for bright friendly UIs |
| **Gowun Dodum** | `[Cute · Soft]` | Warm, sweet gentle Korean sans — super easy on the eyes with `Manrope` |
| **Dongle** | `[Cute · Plump]` (3 weights) | Adorable bubble-rounded Hangul — auto-scaled cleanly to match `Nunito Sans` |
| **Jua (Baemin)** | `[Cute · Cheerful]` | Iconic happy rounded Hangul by Woowa Brothers — fun with `Lexend` |
| **Sunflower** | `[Cute · Sunny]` (3 weights) | Bright, bouncy yet well-structured UI Hangul — pairs great with `Be Vietnam Pro` |
| **Orbit** | `[Cute · Quirky]` | Playful modern rounded-geometric Hangul — sharp with `Inter` |
| **Stylish** | `[Cute · Upbeat]` | Light, lively modern Korean with charming curves — airy with `Open Sans` |
| **Gaegu** | `[Cute · Playful]` (3 weights) | Tidy, cheerful notebook-style Hangul — cute & legible with `Nunito Sans` |

### 3. Japanese Packs (13 On-Demand — Gothic, Rounded, Mincho & Kai)

Auto-downloaded from official Google Fonts OFL repositories when selected:

| Script Pack | Style | Character & Notes |
| :--- | :--- | :--- |
| **BIZ UDPGothic** | Universal Design Gothic | Morisawa UD — #1 crisp Kanji legibility on 1080p 96 DPI screens |
| **LINE Seed JP** | Geometric Rounded | LINE's modern rounded-tech UI — pairs with `LINE Seed KR` |
| **IBM Plex Sans JP** | Technical Corporate | Industrial corporate grotesque — pairs with `IBM Plex Sans` & `KR` |
| **Noto Sans JP** | Universal Variable | Google & Adobe neutral standard (Variable TTF `wght`) |
| **M PLUS 1** | Neo-Grotesque | Crisp modern Japanese UI (Variable TTF `wght`) |
| **M PLUS 2** | Wide Humanist | Open geometric-humanist Japanese UI (Variable TTF `wght`) |
| **M PLUS Rounded 1c** | Soft Maru-Gothic | Friendly rounded-terminal Japanese UI (5 weights) |
| **Zen Kaku Gothic New** | Orthodox Modern | Clean, balanced contemporary Japanese sans (5 weights) |
| **Zen Maru Gothic** | Gentle Rounded | Warm rounded Gothic for long reading comfort (5 weights) |
| **Murecho** | Compact Contemporary | Sleek modern compact UI sans (Variable TTF `wght`) |
| **BIZ UDPMincho** | Universal Design Mincho | Morisawa UD serif engineered for 1080p screen sharpness |
| **Shippori Mincho** | Classic Mincho Serif | Refined editorial Japanese serif (5 weights) |
| **Klee One** | Textbook Semi-Script | Fontworks warm Kyokasho/Kai aesthetic |

### 4. Chinese Packs (12 On-Demand — Balanced 6 Simplified SC + 6 Traditional TC/HK)

Auto-downloaded from official Google Fonts / GitHub Releases when selected:

| Script Pack | Variant & Style | Character & Notes |
| :--- | :--- | :--- |
| **Noto Sans SC** | `[SC · Heiti]` | Google & Adobe universal Simplified Chinese UI (Variable TTF) |
| **LXGW WenKai (Lite)** | `[SC · Kai]` | Beloved warm semi-Kai reading & UI font (3 weights) |
| **LXGW Neo XiHei** | `[SC · Heiti]` | Crisp minimalist neo-heiti tuned for clean screens |
| **LXGW Marker Gothic** | `[SC/TC · Rounded]` | Friendly modern marker-gothic UI sans |
| **WD-XL Lubrifont SC** | `[SC · Compact]` | Compact geometric Simplified Chinese sans |
| **Noto Serif SC** | `[SC · Song Serif]` | Google & Adobe Simplified Chinese editorial serif (Variable TTF) |
| **Noto Sans TC** | `[TC · Heiti]` | Google & Adobe Traditional Chinese (Taiwan) UI (Variable TTF) |
| **Noto Sans HK** | `[HK · Heiti]` | Google & Adobe Hong Kong Traditional UI (Variable TTF) |
| **Chiron Hei HK** | `[HK/TC · Heiti]` | Modernized Source Han Sans with clean printing proportions (Variable TTF) |
| **Chiron GoRound TC** | `[TC · Rounded]` | Soft modern rounded Traditional Chinese UI (Variable TTF) |
| **LXGW WenKai TC** | `[TC · Kai]` | Traditional Chinese semi-Kai reading & UI font (3 weights) |
| **Noto Serif TC** | `[TC · Song Serif]` | Google & Adobe Traditional Chinese editorial serif (Variable TTF) |

</details>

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
| **`10`** | **Nunito + Tmoney RoundWind** *(Soft Cozy)* | Warm, friendly rounded Latin/VN harmonized with breezy, cheerful Korean Hangul |
| **`11`** | **Inter + BIZ UDPGothic** *(Japanese UD)* | Sharp `Inter` paired with Morisawa Universal Design Japanese Kana & Kanji |
| **`12`** | **Nunito + LXGW Marker Gothic** *(Chinese Cute)* | Friendly rounded Latin/VN paired with cute, crisp Simplified & Traditional Chinese Hanzi |

![Real Windows GDI ClearType showcase of the 5 new standout v4.1 Quick Presets](docs/quick-presets-v41.png)

![Preview of the core English, Vietnamese, and Korean presets](docs/preview.png)

---

## Quick Start (GUI or English CLI)

1. Download **`System-Font-Switcher-v*.zip`** from [Releases](https://github.com/duongtx1604/System-Font-Switcher/releases/latest) and **extract the entire folder**.
2. Double-click **`SystemFontSwitcher.exe`** (or **`Switch_System_Font.bat`** for the English-default console menu).
3. Pick any of the **12 Quick Presets**, or open **Custom Mix** to combine any **Latin/VN + Korean + Japanese + Chinese** packs (click **Download, Build & Preview** to fetch on-demand packs and inspect the exact optically merged font live).
4. Click **Apply Font** and **Restart** Windows.
5. *(Optional)* Open **Verify & Tests** (or press **`T`** in CLI) to run all **23 automated checks & live GDI pixel measurements**.

**Want to revert to stock Windows?** Click **Restore Default** in the GUI (or press **`R`** in CLI) and restart.

---

## How the Universal Optical Matching Engine Works (`Build_Merged_Fonts.py` v3.0)

- **On-Demand Downloader & Variable TTF Instancer (`ensure_font_downloaded`):** Downloads requested Japanese/Chinese TTFs on first use into local cache (`fonts/ja/`, `fonts/zh/`) and automatically instantiates Variable TTFs (`Noto Sans JP/SC/TC/HK`, `M PLUS 1/2`, `Chiron Hei/GoRound`, `Noto Serif SC/TC`) into static TrueType weights.
- **Exact Horizontal Ray-Intersection Stem Measurement (`measure_stem_em`):** Casts horizontal rays across Latin `'T'` and script stem anchors (`'ㅣ'` for Korean, `'丨'/'川'/'十'/'木'` for Japanese, `'丨'/'中'/'丰'/'十'` for Chinese) to select the closest matching weight across any font family, backed by a **Bold-Contrast Guard** and **Optical Synthetic Bold** (`_embolden_tt_glyph` — anisotropic FreeType-style contour offset with miter limit `≤ 1.85`, aspect-ratio guard for condensed fonts, and vertical height compensation) so even single-weight fonts get crisp, artifact-free `Bold` weights.
- **11,172/11,172 Real Hangul Auto-Completion (`_count_hangul_syllables`):** Automatically detects partial KS-X-1001 or blank-placeholder Hangul fonts (`Jua`, `Orbit`, `Sunflower`, `Gaegu`, `NanumSquare Round`, `SUIT`) and fills rare missing syllables seamlessly from bundled 6-weight `Noto Sans KR` at matched optical scale and weight.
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

# Run all 23 automated checks & live GDI verification:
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
- All 100 open-source font families (bundled & on-demand) and companion utilities (`BetterClearTypeTuner`, `noMeiryoUI`) retain their respective original licenses — see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and [`licenses/`](licenses/).

*Independent open-source project, not affiliated with Microsoft. Segoe UI is a trademark of Microsoft Corporation.*
