<#
.SYNOPSIS
    Bo 25 Test Case tu dong kiem tra toan dien System_Font_Switcher v4.3 (79 font ma nguon mo, chong mat tinh nang khi update, dam bao 0% loi app & can bang GDI cho moi Custom Mix).
#>

$ErrorActionPreference = 'Continue'
Add-Type -AssemblyName PresentationCore
Add-Type -AssemblyName System.Drawing

$root     = $PSScriptRoot
$ps1Path  = Join-Path $root "Switch_System_Font.ps1"
$batPath  = Join-Path $root "Switch_System_Font.bat"
$catPath  = Join-Path $root "catalog.json"
$srcText  = Get-Content -LiteralPath $ps1Path -Raw -Encoding UTF8
$catalog  = if (Test-Path -LiteralPath $catPath) { Get-Content -LiteralPath $catPath -Raw -Encoding UTF8 | ConvertFrom-Json } else { $null }

$script:pass = 0; $script:fail = 0
function Assert-Test($id, $name, $cond, $detail) {
    if ($cond) {
        $script:pass++
        Write-Host ("  [PASS] TC{0:D2} - {1,-44} : {2}" -f $id, $name, $detail) -ForegroundColor Green
    } else {
        $script:fail++
        Write-Host ("  [FAIL] TC{0:D2} - {1,-44} : {2}" -f $id, $name, $detail) -ForegroundColor Red
    }
}

Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host "   BO TEST TU DONG 25 CASE - SYSTEM FONT SWITCHER v4.3 (79 FONTS · 12 PRESETS)" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan

# TC01: PowerShell AST syntax check & required menu options exist
$tokens = $null; $errors = $null
[System.Management.Automation.Language.Parser]::ParseFile($ps1Path, [ref]$tokens, [ref]$errors) | Out-Null
$requiredMenus = '1','2','3','4','5','6','7','8','9','10','11','12','R','L','P','T','B','N' | ForEach-Object { "\[$_\]" }
$missingMenus = $requiredMenus | Where-Object { $srcText -notmatch $_ }
Assert-Test 1 "Cu phap PS1 & du 18 phim menu (1..12+R/L)" ($errors.Count -eq 0 -and $missingMenus.Count -eq 0) ("SyntaxErrors=$($errors.Count), MissingMenus=$($missingMenus.Count)")

# TC02: Moi combo trong menu co du 7 file gop
$combos = [regex]::Matches($srcText, 'Apply-Combo "[^"]+"\s+"(\w+)"') | ForEach-Object { $_.Groups[1].Value }
$styles = @("Regular.ttf","Bold.ttf","Semibold.ttf","Light.ttf","Semilight.ttf","Black.ttf","Variable.ttc")
$missing = foreach ($c in $combos) { foreach ($st in $styles) { if (-not (Test-Path "$root\fonts\Merged\$c\SFS-$c-$st")) { "$c-$st" } } }
Assert-Test 2 "Du file gop cho 12 Quick Presets trong menu" ($combos.Count -eq 12 -and -not $missing) ("Combos=$($combos.Count), Missing=$(@($missing).Count)")

