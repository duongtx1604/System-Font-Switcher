# System Font Switcher (v3.2)

Đổi font hệ thống Windows 10/11 để giao diện **sắc nét, đẹp và dễ nhìn hơn**, đồng thời chữ **Anh, Việt, Hàn, Nhật và Trung (Giản thể & Phồn thể) luôn khớp kích thước, thẳng hàng và đều nét** — hỗ trợ **55 họ font mã nguồn mở (12 Latin/Việt · 18 Hàn gồm 10 font dễ thương/vui vẻ · 13 Nhật · 12 Trung)**, tích hợp **Optical Synthetic Bold** cho font 1-weight và **tự lấp đủ 11.172/11.172 âm tiết Hangul thật**.

**[⬇ Tải bản mới nhất (zip)](https://github.com/duongtx1604/System-Font-Switcher/releases/latest)** · [English](README.md)

![Giao diện GUI Custom Mix v3.0 đa ngôn ngữ Anh/Việt/Hàn/Nhật/Trung](docs/gui-custom-mix.png)

## Kiểm chứng GDI thực tế: Tiếng Nhật, Tiếng Trung (SC/TC) & Đa ngôn ngữ (`EN/VI + KR + JP`)

Tất cả các gói Nhật (Gothic UD, Variable, Mincho Serif), Trung (Giản thể Variable, Phồn thể Khải) và tổ hợp gộp song song đa ngôn ngữ (`IBM Plex Sans + KR + JP` chỉ 19.591/65.535 glyph) đều được đo GDI ClearType trực tiếp ở 96px & 13px (`1.28x–1.33x`, lệch tâm `≤ 0.5–1px`):

![Bảng đối chiếu GDI thực tế cho Tiếng Nhật, Tiếng Trung và Đa ngôn ngữ](docs/ja-zh-matrix.png)

![Bảng đối chiếu GDI thực tế cho 8 cặp Latin x Hàn](docs/custom-mix-matrix.png)

## 10 font Tiếng Hàn phong cách Dễ thương · Vui vẻ · Dễ nhìn (10/10 PASS GDI)

![Bảng đối chiếu GDI thực tế cho 10 font tiếng Hàn dễ thương vui vẻ](docs/korean-cute-matrix.png)

## Kiểm chứng từng pixel: Optical Synthetic Bold & Lấp đủ 11.172 Hangul (Font 1-weight)

Ngay cả 8 font gốc chỉ có 1 file `Regular` (`Cafe24 Ssurround Air`, `Gowun Dodum`, `Orbit`, `Stylish`, `Jua`, `LXGW Neo XiHei`, `LXGW Marker Gothic`, `WD-XL Lubrifont SC`) đều được nở nét Bold quang học không vỡ góc, bù chiều cao chuẩn xác (`Reg 400 == Bold 700`) và tự lấp đủ 11.172 âm tiết Hangul thật:

![Kiểm chứng từng pixel ở 15px và phóng to 34px cho Optical Synthetic Bold](docs/synthetic-bold-audit.png)

## Danh mục 55 họ font mô-đun

- **12 họ Latin/Việt (đóng gói sẵn — 100% đủ dấu tiếng Việt phức tạp):**
  `Inter` · `Plus Jakarta Sans` · `Lexend` · `Be Vietnam Pro` · `Pretendard GOV` · `IBM Plex Sans` · `Roboto` · `Noto Sans` · `Manrope` · `Nunito Sans` · `Open Sans` · `Source Sans 3`
- **18 gói Tiếng Hàn (8 UI đóng gói sẵn + 10 Dễ thương/Vui vẻ tải On-Demand):**
  - *UI chuẩn / Hiện đại (8):* `SUIT` · `Wanted Sans` · `Pretendard GOV` · `IBM Plex Sans KR` · `Spoqa Han Sans Neo` · `LINE Seed KR` · `NanumSquare Neo` · `Noto Sans KR`
  - *Dễ thương · Bo tròn · Vui vẻ (10):* `NanumSquare Round` · `Tmoney RoundWind` · `Cafe24 Ssurround Air` · `Gowun Dodum` · `Dongle` · `Jua (Baemin)` · `Sunflower` · `Orbit` · `Stylish` · `Gaegu`
- **13 gói Tiếng Nhật (tải On-Demand khi chọn — Gothic, Bo tròn, Mincho & Kai):**
  `BIZ UDPGothic` · `LINE Seed JP` · `IBM Plex Sans JP` · `Noto Sans JP` · `M PLUS 1` · `M PLUS 2` · `M PLUS Rounded 1c` · `Zen Kaku Gothic New` · `Zen Maru Gothic` · `Murecho` · `BIZ UDPMincho` · `Shippori Mincho` · `Klee One`
- **12 gói Tiếng Trung (tải On-Demand khi chọn — cân bằng 6 Giản thể SC + 6 Phồn thể TC/HK):**
  - *Giản thể (`SC`):* `Noto Sans SC` · `LXGW WenKai (Lite)` · `LXGW Neo XiHei` · `LXGW Marker Gothic` · `WD-XL Lubrifont SC` · `Noto Serif SC`
  - *Phồn thể (`TC/HK`):* `Noto Sans TC` · `Noto Sans HK` · `Chiron Hei HK` · `Chiron GoRound TC` · `LXGW WenKai TC` · `Noto Serif TC`

## Cách dùng

1. Tải file zip ở [Releases](https://github.com/duongtx1604/System-Font-Switcher/releases/latest) và **giải nén** cả thư mục.
2. Mở **`SystemFontSwitcher.exe`** (giao diện GUI Dark/Light — hoặc `Switch_System_Font.bat` nếu thích menu dòng lệnh).
3. Chọn **Quick Presets** (7 bộ gộp sẵn áp dụng 1 click) hoặc sang tab **Custom Mix** để tự phối **Latin/Việt + Hàn + Nhật + Trung** (tự chọn **Han Priority `JP > ZH` / `ZH > JP`** khi dùng cả Nhật và Trung; bấm **Download, Build & Preview** để tự tải gói Nhật/Trung và xem trước trực tiếp).
4. Bấm **Apply Font** rồi Restart. Muốn quay lại mặc định: bấm **Restore Default** (hoặc phím `8`) rồi Restart.
5. Vào **Verify & Tests** (hoặc phím `T` trong CLI) để chạy toàn bộ **22 bài test kiểm chứng & đo GDI thực tế**.

## Tự build bằng dòng lệnh

```bash
pip install fonttools   # hoặc: uv run --with fonttools python ...

# Build 7 preset mặc định:
python Build_Merged_Fonts.py

# Build cặp Tiếng Nhật / Tiếng Trung (tự tải On-Demand):
python Build_Merged_Fonts.py --latin Inter --script ja:BIZUDPGothic
python Build_Merged_Fonts.py --latin Roboto --script zh:NotoSansSC

# Build đa ngôn ngữ song song (Anh/Việt + Hàn + Nhật trong cùng 1 file .ttf):
python Build_Merged_Fonts.py --latin IBMPlexSans --script ko:IBMPlexSansKR --script ja:IBMPlexSansJP
```

## An toàn máy công ty & Khôi phục nguyên trạng

- **Không tiêm DLL · 0 MB RAM chạy nền:** An toàn 100% trên máy công ty chạy ESET, Fasoo DRM, MarkAny DLP và phần mềm kỹ thuật Win32/WPF.
- **Bảo vệ tuyệt đối** `Segoe Fluent Icons`, `Segoe UI Emoji` và `Malgun Gothic`.
- Trạng thái gốc lưu tại `C:\ProgramData\SystemFontSwitcher\state.json`; bấm **Restore Default** (`[8]`) để khôi phục 100%.

## Các dự án khác cùng tác giả

- **[Modern Ditto](https://github.com/duongtx1604/modern-ditto)** ([Website](https://ditto.kapydo.me/)) — Trình quản lý clipboard hiện đại, portable cho Windows 11 với 34 giao diện, Dark Mode và hỗ trợ tiếng Việt.
- **[Jboard](https://github.com/duongtx1604/Jboard)** ([Website](https://jboard.kapydo.me/)) — Bàn phím Android siêu nhanh, 100% offline cho tiếng Anh, tiếng Việt (Telex/VNI) và tiếng Hàn, viết bằng Rust.

## Giấy phép

Script, GUI và tài liệu: [MIT](LICENSE). 45 họ font mã nguồn mở và công cụ đi kèm giữ giấy phép gốc, xem [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Dự án độc lập, không liên quan đến Microsoft. Segoe UI là nhãn hiệu của Microsoft.
