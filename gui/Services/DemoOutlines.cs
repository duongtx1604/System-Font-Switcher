using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.IO.Compression;
using System.Text;
using System.Windows.Media;

namespace SystemFontSwitcher.Services
{
    public sealed class DemoGlyph
    {
        private readonly string _path;
        private Geometry _geometry;

        public DemoGlyph(double advance, string path)
        {
            Advance = advance;
            _path = path;
        }

        public double Advance { get; }

        /// <summary>Parsed on first use; null for a space.</summary>
        public Geometry Geometry
        {
            get
            {
                if (_geometry == null && _path.Length > 0)
                {
                    _geometry = Geometry.Parse("F1" + _path);   // F1 = non-zero fill, as in fonts
                    _geometry.Freeze();
                }
                return _geometry;
            }
        }
    }

    public sealed class DemoFont
    {
        public string Text = "";
        public double CapHeight, CapMiddle, Ratio;
        public readonly Dictionary<char, DemoGlyph> Regular = new Dictionary<char, DemoGlyph>();
        public readonly Dictionary<char, DemoGlyph> Bold = new Dictionary<char, DemoGlyph>();
    }

    /// <summary>Outlines of the demo characters of every catalog font (previews.dat, made by Build_Previews.py).</summary>
    public static class DemoOutlines
    {
        private static Dictionary<string, DemoFont> _fonts = new Dictionary<string, DemoFont>();

        public static void Load(string file)
        {
            var fonts = new Dictionary<string, DemoFont>();
            if (File.Exists(file))
            {
                using var reader = new StreamReader(new GZipStream(File.OpenRead(file), CompressionMode.Decompress), Encoding.UTF8);
                DemoFont font = null;
                string line;
                while ((line = reader.ReadLine()) != null)
                {
                    string[] f = line.Split('\t');
                    if (f[0].Length > 1 && f[0][0] == '@')
                    {
                        font = fonts[f[0].Substring(1) + ":" + f[1]] = new DemoFont();
                        if (f[0] == "@latin")
                        {
                            font.CapHeight = Number(f[2]);
                            font.CapMiddle = Number(f[3]);
                            font.Ratio = Number(f[4]);
                        }
                        else font.Text = f[2];
                    }
                    else if (font != null && f.Length == 4)
                        (f[0] == "b" ? font.Bold : font.Regular)[f[1][0]] = new DemoGlyph(Number(f[2]), f[3]);
                }
            }
            _fonts = fonts;
        }

        public static DemoFont Find(string script, string id)
            => id != null && _fonts.TryGetValue(script + ":" + id, out var font) ? font : null;

        private static double Number(string s) => double.Parse(s, CultureInfo.InvariantCulture);
    }
}
