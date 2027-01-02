using System;
using System.Collections.Generic;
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
                LoadDemoOutlines();
                LstPresets.ItemsSource = _catalog.presets;
                if (_catalog.presets.Count > 0) LstPresets.SelectedIndex = 0;

                CmbBaseLatin.ItemsSource = _catalog.latinFonts;
                if (_catalog.latinFonts.Count > 0) CmbBaseLatin.SelectedIndex = 0;

                if (_catalog.scriptPacks != null)
                {
                    if (_catalog.scriptPacks.ContainsKey("ko"))
                    {
                        CmbKoreanPack.ItemsSource = _catalog.scriptPacks["ko"];
                        CmbKoreanPack.SelectedIndex = _catalog.scriptPacks["ko"].Count > 1 ? 1 : 0;
                    }
                    if (_catalog.scriptPacks.ContainsKey("ja"))
                    {
                        CmbJapanesePack.ItemsSource = _catalog.scriptPacks["ja"];
                        CmbJapanesePack.SelectedIndex = 0;
                    }
                    if (_catalog.scriptPacks.ContainsKey("zh"))
                    {
                        CmbChinesePack.ItemsSource = _catalog.scriptPacks["zh"];
                        CmbChinesePack.SelectedIndex = 0;
                    }

                    int latCount = _catalog.latinFonts.Count;
                    int koCount = _catalog.scriptPacks.ContainsKey("ko") ? _catalog.scriptPacks["ko"].Count(x => x.id != "None") : 0;
                    int jaCount = _catalog.scriptPacks.ContainsKey("ja") ? _catalog.scriptPacks["ja"].Count(x => x.id != "None") : 0;
                    int zhCount = _catalog.scriptPacks.ContainsKey("zh") ? _catalog.scriptPacks["zh"].Count(x => x.id != "None") : 0;
                    int total = latCount + koCount + jaCount + zhCount;
                    if (TxtCustomSubtitle != null)
                        TxtCustomSubtitle.Text = $"{total} Open-Source Families ({latCount} Latin/VN · {koCount} Korean · {jaCount} Japanese · {zhCount} Chinese) — auto-matched optically on demand.";
                }

                RefreshSystemStatus();
                UpdateCustomPreview();
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Failed to load catalog.json:\n{ex.Message}", "System Font Switcher", MessageBoxButton.OK, MessageBoxImage.Error);
            }
        }

        private void LoadDemoOutlines()
        {
            try
            {
                DemoOutlines.Load(Path.Combine(_engine.RootDir, "previews.dat"));
            }
            catch (Exception ex) when (ex is IOException || ex is InvalidDataException || ex is FormatException || ex is IndexOutOfRangeException || ex is UnauthorizedAccessException)
            {
                // Demos are optional: without them the previews fall back to the installed or cached source fonts.
                Debug.WriteLine($"previews.dat could not be read: {ex.Message}");
            }
        }

        /// <summary>Shows the stored demo while a mix is not built yet; returns false when there is none for it.</summary>
        private static bool ShowDemo(bool built, Controls.FontDemo demo, UIElement demoBox, UIElement textBox, string latinId, IEnumerable<KeyValuePair<string, string>> scripts)
        {
            bool show = !built && demo.Show(latinId, scripts);
            demoBox.Visibility = show ? Visibility.Visible : Visibility.Collapsed;
            textBox.Visibility = show ? Visibility.Collapsed : Visibility.Visible;
            return show;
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
                res["TextMuted"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#7F849C"));
                res["SuccessBrush"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#A6E3A1"));
                res["WarningBrush"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#F9E2AF"));
                res["DangerBrush"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#F38BA8"));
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
                res["TextMuted"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#8C8FA1"));
                res["SuccessBrush"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#40A02B"));
                res["WarningBrush"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#DF8E1D"));
                res["DangerBrush"] = new SolidColorBrush((Color)ColorConverter.ConvertFromString("#D20F39"));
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
                var (_, _, _, _, _, comboId) = GetCurrentCustomSelection();
                bool built = _engine.IsComboBuilt(comboId);
                BtnApply.Content = built ? "Apply Custom Mix" : "Build & Apply Mix";
            }
            else
            {
                BtnApply.Content = "Apply Font";
            }
        }

        private FontFamily LoadPreviewFontFamily(string comboId, LatinFontEntry latin, IEnumerable<ScriptPackEntry> scriptEntries)
        {
            string mergedRegular = Path.Combine(_engine.RootDir, "fonts", "Merged", comboId, $"SFS-{comboId}-Regular.ttf");
            if (File.Exists(mergedRegular))
            {
                string folderUri = new Uri(Path.GetDirectoryName(mergedRegular) + "\\").AbsoluteUri;
                return new FontFamily(new Uri(folderUri), "./#SFSwitch");
            }

            var sources = new List<string>();
            if (latin != null && !string.IsNullOrEmpty(latin.previewFile))
            {
                string lp = Path.Combine(_engine.RootDir, "fonts", latin.folder.Replace('/', Path.DirectorySeparatorChar), latin.previewFile);
                if (File.Exists(lp))
                {
                    var fam = Fonts.GetFontFamilies(lp).FirstOrDefault();
                    if (fam != null) sources.Add(fam.Source);
                }
            }
            if (scriptEntries != null)
            {
                foreach (var se in scriptEntries)
                {
                    if (se == null || se.id == "None" || string.IsNullOrEmpty(se.folder) || string.IsNullOrEmpty(se.previewFile)) continue;
                    string sp = Path.Combine(_engine.RootDir, "fonts", se.folder.Replace('/', Path.DirectorySeparatorChar), se.previewFile);
                    if (File.Exists(sp))
                    {
                        var sfam = Fonts.GetFontFamilies(sp).FirstOrDefault();
                        if (sfam != null) sources.Add(sfam.Source);
                    }
                }
            }
            return sources.Count == 0 ? new FontFamily("Segoe UI") : new FontFamily(string.Join(", ", sources));
        }

        private void LstPresets_SelectionChanged(object sender, SelectionChangedEventArgs e)
        {
            if (LstPresets.SelectedItem is not PresetEntry p || _catalog == null) return;
            var latin = _catalog.latinFonts.FirstOrDefault(x => x.id == p.latin);
            var list = new List<ScriptPackEntry>();
            if (p.scripts != null)
            {
                foreach (var kv in p.scripts)
                {
                    if (_catalog.scriptPacks.ContainsKey(kv.Key))
                    {
                        var entry = _catalog.scriptPacks[kv.Key].FirstOrDefault(x => x.id == kv.Value);
                        if (entry != null) list.Add(entry);
                    }
                }
            }

            TxtPresetPreviewTitle.Text = $"Live DirectWrite Preview — {p.name}";
            TxtLivePreview.FontFamily = LoadPreviewFontFamily(p.id, latin, list);
            ShowDemo(_engine.IsComboBuilt(p.id), DemoPreset, BoxDemoPreset, TxtLivePreview, p.latin, p.scripts ?? new Dictionary<string, string>());
        }

        private (LatinFontEntry latin, ScriptPackEntry ko, ScriptPackEntry ja, ScriptPackEntry zh, string hanPriority, string comboId) GetCurrentCustomSelection()
        {
            var latin = CmbBaseLatin?.SelectedItem as LatinFontEntry;
            var ko = CmbKoreanPack?.SelectedItem as ScriptPackEntry;
            var ja = CmbJapanesePack?.SelectedItem as ScriptPackEntry;
            var zh = CmbChinesePack?.SelectedItem as ScriptPackEntry;
            string hanPriority = (CmbHanPriority?.SelectedItem as ComboBoxItem)?.Tag as string ?? "ja";
            if (latin == null || _catalog == null) return (null, null, null, null, hanPriority, "");

            var scripts = BuildScriptsDict(ko, ja, zh);
            string comboId = _engine.ResolveComboId(_catalog, latin.id, scripts, hanPriority);
            return (latin, ko, ja, zh, hanPriority, comboId);
        }

        private static Dictionary<string, string> BuildScriptsDict(ScriptPackEntry ko, ScriptPackEntry ja, ScriptPackEntry zh)
        {
            var d = new Dictionary<string, string>();
            if (ko != null && ko.id != "None") d["ko"] = ko.id;
            if (ja != null && ja.id != "None") d["ja"] = ja.id;
            if (zh != null && zh.id != "None") d["zh"] = zh.id;
            return d;
        }

        private static string FormatMixLabel(LatinFontEntry latin, ScriptPackEntry ko, ScriptPackEntry ja, ScriptPackEntry zh)
        {
            var names = new List<string> { latin.name };
            if (ko != null && ko.id != "None") names.Add(ko.name);
            if (ja != null && ja.id != "None") names.Add(ja.name);
            if (zh != null && zh.id != "None") names.Add(zh.name);
            return names.Count == 1 ? $"{latin.name} (Latin Only)" : string.Join(" + ", names);
        }

        private void CustomMix_SelectionChanged(object sender, SelectionChangedEventArgs e) => UpdateCustomPreview();

        private void UpdateCustomPreview()
        {
            if (_catalog == null || TxtCustomPreview == null) return;
            var (latin, ko, ja, zh, hanPriority, comboId) = GetCurrentCustomSelection();
            if (latin == null) return;

            bool bothHan = (ja != null && ja.id != "None") && (zh != null && zh.id != "None");
            if (CmbHanPriority != null) CmbHanPriority.IsEnabled = bothHan;

            bool built = _engine.IsComboBuilt(comboId);
            var activeEntries = new[] { ko, ja, zh }.Where(x => x != null && x.id != "None").ToList();
            var needDownload = new List<string>();
            if (!_engine.IsLatinFontCached(latin)) needDownload.Add(latin.name);
            needDownload.AddRange(activeEntries.Where(x => !_engine.IsScriptPackCached(x)).Select(x => x.name));

            string mixLabel = FormatMixLabel(latin, ko, ja, zh);
            var previewOrder = hanPriority == "zh"
                ? new[] { ko, zh, ja }
                : new[] { ko, ja, zh };
            TxtCustomPreview.FontFamily = LoadPreviewFontFamily(comboId, latin, previewOrder);

            // Han priority decides who draws shared characters, exactly as in the merge engine.
            var demoScripts = BuildScriptsDict(ko, ja, zh).OrderBy(x => x.Key == "ko" ? 2 : x.Key == hanPriority ? 0 : 1);
            bool demo = ShowDemo(built, DemoCustom, BoxDemoCustom, TxtCustomPreview, latin.id, demoScripts);
            string previewKind = built ? "Exact Optical Merged Font" : demo ? "Demo (no download needed)" : "Source Preview (click Build & Preview for exact match)";
            TxtCustomPreviewHeader.Text = $"{mixLabel}  ·  {previewKind}";


            if (built)
                TxtCustomStatus.Text = $"Ready (pre-built: {comboId}) — balanced height, stem & baseline";
            else if (needDownload.Count > 0)
                TxtCustomStatus.Text = $"On-demand pack ({string.Join(", ", needDownload)}) — auto-downloads & balances on build";
            else
                TxtCustomStatus.Text = $"Cached sources ready ({comboId}) — auto-balances height, stem & baseline on build";

            if (BtnBuildPreview != null)
            {
                BtnBuildPreview.Visibility = built ? Visibility.Collapsed : Visibility.Visible;
                BtnBuildPreview.Content = needDownload.Count > 0 ? "Download, Build & Preview" : "Build & Preview Exact Mix";
            }
            UpdateApplyButtonLabel();
        }

        private void PreviewSize_Click(object sender, RoutedEventArgs e)
        {
            if (sender is Button btn && double.TryParse(btn.Tag?.ToString(), out double sz))
                TxtLivePreview.FontSize = DemoPreset.FontSize = sz;
        }

        private void PreviewBold_Click(object sender, RoutedEventArgs e)
        {
            bool isBold = TxtLivePreview.FontWeight == FontWeights.Bold;
            TxtLivePreview.FontWeight = isBold ? FontWeights.Normal : FontWeights.Bold;
            DemoPreset.Bold = !isBold;
            if (BtnPresetBold != null) BtnPresetBold.Content = isBold ? "Bold" : "Regular";
        }

        private void CustomPreviewSize_Click(object sender, RoutedEventArgs e)
        {
            if (sender is Button btn && double.TryParse(btn.Tag?.ToString(), out double sz))
                TxtCustomPreview.FontSize = DemoCustom.FontSize = sz;
        }

        private void CustomPreviewBold_Click(object sender, RoutedEventArgs e)
        {
            bool isBold = TxtCustomPreview.FontWeight == FontWeights.Bold;
            TxtCustomPreview.FontWeight = isBold ? FontWeights.Normal : FontWeights.Bold;
            DemoCustom.Bold = !isBold;
            if (BtnCustomBold != null) BtnCustomBold.Content = isBold ? "Bold" : "Regular";
        }

        private async void BtnBuildPreview_Click(object sender, RoutedEventArgs e)
        {
            if (_isBusy) return;
            var (latin, ko, ja, zh, hanPriority, comboId) = GetCurrentCustomSelection();
            if (latin == null) return;
            var scripts = BuildScriptsDict(ko, ja, zh);
            string label = FormatMixLabel(latin, ko, ja, zh);

            SetBusy(true, $"Downloading (if needed) & building balanced preview for {label}...");
            var buildRes = await _engine.BuildCustomComboAsync(latin.id, scripts, hanPriority, comboId);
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
            Dictionary<string, string> scripts = null;
            string hanPriority = "ja";

            if (NavCustom.IsChecked == true)
            {
                var (latin, ko, ja, zh, hp, cid) = GetCurrentCustomSelection();
                if (latin == null) return;
                comboId = cid;
                latinId = latin.id;
                scripts = BuildScriptsDict(ko, ja, zh);
                hanPriority = hp;
                label = FormatMixLabel(latin, ko, ja, zh);
            }
            else
            {
                if (LstPresets.SelectedItem is not PresetEntry p) return;
                comboId = p.id;
                label = p.name;
                latinId = p.latin;
                scripts = p.scripts ?? new Dictionary<string, string>();
            }

            if (!_engine.IsComboBuilt(comboId))
            {
                SetBusy(true, $"Downloading (if needed) & building balanced font for {label}...");
                var buildRes = await _engine.BuildCustomComboAsync(latinId, scripts, hanPriority, comboId);
                if (!buildRes.Success)
                {
                    SetBusy(false, "Build failed");
                    MessageBox.Show($"Could not merge {label}:\n\n{buildRes.Error}\n{buildRes.Output}", "Build Error", MessageBoxButton.OK, MessageBoxImage.Error);
                    return;
                }
            }

            foreach (var preset in _catalog.presets) preset.IsBuilt = _engine.IsComboBuilt(preset.id);
            LstPresets.Items.Refresh();
            LstPresets_SelectionChanged(null, null);   // a preset that was just built now shows its real font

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
            else if (!string.IsNullOrWhiteSpace(res.Error))
            {
                MessageBox.Show($"Could not restore Windows fonts:\n\n{res.Error}", "Restore Failed", MessageBoxButton.OK, MessageBoxImage.Warning);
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
            else if (!string.IsNullOrWhiteSpace(res.Error))
                MessageBox.Show($"Could not update display settings:\n\n{res.Error}", "Display Error", MessageBoxButton.OK, MessageBoxImage.Warning);
        }

        private async void BtnLegacyDialog_Click(object sender, RoutedEventArgs e)
        {
            if (_isBusy) return;
            SetBusy(true, "Applying legacy Win32 dialog font fix...");
            var res = await _engine.ApplyLegacyDialogFixAsync();
            SetBusy(false, res.Success ? "Legacy Win32 dialog fix applied (Restart required)" : "Legacy dialog fix cancelled or failed");
            if (res.Success)
                MessageBox.Show("Legacy Win32 dialog mapping applied! Restart to apply.", "Done", MessageBoxButton.OK, MessageBoxImage.Information);
            else if (!string.IsNullOrWhiteSpace(res.Error))
                MessageBox.Show($"Could not apply legacy Win32 dialog fix:\n\n{res.Error}", "Legacy Dialog Fix", MessageBoxButton.OK, MessageBoxImage.Warning);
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
            bool isArm64 = string.Equals(Environment.GetEnvironmentVariable("PROCESSOR_ARCHITECTURE"), "ARM64", StringComparison.OrdinalIgnoreCase);
            string exeName = isArm64 ? "BetterClearTypeTuner-ARM64.exe" : "BetterClearTypeTuner.exe";
            string exe = Path.Combine(_engine.RootDir, "BetterClearTypeTuner", exeName);
            if (!File.Exists(exe) && isArm64)
                exe = Path.Combine(_engine.RootDir, "BetterClearTypeTuner", "BetterClearTypeTuner.exe");
            if (File.Exists(exe))
                Process.Start(exe);
            else
                MessageBox.Show($"BetterClearTypeTuner executable was not found at:\n{exe}", "Tool Missing", MessageBoxButton.OK, MessageBoxImage.Warning);
        }

        private void BtnOpenNoMeiryo_Click(object sender, RoutedEventArgs e)
        {
            string exe = Path.Combine(_engine.RootDir, "noMeiryoUI", "noMeiryoUI.exe");
            if (File.Exists(exe))
                Process.Start(exe);
            else
                MessageBox.Show($"noMeiryoUI executable was not found at:\n{exe}", "Tool Missing", MessageBoxButton.OK, MessageBoxImage.Warning);
        }

        private void OpenUrl_Click(object sender, RoutedEventArgs e)
        {
            if (sender is Button btn && btn.Tag is string url)
                Process.Start(new ProcessStartInfo(url) { UseShellExecute = true });
        }
    }
}
