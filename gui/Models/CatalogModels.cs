using System.Collections.Generic;

namespace SystemFontSwitcher.Models
{
    public class FontCatalog
    {
        public string engineVersion { get; set; }
        public string schemaVersion { get; set; }
        public List<LatinFontEntry> latinFonts { get; set; } = new List<LatinFontEntry>();
        public Dictionary<string, List<ScriptPackEntry>> scriptPacks { get; set; } = new Dictionary<string, List<ScriptPackEntry>>();
        public List<PresetEntry> presets { get; set; } = new List<PresetEntry>();
    }

    public class LatinFontEntry
    {
        public string id { get; set; }
        public string name { get; set; }
        public string folder { get; set; }
        public string style { get; set; }
        public bool vietnamese { get; set; }
        public List<string> builtInScripts { get; set; }
        public string previewFile { get; set; }
        public bool onDemand { get; set; }

        public override string ToString() => $"{name}  —  {style}";
    }

    public class ScriptPackEntry
    {
        public string id { get; set; }
        public string name { get; set; }
        public string folder { get; set; }
        public string variant { get; set; }
        public string category { get; set; }
        public string style { get; set; }
        public string previewFile { get; set; }
        public bool onDemand { get; set; }

        public override string ToString() => id == "None" ? name : $"{name}  —  {style}";
    }

    public class PresetEntry
    {
        public string id { get; set; }
        public string key { get; set; }
        public string name { get; set; }
        public string badge { get; set; }
        public string description { get; set; }
        public string latin { get; set; }
        public Dictionary<string, string> scripts { get; set; } = new Dictionary<string, string>();
        public bool IsBuilt { get; set; }
    }

    public class DisplayTuningOptions
    {
        public int Gamma { get; set; } = 1800;
        public int Contrast { get; set; } = 150;
        public int WindowPx { get; set; } = 13;
        public int TextScale { get; set; } = 108;
    }

    public class EngineResult
    {
        public bool Success { get; set; }
        public int ExitCode { get; set; }
        public string Output { get; set; }
        public string Error { get; set; }
    }
}
