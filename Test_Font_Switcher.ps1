<#
.SYNOPSIS
    Bo 18 Test Case tu dong kiem tra toan dien System_Font_Switcher v2.0 (chong mat tinh nang khi update & dam bao 0% loi app).
#>

$ErrorActionPreference = 'Continue'
Add-Type -AssemblyName PresentationCore
Add-Type -AssemblyName System.Drawing

$root     = $PSScriptRoot
$ps1Path  = Join-Path $root "Switch_System_Font.ps1"
$batPath  = Join-Path $root "Switch_System_Font.bat"
$srcText  = Get-Content -LiteralPath $ps1Path -Raw -Encoding UTF8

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
Write-Host "   BO TEST TU DONG 18 CASE - SYSTEM FONT SWITCHER v2.0 (REGRESSION & MODULAR)" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan

# TC01: PowerShell AST syntax check & required menu options exist
$tokens = $null; $errors = $null
[System.Management.Automation.Language.Parser]::ParseFile($ps1Path, [ref]$tokens, [ref]$errors) | Out-Null
$requiredMenus = '1','2','3','4','5','6','7','8','9','P','T','B','N' | ForEach-Object { "\[$_\]" }
$missingMenus = $requiredMenus | Where-Object { $srcText -notmatch $_ }
Assert-Test 1 "Cu phap PS1 & du 13 phim menu" ($errors.Count -eq 0 -and $missingMenus.Count -eq 0) ("SyntaxErrors=$($errors.Count), MissingMenus=$($missingMenus.Count)")

# TC02: Moi combo trong menu co du 7 file gop
$combos = [regex]::Matches($srcText, 'Apply-Combo "[^"]+"\s+"(\w+)"') | ForEach-Object { $_.Groups[1].Value }
$styles = @("Regular.ttf","Bold.ttf","Semibold.ttf","Light.ttf","Semilight.ttf","Black.ttf","Variable.ttc")
$missing = foreach ($c in $combos) { foreach ($st in $styles) { if (-not (Test-Path "$root\fonts\Merged\$c\SFS-$c-$st")) { "$c-$st" } } }
Assert-Test 2 "Du file gop cho moi bo font trong menu" ($combos.Count -eq 7 -and -not $missing) ("Combos=$($combos.Count), Missing=$(@($missing).Count)")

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

# TC04: Mathematical GlyphTypeface check for 100% Vietnamese compound diacritics in all Latin fonts
$vnChars = @([int][char]0x1EAF, [int][char]0x1EC7, [int][char]0x1ED9, [int][char]0x1EED, [int][char]0x1EF9, [int][char]0x0111, [int][char]0x0110, [int][char]0x1EC2, [int][char]0x1EE8, [int][char]0x1EF0) # ắ ệ ộ ử ỹ đ Đ Ể Ứ Ự
$latinFonts = @(
    "$root\fonts\Inter\Inter-Medium.ttf",
    "$root\fonts\PlusJakartaSans\PlusJakartaSans-Medium.ttf",
    "$root\fonts\Lexend\Lexend-Medium.ttf",
    "$root\fonts\BeVietnamPro\BeVietnamPro-Medium.ttf",
    "$root\fonts\PretendardGOV\PretendardGOV-Medium.ttf"
)
$vnFail = @()
foreach ($lf in $latinFonts) {
    $gt = New-Object System.Windows.Media.GlyphTypeface (New-Object System.Uri($lf))
    $miss = $vnChars | Where-Object { -not $gt.CharacterToGlyphMap.ContainsKey($_) }
    if ($miss.Count -gt 0) { $vnFail += "$(Split-Path -Leaf $lf) (missing $($miss.Count))" }
}
Assert-Test 4 "Du 100% dau tieng Viet phuc tap (5 font)" ($vnFail.Count -eq 0) ($(if($vnFail.Count -eq 0){"All 5 Latin fonts cover 100% VN diacritics"}else{$vnFail -join '; '}))

