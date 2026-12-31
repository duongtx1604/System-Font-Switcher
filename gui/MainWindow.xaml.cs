using System;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Media;
using SystemFontSwitcher.Models;
using SystemFontSwitcher.Services;

namespace SystemFontSwitcher
{
    public partial class MainWindow : Window
    {
        private readonly FontEngineService _engine;
        private FontCatalog _catalog;
        private bool _isDark = true;
        private bool _isBusy = false;

        public MainWindow()
        {
            InitializeComponent();
            string appDir = AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\');
            // Support running from gui\bin or root folder
            if (!File.Exists(Path.Combine(appDir, "catalog.json")) && File.Exists(Path.Combine(appDir, "..", "catalog.json")))
                appDir = Path.GetFullPath(Path.Combine(appDir, ".."));

            _engine = new FontEngineService(appDir);
            LoadData();
        }

        private void LoadData()
        {
            try
            {
                _catalog = _engine.LoadCatalog();
                LstPresets.ItemsSource = _catalog.presets;
                if (_catalog.presets.Count > 0) LstPresets.SelectedIndex = 0;

                CmbBaseLatin.ItemsSource = _catalog.latinFonts;
                if (_catalog.latinFonts.Count > 0) CmbBaseLatin.SelectedIndex = 0;

                if (_catalog.scriptPacks != null && _catalog.scriptPacks.ContainsKey("ko"))
                {
                    CmbKoreanPack.ItemsSource = _catalog.scriptPacks["ko"];
                    CmbKoreanPack.SelectedIndex = _catalog.scriptPacks["ko"].Count > 1 ? 1 : 0;
                    int latCount = _catalog.latinFonts.Count;
                    int koCount = _catalog.scriptPacks["ko"].Count(x => x.id != "None");
                    int totalMixes = latCount * (koCount + 1);
                    if (TxtCustomSubtitle != null)
                        TxtCustomSubtitle.Text = $"{latCount} Latin/VN × {koCount} Korean (+ Latin-Only) = {totalMixes} mixes — auto-matched in optical height, stroke weight, baseline & rhythm.";
                }

                RefreshSystemStatus();
                UpdateCustomPreview();
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Failed to load catalog.json:\n{ex.Message}", "System Font Switcher", MessageBoxButton.OK, MessageBoxImage.Error);
            }
        }

        private void RefreshSystemStatus()
        {
            string active = _engine.GetActiveSegoeUiFont();
            bool hasBackup = _engine.HasBackupState();
            TxtFooterStatus.Text = $"Active: {active}";
            TxtAboutActiveFont.Text = $"Segoe UI (TrueType): {active}";
            TxtAboutBackup.Text = hasBackup
                ? $"Original state snapshot: Saved ({_engine.StateFilePath})"
                : "Original state snapshot: Will be created automatically on first apply";
        }

        private void TitleBar_MouseLeftButtonDown(object sender, MouseButtonEventArgs e)
        {
            if (e.ChangedButton == MouseButton.Left) DragMove();
        }

        private void BtnMinimize_Click(object sender, RoutedEventArgs e) => WindowState = WindowState.Minimized;
        private void BtnClose_Click(object sender, RoutedEventArgs e) => Close();