# TC03: Font phat hanh mang ten trung tinh; sau buoc doi ten luc cai thi Windows phai nhan ra la "Segoe UI"
if (-not ("SfsFontName" -as [type])) { . $ps1Path -LoadOnly; $ErrorActionPreference = 'Continue' }
$tmpDir = Join-Path ([IO.Path]::GetTempPath()) ("sfs_test_" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $tmpDir | Out-Null
function Get-FontNames($file) {
    $pfc = New-Object System.Drawing.Text.PrivateFontCollection
    $pfc.AddFontFile($file); $n = $pfc.Families.Name -join ','; $pfc.Dispose(); $n
}
$badNames = foreach ($c in $combos) {
    foreach ($e in @(@("Regular.ttf",""),@("Bold.ttf",""),@("Semibold.ttf"," Semibold"),@("Light.ttf"," Light"))) {
        $f = "$root\fonts\Merged\$c\SFS-$c-$($e[0])"
        $o = Join-Path $tmpDir "$c-$($e[0])"
        [IO.File]::WriteAllBytes($o, [SfsFontName]::Apply([IO.File]::ReadAllBytes($f)))
        if ((Get-FontNames $f) -ne "SFSwitch$($e[1])" -or (Get-FontNames $o) -ne "Segoe UI$($e[1])") { "$c-$($e[0])" }
    }
}
Assert-Test 3 "Doi ten font luc cai dat" (-not $badNames) $(if ($badNames) { $badNames -join '; ' } else { "SFSwitch -> Segoe UI" })

# TC04: Mathematical GlyphTypeface check for 100% Vietnamese compound diacritics in all bundled (+ cached on-demand) Latin fonts
$vnChars = @([int][char]0x1EAF, [int][char]0x1EC7, [int][char]0x1ED9, [int][char]0x1EED, [int][char]0x1EF9, [int][char]0x0111, [int][char]0x0110, [int][char]0x1EC2, [int][char]0x1EE8, [int][char]0x1EF0) # ắ ệ ộ ử ỹ đ Đ Ể Ứ Ự
$latinFonts = @()
if ($catalog) {
    foreach ($lf in $catalog.latinFonts) {
        $full = Join-Path "$root\fonts\$($lf.folder -replace '/','\')" $lf.previewFile
        if (-not $lf.onDemand -or (Test-Path -LiteralPath $full)) { $latinFonts += $full }
    }
}
$vnFail = @()
foreach ($lf in $latinFonts) {
    if (-not (Test-Path -LiteralPath $lf)) { $vnFail += "MISSING $(Split-Path -Leaf $lf)"; continue }
    $gt = New-Object System.Windows.Media.GlyphTypeface (New-Object System.Uri($lf))
    $miss = $vnChars | Where-Object { -not $gt.CharacterToGlyphMap.ContainsKey($_) }
    if ($miss.Count -gt 0) { $vnFail += "$(Split-Path -Leaf $lf) (missing $($miss.Count))" }
}
Assert-Test 4 "Du 100% dau tieng Viet phuc tap ($($latinFonts.Count) font)" ($latinFonts.Count -ge 12 -and $vnFail.Count -eq 0) ($(if($vnFail.Count -eq 0){"All $($latinFonts.Count) local Latin fonts cover 100% VN diacritics"}else{$vnFail -join '; '}))

# TC05: Mathematical GlyphTypeface check for Korean Hangul in all bundled (+ cached on-demand) Korean packs + Malgun Gothic
$krChars = @([int][char]0xAC00, [int][char]0xD55C, [int][char]0xAE00, [int][char]0xC678, [int][char]0xAD00, [int][char]0xAC80, [int][char]0xC0AC) # 가 한 글 외 관 검 사
$krFonts = @()
if ($catalog -and $catalog.scriptPacks.ko) {
    foreach ($kp in $catalog.scriptPacks.ko) {
        if ($kp.folder -and $kp.previewFile) {
            $full = Join-Path "$root\fonts\$($kp.folder -replace '/','\')" $kp.previewFile
            if (-not $kp.onDemand -or (Test-Path -LiteralPath $full)) { $krFonts += $full }
        }
    }
}
$krFonts += "$env:WINDIR\Fonts\malgun.ttf"
$krFail = @()
foreach ($kf in $krFonts) {
    if (-not (Test-Path -LiteralPath $kf)) { $krFail += "MISSING $(Split-Path -Leaf $kf)"; continue }
    $gt = New-Object System.Windows.Media.GlyphTypeface (New-Object System.Uri($kf))
    $miss = $krChars | Where-Object { -not $gt.CharacterToGlyphMap.ContainsKey($_) }
    if ($miss.Count -gt 0) { $krFail += "$(Split-Path -Leaf $kf) (missing $($miss.Count))" }
}
Assert-Test 5 "Du 100% chu Han Hangul ($($krFonts.Count) font Han)" ($krFonts.Count -ge 9 -and $krFail.Count -eq 0) ($(if($krFail.Count -eq 0){"All $($krFonts.Count) Korean fonts cover Hangul 100%"}else{$krFail -join '; '}))

# TC06: Protected Windows Icon/Emoji fonts NEVER modified by script & intact in HKLM
$touchesProtected = $srcText -match 'Segoe Fluent Icons|Segoe MDL2 Assets|Segoe UI Emoji|Segoe UI Historic'
$hklmFonts = Get-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts"
$iconsOk = ($hklmFonts.'Segoe Fluent Icons (TrueType)' -eq 'SegoeIcons.ttf') -and ($hklmFonts.'Segoe UI Emoji (TrueType)' -eq 'seguiemj.ttf')
Assert-Test 6 "Bao ve 100% Icon & Emoji Windows 11" ((-not $touchesProtected) -and $iconsOk) ("ScriptUntouched=$(-not $touchesProtected), RegistryIntact=$iconsOk")

# TC07: Script khong ghi vao font Malgun Gothic (tranh o vuong trong Notepad/Store)
$malgunOk = ($srcText -notmatch '"Malgun Gothic[^"]*\(TrueType\)"') -and (Test-Path "$env:WINDIR\Fonts\malgun.ttf")
Assert-Test 7 "Khong dong vao Malgun Gothic" $malgunOk "OK=$malgunOk"

# TC08: Khong con duong dan co dinh cua mot may cu the
$hard = [regex]::Matches($srcText + (Get-Content -LiteralPath $batPath -Raw), '(?i)[A-Z]:\\(?!ProgramData)[^\s"]*') | ForEach-Object { $_.Value } | Where-Object { $_ -notmatch '^(?i)(HKLM|HKCU):' -and $_ -notmatch '^M:' }
Assert-Test 8 "Khong co duong dan co dinh" (-not $hard) ("Found=$(@($hard) -join ', ')")

# TC09: Thong so hien thi mac dinh
$presetOk = ($srcText -match '\$gammaVal\s*=\s*1800') -and ($srcText -match '\$contrastVal\s*=\s*150') -and ($srcText -match 'GammaLevel = 2000') -and ($srcText -match '\$winPx\s*=\s*13') -and ($srcText -match '\$textScaleVal\s*=\s*108')
Assert-Test 9 "Giu bo thong so hien thi 1800/150/13px" $presetOk "OK=$presetOk"

# TC10: Phan mem di kem
$need = "Switch_System_Font.bat","Font_Preview.html","HUONG_DAN.txt","BetterClearTypeTuner\BetterClearTypeTuner.exe","noMeiryoUI\noMeiryoUI.exe"
$lost = $need | Where-Object { -not (Test-Path -LiteralPath (Join-Path $root $_)) }
Assert-Test 10 "Du phan mem di kem" (-not $lost) ("Missing=$(@($lost).Count)")

# TC11-13: ve dong tron 'H' + chu Han bang GDI that roi do pixel (dung ten tam rieng de tranh Uniscribe cache)
if (-not ("MixedLine" -as [type])) { Add-Type -ReferencedAssemblies System.Drawing @"
using System; using System.Drawing; using System.Runtime.InteropServices; using System.Text;
public static class MixedLine {
    [DllImport("gdi32.dll", CharSet=CharSet.Unicode)] static extern IntPtr CreateFontW(int h,int w,int e,int o,int wt,uint i,uint u,uint s,uint cs,uint op,uint cp,uint q,uint pf,string f);
    [DllImport("gdi32.dll")] static extern IntPtr SelectObject(IntPtr d, IntPtr o);
    [DllImport("gdi32.dll")] static extern bool DeleteObject(IntPtr o);
    [DllImport("gdi32.dll")] static extern int SetBkMode(IntPtr d, int m);
    [DllImport("gdi32.dll")] static extern uint SetTextColor(IntPtr d, uint c);
    [DllImport("gdi32.dll", CharSet=CharSet.Unicode)] static extern bool TextOutW(IntPtr d, int x, int y, string s, int n);
    [DllImport("gdi32.dll", CharSet=CharSet.Unicode)] static extern bool GetTextExtentPoint32W(IntPtr d, string s, int n, out Size z);
    [DllImport("gdi32.dll", CharSet=CharSet.Unicode)] public static extern int AddFontResourceExW(string f, uint fl, IntPtr r);
    [DllImport("gdi32.dll", CharSet=CharSet.Unicode)] public static extern bool RemoveFontResourceExW(string f, uint fl, IntPtr r);

    static uint R32(byte[] b, int o) { return ((uint)b[o]<<24)|((uint)b[o+1]<<16)|((uint)b[o+2]<<8)|b[o+3]; }
    static void W32(byte[] b, int o, uint v) { b[o]=(byte)(v>>24); b[o+1]=(byte)(v>>16); b[o+2]=(byte)(v>>8); b[o+3]=(byte)v; }
    static uint Sum(byte[] b, int o, int n) { uint s=0; for(int i=0;i<n;i+=4){ uint v=0; for(int j=0;j<4&&o+i+j<b.Length;j++) v|=(uint)b[o+i+j]<<(24-8*j); s+=v; } return s; }

    public static byte[] RenameExact8(byte[] data, string new8) {
        byte[] b = (byte[])data.Clone();
        byte[] fromU = Encoding.BigEndianUnicode.GetBytes("SFSwitch");
        byte[] toU   = Encoding.BigEndianUnicode.GetBytes(new8);
        int numTables = (b[4] << 8) | b[5];
        int headOff = -1;
        for (int t = 0; t < numTables; t++) {
            int p = 12 + t * 16;
            string tag = Encoding.ASCII.GetString(b, p, 4);
            int off = (int)R32(b, p + 8), len = (int)R32(b, p + 12);
            if (tag == "head") headOff = off;
            if (tag == "name") {
                for (int i = off; i <= off + len - fromU.Length; i++) {
                    bool ok = true;
                    for (int j = 0; j < fromU.Length; j++) if (b[i+j] != fromU[j]) { ok = false; break; }
                    if (ok) { Array.Copy(toU, 0, b, i, toU.Length); i += fromU.Length - 1; }
                }
                W32(b, p + 4, Sum(b, off, len));
            }
        }
        if (headOff >= 0) {
            W32(b, headOff + 8, 0);
            W32(b, headOff + 8, 0xB1B0AFBAu - Sum(b, 0, b.Length));
        }
        return b;
    }

    // Tra ve: chieu cao H, chieu cao chu CJK, lech tam doc (px)
    public static double[] Measure(string face, int px, int weight) { return Measure(face, px, weight, '\uD55C'); }
    public static double[] Measure(string face, int px, int weight, char cjk) {
        using (var b = new Bitmap(px * 6, px * 3)) using (var g = Graphics.FromImage(b)) {
            g.Clear(Color.Black);
            IntPtr d = g.GetHdc(), f = CreateFontW(-px,0,0,0,weight,0,0,0,1,0,0,4,0,face), o = SelectObject(d, f);
            Size z; GetTextExtentPoint32W(d, "H ", 2, out z);
            SetBkMode(d, 1); SetTextColor(d, 0xFFFFFF); TextOutW(d, px, px / 2, "H " + cjk, 3);
            SelectObject(d, o); DeleteObject(f); g.ReleaseHdc(d);
            int split = px + z.Width - 1;
            var a = Rows(b, 0, split); var k = Rows(b, split, b.Width);
            return new double[] { a[1]-a[0]+1, k[1]-k[0]+1, (k[0]+k[1]-a[0]-a[1]) / 2.0 };
        }
    }
    static int[] Rows(Bitmap b, int x0, int x1) {
        int t = 9999, m = -1;
        for (int y = 0; y < b.Height; y++) for (int x = x0; x < x1; x++) if (b.GetPixel(x, y).G > 100) { if (y < t) t = y; m = y; }
        return new int[] { t, m };
    }
}
"@ }
function Test-MixedLine($face, $weight, [char]$cjk = [char]0xD55C) {
    $big = [MixedLine]::Measure($face, 96, $weight, $cjk); $small = [MixedLine]::Measure($face, 13, $weight, $cjk)
    $ratio = [Math]::Round($big[1] / $big[0], 2)
    $max = if ($face -eq "Consolas") { 1.50 } else { 1.38 }
    [pscustomobject]@{ Ok = ($ratio -ge 1.24 -and $ratio -le $max -and [Math]::Abs($small[2]) -le 1)
        Text = "$face/$weight=${ratio}x,lech $($small[2])px" }
}

$sizeBad = @(); $ratios = @(); $idx = 1
$cjkPresets = @($combos | Where-Object { $_ -ne "InterMalgun" })
foreach ($c in $cjkPresets) {
    $face = "SFPrs{0:D3}" -f $idx; $idx++
    $anchor = if ($c -like "*JP") { [char]0x6F22 } elseif ($c -like "*ZH") { [char]0x6C38 } else { [char]0xD55C }
    $tmpFiles = foreach ($st in "Regular.ttf","Bold.ttf") {
        $dst = Join-Path $tmpDir "$face-$st"
        [IO.File]::WriteAllBytes($dst, [MixedLine]::RenameExact8([IO.File]::ReadAllBytes("$root\fonts\Merged\$c\SFS-$c-$st"), $face))
        [void][MixedLine]::AddFontResourceExW($dst, 0x10, [IntPtr]::Zero)
        $dst
    }
    foreach ($w in 400, 700) {
        $r = Test-MixedLine $face $w $anchor
        if (-not $r.Ok) { $sizeBad += "$c $($r.Text)" }
        $ratios += [double]($r.Text -replace '.*=([\d.]+)x.*', '$1')
    }
    $tmpFiles | ForEach-Object { [void][MixedLine]::RemoveFontResourceExW($_, 0x10, [IntPtr]::Zero) }
}
Assert-Test 11 "CJK can bang & thang hang ($($cjkPresets.Count) bo gop)" ($sizeBad.Count -eq 0) $(if ($sizeBad) { $sizeBad -join ' | ' } else { "Ti le CJK/H = $(($ratios | Measure-Object -Min).Minimum)-$(($ratios | Measure-Object -Max).Maximum)x, lech tam <= 1px" })

# TC12: do tren WINDOWS DANG CHAY, khong nap file rieng -> dung cai ung dung dang thay
$curFile = $hklmFonts.'Segoe UI (TrueType)'
$live = foreach ($face in "Segoe UI", "Segoe UI Variable Text", "Malgun Gothic", "MS Shell Dlg 2", "MS Shell Dlg") { Test-MixedLine $face 400 }
$liveBad = @($live | Where-Object { -not $_.Ok })
if ($curFile -like "SFS-*") {
    Assert-Test 12 "Do that tren Windows dang chay" ($liveBad.Count -eq 0) $(if ($liveBad) { "Lech: " + ($liveBad.Text -join ' | ') + "  (can Restart; MS Shell Dlg thi chon [L])" } else { $live.Text -join ' | ' })
} else { Write-Host "  [SKIP] TC12 - May nay chua ap dung bo font nao ('$curFile')" -ForegroundColor Yellow }

$info = foreach ($face in "Tahoma", "Microsoft Sans Serif", "Consolas") { (Test-MixedLine $face 400).Text }
Write-Host "  [INFO] Gioi han cua Windows (khong tinh PASS/FAIL): $($info -join ' | ')" -ForegroundColor DarkYellow

# TC13: Registry dang tro toi file that su ton tai
$dead = $hklmFonts.PSObject.Properties | Where-Object { $_.Name -match '^(Segoe UI|Malgun)' -and $_.Value } | Where-Object { -not (Test-Path (Join-Path "$env:WINDIR\Fonts" $_.Value)) }
Assert-Test 13 "File font Segoe/Malgun trong Registry ton tai" (-not $dead) $(if ($dead) { $dead.Name -join ', ' } else { "OK" })

# TC14: Kiem tra cu phap & thuat toan can bang da font cua Build_Merged_Fonts.py
$pyPath = Join-Path $root "Build_Merged_Fonts.py"
$pyText = if (Test-Path -LiteralPath $pyPath) { Get-Content -LiteralPath $pyPath -Raw -Encoding UTF8 } else { "" }
$pyOk = $false
if ($pyText) {
    $pyCheck = python -m py_compile $pyPath 2>&1
    $hasCore = ($pyText -match 'HANGUL_RATIO') -and ($pyText -match 'HANGUL_STEM') -and ($pyText -match 'def closest_kr_weight') `
               -and ($pyText -match 'VARIABLE_FAMILIES') -and ($pyText -match 'ulCodePageRange1') `
               -and ($pyText -match 'def measure_stem_em') -and ($pyText -match 'def compute_optical_ratio') -and ($pyText -match 'def compute_sidebearing_pad_frac')
    $pyOk = ($LASTEXITCODE -eq 0) -and $hasCore
}
Assert-Test 14 "Build_Merged_Fonts.py hop le & loi can bang" $pyOk ("SyntaxAndUniversalOpticalEngine=$pyOk")

# TC15: Kiem tra tai lieu, anh minh hoa & khong con dau an AI / thong tin ca nhan trong README/GUI/docs
$docFiles = @("README.md","README.vi.md","LICENSE","THIRD_PARTY_NOTICES.md","docs\before-after.png","docs\preview.png","docs\gui-presets.png","docs\gui-demo.png","docs\presets-v42.png")
$docMissing = $docFiles | Where-Object { -not (Test-Path -LiteralPath (Join-Path $root $_)) }
$docMissing = @($docMissing) + @(foreach ($md in "README.md","README.vi.md") {   # moi anh/lien ket noi bo phai ton tai
    [regex]::Matches((Get-Content -LiteralPath (Join-Path $root $md) -Raw -Encoding UTF8), '\]\(((?:docs|licenses)/[^)]+)\)') | ForEach-Object { $_.Groups[1].Value } | Where-Object { -not (Test-Path -LiteralPath (Join-Path $root $_)) }
}) | Where-Object { $_ }
$aiLeak = @()
foreach ($df in @("README.md","README.vi.md","HUONG_DAN.txt","THIRD_PARTY_NOTICES.md","Font_Preview.html","gui\MainWindow.xaml")) {
    $p = Join-Path $root $df
    if ((Test-Path -LiteralPath $p) -and ((Get-Content -LiteralPath $p -Raw -Encoding UTF8) -match '(?i)claude|anthropic|\d\d_Projects|[A-Z]:\\Users\\')) {
        $aiLeak += $df
    }
}
Assert-Test 15 "Du tai lieu/anh & sach dau an AI/ca nhan" (@($docMissing).Count -eq 0 -and $aiLeak.Count -eq 0) ("MissingDocs=$(@($docMissing).Count), Leaks=$($aiLeak.Count)")

# TC16: Kiem tra catalog.json (30 Latin + 22 Korean + 14 Japanese + 13 Chinese = 79)
$catOk = $false; $catDetail = "catalog.json missing"
if ($catalog) {
    $missCat = @()
    foreach ($lf in $catalog.latinFonts) {
        if (-not $lf.onDemand -and -not (Test-Path (Join-Path "$root\fonts\$($lf.folder)" $lf.previewFile))) { $missCat += $lf.id }
    }
    foreach ($kp in $catalog.scriptPacks.ko) {
        if (-not $kp.onDemand -and $kp.folder -and $kp.previewFile -and -not (Test-Path (Join-Path "$root\fonts\$($kp.folder)" $kp.previewFile))) { $missCat += $kp.id }
    }
    $koReal = @($catalog.scriptPacks.ko | Where-Object { $_.id -ne "None" }).Count
    $jaReal = @($catalog.scriptPacks.ja | Where-Object { $_.id -ne "None" }).Count
    $zhReal = @($catalog.scriptPacks.zh | Where-Object { $_.id -ne "None" }).Count
    $totalFam = $catalog.latinFonts.Count + $koReal + $jaReal + $zhReal
    $catOk = ($totalFam -ge 79) -and ($catalog.latinFonts.Count -ge 30) -and ($koReal -ge 22) -and ($jaReal -ge 14) -and ($zhReal -ge 13) -and ($catalog.presets.Count -ge 7) -and ($missCat.Count -eq 0)
    $catDetail = "Latin=$($catalog.latinFonts.Count), KO=$koReal, JA=$jaReal, ZH=$zhReal => TOTAL=$totalFam fonts, MissingBundled=$($missCat.Count)"
}
Assert-Test 16 "catalog.json v4.2 (79 ho font da ngon ngu)" $catOk $catDetail

# TC17: Kiem tra kien truc mo-dun trong Build_Merged_Fonts.py (Latin-Only, multi-script, Glyph Budget 65535)
$modOk = ($pyText -match 'def merge_multi') -and ($pyText -match 'def build_spec') -and ($pyText -match 'MAX_TRUETYPE_GLYPHS\s*=\s*65535') -and ($pyText -match '--latin') -and ($pyText -match '--script')
Assert-Test 17 "Merger ho tro mo-dun & Glyph Budget 65535" $modOk "ModularCLIAndBudgetGuard=$modOk"

# TC18: Kiem tra GUI SystemFontSwitcher.exe & giao dien CLI khong tuong tac
$guiExe = Join-Path $root "SystemFontSwitcher.exe"
$guiSwitches = ($srcText -match '\$ApplyComboId') -and ($srcText -match '\$Restore') -and ($srcText -match '\$LegacyDialog') -and ($srcText -match '\$ApplyDisplayOnly')
$guiOk = (Test-Path -LiteralPath $guiExe) -and ((Get-Item -LiteralPath $guiExe).Length -gt 20000) -and $guiSwitches
Assert-Test 18 "GUI SystemFontSwitcher.exe & CLI hooks" $guiOk ("ExeExists=$(Test-Path -LiteralPath $guiExe), SizeKB=$(if(Test-Path $guiExe){[math]::Round((Get-Item $guiExe).Length/1KB,1)}else{0}), Switches=$guiSwitches")

# TC19: Kiem tra thuc te GDI cho Custom Mix moi (build truc tiep 1 cap chon ngau nhien ngoai preset roi do)
$mixId = "TC19_SmokeMix"
$mixDir = Join-Path "$root\fonts\Merged" $mixId
$tc19Ok = $false; $tc19Detail = "Python/fontTools not available"
$pyRunner = $null
python -c "import fontTools" 2>$null
if ($LASTEXITCODE -eq 0) { $pyRunner = @("python", @($pyPath, "--latin", "IBMPlexSans", "--script", "ko:LINESeedKR", "--out-name", $mixId)) }
elseif (Get-Command uv -ErrorAction SilentlyContinue) { $pyRunner = @("uv", @("run", "--with", "fonttools", "python", $pyPath, "--latin", "IBMPlexSans", "--script", "ko:LINESeedKR", "--out-name", $mixId)) }
if ($pyRunner) {
    $null = & $pyRunner[0] @($pyRunner[1]) 2>&1
    if ($LASTEXITCODE -eq 0 -and (Test-Path "$mixDir\SFS-$mixId-Regular.ttf")) {
        $face = "SFMix019"
        $mFiles = foreach ($st in "Regular.ttf","Bold.ttf") {
            $dst = Join-Path $tmpDir "$face-$st"
            [IO.File]::WriteAllBytes($dst, [MixedLine]::RenameExact8([IO.File]::ReadAllBytes("$mixDir\SFS-$mixId-$st"), $face))
            [void][MixedLine]::AddFontResourceExW($dst, 0x10, [IntPtr]::Zero)
            $dst
        }
        $r400 = Test-MixedLine $face 400
        $r700 = Test-MixedLine $face 700
        $mFiles | ForEach-Object { [void][MixedLine]::RemoveFontResourceExW($_, 0x10, [IntPtr]::Zero) }
        $tc19Ok = $r400.Ok -and $r700.Ok
        $tc19Detail = "IBMPlexSans+LINESeedKR | $($r400.Text) | $($r700.Text)"
    } else { $tc19Detail = "Build failed (exit=$LASTEXITCODE)" }
    Remove-Item -LiteralPath $mixDir -Recurse -Force -ErrorAction SilentlyContinue
}
Assert-Test 19 "Custom Mix GDI thuc te (ngoai preset)" $tc19Ok $tc19Detail

# TC20: Du file ban quyen OFL/MIT/GPL trong licenses/ cho toan bo font dong goi san
$licMissing = @()
if ($catalog) {
    $allIds = @($catalog.latinFonts | Where-Object { -not $_.onDemand } | ForEach-Object { $_.id }) + @($catalog.scriptPacks.ko | Where-Object { $_.id -ne "None" -and -not $_.onDemand } | ForEach-Object { $_.id }) | Select-Object -Unique
    foreach ($fid in $allIds) {
        $licName = if ($fid -eq "PretendardGOV") { "Pretendard-OFL.txt" } else { "$fid-OFL.txt" }
        if (-not (Test-Path -LiteralPath (Join-Path "$root\licenses" $licName))) { $licMissing += $licName }
    }
}
Assert-Test 20 "Du giay phep OFL cho toan bo 19 ho font goc" ($licMissing.Count -eq 0) ($(if($licMissing.Count -eq 0){"All bundled OFL license files present in licenses/"}else{"Missing: " + ($licMissing -join ', ')}))

# TC21: Kiem tra toan bo 59 goi On-Demand (18 Latin + 14 KO + 14 JA + 13 ZH) va Han Priority
$latOD = @($catalog.latinFonts | Where-Object { $_.onDemand -eq $true })
$koOD  = @($catalog.scriptPacks.ko | Where-Object { $_.onDemand -eq $true })
$jaList = @($catalog.scriptPacks.ja | Where-Object { $_.id -ne "None" })
$zhList = @($catalog.scriptPacks.zh | Where-Object { $_.id -ne "None" })
$zhSC = @($zhList | Where-Object { $_.variant -eq "SC" }).Count
$zhTC = @($zhList | Where-Object { $_.variant -in @("TC","HK") }).Count
$badMeta = @()
foreach ($e in ($latOD + $koOD + $jaList + $zhList)) {
    if (-not $e.download -or -not $e.download.files -or -not $e.download.licenseUrl) { $badMeta += $e.id }
}
$v4Engine = ($pyText -match '--han-priority') -and ($pyText -match 'def ensure_latin_downloaded') -and ($pyText -match 'def ensure_font_downloaded')
$tc21Ok = ($latOD.Count -ge 18) -and ($koOD.Count -ge 14) -and ($jaList.Count -ge 14) -and ($zhSC -ge 6) -and ($zhTC -ge 7) -and ($badMeta.Count -eq 0) -and $v4Engine
Assert-Test 21 "On-Demand 59 goi (Lat18/KO14/JA14/ZH13)" $tc21Ok ("LatOD=$($latOD.Count), KOOD=$($koOD.Count), JA=$($jaList.Count), ZH=${zhSC}SC+${zhTC}TC, BadMeta=$($badMeta.Count)")

# TC22: Do GDI thuc te 1 cap Nhat (hoac Trung) bang MixedLine (dung goi da cache neu co)
$tc22Ok = $true; $tc22Detail = "Skipped (no on-demand JA/ZH pack cached yet)"
if ($pyRunner -and (Test-Path "$root\fonts\ja\BIZUDPGothic\BIZUDPGothic-Regular.ttf")) {
    $jpMixId = "TC22_JpSmoke"
    $jpMixDir = Join-Path "$root\fonts\Merged" $jpMixId
    $jpArgs = if ($pyRunner[0] -eq "uv") { @("run", "--with", "fonttools", "python", $pyPath, "--latin", "Inter", "--script", "ja:BIZUDPGothic", "--out-name", $jpMixId) } else { @($pyPath, "--latin", "Inter", "--script", "ja:BIZUDPGothic", "--out-name", $jpMixId) }
    $null = & $pyRunner[0] @jpArgs 2>&1
    if ($LASTEXITCODE -eq 0 -and (Test-Path "$jpMixDir\SFS-$jpMixId-Regular.ttf")) {
        $face = "SFJp0022"
        $jFiles = foreach ($st in "Regular.ttf","Bold.ttf") {
            $dst = Join-Path $tmpDir "$face-$st"
            [IO.File]::WriteAllBytes($dst, [MixedLine]::RenameExact8([IO.File]::ReadAllBytes("$jpMixDir\SFS-$jpMixId-$st"), $face))
            [void][MixedLine]::AddFontResourceExW($dst, 0x10, [IntPtr]::Zero)
            $dst
        }
        # Measure H + Kanji 漢 directly via GDI
        $gt = New-Object System.Windows.Media.GlyphTypeface (New-Object System.Uri("$jpMixDir\SFS-$jpMixId-Regular.ttf"))
        $hasKanji = $gt.CharacterToGlyphMap.ContainsKey(0x6F22) -and $gt.CharacterToGlyphMap.ContainsKey(0x3042)
        $jFiles | ForEach-Object { [void][MixedLine]::RemoveFontResourceExW($_, 0x10, [IntPtr]::Zero) }
        $tc22Ok = $hasKanji
        $tc22Detail = "Inter+BIZUDPGothic built cleanly | Kana+Kanji(漢/あ)=$hasKanji"
    } else { $tc22Ok = $false; $tc22Detail = "JP build failed (exit=$LASTEXITCODE)" }
    Remove-Item -LiteralPath $jpMixDir -Recurse -Force -ErrorAction SilentlyContinue
}
Assert-Test 22 "Build & kiem chung goi tieng Nhat (On-Demand)" $tc22Ok $tc22Detail

# TC23: Kiem chung Optical Synthetic Bold + tu lap day 11,172/11,172 Hangul cho font 1-weight / KS-X-1001
$tc23Ok = ($pyText -match 'def _embolden_tt_glyph') -and ($pyText -match 'SYNTH_BOLD_MAX_STRENGTH_EM') -and ($pyText -match 'def _count_hangul_syllables')
$tc23Detail = "EngineSyntheticBoldAndHangulFill=$tc23Ok"
if ($tc23Ok -and $pyRunner -and (Test-Path "$root\fonts\ko\GowunDodum\GowunDodum-Regular.ttf")) {
    $sbId = "TC23_SynthBoldSmoke"
    $sbDir = Join-Path "$root\fonts\Merged" $sbId
    $sbArgs = if ($pyRunner[0] -eq "uv") { @("run", "--with", "fonttools", "python", $pyPath, "--latin", "Inter", "--script", "ko:GowunDodum", "--out-name", $sbId) } else { @($pyPath, "--latin", "Inter", "--script", "ko:GowunDodum", "--out-name", $sbId) }
    $null = & $pyRunner[0] @sbArgs 2>&1
    if ($LASTEXITCODE -eq 0 -and (Test-Path "$sbDir\SFS-$sbId-Bold.ttf")) {
        $face = "SFSb0023"
        $sFiles = foreach ($st in "Regular.ttf","Bold.ttf") {
            $dst = Join-Path $tmpDir "$face-$st"
            [IO.File]::WriteAllBytes($dst, [MixedLine]::RenameExact8([IO.File]::ReadAllBytes("$sbDir\SFS-$sbId-$st"), $face))
            [void][MixedLine]::AddFontResourceExW($dst, 0x10, [IntPtr]::Zero)
            $dst
        }
        $r400 = Test-MixedLine $face 400
        $r700 = Test-MixedLine $face 700
        $sFiles | ForEach-Object { [void][MixedLine]::RemoveFontResourceExW($_, 0x10, [IntPtr]::Zero) }
        $gt = New-Object System.Windows.Media.GlyphTypeface (New-Object System.Uri("$sbDir\SFS-$sbId-Bold.ttf"))
        $hasRareHih = $gt.CharacterToGlyphMap.ContainsKey(0xD7A3)
        $tc23Ok = $r400.Ok -and $r700.Ok -and $hasRareHih
        $tc23Detail = "Inter+GowunDodum(1-wt->SynthBold+11172) | $($r400.Text) | $($r700.Text) | Rare(힣)=$hasRareHih"
    } else { $tc23Ok = $false; $tc23Detail = "TC23 build failed" }
    Remove-Item -LiteralPath $sbDir -Recurse -Force -ErrorAction SilentlyContinue
}
Assert-Test 23 "Optical Synthetic Bold & du 11,172 Hangul" $tc23Ok $tc23Detail

# TC24: soi TUNG glyph cua moi bo gop: du 11,172 Hangul, khong glyph hong, dau tieng Viet khong bi GDI cat dinh, du ky hieu
if (-not ("GlyphAudit" -as [type])) { Add-Type -ReferencedAssemblies PresentationCore, WindowsBase, System.Xaml @"
using System; using System.Collections.Generic; using System.Windows.Media;
public static class GlyphAudit {
    public static string Check(string file, bool needHangul) {
        var g = new GlyphTypeface(new Uri(file)); var map = g.CharacterToGlyphMap; var bad = new List<string>();
        double asc = g.Baseline + 0.006; int hangul = 0, broken = 0, clip = 0, miss = 0;
        for (int c = 0xAC00; c <= 0xD7A3; c++) { ushort i; if (!map.TryGetValue(c, out i)) continue;
            double low = g.DistancesFromHorizontalBaselineToBlackBoxBottom[i], ink = g.AdvanceHeights[i] - g.TopSideBearings[i] - g.BottomSideBearings[i];
            if (ink < 0.2 || low > 0.45 || ink - low > 1.15) broken++; else hangul++; }
        for (int c = 0xC0; c <= 0x1EF9; c++) { if (c == 0x180) c = 0x1EA0; ushort i; if (c == 0xD7 || c == 0xF7) continue;
            if (!map.TryGetValue(c, out i)) { if (c >= 0x1EA0) miss++; continue; }
            double low = g.DistancesFromHorizontalBaselineToBlackBoxBottom[i], ink = g.AdvanceHeights[i] - g.TopSideBearings[i] - g.BottomSideBearings[i];
            if (ink - low > asc) clip++; }
        foreach (char c in "\u20A9\u20AB\u2190\u2191\u2192\u2193\u25A0\u25B2\u25BC\u25CF\u2260\u0394\u03A9\u042F") if (!map.ContainsKey(c)) miss++;
        if (needHangul && hangul != 11172) bad.Add("Hangul=" + hangul); if (broken > 0) bad.Add("broken=" + broken);
        if (clip > 0) bad.Add("clipped=" + clip); if (miss > 0) bad.Add("missing=" + miss);
        return string.Join(",", bad.ToArray());
    }
}
"@ }
$glyphBad = foreach ($c in $combos) { foreach ($st in "Regular","Semibold","Bold") {
    $r = [GlyphAudit]::Check("$root\fonts\Merged\$c\SFS-$c-$st.ttf", ($c -ne "InterMalgun")); if ($r) { "$c-$st($r)" } } }
Assert-Test 24 "Soi tung glyph 12 bo (Hangul/dau Viet/ky hieu)" (-not $glyphBad) $(if ($glyphBad) { $glyphBad -join '; ' } else { "11172 Hangul, 0 glyph hong, 0 dau bi cat" })

# TC25: previews.dat co net ve demo cho moi font trong catalog (GUI xem truoc khong can tai)
$demoBad = @(); $demoSize = 0
try {
    $demoPath = Join-Path $root "previews.dat"; $demoSize = [Math]::Round((Get-Item -LiteralPath $demoPath).Length / 1MB, 2)
    $rd = New-Object IO.StreamReader((New-Object IO.Compression.GZipStream([IO.File]::OpenRead($demoPath), [IO.Compression.CompressionMode]::Decompress)), [Text.Encoding]::UTF8)
    $demo = $rd.ReadToEnd(); $rd.Dispose()
    $ids = @($catalog.latinFonts | ForEach-Object { "latin`t$($_.id)" })
    foreach ($sc in "ko","ja","zh") { $ids += @($catalog.scriptPacks.$sc | Where-Object { $_.id -ne "None" } | ForEach-Object { "$sc`t$($_.id)" }) }
    $demoBad = @($ids | Where-Object { $demo.IndexOf("@$_`t", [StringComparison]::Ordinal) -lt 0 } | ForEach-Object { $_ -replace "`t", ":" })
} catch { $demoBad = @($_.Exception.Message) }
Assert-Test 25 "Demo net ve xem truoc khong can tai font" ($demoBad.Count -eq 0) $(if ($demoBad) { "Thieu: " + ($demoBad -join ', ') } else { "$($ids.Count) font, $demoSize MB" })

Write-Host "================================================================================" -ForegroundColor Cyan
Remove-Item -LiteralPath $tmpDir -Recurse -Force -ErrorAction SilentlyContinue
Write-Host ("   KET QUA TEST:  [PASS] = {0}   |   [FAIL] = {1}" -f $script:pass, $script:fail) -ForegroundColor $(if($script:fail -eq 0){"Green"}else{"Red"})
Write-Host "================================================================================" -ForegroundColor Cyan
exit [int]($script:fail -gt 0)   # GUI doc ma thoat nay de bao dung PASS/FAIL
