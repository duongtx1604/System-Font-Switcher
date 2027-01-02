using System;
using System.Collections.Generic;
using System.Windows;
using System.Windows.Documents;
using System.Windows.Media;
using SystemFontSwitcher.Models;
using SystemFontSwitcher.Services;

namespace SystemFontSwitcher.Controls
{
    /// <summary>Draws demo text from stored outlines, so a font can be seen before it is downloaded.</summary>
    public class FontDemo : FrameworkElement
    {
        private const double LineHeight = 1.33;   // Segoe UI line box, same as the merged fonts
        private const double Ascent = 1.079;

        public static readonly DependencyProperty ForegroundProperty = TextElement.ForegroundProperty.AddOwner(typeof(FontDemo),
            new FrameworkPropertyMetadata(Brushes.Black, FrameworkPropertyMetadataOptions.Inherits | FrameworkPropertyMetadataOptions.AffectsRender));
        public static readonly DependencyProperty FontSizeProperty = DependencyProperty.Register(nameof(FontSize), typeof(double), typeof(FontDemo),
            new FrameworkPropertyMetadata(14.7, FrameworkPropertyMetadataOptions.AffectsMeasure | FrameworkPropertyMetadataOptions.AffectsRender));
        public static readonly DependencyProperty BoldProperty = DependencyProperty.Register(nameof(Bold), typeof(bool), typeof(FontDemo),
            new FrameworkPropertyMetadata(false, FrameworkPropertyMetadataOptions.AffectsMeasure | FrameworkPropertyMetadataOptions.AffectsRender));
        /// <summary>A catalog entry: shows a short sample of that font (used inside the drop-down lists).</summary>
        public static readonly DependencyProperty EntryProperty = DependencyProperty.Register(nameof(Entry), typeof(object), typeof(FontDemo),
            new FrameworkPropertyMetadata(null, (d, e) => ((FontDemo)d).ShowEntry(e.NewValue)));

        public Brush Foreground { get => (Brush)GetValue(ForegroundProperty); set => SetValue(ForegroundProperty, value); }
        public double FontSize { get => (double)GetValue(FontSizeProperty); set => SetValue(FontSizeProperty, value); }
        public bool Bold { get => (bool)GetValue(BoldProperty); set => SetValue(BoldProperty, value); }
        public object Entry { get => GetValue(EntryProperty); set => SetValue(EntryProperty, value); }

        private DemoFont _latin;
        private readonly List<DemoFont> _scripts = new List<DemoFont>();
        private string _text = "";

        /// <summary>Scripts are in priority order: the first one that has a character draws it. False when a font has no stored demo.</summary>
        public bool Show(string latinId, IEnumerable<KeyValuePair<string, string>> scripts)
        {
            _latin = DemoOutlines.Find("latin", latinId);
            _scripts.Clear();
            bool complete = _latin != null;
            var lines = new List<string>
            {
                "The quick brown fox jumps over the lazy dog — 0123456789",
                "Il1| O0Q rn/m {} [] () <> +-=*/% &@# · Cài đặt hệ thống, Tiếng Việt: ắ ằ ẳ ẵ ặ ệ ể ộ ổ ử ự ỹ đ · Ấ Ẳ Ể Ộ Ữ Đ"
            };
            foreach (var s in scripts)
            {
                var font = DemoOutlines.Find(s.Key, s.Value);
                if (font == null) { complete = false; continue; }
                _scripts.Add(font);
                lines.Add(font.Text);
            }
            _text = complete ? string.Join("\n", lines) : "";
            InvalidateMeasure();
            InvalidateVisual();
            return complete;
        }

        private void ShowEntry(object entry)
        {
            _scripts.Clear();
            _latin = DemoOutlines.Find("latin", "Inter");
            _text = "";
            if (entry is LatinFontEntry l)
            {
                _latin = DemoOutlines.Find("latin", l.id);
                _text = "Aa Việt 123";
            }
            else if (entry is ScriptPackEntry s)
            {
                foreach (string code in new[] { "ko", "ja", "zh" })
                {
                    var font = DemoOutlines.Find(code, s.id);
                    if (font == null) continue;
                    _scripts.Add(font);
                    _text = code == "ko" ? "한국어 설정" : code == "ja" ? "日本語 カナ" : s.variant == "SC" ? "中文 设置" : "中文 設定";
                    break;
                }
            }
            Visibility = _text.Length > 0 && _latin != null ? Visibility.Visible : Visibility.Collapsed;   // "None" has no sample
            InvalidateMeasure();
            InvalidateVisual();
        }

        private struct Placed { public Geometry Shape; public double Scale, X, Y; }

        private Size LayOut(double width, List<Placed> output)
        {
            if (_latin == null || _text.Length == 0) return new Size(0, 0);
            double em = FontSize / 1000, x = 0, y = Math.Round(Ascent * FontSize), widest = 0;
            double scriptScale = em * _latin.CapHeight * _latin.Ratio / 1000;
            var word = new List<Placed>();
            double wordWidth = 0;

            void Flush()
            {
                if (x > 0 && x + wordWidth > width) { x = 0; y += Math.Round(LineHeight * FontSize); }
                foreach (var p in word)
                {
                    var q = p;
                    q.X += x;
                    q.Y += y;
                    output?.Add(q);
                }
                x += wordWidth;
                widest = Math.Max(widest, x);
                word.Clear();
                wordWidth = 0;
            }

            foreach (char c in _text)
            {
                if (c == '\n') { Flush(); x = 0; y += Math.Round(LineHeight * FontSize); continue; }
                double scale = em, dy = 0;
                bool ideograph = c > 0x2FFF && !(c >= 0xAC00 && c <= 0xD7A3);   // may break anywhere; Korean breaks at spaces
                DemoGlyph glyph = null;
                if (c > 0x2FFF)
                {
                    foreach (var s in _scripts)
                        if ((Bold ? s.Bold : s.Regular).TryGetValue(c, out glyph)) break;
                    scale = scriptScale;
                    dy = -_latin.CapMiddle * em;
                }
                else (Bold ? _latin.Bold : _latin.Regular).TryGetValue(c, out glyph);
                if (glyph == null) continue;

                if (ideograph) Flush();
                if (glyph.Geometry != null) word.Add(new Placed { Shape = glyph.Geometry, Scale = scale, X = wordWidth, Y = dy });
                wordWidth += glyph.Advance * scale;
                if (ideograph || c == ' ') Flush();
            }
            Flush();
            return new Size(widest, y + Math.Ceiling((LineHeight - Ascent) * FontSize));
        }

        protected override Size MeasureOverride(Size available) => LayOut(available.Width, null);

        protected override void OnRender(DrawingContext dc)
        {
            var glyphs = new List<Placed>();
            LayOut(ActualWidth + 0.5, glyphs);
            foreach (var g in glyphs)
            {
                dc.PushTransform(new MatrixTransform(g.Scale, 0, 0, g.Scale, g.X, g.Y));
                dc.DrawGeometry(Foreground, null, g.Shape);
                dc.Pop();
            }
        }
    }
}
