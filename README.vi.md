# System Font Switcher (v4.3 — 12 Quick Presets & 79 Họ Font Đa Ngôn Ngữ)

Đổi font hệ thống Windows 10/11 để giao diện **sắc nét, dễ thương, đẹp và dễ nhìn hơn**, đồng thời chữ **Anh, Việt, Hàn, Nhật và Trung (Giản thể & Phồn thể) luôn khớp kích thước, thẳng hàng và đều nét** — tích hợp sẵn **12 Quick Presets nổi bật nhất** (áp dụng 1 click qua GUI hoặc CLI tiếng Anh mặc định) và **79 họ font mã nguồn mở (30 Latin/Việt · 22 Hàn · 14 Nhật · 13 Trung)** với **Optical Synthetic Bold** và **tự lấp đủ 11.172/11.172 âm tiết Hangul thật**.

**[⬇ Tải bản mới nhất (zip)](https://github.com/duongtx1604/System-Font-Switcher/releases/latest)** · [English](README.md)

![Giao diện GUI Custom Mix v4.2 đa ngôn ngữ Anh/Việt/Hàn/Nhật/Trung](docs/gui-custom-mix.png)

## 12 Quick Presets, vẽ bằng chính Windows GDI

![12 Quick Presets v4.2 vẽ bằng Windows GDI ở 13px và 20px, nét thường và đậm](docs/presets-v42.png)

## Danh mục 79 họ font

**Xem trước không cần tải:** mỗi font có sẵn mẫu chữ ngay trong danh sách chọn và khung xem trước.

Chỉ giữ font hợp làm giao diện: đọc rõ ở 13px, đủ chữ cho ngôn ngữ của nó và giấy phép cho phép sửa đổi. Bản v4.2 đã loại font viết tay, cọ, trang trí (`Sriracha`, `Dongle`, `Hachi Maru Pop`, `ZCOOL KuaiLe`…), `Murecho` (thiếu 797 chữ Kanji thông dụng) và `Tmoney RoundWind` (giấy phép cấm phát hành bản đã sửa).

- **30 Latin/Việt** — kèm sẵn: `Inter` · `Plus Jakarta Sans` · `Lexend` · `Be Vietnam Pro` · `Pretendard GOV` · `IBM Plex Sans` · `Roboto` · `Noto Sans` · `Manrope` · `Nunito Sans` · `Open Sans` · `Source Sans 3`. Tải khi cần: `Quicksand` · `Nunito` · `Baloo 2` · `Montserrat` · `Signika Negative` · `Bitter` · `Space Grotesk` · `Work Sans` · `Public Sans` · `Mulish` · `Onest` · `Hanken Grotesk` · `Geist` · `Reddit Sans` · `Wix Madefor Text` · `Inclusive Sans` · `Fira Sans` · `Barlow`.
- **22 Hàn** (đều lấp đủ 11.172 chữ Hangul) — kèm sẵn: `SUIT` · `Wanted Sans` · `Pretendard GOV` · `IBM Plex Sans KR` · `Spoqa Han Sans Neo` · `LINE Seed KR` · `NanumSquare Neo` · `Noto Sans KR`. Tải khi cần: `NanumSquare Round` · `Gowun Dodum` · `SUITE` · `Gothic A1` · `Asta Sans` · `Nanum Gothic` · `Nanum Barun Gothic` · `NanumSquare` · `Goorm Sans` · `Freesentation` · `Paperlogy` · `Elice DX Neolli` · `Gmarket Sans` · `Happiness Sans`.
- **14 Nhật** (tải khi cần) — `BIZ UDPGothic` · `LINE Seed JP` · `IBM Plex Sans JP` · `Noto Sans JP` · `M PLUS 1` · `M PLUS 2` · `M PLUS Rounded 1c` · `Zen Kaku Gothic New` · `Zen Maru Gothic` · `BIZ UDPMincho` · `Kosugi Maru` · `Noto Serif JP` · `Pretendard JP` · `Zen Kaku Gothic Antique`.
- **13 Trung** (tải khi cần) — Giản thể: `Noto Sans SC` · `LXGW WenKai (Lite)` · `LXGW Neo XiHei` · `LXGW Marker Gothic` · `Noto Serif SC` · `IBM Plex Sans SC`. Phồn thể: `Noto Sans TC` · `Noto Sans HK` · `Chiron Hei HK` · `Chiron GoRound TC` · `LXGW WenKai TC` · `Noto Serif TC` · `IBM Plex Sans TC`.

## Cách dùng

1. Tải file zip ở [Releases](https://github.com/duongtx1604/System-Font-Switcher/releases/latest) và **giải nén** cả thư mục.
2. Mở **`SystemFontSwitcher.exe`** (giao diện GUI Dark/Light — hoặc `Switch_System_Font.bat` với menu dòng lệnh tiếng Anh mặc định).
3. Chọn **Quick Presets** (**12 bộ nổi bật gộp sẵn** áp dụng 1 click: từ sắc nét kiểu Figma, IBM Plex Pro Tech, Cute bo tròn `Quicksand + NanumSquare Round` / `Nunito + SUITE` đến tiếng Nhật `BIZ UDPGothic` và tiếng Trung `LXGW Marker Gothic`) hoặc sang tab **Custom Mix** để tự phối **79 họ font Anh/Việt + Hàn + Nhật + Trung**.
4. Bấm **Apply Font** rồi Restart. Muốn quay lại mặc định: bấm **Restore Default** (hoặc phím `R` trong CLI) rồi Restart.
5. Vào **Verify & Tests** (hoặc phím `T` trong CLI) để chạy toàn bộ **25 bài test kiểm chứng & đo GDI thực tế**.

## Tự build bằng dòng lệnh

```bash
pip install fonttools   # hoặc: uv run --with fonttools python ...

# Build toàn bộ 12 Quick Presets mặc định:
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
- Trạng thái gốc lưu tại `C:\ProgramData\SystemFontSwitcher\state.json`; bấm **Restore Default** (`[R]`) để khôi phục 100%.

## Các dự án khác cùng tác giả

- **[Modern Ditto](https://github.com/duongtx1604/modern-ditto)** ([Website](https://ditto.kapydo.me/)) — Trình quản lý clipboard hiện đại, portable cho Windows 11 với 34 giao diện, Dark Mode và hỗ trợ tiếng Việt.
- **[Jboard](https://github.com/duongtx1604/Jboard)** ([Website](https://jboard.kapydo.me/)) — Bàn phím Android siêu nhanh, 100% offline cho tiếng Anh, tiếng Việt (Telex/VNI) và tiếng Hàn, viết bằng Rust.

## Giấy phép

Script, GUI và tài liệu: [MIT](LICENSE). Toàn bộ 79 họ font mã nguồn mở và công cụ đi kèm giữ giấy phép gốc, xem [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Dự án độc lập, không liên quan đến Microsoft. Segoe UI là nhãn hiệu của Microsoft.