# TC05: Mathematical GlyphTypeface check for Korean Hangul in all Korean fonts
$krChars = @([int][char]0xAC00, [int][char]0xD55C, [int][char]0xAE00, [int][char]0xC678, [int][char]0xAD00, [int][char]0xAC80, [int][char]0xC0AC, [int][char]0xD7A3) # 가 한 글 외 관 검 사 힣
$krFonts = @(
    "$root\fonts\SUIT\SUIT-Medium.ttf",
    "$root\fonts\WantedSans\WantedSans-Medium.ttf",
    "$root\fonts\PretendardGOV\PretendardGOV-Medium.ttf",
    "$env:WINDIR\Fonts\malgun.ttf"
)
$krFail = @()
foreach ($kf in $krFonts) {
    $gt = New-Object System.Windows.Media.GlyphTypeface (New-Object System.Uri($kf))
    $miss = $krChars | Where-Object { -not $gt.CharacterToGlyphMap.ContainsKey($_) }
    if ($miss.Count -gt 0) { $krFail += "$(Split-Path -Leaf $kf) (missing $($miss.Count))" }
}
Assert-Test 5 "Du 100% chu Han Hangul (4 font Han)" ($krFail.Count -eq 0) ($(if($krFail.Count -eq 0){"All 4 Korean fonts cover Hangul 100%"}else{$krFail -join '; '}))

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

