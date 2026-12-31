<#
.SYNOPSIS
    System Font Switcher (Portable) - Upgrade Windows 10/11 system typography with optically balanced EN / VI / KO / JA / ZH fonts.
    Each preset ships as merged TrueType + Variable TTC files (see Build_Merged_Fonts.py).
    Runs from any drive or USB stick. Per-machine original state backup is saved at C:\ProgramData\SystemFontSwitcher\state.json.
#>
param(
    [switch]$LoadOnly,          # -LoadOnly: chi nap ham, dung de kiem thu
    [string]$ApplyComboId = "", # Goi khong tuong tac tu GUI: -ApplyComboId "InterSUIT"
    [string]$ApplyLabel   = "",
    [switch]$Restore,
    [switch]$LegacyDialog,
    [switch]$ApplyDisplayOnly,
    [int]$Gamma           = 1800,
    [int]$Contrast        = 150,
    [int]$WindowPx        = 13,
    [int]$TextScale       = 108,
    [switch]$NoPrompt
)

$ErrorActionPreference = 'Stop'
$root      = $PSScriptRoot
$fontsRoot = Join-Path $root "fonts"
$fontsDir  = Join-Path $env:WINDIR "Fonts"
$stateFile = Join-Path $env:ProgramData "SystemFontSwitcher\state.json"
$mRoot     = "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion"

