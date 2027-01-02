using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Runtime.Serialization.Json;
using System.Security.Principal;
using System.Text;
using System.Threading.Tasks;
using Microsoft.Win32;
using SystemFontSwitcher.Models;

namespace SystemFontSwitcher.Services
{
    public class FontEngineService
    {
        public string RootDir { get; }
        public string CatalogPath => Path.Combine(RootDir, "catalog.json");
        public string ApplierScriptPath => Path.Combine(RootDir, "Switch_System_Font.ps1");
        public string MergerScriptPath => Path.Combine(RootDir, "Build_Merged_Fonts.py");
        public string TestScriptPath => Path.Combine(RootDir, "Test_Font_Switcher.ps1");
        public string StateFilePath => Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.CommonApplicationData), "SystemFontSwitcher", "state.json");

        private string _engineVersion = "";

        public FontEngineService(string rootDir)
        {
            RootDir = rootDir;
        }

        public bool IsAdministrator()
        {
            try
            {
                using var id = WindowsIdentity.GetCurrent();
                return new WindowsPrincipal(id).IsInRole(WindowsBuiltInRole.Administrator);
            }
            catch { return false; }
        }

        public FontCatalog LoadCatalog()
        {
            if (!File.Exists(CatalogPath))
                throw new FileNotFoundException("catalog.json not found", CatalogPath);

            var settings = new DataContractJsonSerializerSettings { UseSimpleDictionaryFormat = true };
            var serializer = new DataContractJsonSerializer(typeof(FontCatalog), settings);
            using var fs = File.OpenRead(CatalogPath);
            var catalog = serializer.ReadObject(fs) as FontCatalog ?? new FontCatalog();
            _engineVersion = catalog.engineVersion ?? "";
            foreach (var p in catalog.presets)
            {
                p.IsBuilt = IsComboBuilt(p.id);
            }
            return catalog;
        }

        public bool IsComboBuilt(string comboId)
        {
            string dir = Path.Combine(RootDir, "fonts", "Merged", comboId);
            // A custom mix built by an older engine still has that engine's defects: offer to rebuild it.
            if (comboId.StartsWith("Custom_", StringComparison.Ordinal))
            {
                string stamp = Path.Combine(dir, "engine.txt");
                if (!File.Exists(stamp) || File.ReadAllText(stamp).Trim() != _engineVersion) return false;
            }
            return File.Exists(Path.Combine(dir, $"SFS-{comboId}-Regular.ttf"))
                && File.Exists(Path.Combine(dir, $"SFS-{comboId}-Bold.ttf"))
                && File.Exists(Path.Combine(dir, $"SFS-{comboId}-Variable.ttc"));
        }

        public bool IsLatinFontCached(LatinFontEntry entry)
        {
            if (entry == null || string.IsNullOrEmpty(entry.folder)) return true;
            string folderPath = Path.Combine(RootDir, "fonts", entry.folder.Replace('/', Path.DirectorySeparatorChar));
            string preview = string.IsNullOrEmpty(entry.previewFile) ? $"{entry.id}-Regular.ttf" : entry.previewFile;
            return File.Exists(Path.Combine(folderPath, preview));
        }

        public bool IsScriptPackCached(ScriptPackEntry entry)
        {
            if (entry == null || entry.id == "None" || string.IsNullOrEmpty(entry.folder)) return true;
            string folderPath = Path.Combine(RootDir, "fonts", entry.folder.Replace('/', Path.DirectorySeparatorChar));
            string preview = string.IsNullOrEmpty(entry.previewFile) ? $"{entry.id}-Regular.ttf" : entry.previewFile;
            return File.Exists(Path.Combine(folderPath, preview));
        }

        public string ResolveComboId(FontCatalog catalog, string latinId, Dictionary<string, string> scripts, string hanPriority = "ja")
        {
            var active = new Dictionary<string, string>();
            if (scripts != null)
            {
                foreach (var kv in scripts)
                {
                    if (!string.IsNullOrEmpty(kv.Value) && kv.Value != "None")
                        active[kv.Key] = kv.Value;
                }
            }

            // Match existing Quick Preset when active script map matches identically
            var match = catalog.presets.FirstOrDefault(p =>
            {
                if (!string.Equals(p.latin, latinId, StringComparison.OrdinalIgnoreCase)) return false;
                var pActive = (p.scripts ?? new Dictionary<string, string>())
                    .Where(kv => !string.IsNullOrEmpty(kv.Value) && kv.Value != "None")
                    .ToDictionary(kv => kv.Key, kv => kv.Value);
                if (pActive.Count != active.Count) return false;
                return pActive.All(kv => active.ContainsKey(kv.Key) && string.Equals(active[kv.Key], kv.Value, StringComparison.OrdinalIgnoreCase));
            });
            if (match != null) return match.id;

            if (active.Count == 0) return $"Custom_{latinId}_Only";

            var parts = new List<string>();
            if (active.ContainsKey("ko")) parts.Add($"ko_{active["ko"]}");
            var hanOrder = hanPriority == "zh" ? new[] { "zh", "ja" } : new[] { "ja", "zh" };
            foreach (var h in hanOrder)
                if (active.ContainsKey(h)) parts.Add($"{h}_{active[h]}");
            foreach (var kv in active)
                if (kv.Key != "ko" && kv.Key != "ja" && kv.Key != "zh")
                    parts.Add($"{kv.Key}_{kv.Value}");

            return $"Custom_{latinId}_{string.Join("_", parts)}";
        }

        public string GetActiveSegoeUiFont()
        {
            try
            {
                using var key = Registry.LocalMachine.OpenSubKey(@"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts");
                return key?.GetValue("Segoe UI (TrueType)") as string ?? "segoeui.ttf";
            }
            catch { return "Unknown"; }
        }

        public bool HasBackupState() => File.Exists(StateFilePath);

        public (string exe, string prefixArgs) FindPythonRunner()
        {
            foreach (var cmd in new[] { "python", "py" })
            {
                try
                {
                    var psi = new ProcessStartInfo(cmd, "-c \"import fontTools\"")
                    {
                        UseShellExecute = false,
                        RedirectStandardOutput = true,
                        RedirectStandardError = true,
                        CreateNoWindow = true
                    };
                    using var p = Process.Start(psi);
                    p.WaitForExit(4000);
                    if (p.ExitCode == 0) return (cmd, "");
                }
                catch { }
            }
            // Fallback to uv (zero-install fontTools runner)
            try
            {
                var psi = new ProcessStartInfo("uv", "--version")
                {
                    UseShellExecute = false,
                    RedirectStandardOutput = true,
                    RedirectStandardError = true,
                    CreateNoWindow = true
                };
                using var p = Process.Start(psi);
                p.WaitForExit(3000);
                if (p.ExitCode == 0) return ("uv", "run --with fonttools python ");
            }
            catch { }
            return (null, null);
        }

        public async Task<EngineResult> BuildCustomComboAsync(string latinId, Dictionary<string, string> scripts, string hanPriority, string comboId)
        {
            var (exe, prefix) = FindPythonRunner();
            if (string.IsNullOrEmpty(exe))
            {
                return new EngineResult
                {
                    Success = false,
                    ExitCode = -1,
                    Error = "Python + fontTools (or uv) is required to build a brand-new custom combination.\nInstall with: pip install fonttools"
                };
            }

            var args = new StringBuilder($"{prefix}\"{MergerScriptPath}\" --latin \"{latinId}\" --out-name \"{comboId}\" --han-priority \"{hanPriority}\"");
            if (scripts != null)
            {
                foreach (var kv in scripts)
                {
                    if (!string.IsNullOrEmpty(kv.Value) && kv.Value != "None")
                        args.Append($" --script \"{kv.Key}:{kv.Value}\"");
                }
            }

            return await RunProcessCaptureAsync(exe, args.ToString(), RootDir);
        }

        private static string PsLiteral(string value) => "'" + (value ?? "").Replace("'", "''") + "'";

        private static string EncodePsCommand(string script)
            => Convert.ToBase64String(Encoding.Unicode.GetBytes(script));

        public async Task<EngineResult> ApplyComboAsync(string comboId, string label, DisplayTuningOptions tuning)
        {
            string cmd = $"& {PsLiteral(ApplierScriptPath)} " +
                         $"-ApplyComboId {PsLiteral(comboId)} -ApplyLabel {PsLiteral(label)} " +
                         $"-Gamma {tuning.Gamma} -Contrast {tuning.Contrast} -WindowPx {tuning.WindowPx} -TextScale {tuning.TextScale} -NoPrompt";
            return await RunPowerShellElevatedAsync(cmd);
        }

        public async Task<EngineResult> ApplyDisplayOnlyAsync(DisplayTuningOptions tuning)
        {
            string cmd = $"& {PsLiteral(ApplierScriptPath)} " +
                         $"-ApplyDisplayOnly -Gamma {tuning.Gamma} -Contrast {tuning.Contrast} -WindowPx {tuning.WindowPx} -TextScale {tuning.TextScale} -NoPrompt";
            return await RunPowerShellElevatedAsync(cmd);
        }

        public async Task<EngineResult> RestoreDefaultAsync()
        {
            string cmd = $"& {PsLiteral(ApplierScriptPath)} -Restore -NoPrompt";
            return await RunPowerShellElevatedAsync(cmd);
        }

        public async Task<EngineResult> ApplyLegacyDialogFixAsync()
        {
            string cmd = $"& {PsLiteral(ApplierScriptPath)} -LegacyDialog -NoPrompt";
            return await RunPowerShellElevatedAsync(cmd);
        }

        public async Task<EngineResult> RunTestsAsync()
        {
            string encoded = EncodePsCommand($"[Console]::OutputEncoding = [Text.Encoding]::UTF8; $ProgressPreference = 'SilentlyContinue'; & {PsLiteral(TestScriptPath)}; exit $LASTEXITCODE");
            return await RunProcessCaptureAsync("powershell.exe", $"-NoProfile -ExecutionPolicy Bypass -EncodedCommand {encoded}", RootDir);
        }

        private async Task<EngineResult> RunPowerShellElevatedAsync(string psCommand)
        {
            if (IsAdministrator())
            {
                string directEncoded = EncodePsCommand($"[Console]::OutputEncoding = [Text.Encoding]::UTF8; {psCommand}; exit $LASTEXITCODE");
                return await RunProcessCaptureAsync("powershell.exe", $"-NoProfile -ExecutionPolicy Bypass -EncodedCommand {directEncoded}", RootDir);
            }

            // Elevate cleanly via UAC using UTF-16LE -EncodedCommand so parentheses/spaces/Unicode in labels or paths never break quoting
            string logFile = Path.Combine(Path.GetTempPath(), $"sfs_op_{Guid.NewGuid():N}.log");
            string wrappedScript =
                $"$ProgressPreference = 'SilentlyContinue'; " +
                $"try {{ {psCommand} *>&1 | Out-File -LiteralPath {PsLiteral(logFile)} -Encoding UTF8; exit $LASTEXITCODE }} " +
                $"catch {{ $_.Exception.Message | Out-File -LiteralPath {PsLiteral(logFile)} -Encoding UTF8 -Append; exit 1 }}";
            string encoded = EncodePsCommand(wrappedScript);
            string wrappedArgs = $"-NoProfile -ExecutionPolicy Bypass -EncodedCommand {encoded}";

            return await Task.Run(() =>
            {
                try
                {
                    var psi = new ProcessStartInfo("powershell.exe", wrappedArgs)
                    {
                        UseShellExecute = true,
                        Verb = "runas",
                        WindowStyle = ProcessWindowStyle.Hidden,
                        WorkingDirectory = RootDir
                    };
                    using var proc = Process.Start(psi);
                    proc.WaitForExit();
                    string log = File.Exists(logFile) ? File.ReadAllText(logFile, Encoding.UTF8).Trim() : "";
                    try { File.Delete(logFile); } catch { }
                    return new EngineResult
                    {
                        Success = proc.ExitCode == 0,
                        ExitCode = proc.ExitCode,
                        Output = log,
                        Error = proc.ExitCode == 0 ? "" : log
                    };
                }
                catch (Exception ex)
                {
                    return new EngineResult { Success = false, ExitCode = -1, Error = ex.Message };
                }
            });
        }

        private Task<EngineResult> RunProcessCaptureAsync(string fileName, string arguments, string workDir)
        {
            return Task.Run(() =>
            {
                try
                {
                    var psi = new ProcessStartInfo(fileName, arguments)
                    {
                        UseShellExecute = false,
                        RedirectStandardOutput = true,
                        RedirectStandardError = true,
                        StandardOutputEncoding = Encoding.UTF8,
                        StandardErrorEncoding = Encoding.UTF8,
                        CreateNoWindow = true,
                        WorkingDirectory = workDir
                    };
                    using var proc = Process.Start(psi);
                    // Drain both pipes at once: reading them one after the other hangs when a download fills stderr.
                    var errTask = proc.StandardError.ReadToEndAsync();
                    string stdout = proc.StandardOutput.ReadToEnd();
                    string stderr = errTask.Result;
                    proc.WaitForExit();
                    return new EngineResult
                    {
                        Success = proc.ExitCode == 0,
                        ExitCode = proc.ExitCode,
                        Output = stdout,
                        Error = stderr
                    };
                }
                catch (Exception ex)
                {
                    return new EngineResult { Success = false, ExitCode = -1, Error = ex.Message };
                }
            });
        }
    }
}
