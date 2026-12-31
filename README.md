<div align="center">

# System Font Switcher for Windows 10/11

**Make Windows system fonts sharper, cleaner, and easier on the eyes — with unified English, Vietnamese, and Korean typography.**
12 Latin/VN × 8 Korean Packs (108 Auto-Balanced Mixes) · Native Desktop GUI · Zero DLL Injection · 100% Reversible

[![Latest release](https://img.shields.io/github/v/release/duongtx1604/System-Font-Switcher?sort=semver&label=download)](https://github.com/duongtx1604/System-Font-Switcher/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/duongtx1604/System-Font-Switcher/total)](https://github.com/duongtx1604/System-Font-Switcher/releases)
![Windows 10/11](https://img.shields.io/badge/Windows-10%20%2F%2011-0078d4)
![Zero DLL Injection](https://img.shields.io/badge/DLL%20injection-none-success)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[**⬇ Download the portable zip**](https://github.com/duongtx1604/System-Font-Switcher/releases/latest) · [All releases](https://github.com/duongtx1604/System-Font-Switcher/releases) · [Tiếng Việt](README.vi.md)

</div>

---

## Desktop GUI & Custom Mix (108 Auto-Balanced Combinations)

Launch **`SystemFontSwitcher.exe`** (a lightweight **~60 KB** native .NET 4.8 WPF app — zero runtime install on Windows 10/11, Dark & Light themes) to apply **Quick Presets** in one click or combine **any of 12 Latin/Vietnamese base fonts with any of 8 Korean Hangul packs (or Latin-Only)** in **Custom Mix & Match** with live DirectWrite preview, ClearType tuning, one-click **20-test verification**, and instant restore. *(The classic `Switch_System_Font.bat` CLI menu remains fully supported.)*

![System Font Switcher v2.1 Custom Mix GUI showing 12 Latin/VN x 8 Korean packs with Live DirectWrite Preview](docs/gui-custom-mix.png)

<details>
<summary><strong>View Quick Presets GUI screenshot</strong></summary>

![System Font Switcher Quick Presets GUI with Live DirectWrite Preview](docs/gui-presets.png)

</details>

---

## Real Windows GDI Proof: Any Latin × Any Korean Stays Matched

Most font-merging tools hardcode one scaling constant for a single pair—so mixing a delicate geometric font (`Manrope`), a compact humanist (`Source Sans 3`), or a lower x-height font (`Nunito Sans`) with diverse Korean families (`LINE Seed KR`, `NanumSquare Neo`, `IBM Plex Sans KR`, `Spoqa Han Sans Neo`) produces mismatched stroke weights, crooked baselines, or oversized Hangul.

**System Font Switcher v2.1** uses a **Universal Optical Matching Engine** verified live with Windows GDI ClearType pixel measurements (`96 px` & `13 px`, Regular `400` & Bold `700`):

![Real Windows GDI ClearType verification matrix across 8 diverse Latin x Korean custom mixes](docs/custom-mix-matrix.png)

### Visual Comparison: Before & After

![Before and after comparison showing balanced English, Korean, and Vietnamese typography on Windows](docs/before-after.png)

---

## Why System Font Switcher?

Windows 10 and Windows 11 ship with legacy UI font defaults (`Segoe UI` + `Malgun Gothic` + `Gulim` fallbacks) that often look cramped, uneven, or blurry—especially on **1080p monitors at 100% scaling (96 DPI)** and in **Dark Mode**.

- **108 Modular Combinations (12 Latin/VN × 8 Korean + Latin-Only):** Mix and match freely across Neo-Grotesque, Geometric, Humanist, Technical/Corporate, Wide-Reading, and Square-Editorial styles—every single combination auto-aligns in height, stroke density, baseline, and spacing rhythm.
- **100% Vietnamese & Korean Coverage Verified Mathematically:** Every bundled Latin family is verified via WPF `GlyphTypeface` for full compound Vietnamese diacritics (`ắ, ệ, ộ, ử, ỹ, đ, Đ, Ể, Ứ, Ự`), and every Korean pack covers 100% of Hangul syllables (`가–힣`) + Jamo.
- **Zero DLL Injection & 0 MB Background RAM:** Unlike hook-based renderers (`MacType`, `Windhawk`, `FontMod`), this tool runs no resident service and injects no DLLs. Safe for corporate/work laptops running enterprise EDR/DLP/DRM suites (ESET, Fasoo, MarkAny) and industrial Win32/WPF software.
- **Measured on Live Windows, Not Just Claimed:** Includes an automated **20-case regression & live GDI pixel-measurement suite** (`Test_Font_Switcher.ps1`) that checks all 12 Latin + 8 Korean source fonts, license completeness, glyph budget (`≤ 65,535`), protected Windows icons, live OS rendering, and an on-the-fly Custom Mix GDI build test.

| Metric (Measured on Windows 11, 1080p @ 100%) | Naive Registry Swap | System Font Switcher v2.1 |
| :--- | :---: | :---: |
| **Hangul / Latin Cap-Height Ratio (`한 / H`)** | ~1.06–1.18x (visibly shrunk) | **1.28–1.32x** across all mixes (Microsoft target `1.32x`) |
| **Vertical Baseline Alignment Error (`13 px` GDI)** | 2–3 px off-center | **≤ 0.5–1 px** |
| **Background RAM / Resident Process** | 0 MB | **0 MB** |
| **DLL Injection / EDR-DRM Conflicts** | None | **None (100% native Windows)** |
| **Windows 11 Icons & Emoji (`Segoe Fluent Icons`)** | Often broken if misconfigured | **100% untouched & verified** |
| **Notepad / Store App Korean (`Malgun Gothic`)** | Can show `▯▯▯` boxes | **100% preserved & verified** |
| **One-Click Full Rollback** | Manual | **Built-in (`Restore Default` / `[8]`)** |

---

## Modular Font Catalog (12 Latin/VN × 8 Korean)

### Base Latin & Vietnamese Fonts (12 Families — 100% Vietnamese Verified)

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

### Optional Korean Hangul Script Packs (8 Families + Latin-Only)

| Script Pack | Style | Character & Pairing Notes |
| :--- | :--- | :--- |
| **None (Latin Only)** | Windows Default | Lightest output — leaves Korean to Windows `Malgun Gothic` |
| **SUIT** | Rounded UI | Korea's #1 open, friendly rounded UI Hangul — pairs great with almost any Latin |
| **Wanted Sans** | Wide Geometric | Sleek modern Hangul with generous horizontal presence |
| **Pretendard GOV** | Korean Gov Standard | Clean Source Han Sans-derived UI Hangul with crisp proportions |
| **IBM Plex Sans KR** | Technical Corporate | Structured corporate Hangul — natural sibling to `IBM Plex Sans` & `Source Sans 3` |
| **Spoqa Han Sans Neo** | Neo-Grotesque UI | High-density dashboard & UI Hangul — pairs seamlessly with `Roboto` & `Inter` |
| **LINE Seed KR** | Geometric Rounded | LINE's distinctive friendly rounded-square Hangul — great with `Manrope` & `Plus Jakarta Sans` |
| **NanumSquare Neo** | Square Editorial | Naver's crisp square-geometric Hangul — razor-sharp edges at 96 DPI |
| **Noto Sans KR** | Universal Standard | Google & Adobe's balanced, neutral Korean standard |

---

## 7 Pre-Built Quick Presets

All 7 curated presets are pre-merged in the [portable release zip](https://github.com/duongtx1604/System-Font-Switcher/releases/latest) — ready to apply in one click without Python:

| Key | Preset | Style & Best For |
| :---: | :--- | :--- |
| **`1`** | **Inter + SUIT** *(Recommended)* | Sharp Figma/Linear-style Latin/VN paired with Korea's cleanest rounded UI Hangul |
| **`2`** | **Inter + Wanted Sans** | Crisp `Inter` paired with sleek, wide modern Korean Hangul |
| **`3`** | **Inter Only (Windows Korean)** | Pure `Inter` for English/Vietnamese; keeps Windows' native `Malgun Gothic` for Korean |
| **`4`** | **Pretendard GOV** | Single unified Korean government UI font with clear `I/l/1` and `0/O` |
| **`5`** | **Plus Jakarta Sans + SUIT** | Friendly rounded geometric Latin/VN harmonized with `SUIT` Hangul |
| **`6`** | **Lexend + SUIT** | Extra-wide spacing engineered for low-fatigue 1080p reading |
| **`7`** | **Be Vietnam Pro + SUIT** | Purpose-built Vietnamese typography paired with `SUIT` Hangul |

![Preview of all 7 curated English, Vietnamese, and Korean presets](docs/preview.png)

---

## Quick Start (GUI or 1-Click CLI)

1. Download **`System-Font-Switcher-v*.zip`** from [Releases](https://github.com/duongtx1604/System-Font-Switcher/releases/latest) and **extract the entire folder**.
   *(GitHub's auto-generated "Source code (zip)" excludes pre-built `fonts/Merged` binaries; use the release zip or build locally via Python/uv.)*
2. Double-click **`SystemFontSwitcher.exe`** (or **`Switch_System_Font.bat`** for the classic console menu).
3. Pick a **Quick Preset** or open **Custom Mix** to pair any of the **12 Latin/VN fonts** with any of the **8 Korean packs** (click **Build & Preview Exact Mix** to inspect the optically merged font live before applying).
4. Click **Apply Font** and **Restart** Windows.
5. *(Optional)* Open **Verify & Tests** (or press **`T`** in CLI) to run all **20 automated checks & live GDI pixel measurements**.

**Want to revert to stock Windows?** Click **Restore Default** in the GUI (or press **`8`** in CLI) and restart.

---

## How the Universal Optical Matching Engine Works

Why do standard Registry font-changer scripts—or naive font mergers—fail on multilingual Windows setups?
1. Windows resolves fonts by the **internal `name` table inside the `.ttf` file**, not the Registry value name.
2. When a font lacks Korean glyphs, GDI (Uniscribe) falls back to `Malgun Gothic` and **shrinks it by ~12–17%**, while DirectWrite and Chromium ignore `FontLink` scale multipliers altogether.
3. Even when merging two fonts, different Latin families vary dramatically in stroke thickness (`Manrope` `0.074em` vs `Lexend` `0.108em`), `CapHeight` (`Source Sans 3` `0.655` vs `Plus Jakarta Sans` `0.745`), `x-height`, and character width (`Roboto` vs `Open Sans`).

**`Build_Merged_Fonts.py` (v2.1)** solves all of these automatically for **any** combination:
- **Exact Horizontal Ray-Intersection Stem Measurement (`measure_stem_em`):** Decomposes TrueType quadratic/cubic/composite outlines and casts horizontal rays across Latin `'T'` and Korean `'ㅣ'` to measure true vertical stem thickness—accurate even on rounded or slab-serif fonts.
- **Automatic Stem Matching + Bold-Contrast Guard (`closest_script_weight`):** Applies a `0.90` visual-density factor for dense Hangul strokes and selects the closest Korean weight across `Thin..Black`, while guaranteeing Bold (`700`) always maintains clear weight separation over Regular (`400`) even for sparse Korean families like `LINE Seed KR`.
- **Blended `CapHeight` + `xHeight` Optical Scaling (`compute_optical_ratio`):** Harmonizes Hangul height with both uppercase `'H'` and lowercase `'x'` while clamping `한 / H` tightly inside `1.27×–1.33×`.
- **Multi-Glyph Vertical Midline Centering:** Aligns the optical center of `'한'`, `'가'`, `'글'` to the exact Latin `'H'` vertical midpoint (`≤ 0.5–1 px` error at `13 px` GDI).
- **Proportional Horizontal Rhythm (`compute_sidebearing_pad_frac`):** Adds subtle symmetric sidebearing breathing room (`0%–3.5%`) when pairing extra-wide Latin fonts (`Lexend`, `Open Sans`, `Noto Sans`) with compact Hangul packs.
- **In-Place Script Override & 65,535 Glyph Budget Guard:** Cleanly replaces built-in Hangul (e.g. `Pretendard GOV + LINE Seed KR`) without duplicating glyphs or exceeding TrueType's `65,535` glyph limit.
- **Native Windows 11 Family Packaging:** Exports 6 static weights + a shared `Variable.ttc` (`Segoe UI Variable`, `Text`, `Display`, `Small`) using neutral `SFSwitch` names renamed to `Segoe UI` only at install time with hash-suffixed filenames (`SFS-*.ttf`).

---

## What Changes & One-Click Rollback

| Location | Change Applied |
| :--- | :--- |
| `C:\Windows\Fonts` | Adds `SFS-*` merged font files. **Never deletes or overwrites stock Windows fonts.** |
| `HKLM\...\Fonts` & `FontSubstitutes` | Maps `Segoe UI` / dialog fonts to the selected merged combo. Keeps `Segoe Fluent Icons`, `Segoe UI Emoji`, and `Malgun Gothic` intact. |
| `HKCU\Control Panel\Desktop` & `Avalon.Graphics` | Tunes ClearType (`FontSmoothingGamma = 1800`, `EnhancedContrastLevel = 150`, `GammaLevel = 2000`), `13px` window metrics, and airy icon spacing. |
| `HKCU\Software\Microsoft\Accessibility` | Sets text size to `108%` while preserving **Display Scale at 100%**. |

Before making its first change, the tool snapshots your machine's exact original configuration to `C:\ProgramData\SystemFontSwitcher\state.json`. Clicking **Restore Default** (or pressing **`8`**) restores that exact snapshot.

> [!WARNING]
> This utility modifies Windows Registry font keys. Create a System Restore Point before first use. Primarily verified on Windows 11 (1080p @ 100% scale); Windows 10 and other DPI scales have not been exhaustively verified on physical hardware.

### Known Limitations
- Legacy apps that explicitly hardcode `Tahoma`, `Microsoft Sans Serif`, or `Consolas` still use Windows' built-in fallback sizing for Korean.
- Web apps and Electron apps that bundle their own embedded fonts remain unaffected.
- Major Windows feature updates may reset system font mappings; simply re-apply your chosen preset or custom mix.

---

## Building From Source & Extending

`fonts/Merged` is excluded from Git and distributed via [Releases](https://github.com/duongtx1604/System-Font-Switcher/releases/latest). The GUI automatically detects either `python` (with `fonttools`) or **`uv`** (`uv run --with fonttools`) to build any Custom Mix on demand.

```bash
pip install fonttools   # or use: uv run --with fonttools python ...

# Build all 7 Quick Presets defined in catalog.json:
python Build_Merged_Fonts.py

# Build any of the 108 Custom Mix combinations:
python Build_Merged_Fonts.py --latin IBMPlexSans --script ko:LINESeedKR --out-name Custom_IBMPlexSans_ko_LINESeedKR
python Build_Merged_Fonts.py --latin Manrope --script ko:NanumSquareNeo --out-name Custom_Manrope_ko_NanumSquareNeo
python Build_Merged_Fonts.py --latin OpenSans --out-name Custom_OpenSans_Only

# Run all 20 automated checks & live GDI verification:
powershell -ExecutionPolicy Bypass -File Test_Font_Switcher.ps1
```

To add your own font or future script pack (Japanese, Chinese, Thai — profiles already scaffolded in `catalog.json`):
1. Drop your static `.ttf` weights into `fonts/<FontFamily>/` and its license into `licenses/<FontFamily>-OFL.txt`.
2. Register the font in **`catalog.json`** (single source of truth for both `Build_Merged_Fonts.py` and `SystemFontSwitcher.exe`).
3. Run **`Test_Font_Switcher.ps1`** to verify glyph coverage, licenses, and live GDI optical balance.

---

## Related Projects

More fast, native, privacy-first tools by **Duong Truong** (`duongtx1604`):

- **[Modern Ditto](https://github.com/duongtx1604/modern-ditto)** ([Website](https://ditto.kapydo.me/)) — Modern, portable clipboard manager for Windows 11 with searchable history, 34 themes, dark mode, and Vietnamese support (~7 MB RAM, no Electron, no cloud).
- **[Jboard](https://github.com/duongtx1604/Jboard)** ([Website](https://jboard.kapydo.me/)) — Fast, 100% offline Android keyboard for English, Vietnamese (Telex/VNI), and Korean with an iOS-inspired look and Rust typing engine.

---

## Licenses & Credits

- Scripts, GUI, and documentation: [MIT License](LICENSE).
- All 19 bundled open-source font families and companion utilities (`BetterClearTypeTuner`, `noMeiryoUI`) retain their respective original licenses — see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and the [`licenses/`](licenses/) directory.

*Independent open-source project, not affiliated with Microsoft. Segoe UI is a trademark of Microsoft Corporation.*