# Neu UAC dung tai khoan admin KHAC, HKCU la cua admin do. Lay dung nguoi dang ngoi truoc man hinh.
function Get-DesktopUserSid {
    try {
        $sess = (Get-Process -Id $PID).SessionId
        $exp  = Get-CimInstance Win32_Process -Filter "Name='explorer.exe' AND SessionId=$sess" | Select-Object -First 1
        $sid  = (Invoke-CimMethod -InputObject $exp -MethodName GetOwnerSid).Sid
        if ($sid -and (Test-Path "Registry::HKEY_USERS\$sid")) { return $sid }
    } catch {}
    return [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
}
$userSid = Get-DesktopUserSid
$uRoot   = "Registry::HKEY_USERS\$userSid"

$mergedMap = [ordered]@{
    "Segoe UI (TrueType)"                  = "Regular.ttf"
    "Segoe UI Italic (TrueType)"           = "Regular.ttf"
    "Segoe UI Bold (TrueType)"             = "Bold.ttf"
    "Segoe UI Bold Italic (TrueType)"      = "Bold.ttf"
    "Segoe UI Black (TrueType)"            = "Black.ttf"
    "Segoe UI Black Italic (TrueType)"     = "Black.ttf"
    "Segoe UI Light (TrueType)"            = "Light.ttf"
    "Segoe UI Light Italic (TrueType)"     = "Light.ttf"
    "Segoe UI Semilight (TrueType)"        = "Semilight.ttf"
    "Segoe UI Semilight Italic (TrueType)" = "Semilight.ttf"
    "Segoe UI Semibold (TrueType)"         = "Semibold.ttf"
    "Segoe UI Semibold Italic (TrueType)"  = "Semibold.ttf"
    "Segoe UI Variable (TrueType)"         = "Variable.ttc"
}
# Chi dung khi may khong co ban luu trang thai goc
$windowsFonts = [ordered]@{
    "Segoe UI (TrueType)" = "segoeui.ttf";                 "Segoe UI Italic (TrueType)" = "segoeuii.ttf"
    "Segoe UI Bold (TrueType)" = "segoeuib.ttf";           "Segoe UI Bold Italic (TrueType)" = "segoeuiz.ttf"
    "Segoe UI Black (TrueType)" = "seguibl.ttf";           "Segoe UI Black Italic (TrueType)" = "seguibli.ttf"
    "Segoe UI Light (TrueType)" = "segoeuil.ttf";          "Segoe UI Light Italic (TrueType)" = "seguili.ttf"
    "Segoe UI Semilight (TrueType)" = "segoeuisl.ttf";     "Segoe UI Semilight Italic (TrueType)" = "seguisli.ttf"
    "Segoe UI Semibold (TrueType)" = "seguisb.ttf";        "Segoe UI Semibold Italic (TrueType)" = "seguisbi.ttf"
    "Segoe UI Variable (TrueType)" = "SegUIVar.ttf"
}
$wmFonts = "CaptionFont","IconFont","MenuFont","MessageFont","SmCaptionFont","StatusFont"

# ---------- Luu / tra trang thai goc ----------
# Danh sach DUY NHAT cac gia tri cong cu duoc phep dong vao; luu va khoi phuc deu di theo danh sach nay.
function Get-ManagedValues {
    foreach ($n in $mergedMap.Keys) { [pscustomobject]@{ Hive = "M"; Path = "Fonts"; Name = $n } }
    foreach ($n in "MS Shell Dlg", "MS Shell Dlg 2", "Segoe UI", "Segoe UI Variable") { [pscustomobject]@{ Hive = "M"; Path = "FontSubstitutes"; Name = $n } }
    foreach ($n in "Tahoma", "Microsoft Sans Serif", "Consolas", "Cascadia Mono") { [pscustomobject]@{ Hive = "M"; Path = "FontLink\SystemLink"; Name = $n } }
    foreach ($n in "FontSmoothing", "FontSmoothingType", "FontSmoothingGamma", "FontSmoothingOrientation") { [pscustomobject]@{ Hive = "U"; Path = "Control Panel\Desktop"; Name = $n } }
    foreach ($n in $wmFonts + "IconSpacing" + "IconVerticalSpacing" + "MenuHeight") { [pscustomobject]@{ Hive = "U"; Path = "Control Panel\Desktop\WindowMetrics"; Name = $n } }
    foreach ($n in "ClearTypeLevel", "EnhancedContrastLevel", "GrayscaleEnhancedContrastLevel", "GammaLevel", "PixelStructure", "TextContrastLevel") { [pscustomobject]@{ Hive = "U"; Path = "SOFTWARE\Microsoft\Avalon.Graphics\DISPLAY1"; Name = $n } }
    [pscustomobject]@{ Hive = "U"; Path = "Software\Microsoft\Accessibility"; Name = "TextScaleFactor" }
}
function Get-FullPath($v) { if ($v.Hive -eq "M") { "$mRoot\$($v.Path)" } else { "$uRoot\$($v.Path)" } }
function Get-StateId($v)  { if ($v.Hive -eq "M") { "M|$($v.Path)|$($v.Name)" } else { "U:$userSid|$($v.Path)|$($v.Name)" } }

function Read-State {
    $h = @{}
    if (Test-Path -LiteralPath $stateFile) {
        foreach ($p in (Get-Content -LiteralPath $stateFile -Raw -Encoding UTF8 | ConvertFrom-Json).PSObject.Properties) { $h[$p.Name] = $p.Value }
    }
    return $h
}
function Write-State($h) {
    if ($h.Count -eq 0) { if (Test-Path -LiteralPath $stateFile) { Remove-Item -LiteralPath $stateFile -Force }; return }
    New-Item -ItemType Directory -Path (Split-Path $stateFile) -Force | Out-Null
    ConvertTo-Json $h -Depth 5 | Out-File -LiteralPath $stateFile -Encoding utf8
}
function Get-RegValue($path, $name) {
    if (-not (Test-Path $path)) { return $null }
    $key = Get-Item $path
    if ($key.GetValueNames() -notcontains $name) { return $null }
    [pscustomobject]@{ Kind = "$($key.GetValueKind($name))"; Data = $key.GetValue($name, $null, 'DoNotExpandEnvironmentNames') }
}
function Set-RegValue($path, $name, $value, $kind) {
    if (-not (Test-Path $path)) { New-Item -Path $path -Force | Out-Null }
    Set-ItemProperty -Path $path -Name $name -Value $value -Type $kind -Force
}
function Remove-RegValue($path, $name) { if (Get-RegValue $path $name) { Remove-ItemProperty -Path $path -Name $name -Force } }

function Test-ToolActive { $v = Get-RegValue "$mRoot\Fonts" "Segoe UI (TrueType)"; return [bool]($v -and $v.Data -like "SFS-*") }

# Chi ghi lan dau tren moi may/nguoi dung; khong bao gio luu trang thai da bi cong cu sua thanh "goc".
function Save-OriginalState {
    $state = Read-State
    $spacing = Get-RegValue "$uRoot\Control Panel\Desktop\WindowMetrics" "IconSpacing"
    $skip = @{ M = (Test-ToolActive); U = [bool]($spacing -and $spacing.Data -eq "-1350") }
    foreach ($v in Get-ManagedValues) {
        $id = Get-StateId $v
        if ($state.ContainsKey($id) -or $skip[$v.Hive]) { continue }
        $cur = Get-RegValue (Get-FullPath $v) $v.Name
        if (-not $cur) { $state[$id] = [pscustomobject]@{ Kind = "Absent"; Data = $null }; continue }
        $data = switch ($cur.Kind) { "Binary" { [Convert]::ToBase64String([byte[]]$cur.Data) } "MultiString" { , @($cur.Data) } default { $cur.Data } }
        $state[$id] = [pscustomobject]@{ Kind = $cur.Kind; Data = $data }
    }
    Write-State $state
    if ($state.Count -and -not (Test-Path -LiteralPath $stateFile)) { throw "Failed to save original system state to $stateFile" }
}

# ---------- Ap dung ----------
# Font phat hanh mang ten trung tinh "SFSwitch". Windows tim font theo ten BEN TRONG file, nen luc cai phai doi
# sang "Segoe UI" (cung do dai, chi sua bang 'name' va checksum) - chi tren may nay.
if (-not ("SfsFontName" -as [type])) { Add-Type -TypeDefinition @"
using System; using System.Text;
public static class SfsFontName {
    static uint U32(byte[] b, int o) { return ((uint)b[o] << 24) | ((uint)b[o+1] << 16) | ((uint)b[o+2] << 8) | b[o+3]; }
    static void Put(byte[] b, int o, uint v) { b[o] = (byte)(v >> 24); b[o+1] = (byte)(v >> 16); b[o+2] = (byte)(v >> 8); b[o+3] = (byte)v; }
    static uint Sum(byte[] b, int o, int n) { uint s = 0; for (int i = 0; i < n; i++) s += (uint)b[o+i] << (24 - 8 * (i % 4)); return s; }
    static int Swap(byte[] b, int o, int n, string from, string to) {
        byte[] f = Encoding.BigEndianUnicode.GetBytes(from), t = Encoding.BigEndianUnicode.GetBytes(to); int hits = 0;
        for (int i = o; i <= o + n - f.Length; i++) { int k = 0; while (k < f.Length && b[i+k] == f[k]) k++;
            if (k == f.Length) { Array.Copy(t, 0, b, i, t.Length); hits++; i += k - 1; } }
        return hits;
    }
    public static byte[] Apply(byte[] src) {
        byte[] b = (byte[])src.Clone(); bool ttc = Encoding.ASCII.GetString(b, 0, 4) == "ttcf";
        int faces = ttc ? (int)U32(b, 8) : 1;
        for (int f = 0; f < faces; f++) {
            int dir = ttc ? (int)U32(b, 12 + 4 * f) : 0, tables = (b[dir+4] << 8) | b[dir+5], head = -1;
            for (int t = 0; t < tables; t++) {
                int e = dir + 12 + 16 * t; string tag = Encoding.ASCII.GetString(b, e, 4);
                int off = (int)U32(b, e + 8), len = (int)U32(b, e + 12);
                if (tag == "head") head = off;
                if (tag == "name") { Swap(b, off, len, "SFSwitch", "Segoe UI"); Swap(b, off, len, "SFSwtch", "SegoeUI"); Put(b, e + 4, Sum(b, off, len)); }
            }
            if (!ttc && head >= 0) { Put(b, head + 8, 0); Put(b, head + 8, 0xB1B0AFBA - Sum(b, 0, b.Length)); }
        }
        return b;
    }
}
"@ }
# Ten file kem ma bam noi dung nen khong bao gio phai ghi de file Windows dang khoa.
function Install-MergedFonts($combo) {
    $installed = @{}
    foreach ($style in ($mergedMap.Values | Sort-Object -Unique)) {
        $src = Join-Path $fontsRoot "Merged\$combo\SFS-$combo-$style"
        if (-not (Test-Path -LiteralPath $src)) { throw "Missing merged font file: $src" }
        $data = [SfsFontName]::Apply([IO.File]::ReadAllBytes($src))
        $hash = [BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash($data)) -replace '-', ''
        $name = "{0}-{1}{2}" -f [IO.Path]::GetFileNameWithoutExtension($src), $hash.Substring(0, 8), [IO.Path]::GetExtension($src)
        $dst  = Join-Path $fontsDir $name
        if (-not (Test-Path -LiteralPath $dst)) { [IO.File]::WriteAllBytes($dst, $data) }
        if ((Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash -ne $hash) { throw "File verification failed after copy: $dst" }
        $installed[$style] = $name
    }
    return $installed
}
function Remove-UnusedMergedFonts {
    $key  = Get-Item "$mRoot\Fonts"
    $used = $key.GetValueNames() | ForEach-Object { $key.GetValue($_) }
    Get-ChildItem -Path $fontsDir -Filter "SFS-*" -File | Where-Object { $used -notcontains $_.Name } |
        Remove-Item -Force -ErrorAction SilentlyContinue   # file dang khoa se duoc don lan sau
}
function Set-WindowFont($px96, $face) {
    $wm  = "$uRoot\Control Panel\Desktop\WindowMetrics"
    $dpi = Get-RegValue $wm "AppliedDPI"
    $dpi = if ($dpi -and $dpi.Data -ge 96) { $dpi.Data } else { 96 }
    $h   = -[int][Math]::Round($px96 * $dpi / 96)   # may scale 125%/150% can so pixel lon hon
    foreach ($k in $wmFonts) {
        $cur = Get-RegValue $wm $k
        if (-not $cur -or $cur.Data.Length -lt 92) { continue }
        $b = [byte[]]$cur.Data.Clone()
        [Array]::Copy([BitConverter]::GetBytes($h), 0, $b, 0, 4)
        [Array]::Clear($b, 28, 64)
        $f = [Text.Encoding]::Unicode.GetBytes($face)
        [Array]::Copy($f, 0, $b, 28, [Math]::Min($f.Length, 62))
        Set-RegValue $wm $k $b "Binary"
    }
}
function Set-DisplayPreset($gammaVal = 1800, $contrastVal = 150, $winPx = 13, $textScaleVal = 108) {
    $desk = "$uRoot\Control Panel\Desktop"
    Set-RegValue $desk "FontSmoothing" "2" "String"
    Set-RegValue $desk "FontSmoothingType" 2 "DWord"
    Set-RegValue $desk "FontSmoothingGamma" $gammaVal "DWord"
    Set-RegValue $desk "FontSmoothingOrientation" 1 "DWord"
    $av = "$uRoot\SOFTWARE\Microsoft\Avalon.Graphics\DISPLAY1"
    $preset = [ordered]@{ ClearTypeLevel = 100; EnhancedContrastLevel = $contrastVal; GrayscaleEnhancedContrastLevel = $contrastVal; GammaLevel = 2000; PixelStructure = 1; TextContrastLevel = 1 }
    foreach ($k in $preset.Keys) { Set-RegValue $av $k $preset[$k] "DWord" }
    Set-WindowFont $winPx "Segoe UI"
    Set-RegValue "$desk\WindowMetrics" "IconSpacing" "-1350" "String"
    Set-RegValue "$desk\WindowMetrics" "IconVerticalSpacing" "-1350" "String"
    Set-RegValue "$desk\WindowMetrics" "MenuHeight" "-315" "String"
    Set-RegValue "$uRoot\Software\Microsoft\Accessibility" "TextScaleFactor" $textScaleVal "DWord"
}
function Request-Restart {
    if ($NoPrompt) { return }
    $ans = Read-Host "A Windows restart is required to reload system fonts. Save your work first. Restart now? [y/N]"
    if ($ans -match '^[Yy]') { Restart-Computer -Force }
}
function Apply-Combo($label, $combo) {
    Save-OriginalState
    $files = Install-MergedFonts $combo      # If anything fails here, Registry stays untouched
    foreach ($kv in $mergedMap.GetEnumerator()) { Set-RegValue "$mRoot\Fonts" $kv.Key $files[$kv.Value] "String" }
    foreach ($n in "Segoe UI", "Segoe UI Variable") { Remove-RegValue "$mRoot\FontSubstitutes" $n }
    Set-RegValue "$mRoot\FontSubstitutes" "MS Shell Dlg 2" "Segoe UI" "String"
    Set-DisplayPreset $Gamma $Contrast $WindowPx $TextScale
    Remove-UnusedMergedFonts
    Write-Host "`n  [OK] Applied: $label" -ForegroundColor Green
    Write-Host "  After restarting, reopen this tool and press [T] to measure live GDI alignment." -ForegroundColor Cyan
    Request-Restart
}
# Legacy Win32 dialogs use the virtual "MS Shell Dlg" font name; mapping it to Segoe UI fixes small CJK fallback text.
function Set-LegacyDialogFont {
    if (-not (Test-ToolActive)) {
        $msg = "Please apply a font preset [1]-[12] first before fixing legacy Win32 dialogs."
        Write-Host "`n  $msg" -ForegroundColor Yellow
        if ($NoPrompt) { throw $msg }
        return
    }
    Set-RegValue "$mRoot\FontSubstitutes" "MS Shell Dlg" "Segoe UI" "String"
    Write-Host "`n  [OK] Legacy Win32 dialogs will now use your merged system font." -ForegroundColor Green
    Request-Restart
}

# ---------- Khoi phuc ----------
function Restore-Default {
    $state = Read-State
    $missing = @{ M = $false; U = $false }
    foreach ($v in Get-ManagedValues) {
        $id = Get-StateId $v; $path = Get-FullPath $v
        if (-not $state.ContainsKey($id)) { $missing[$v.Hive] = $true; continue }
        $s = $state[$id]
        switch ($s.Kind) {
            "Absent"      { Remove-RegValue $path $v.Name }
            "Binary"      { Set-RegValue $path $v.Name ([Convert]::FromBase64String($s.Data)) "Binary" }
            "MultiString" { Set-RegValue $path $v.Name ([string[]]$s.Data) "MultiString" }
            default       { Set-RegValue $path $v.Name $s.Data $s.Kind }
        }
        $state.Remove($id)
    }
    if ($missing.M -and (Test-ToolActive)) {
        foreach ($kv in $windowsFonts.GetEnumerator()) {
            if (Test-Path -LiteralPath (Join-Path $fontsDir $kv.Value)) { Set-RegValue "$mRoot\Fonts" $kv.Key $kv.Value "String" }
            else { Remove-RegValue "$mRoot\Fonts" $kv.Key }
        }
        Set-RegValue "$mRoot\FontSubstitutes" "MS Shell Dlg" "Microsoft Sans Serif" "String"
        Set-RegValue "$mRoot\FontSubstitutes" "MS Shell Dlg 2" "Tahoma" "String"
    }
    $spacing = Get-RegValue "$uRoot\Control Panel\Desktop\WindowMetrics" "IconSpacing"
    if ($missing.U -and $spacing -and $spacing.Data -eq "-1350") {
        Set-WindowFont 12 "Segoe UI"
        Set-RegValue "$uRoot\Control Panel\Desktop\WindowMetrics" "IconSpacing" "-1125" "String"
        Set-RegValue "$uRoot\Control Panel\Desktop\WindowMetrics" "IconVerticalSpacing" "-1125" "String"
        Set-RegValue "$uRoot\Control Panel\Desktop\WindowMetrics" "MenuHeight" "-285" "String"
        Set-RegValue "$uRoot\Software\Microsoft\Accessibility" "TextScaleFactor" 100 "DWord"
    }
    Write-State $state
    Remove-UnusedMergedFonts
    if ($missing.M -or $missing.U) { Write-Host "`n  [OK] No complete original backup found on this PC: restored standard Windows defaults." -ForegroundColor Yellow }
    else { Write-Host "`n  [OK] Restored this PC to its exact original state before using System Font Switcher." -ForegroundColor Green }
    Request-Restart
}

if ($LoadOnly) { return }

$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) { Write-Host "Administrator privileges required: please launch via Switch_System_Font.bat or SystemFontSwitcher.exe" -ForegroundColor Red; if (-not $NoPrompt) { Read-Host "Press Enter to exit" }; exit 1 }

# Non-interactive CLI entry points for GUI / automation
if ($ApplyComboId -or $Restore -or $LegacyDialog -or $ApplyDisplayOnly) {
    try {
        if ($ApplyComboId) {
            $lbl = if ($ApplyLabel) { $ApplyLabel } else { $ApplyComboId }
            Apply-Combo $lbl $ApplyComboId
        } elseif ($Restore) {
            Restore-Default
        } elseif ($LegacyDialog) {
            Set-LegacyDialogFont
        } elseif ($ApplyDisplayOnly) {
            Save-OriginalState
            Set-DisplayPreset $Gamma $Contrast $WindowPx $TextScale
            Write-Host "  [OK] Updated display & ClearType settings (Gamma=$Gamma, Contrast=$Contrast, Size=${WindowPx}px, Text=${TextScale}%)." -ForegroundColor Green
        }
        exit 0
    } catch {
        Write-Host "[ERROR] $($_.Exception.Message)" -ForegroundColor Red
        exit 1
    }
}

$cur  = Get-RegValue "$mRoot\Fonts" "Segoe UI (TrueType)"
$line = "=" * 84
Write-Host $line -ForegroundColor Cyan
Write-Host "   SYSTEM FONT SWITCHER v4.1 — OPTICALLY BALANCED WINDOWS 10/11 TYPOGRAPHY" -ForegroundColor Cyan
Write-Host $line -ForegroundColor Cyan
Write-Host "   Active: Segoe UI -> '$($cur.Data)'" -ForegroundColor Yellow
Write-Host ("-" * 84) -ForegroundColor DarkGray
Write-Host "   [1]  Inter + SUIT                     [Recommended · Sharp UI + Clean Hangul]" -ForegroundColor Green
Write-Host "   [2]  Inter + Wanted Sans              [Modern · Sleek Wide Korean]" -ForegroundColor White
Write-Host "   [3]  Inter Only (Windows Korean)      [Latin Only · Keeps Windows Malgun]" -ForegroundColor White
Write-Host "   [4]  Pretendard GOV                   [All-in-One · Unified EN/VN/KR]" -ForegroundColor White
Write-Host "   [5]  Plus Jakarta Sans + SUIT         [Rounded · Warm Geometric UI]" -ForegroundColor White
Write-Host "   [6]  Lexend + SUIT                    [Wide Spacing · Anti-Fatigue 1080p]" -ForegroundColor White
Write-Host "   [7]  Be Vietnam Pro + SUIT            [Vietnamese+ · Native VN Diacritics]" -ForegroundColor White
Write-Host "   [8]  IBM Plex Sans + IBM Plex Sans KR [Pro Tech · Unified IBM Engineering]" -ForegroundColor Cyan
Write-Host "   [9]  Quicksand + NanumSquare Round    [Cute Rounded · Cheerful Daily UI]" -ForegroundColor Magenta
Write-Host "   [10] Nunito + Tmoney RoundWind        [Soft Cozy · Warm Rounded Hangul]" -ForegroundColor Magenta
Write-Host "   [11] Inter + BIZ UDPGothic            [Japanese UD · Crisp Kana & Kanji]" -ForegroundColor Cyan
Write-Host "   [12] Nunito + LXGW Marker Gothic      [Chinese Cute · Rounded SC/TC Hanzi]" -ForegroundColor Cyan
Write-Host ("-" * 84) -ForegroundColor DarkGray
Write-Host "   [R]  RESTORE Windows Default fonts & original display settings" -ForegroundColor Yellow
Write-Host "   [L]  Fix small CJK text in Legacy Win32 Dialogs (apply a preset first)" -ForegroundColor White
Write-Host "   [P]  HTML Preview | [T] Automated Tests | [B] ClearType Tuner | [N] noMeiryoUI | [0] Exit" -ForegroundColor Gray
Write-Host "   Tip: Open SystemFontSwitcher.exe to mix & preview all 100 open-source fonts!" -ForegroundColor DarkCyan
Write-Host $line -ForegroundColor Cyan

$choice = Read-Host "Select option (1..12 / R / L / P / T / B / N / 0)"
try {
    switch ($choice.Trim().ToUpper()) {
        "1"  { Apply-Combo "Inter + SUIT"                     "InterSUIT" }
        "2"  { Apply-Combo "Inter + Wanted Sans"              "InterWanted" }
        "3"  { Apply-Combo "Inter Only (Windows Korean)"      "InterMalgun" }
        "4"  { Apply-Combo "Pretendard GOV"                   "PretendardGOV" }
        "5"  { Apply-Combo "Plus Jakarta Sans + SUIT"         "JakartaSUIT" }
        "6"  { Apply-Combo "Lexend + SUIT"                    "LexendSUIT" }
        "7"  { Apply-Combo "Be Vietnam Pro + SUIT"            "BeVietnamSUIT" }
        "8"  { Apply-Combo "IBM Plex Sans + IBM Plex Sans KR" "IBMPlexKR" }
        "9"  { Apply-Combo "Quicksand + NanumSquare Round"    "QuicksandRound" }
        "10" { Apply-Combo "Nunito + Tmoney RoundWind"        "NunitoRoundWind" }
        "11" { Apply-Combo "Inter + BIZ UDPGothic"            "InterBIZJP" }
        "12" { Apply-Combo "Nunito + LXGW Marker Gothic"      "NunitoMarkerZH" }
        "R"  { Restore-Default }
        "L"  { Set-LegacyDialogFont }
        "P"  { Start-Process (Join-Path $root "Font_Preview.html") }
        "T"  { & (Join-Path $root "Test_Font_Switcher.ps1") }
        "B"  { $exe = if ($env:PROCESSOR_ARCHITECTURE -eq "ARM64") { "BetterClearTypeTuner-ARM64.exe" } else { "BetterClearTypeTuner.exe" }
               Start-Process (Join-Path $root "BetterClearTypeTuner\$exe") }
        "N"  { Start-Process (Join-Path $root "noMeiryoUI\noMeiryoUI.exe") }
        default { Write-Host "Exited." -ForegroundColor Gray }
    }
} catch {
    Write-Host "`n  [ERROR] $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "  If an error occurred mid-way, reopen this script and press [R] to restore." -ForegroundColor Yellow
}
Read-Host "Press Enter to close"
