<div align="center">

# System Font Switcher for Windows 10/11

**Make Windows system fonts sharper, cleaner, and easier on the eyes — with unified English, Vietnamese, and Korean typography.**
Native Registry & Merged Fonts · Zero DLL Injection · 100% Reversible · Safe for Work PCs

[![Latest release](https://img.shields.io/github/v/release/duongtx1604/System-Font-Switcher?sort=semver&label=download)](https://github.com/duongtx1604/System-Font-Switcher/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/duongtx1604/System-Font-Switcher/total)](https://github.com/duongtx1604/System-Font-Switcher/releases)
![Windows 10/11](https://img.shields.io/badge/Windows-10%20%2F%2011-0078d4)
![Zero DLL Injection](https://img.shields.io/badge/DLL%20injection-none-success)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[**⬇ Download the portable zip**](https://github.com/duongtx1604/System-Font-Switcher/releases/latest) · [All releases](https://github.com/duongtx1604/System-Font-Switcher/releases) · [Tiếng Việt](README.vi.md)

</div>

---

## Desktop GUI (Modern Ditto-Inspired) & Live Preview

No console menus required: launch **`SystemFontSwitcher.exe`** (a tiny **56 KB** native .NET 4.8 WPF app — zero runtime install on Windows 10/11, Dark & Light themes) to browse **Quick Presets**, build **Custom Mix & Match** combinations (Base Latin/VN + optional language packs), type directly into the **Live DirectWrite Preview**, tune ClearType, run all **18 automated tests**, or restore Windows defaults in one click. *(The classic `Switch_System_Font.bat` CLI menu remains available for keyboard/script users.)*

![System Font Switcher v2.0 desktop GUI with Quick Presets and Live DirectWrite Preview](docs/gui-presets.png)

## Visual Comparison: Before & After

Replacing the default Windows UI font (`Segoe UI` / `Malgun Gothic`) with a modern typeface like **Inter** normally causes Korean Hangul to render noticeably smaller, thinner, and misaligned on the same line. **System Font Switcher** merges and balances Latin, Vietnamese, and Korean glyphs into a single native font family so every character shares one consistent visual weight, height, and baseline across File Explorer, Settings, menus, and desktop apps.

![Before and after comparison showing balanced English, Korean, and Vietnamese typography on Windows](docs/before-after.png)

---

## Why System Font Switcher?

Windows 10 and Windows 11 ship with legacy UI font defaults (`Segoe UI` + `Malgun Gothic` + `Gulim` fallbacks) that often look cramped, uneven, or blurry—especially on **1080p monitors at 100% scaling (96 DPI)** and in **Dark Mode**.

- **Cleaner, sharper Windows UI:** Upgrades system typography to modern, high-legibility UI fonts (`Inter`, `SUIT`, `Wanted Sans`, `Pretendard GOV`, `Plus Jakarta Sans`, `Lexend`, `Be Vietnam Pro`) paired with tuned ClearType & DirectWrite contrast settings.
- **Unified English, Vietnamese & Korean on one baseline:** Full Vietnamese compound diacritics (`ắ, ệ, ộ, ử, ỹ, Ể, Ứ, Ự`) and balanced Korean Hangul live inside the **exact same `.ttf` / `.ttc` file**—no jarring font switching mid-sentence.
- **Zero DLL injection & 0 MB background RAM:** Unlike hook-based renderers (`MacType`, `Windhawk`, `FontMod`), this tool runs no resident service and injects no DLLs. It is safe for corporate/work laptops running enterprise EDR/DLP/DRM suites (ESET, Fasoo, MarkAny) and industrial Win32/WPF software.
- **Measured on live Windows, not just claimed:** Includes an automated **18-case verification & pixel-measurement suite** (`Test_Font_Switcher.ps1`) that validates `catalog.json`, modular glyph budgets (`≤ 65,535`), GUI binary integrity, and actual GDI rendered output directly on your running system.

| Metric (Measured on Windows 11, 1080p @ 100%) | Naive Registry Swap | System Font Switcher (Merged) |
| :--- | :---: | :---: |
| **Hangul / Latin Cap-Height Ratio (`한 / H`)** | ~1.06–1.18x (visibly shrunk) | **1.30–1.31x** (matches Microsoft standard `1.32x`) |
| **Vertical Baseline Alignment Error** | 2–3 px off-center | **≤ 1 px** |
| **Background RAM / Resident Process** | 0 MB | **0 MB** |
| **DLL Injection / EDR-DRM Conflicts** | None | **None (100% native Windows)** |
| **Windows 11 Icons & Emoji (`Segoe Fluent Icons`)** | Often broken if misconfigured | **100% untouched & verified** |
| **Notepad / Store App Korean (`Malgun Gothic`)** | Can show `▯▯▯` boxes | **100% preserved & verified** |
| **One-Click Full Rollback** | Manual | **Built-in (`[8]` restores exact machine state)** |

---

## 7 Curated Font Combos

All 7 combos are pre-merged and pre-balanced in the [portable release zip](https://github.com/duongtx1604/System-Font-Switcher/releases/latest) — no Python installation required to use them.

| Key | Font Combo | Style & Best For |
| :---: | :--- | :--- |
| **`1`** | **Inter + SUIT** *(Recommended)* | Modern, crisp UI aesthetic (similar to Figma / Linear) paired with Korea's most readable rounded UI Hangul |
| **`2`** | **Inter + Wanted Sans** | Crisp `Inter` Latin/Vietnamese paired with sleek, wide modern Korean Hangul |
| **`3`** | **Inter + Malgun Gothic** | `Inter` Latin/Vietnamese paired with Windows' native 96-DPI pixel-hinted Korean |
| **`4`** | **Pretendard GOV** | Unified single-family Korean government UI standard with clear `I/l/1` and `0/O` distinction |
| **`5`** | **Plus Jakarta Sans + SUIT** | Friendly, geometric rounded Latin/Vietnamese paired with `SUIT` Hangul |
| **`6`** | **Lexend + SUIT** | Extra-wide letter spacing engineered for maximum reading comfort at 1080p |
| **`7`** | **Be Vietnam Pro + SUIT** | Purpose-built Vietnamese typography paired with `SUIT` Hangul |

![Preview of all 7 curated English, Vietnamese, and Korean font combos](docs/preview.png)

---

## Quick Start (GUI or 1-Click CLI)

1. Download **`System-Font-Switcher-v*.zip`** from [Releases](https://github.com/duongtx1604/System-Font-Switcher/releases/latest) and **extract the entire folder**.
   *(Do not download GitHub's auto-generated "Source code (zip)" — it excludes the pre-built `fonts/Merged` binaries.)*
2. Double-click **`SystemFontSwitcher.exe`** (modern Dark/Light GUI with live preview) — or **`Switch_System_Font.bat`** if you prefer the classic terminal menu.
3. Choose a **Quick Preset** (such as **Inter + SUIT** or **Inter Only**) or switch to **Custom Mix** to combine any Base Latin font with an optional Korean pack (more languages plug directly into `catalog.json`), then click **Apply Font** and **Restart**.
4. *(Optional)* Use **Display & ClearType** to fine-tune Gamma/Contrast or fix legacy Win32 dialogs (`[9]`).
5. Click **Run Automated Test Suite** (or press **`T`** in CLI) to verify all **18 checks & live GDI pixel balance**.

**Want to revert to stock Windows?** Click **Restore Default** in the GUI (or press **`8`** in CLI) and restart.

---

## How It Works Under the Hood

Why do standard Registry font-changer scripts fail on multilingual Windows setups?
1. Windows resolves fonts by the **internal `name` table inside the `.ttf` file**, not the Registry value name. Pointing `"Segoe UI"` to `Inter-Medium.ttf` removes the `"Segoe UI"` family from GDI/DirectWrite.
2. When a font lacks Korean glyphs, GDI (Uniscribe) falls back to `Malgun Gothic` and **shrinks it by ~12–17%** to fit the line box, while DirectWrite and Chromium ignore `FontLink` scale multipliers altogether.

**`Build_Merged_Fonts.py`** eliminates these issues permanently:
- **True Glyph Merging:** Merges CJK/Hangul Unicode blocks (`U+3000–303F`, `U+3130–318F`, `U+3200–33FF`, `U+AC00–D7A3`, `U+FF00–FFEF`) directly into the Latin/Vietnamese font.
- **Automatic Stem-Density Matching (`closest_kr_weight`):** Measures the vertical stem width of Latin `'T'`, applies a `0.90` visual-density factor for multi-stroke Hangul, and automatically selects the Korean weight whose `'ㅣ'` stem best matches after scaling.
- **Exact Baseline & Scale Alignment:** Scales Hangul to `1.30×` Latin Cap Height (`H`) and centers it vertically on the same coordinate system, while preserving native `Segoe UI` line metrics (`Ascent = 1.079`, `Descent = 0.251`) and enabling both Korean Wansung (`bit 19`) and Vietnamese (`bit 8`) `OS/2` codepage flags.
- **Native Windows 11 Family Packaging:** Exports 6 static weights (`Regular`, `Bold`, `Semibold`, `Light`, `Semilight`, `Black`) plus a shared `Variable.ttc` covering `Segoe UI Variable`, `Text`, `Display`, and `Small`, using neutral release names renamed to `Segoe UI` only at install time with hash-suffixed filenames (`SFS-*.ttf`) to prevent file-in-use locks.

---

## What Changes & One-Click Rollback

| Location | Change Applied |
| :--- | :--- |
| `C:\Windows\Fonts` | Adds `SFS-*` merged font files. **Never deletes or overwrites stock Windows fonts.** |
| `HKLM\...\Fonts` & `FontSubstitutes` | Maps `Segoe UI` / dialog fonts to the selected merged combo. Keeps `Segoe Fluent Icons`, `Segoe UI Emoji`, and `Malgun Gothic` intact. |
| `HKCU\Control Panel\Desktop` & `Avalon.Graphics` | Tunes ClearType (`FontSmoothingGamma = 1800`, `EnhancedContrastLevel = 150`, `GammaLevel = 2000`), `13px` window metrics, and airy icon spacing. |
| `HKCU\Software\Microsoft\Accessibility` | Sets text size to `108%` while preserving **Display Scale at 100%**. |

Before making its first change, the tool snapshots your machine's exact original configuration to `C:\ProgramData\SystemFontSwitcher\state.json`. Pressing **`8`** restores that exact snapshot. Do not delete `state.json` while a custom font is active.

> [!WARNING]
> This utility modifies Windows Registry font keys. Create a System Restore Point before first use. Primarily verified on Windows 11 (1080p @ 100% scale); Windows 10 and other DPI scales have not been exhaustively verified on physical hardware.

### Known Limitations
- Legacy apps that explicitly hardcode `Tahoma`, `Microsoft Sans Serif`, or `Consolas` still use Windows' built-in fallback sizing for Korean.
- Web apps and Electron apps that bundle their own embedded fonts remain unaffected.
- Major Windows feature updates may reset system font mappings; simply re-run `1` (and `9` if used).

---

## Building From Source & Adding Custom Combos

`fonts/Merged` is excluded from Git and distributed via [Releases](https://github.com/duongtx1604/System-Font-Switcher/releases/latest). To build locally:

```bash
pip install fonttools
# Build all presets defined in catalog.json:
python Build_Merged_Fonts.py

# Or build any modular Latin-Only / Custom Mix combination:
python Build_Merged_Fonts.py --latin PlusJakartaSans --out-name Custom_PlusJakartaSans_Only
python Build_Merged_Fonts.py --latin Lexend --script ko:WantedSans --out-name Custom_Lexend_WantedSans
```

To add your own font or a new language script pack (Japanese, Chinese, Thai, etc.):
1. Drop your `.ttf` weights into `fonts/<FontFamily>/`.
2. Register the font or script pack in **`catalog.json`** (single source of truth shared by both the Python merger and C# WPF GUI).
3. Run **`Test_Font_Switcher.ps1`** (or **Verify & Tests** in the GUI) to confirm all **18 checks** pass.

---

## Related Projects

More fast, native, privacy-first tools by **Duong Truong** (`duongtx1604`):

- **[Modern Ditto](https://github.com/duongtx1604/modern-ditto)** ([Website](https://ditto.kapydo.me/)) — Modern, portable clipboard manager for Windows 11 with searchable history, 34 themes, dark mode, and Vietnamese support (~7 MB RAM, no Electron, no cloud).
- **[Jboard](https://github.com/duongtx1604/Jboard)** ([Website](https://jboard.kapydo.me/)) — Fast, 100% offline Android keyboard for English, Vietnamese (Telex/VNI), and Korean with an iOS-inspired look and Rust typing engine.

---

## Licenses & Credits

- Scripts and documentation: [MIT License](LICENSE).
- Bundled open-source fonts (`Inter`, `SUIT`, `Wanted Sans`, `Pretendard GOV`, `Plus Jakarta Sans`, `Lexend`, `Be Vietnam Pro`) and companion utilities (`BetterClearTypeTuner`, `noMeiryoUI`) retain their respective original licenses — see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and the [`licenses/`](licenses/) directory.

*Independent open-source project, not affiliated with Microsoft. Segoe UI is a trademark of Microsoft Corporation.*