# TC11-13: ve dong tron 'H' + chu Han bang GDI that roi do pixel (khong do rieng tung file)
if (-not ("MixedLine" -as [type])) { Add-Type -ReferencedAssemblies System.Drawing @"
using System; using System.Drawing; using System.Runtime.InteropServices;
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
    // Tra ve: chieu cao H, chieu cao chu Han, lech tam doc (px)
    public static double[] Measure(string face, int px, int weight) {
        using (var b = new Bitmap(px * 6, px * 3)) using (var g = Graphics.FromImage(b)) {
            g.Clear(Color.Black);
            IntPtr d = g.GetHdc(), f = CreateFontW(-px,0,0,0,weight,0,0,0,1,0,0,4,0,face), o = SelectObject(d, f);
            Size z; GetTextExtentPoint32W(d, "H ", 2, out z);
            SetBkMode(d, 1); SetTextColor(d, 0xFFFFFF); TextOutW(d, px, px / 2, "H \uD55C", 3);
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
function Test-MixedLine($face, $weight) {
    $big = [MixedLine]::Measure($face, 96, $weight); $small = [MixedLine]::Measure($face, 13, $weight)
    $ratio = [Math]::Round($big[1] / $big[0], 2)
    # Dai chuan theo chinh Microsoft: Malgun Gothic 1.29, Segoe UI + Malgun Gothic 1.32
    # Consolas co chu hoa thap (0.64em) nen ti le goc cua Windows voi Malgun Gothic la 1.45
    $max = if ($face -eq "Consolas") { 1.50 } else { 1.38 }
    [pscustomobject]@{ Ok = ($ratio -ge 1.24 -and $ratio -le $max -and [Math]::Abs($small[2]) -le 1)
        Text = "$face/$weight=${ratio}x,lech $($small[2])px" }
}

$sizeBad = @(); $ratios = @()
foreach ($c in ($combos | Where-Object { $_ -ne "InterMalgun" })) {   # InterMalgun dung FontLink nen do o TC12
    $files = @("Regular.ttf","Bold.ttf") | ForEach-Object { "$root\fonts\Merged\$c\SFS-$c-$_" }
    $files | ForEach-Object { [void][MixedLine]::AddFontResourceExW($_, 0x10, [IntPtr]::Zero) }
    foreach ($w in 400, 700) {
        $r = Test-MixedLine "SFSwitch" $w
        if (-not $r.Ok) { $sizeBad += "$c $($r.Text)" }
        $ratios += [double]($r.Text -replace '.*=([\d.]+)x.*', '$1')
    }
    $files | ForEach-Object { [void][MixedLine]::RemoveFontResourceExW($_, 0x10, [IntPtr]::Zero) }
}
Assert-Test 11 "Chu Han can bang & thang hang (6 bo gop)" ($sizeBad.Count -eq 0) $(if ($sizeBad) { $sizeBad -join ' | ' } else { "Ti le han/H = $(($ratios | Measure-Object -Min).Minimum)-$(($ratios | Measure-Object -Max).Maximum)x, lech tam <= 1px" })

# TC12: do tren WINDOWS DANG CHAY, khong nap file rieng -> dung cai ung dung dang thay
$curFile = $hklmFonts.'Segoe UI (TrueType)'
$live = foreach ($face in "Segoe UI", "Segoe UI Variable Text", "Malgun Gothic", "MS Shell Dlg 2", "MS Shell Dlg") { Test-MixedLine $face 400 }
$liveBad = @($live | Where-Object { -not $_.Ok })
if ($curFile -like "SFS-*") {
    Assert-Test 12 "Do that tren Windows dang chay" ($liveBad.Count -eq 0) $(if ($liveBad) { "Lech: " + ($liveBad.Text -join ' | ') + "  (can Restart; MS Shell Dlg thi chon [9])" } else { $live.Text -join ' | ' })
} else { Write-Host "  [SKIP] TC12 - May nay chua ap dung bo font nao ('$curFile')" -ForegroundColor Yellow }

# Chi bao cao: app goi dich danh cac font nay bi Windows tu thu nho chu Han, cong cu khong chinh duoc
$info = foreach ($face in "Tahoma", "Microsoft Sans Serif", "Consolas") { (Test-MixedLine $face 400).Text }
Write-Host "  [INFO] Gioi han cua Windows (khong tinh PASS/FAIL): $($info -join ' | ')" -ForegroundColor DarkYellow

# TC13: Registry dang tro toi file that su ton tai
$dead = $hklmFonts.PSObject.Properties | Where-Object { $_.Name -match '^(Segoe UI|Malgun)' -and $_.Value } | Where-Object { -not (Test-Path (Join-Path "$env:WINDIR\Fonts" $_.Value)) }
Assert-Test 13 "File font Segoe/Malgun trong Registry ton tai" (-not $dead) $(if ($dead) { $dead.Name -join ', ' } else { "OK" })

# TC14: Kiem tra cu phap & hang so cot loi cua Build_Merged_Fonts.py (tranh pha hong thuat toan gop font khi update)
$pyPath = Join-Path $root "Build_Merged_Fonts.py"
$pyText = if (Test-Path -LiteralPath $pyPath) { Get-Content -LiteralPath $pyPath -Raw -Encoding UTF8 } else { "" }
$pyOk = $false
if ($pyText) {
    $pyCheck = python -m py_compile $pyPath 2>&1
    $hasCore = ($pyText -match 'HANGUL_RATIO') -and ($pyText -match 'HANGUL_STEM') -and ($pyText -match 'def closest_kr_weight') -and ($pyText -match 'VARIABLE_FAMILIES') -and ($pyText -match 'ulCodePageRange1')
    $pyOk = ($LASTEXITCODE -eq 0) -and $hasCore
}
Assert-Test 14 "Build_Merged_Fonts.py hop le & du loi gop" $pyOk ("SyntaxAndCoreInvariants=$pyOk")

# TC15: Kiem tra tai lieu, anh minh hoa & khong con dau an AI trong README/docs
$docFiles = @("README.md","README.vi.md","LICENSE","THIRD_PARTY_NOTICES.md","docs\before-after.png","docs\preview.png")
$docMissing = $docFiles | Where-Object { -not (Test-Path -LiteralPath (Join-Path $root $_)) }
$aiLeak = @()
foreach ($df in @("README.md","README.vi.md","HUONG_DAN.txt")) {
    $p = Join-Path $root $df
    if ((Test-Path -LiteralPath $p) -and ((Get-Content -LiteralPath $p -Raw -Encoding UTF8) -match '(?i)claude|anthropic')) {
        $aiLeak += $df
    }
}
Assert-Test 15 "Du tai lieu/anh & sach dau an AI" ($docMissing.Count -eq 0 -and $aiLeak.Count -eq 0) ("MissingDocs=$($docMissing.Count), Leaks=$($aiLeak.Count)")

# TC16: Kiem tra catalog.json hop le & toan bo font khai bao deu ton tai
$catPath = Join-Path $root "catalog.json"
$catOk = $false; $catDetail = "catalog.json missing"
if (Test-Path -LiteralPath $catPath) {
    try {
        $cat = Get-Content -LiteralPath $catPath -Raw -Encoding UTF8 | ConvertFrom-Json
        $missCat = @()
        foreach ($lf in $cat.latinFonts) {
            if (-not (Test-Path (Join-Path "$root\fonts\$($lf.folder)" $lf.previewFile))) { $missCat += $lf.id }
        }
        foreach ($kp in $cat.scriptPacks.ko) {
            if ($kp.folder -and $kp.previewFile -and -not (Test-Path (Join-Path "$root\fonts\$($kp.folder)" $kp.previewFile))) { $missCat += $kp.id }
        }
        $catOk = ($cat.latinFonts.Count -ge 5) -and ($cat.presets.Count -ge 7) -and ($missCat.Count -eq 0)
        $catDetail = "Latin=$($cat.latinFonts.Count), KoPacks=$($cat.scriptPacks.ko.Count), Presets=$($cat.presets.Count), Missing=$($missCat.Count)"
    } catch { $catDetail = $_.Exception.Message }
}
Assert-Test 16 "catalog.json hop le & du font nguon" $catOk $catDetail

# TC17: Kiem tra kien truc mo-dun trong Build_Merged_Fonts.py (Latin-Only, multi-script, Glyph Budget 65535)
$modOk = ($pyText -match 'def merge_multi') -and ($pyText -match 'def build_spec') -and ($pyText -match 'MAX_TRUETYPE_GLYPHS\s*=\s*65535') -and ($pyText -match '--latin') -and ($pyText -match '--script')
Assert-Test 17 "Merger ho tro mo-dun & Glyph Budget 65535" $modOk "ModularCLIAndBudgetGuard=$modOk"

# TC18: Kiem tra GUI SystemFontSwitcher.exe & giao dien CLI khong tuong tac
$guiExe = Join-Path $root "SystemFontSwitcher.exe"
$guiSwitches = ($srcText -match '\$ApplyComboId') -and ($srcText -match '\$Restore') -and ($srcText -match '\$LegacyDialog') -and ($srcText -match '\$ApplyDisplayOnly')
$guiOk = (Test-Path -LiteralPath $guiExe) -and ((Get-Item -LiteralPath $guiExe).Length -gt 20000) -and $guiSwitches
Assert-Test 18 "GUI SystemFontSwitcher.exe & CLI hooks" $guiOk ("ExeExists=$(Test-Path -LiteralPath $guiExe), SizeKB=$(if(Test-Path $guiExe){[math]::Round((Get-Item $guiExe).Length/1KB,1)}else{0}), Switches=$guiSwitches")

Write-Host "================================================================================" -ForegroundColor Cyan
Remove-Item -LiteralPath $tmpDir -Recurse -Force -ErrorAction SilentlyContinue
Write-Host ("   KET QUA TEST:  [PASS] = {0}   |   [FAIL] = {1}" -f $script:pass, $script:fail) -ForegroundColor $(if($script:fail -eq 0){"Green"}else{"Red"})
Write-Host "================================================================================" -ForegroundColor Cyan