        private void BtnThemeToggle_Click(object sender, RoutedEventArgs e)
        {
            _isDark = !_isDark;
            var res = Application.Current.Resources;
            if (_isDark)
            {
                // Catppuccin Mocha (Modern Ditto Dark)
                res["BgWindow"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#1E1E2E"));
                res["BgSidebar"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#181825"));
                res["BgSurface"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#252538"));
                res["BgSurfaceHover"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#313244"));
                res["BgInput"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#2A2B3D"));
                res["BorderSubtle"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#3B3D52"));
                res["AccentBrush"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#CBA6F7"));
                res["AccentHoverBrush"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#D9BEFB"));
                res["AccentFgBrush"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#1E1E2E"));
                res["TextPrimary"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#CDD6F4"));
                res["TextSecondary"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#A6ADC8"));
                BtnThemeToggle.Content = "Light Mode";
            }
            else
            {
                // Catppuccin Latte (Modern Ditto Light)
                res["BgWindow"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#EFF1F5"));
                res["BgSidebar"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#E6E9EF"));
                res["BgSurface"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#FFFFFF"));
                res["BgSurfaceHover"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#DCE0E8"));
                res["BgInput"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#FFFFFF"));
                res["BorderSubtle"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#CCD0DA"));
                res["AccentBrush"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#8839EF"));
                res["AccentHoverBrush"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#722ED1"));
                res["AccentFgBrush"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#FFFFFF"));
                res["TextPrimary"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#4C4F69"));
                res["TextSecondary"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#6C6F85"));
                BtnThemeToggle.Content = "Dark Mode";
            }
        }

        private void Nav_Checked(object sender, RoutedEventArgs e)
        {
            if (ViewPresets == null) return;
            ViewPresets.Visibility = NavPresets.IsChecked == true ? Visibility.Visible : Visibility.Collapsed;
            ViewCustom.Visibility = NavCustom.IsChecked == true ? Visibility.Visible : Visibility.Collapsed;
            ViewDisplay.Visibility = NavDisplay.IsChecked == true ? Visibility.Visible : Visibility.Collapsed;
            ViewTests.Visibility = NavTests.IsChecked == true ? Visibility.Visible : Visibility.Collapsed;
            ViewAbout.Visibility = NavAbout.IsChecked == true ? Visibility.Visible : Visibility.Collapsed;
            UpdateApplyButtonLabel();
        }

        private void UpdateApplyButtonLabel()
        {
            if (BtnApply == null) return;
            if (NavCustom?.IsChecked == true)
            {
                var (latin, ko, comboId) = GetCurrentCustomSelection();
                bool built = _engine.IsComboBuilt(comboId);
                BtnApply.Content = built ? "Apply Custom Mix" : "Build & Apply Mix";
            }
            else
            {
                BtnApply.Content = "Apply Font";
            }
        }

        private FontFamily LoadPreviewFontFamily(string comboId, LatinFontEntry latin, ScriptPackEntry ko)
        {
            // Prefer the actual pre-merged .ttf (exact balanced output!)
            string mergedRegular = Path.Combine(_engine.RootDir, "fonts", "Merged", comboId, $"SFS-{comboId}-Regular.ttf");
            if (File.Exists(mergedRegular))
            {
                string folderUri = new Uri(Path.GetDirectoryName(mergedRegular) + "\\").AbsoluteUri;
                return new FontFamily(new Uri(folderUri), "./#SFSwitch");
            }

            // Fallback live composite preview from source TTFs
            string spec = "";
            if (latin != null && !string.IsNullOrEmpty(latin.previewFile))
            {
                string lp = Path.Combine(_engine.RootDir, "fonts", latin.folder, latin.previewFile);
                if (File.Exists(lp))
                {
                    var fam = Fonts.GetFontFamilies(lp).FirstOrDefault();
                    if (fam != null) spec = fam.Source;
                }
            }
            if (ko != null && !string.IsNullOrEmpty(ko.folder) && !string.IsNullOrEmpty(ko.previewFile))
            {
                string kp = Path.Combine(_engine.RootDir, "fonts", ko.folder, ko.previewFile);
                if (File.Exists(kp))
                {
                    var kfam = Fonts.GetFontFamilies(kp).FirstOrDefault();
                    if (kfam != null) spec = string.IsNullOrEmpty(spec) ? kfam.Source : $"{spec}, {kfam.Source}";
                }
            }
            return string.IsNullOrEmpty(spec) ? new FontFamily("Segoe UI") : new FontFamily(spec);
        }

        private void LstPresets_SelectionChanged(object sender, SelectionChangedEventArgs e)
        {
            if (LstPresets.SelectedItem is not PresetEntry p || _catalog == null) return;
            var latin = _catalog.latinFonts.FirstOrDefault(x => x.id == p.latin);
            string koId = (p.scripts != null && p.scripts.ContainsKey("ko")) ? p.scripts["ko"] : "None";
            var ko = _catalog.scriptPacks.ContainsKey("ko") ? _catalog.scriptPacks["ko"].FirstOrDefault(x => x.id == koId) : null;

            TxtPresetPreviewTitle.Text = $"Live DirectWrite Preview — {p.name}";
            TxtLivePreview.FontFamily = LoadPreviewFontFamily(p.id, latin, ko);
        }

        private (LatinFontEntry latin, ScriptPackEntry ko, string comboId) GetCurrentCustomSelection()
        {
            var latin = CmbBaseLatin.SelectedItem as LatinFontEntry;
            var ko = CmbKoreanPack.SelectedItem as ScriptPackEntry;
            if (latin == null || _catalog == null) return (null, null, "");
            string comboId = _engine.ResolveComboId(_catalog, latin.id, ko?.id ?? "None");
            return (latin, ko, comboId);
        }

        private void CustomMix_SelectionChanged(object sender, SelectionChangedEventArgs e) => UpdateCustomPreview();

        private void UpdateCustomPreview()
        {
            if (_catalog == null || TxtCustomPreview == null) return;
            var (latin, ko, comboId) = GetCurrentCustomSelection();
            if (latin == null) return;

            bool built = _engine.IsComboBuilt(comboId);
            string koLabel = (ko == null || ko.id == "None") ? "Latin Only" : ko.name;
            string previewKind = built ? "Exact Optical Merged Font" : "Source Preview (click Build & Preview for exact match)";
            TxtCustomPreviewHeader.Text = $"{latin.name} + {koLabel}  ·  {previewKind}";
            TxtCustomPreview.FontFamily = LoadPreviewFontFamily(comboId, latin, ko);
            TxtCustomStatus.Text = built
                ? $"Ready (pre-built: {comboId}) — balanced height, stem & baseline"
                : $"On-demand mix ({comboId}) — auto-balances stem & height when built";
            if (BtnBuildPreview != null)
                BtnBuildPreview.Visibility = built ? Visibility.Collapsed : Visibility.Visible;
            UpdateApplyButtonLabel();
        }

        private void PreviewSize_Click(object sender, RoutedEventArgs e)
        {
            if (sender is Button btn && double.TryParse(btn.Tag?.ToString(), out double sz))
                TxtLivePreview.FontSize = sz;
        }

        private void PreviewBold_Click(object sender, RoutedEventArgs e)
        {
            bool isBold = TxtLivePreview.FontWeight == FontWeights.Bold;
            TxtLivePreview.FontWeight = isBold ? FontWeights.Normal : FontWeights.Bold;
            if (BtnPresetBold != null) BtnPresetBold.Content = isBold ? "Bold" : "Regular";
        }

        private void CustomPreviewSize_Click(object sender, RoutedEventArgs e)
        {
            if (sender is Button btn && double.TryParse(btn.Tag?.ToString(), out double sz))
                TxtCustomPreview.FontSize = sz;
        }

        private void CustomPreviewBold_Click(object sender, RoutedEventArgs e)
        {
            bool isBold = TxtCustomPreview.FontWeight == FontWeights.Bold;
            TxtCustomPreview.FontWeight = isBold ? FontWeights.Normal : FontWeights.Bold;
            if (BtnCustomBold != null) BtnCustomBold.Content = isBold ? "Bold" : "Regular";
        }

        private async void BtnBuildPreview_Click(object sender, RoutedEventArgs e)
        {
            if (_isBusy) return;
            var (latin, ko, comboId) = GetCurrentCustomSelection();
            if (latin == null) return;
            string koId = ko?.id ?? "None";
            string label = koId == "None" ? $"{latin.name} (Latin Only)" : $"{latin.name} + {ko.name}";

            SetBusy(true, $"Building optically balanced preview for {label}...");
            var buildRes = await _engine.BuildCustomComboAsync(latin.id, koId, comboId);
            if (!buildRes.Success)
            {
                SetBusy(false, "Build failed");
                MessageBox.Show($"Could not build {label}:\n\n{buildRes.Error}\n{buildRes.Output}", "Build Error", MessageBoxButton.OK, MessageBoxImage.Error);
                return;
            }
            UpdateCustomPreview();
            SetBusy(false, $"Built & previewing exact merged font: {label}");
        }

        private void TuningSlider_ValueChanged(object sender, RoutedPropertyChangedEventArgs<double> e)
        {
            if (LblGamma == null || LblContrast == null || LblWinPx == null || LblTextScale == null) return;
            LblGamma.Text = ((int)SldGamma.Value).ToString();
            LblContrast.Text = ((int)SldContrast.Value).ToString();
            LblWinPx.Text = $"{(int)SldWinPx.Value} px";
            LblTextScale.Text = $"{(int)SldTextScale.Value}%";
        }

        private DisplayTuningOptions GetTuning() => new DisplayTuningOptions
        {
            Gamma = (int)SldGamma.Value,
            Contrast = (int)SldContrast.Value,
            WindowPx = (int)SldWinPx.Value,
            TextScale = (int)SldTextScale.Value
        };

        private void SetBusy(bool busy, string status)
        {
            _isBusy = busy;
            BtnApply.IsEnabled = !busy;
            BtnRestore.IsEnabled = !busy;
            if (BtnRunTests != null) BtnRunTests.IsEnabled = !busy;
            if (BtnBuildPreview != null) BtnBuildPreview.IsEnabled = !busy;
            TxtFooterStatus.Text = status;
        }

        private async void BtnApply_Click(object sender, RoutedEventArgs e)
        {
            if (_isBusy) return;
            string comboId;
            string label;
            string latinId = null;
            string koId = null;

            if (NavCustom.IsChecked == true)
            {
                var (latin, ko, cid) = GetCurrentCustomSelection();
                if (latin == null) return;
                comboId = cid;
                latinId = latin.id;
                koId = ko?.id ?? "None";
                label = koId == "None" ? $"{latin.name} (Latin Only)" : $"{latin.name} + {ko.name}";
            }
            else
            {
                if (LstPresets.SelectedItem is not PresetEntry p) return;
                comboId = p.id;
                label = p.name;
                latinId = p.latin;
                koId = (p.scripts != null && p.scripts.ContainsKey("ko")) ? p.scripts["ko"] : "None";
            }

            if (!_engine.IsComboBuilt(comboId))
            {
                SetBusy(true, $"Building balanced merged font for {label}...");
                var buildRes = await _engine.BuildCustomComboAsync(latinId, koId, comboId);
                if (!buildRes.Success)
                {
                    SetBusy(false, "Build failed");
                    MessageBox.Show($"Could not merge {label}:\n\n{buildRes.Error}\n{buildRes.Output}", "Build Error", MessageBoxButton.OK, MessageBoxImage.Error);
                    return;
                }
            }

            SetBusy(true, $"Applying {label} (UAC prompt may appear)...");
            var res = await _engine.ApplyComboAsync(comboId, label, GetTuning());
            RefreshSystemStatus();
            UpdateCustomPreview();
            SetBusy(false, res.Success ? $"Applied: {label} (Restart required)" : "Apply cancelled or failed");

            if (res.Success)
            {
                var ask = MessageBox.Show(
                    $"Successfully applied '{label}'!\n\nWindows needs to restart to reload system fonts across all apps. Restart now?",
                    "Font Applied", MessageBoxButton.YesNo, MessageBoxImage.Information);
                if (ask == MessageBoxResult.Yes)
                    Process.Start("shutdown.exe", "/r /t 0");
            }
            else if (!string.IsNullOrWhiteSpace(res.Error))
            {
                MessageBox.Show($"Could not apply font:\n\n{res.Error}", "System Font Switcher", MessageBoxButton.OK, MessageBoxImage.Warning);
            }
        }

        private async void BtnRestore_Click(object sender, RoutedEventArgs e)
        {
            if (_isBusy) return;
            var confirm = MessageBox.Show(
                "Restore Windows 10/11 back to its original fonts, ClearType, and display metrics?",
                "Restore Windows Default", MessageBoxButton.YesNo, MessageBoxImage.Question);
            if (confirm != MessageBoxResult.Yes) return;

            SetBusy(true, "Restoring original Windows state...");
            var res = await _engine.RestoreDefaultAsync();
            RefreshSystemStatus();
            SetBusy(false, res.Success ? "Restored to Windows Default (Restart required)" : "Restore cancelled or failed");

            if (res.Success)
            {
                var ask = MessageBox.Show("Original Windows fonts restored! Restart now to apply?", "Restored", MessageBoxButton.YesNo, MessageBoxImage.Information);
                if (ask == MessageBoxResult.Yes) Process.Start("shutdown.exe", "/r /t 0");
            }
        }

        private async void BtnApplyDisplay_Click(object sender, RoutedEventArgs e)
        {
            if (_isBusy) return;
            SetBusy(true, "Applying display & ClearType tuning...");
            var res = await _engine.ApplyDisplayOnlyAsync(GetTuning());
            SetBusy(false, res.Success ? "Display & ClearType settings updated" : "Failed to update display settings");
            if (res.Success)
                MessageBox.Show("ClearType & WindowMetrics updated! Sign out or restart to see full effect.", "Display Updated", MessageBoxButton.OK, MessageBoxImage.Information);
        }

        private async void BtnLegacyDialog_Click(object sender, RoutedEventArgs e)
        {
            if (_isBusy) return;
            SetBusy(true, "Applying legacy Win32 dialog font fix...");
            var res = await _engine.ApplyLegacyDialogFixAsync();
            SetBusy(false, res.Success ? "Legacy Win32 dialog fix applied (Restart required)" : "Failed");
            if (res.Success)
                MessageBox.Show("Legacy Win32 dialog mapping applied! Restart to apply.", "Done", MessageBoxButton.OK, MessageBoxImage.Information);
        }

        private async void BtnRunTests_Click(object sender, RoutedEventArgs e)
        {
            if (_isBusy) return;
            SetBusy(true, "Running automated verification & live GDI pixel tests...");
            TxtTestOutput.Text = "Running Test_Font_Switcher.ps1...\n";
            var res = await _engine.RunTestsAsync();
            TxtTestOutput.Text = string.IsNullOrWhiteSpace(res.Output) ? res.Error : res.Output;
            TxtTestSummary.Text = res.Success ? "All checks completed!" : "Some checks reported issues";
            SetBusy(false, "Verification finished");
        }

        private void BtnOpenBctt_Click(object sender, RoutedEventArgs e)
        {
            string exe = Path.Combine(_engine.RootDir, "BetterClearTypeTuner", "BetterClearTypeTuner.exe");
            if (File.Exists(exe)) Process.Start(exe);
        }

        private void BtnOpenNoMeiryo_Click(object sender, RoutedEventArgs e)
        {
            string exe = Path.Combine(_engine.RootDir, "noMeiryoUI", "noMeiryoUI.exe");
            if (File.Exists(exe)) Process.Start(exe);
        }

        private void OpenUrl_Click(object sender, RoutedEventArgs e)
        {
            if (sender is Button btn && btn.Tag is string url)
                Process.Start(new ProcessStartInfo(url) { UseShellExecute = true });
        }
    }
}
