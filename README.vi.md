# System Font Switcher (v2.1)

Đổi font hệ thống Windows 10/11 để giao diện **sắc nét, đẹp và dễ nhìn hơn**, đồng thời chữ **Anh, Hàn và Việt luôn khớp kích thước, thẳng hàng và đều nét** — hỗ trợ **12 họ font Latin/Việt × 8 họ font tiếng Hàn (+ Latin-Only) = 108 tổ hợp tự động cân bằng**.

**[⬇ Tải bản mới nhất (zip)](https://github.com/duongtx1604/System-Font-Switcher/releases/latest)** · [English](README.md)

![Giao diện GUI Custom Mix v2.1 với 12 font Latin/Việt x 8 font Hàn và xem trước trực tiếp](docs/gui-custom-mix.png)

## Kiểm chứng GDI thực tế: Ghép bất kỳ font Latin × Hàn nào vẫn đồng đều

Dù kết hợp font nét mảnh (`Manrope`), font dáng thấp (`Source Sans 3`), font x-height nhỏ (`Nunito Sans`) với các họ font Hàn rất khác biệt (`LINE Seed KR`, `NanumSquare Neo`, `IBM Plex Sans KR`, `Spoqa Han Sans Neo`, `SUIT`, `Wanted Sans`, `Noto Sans KR`), lõi cân bằng quang học v2.1 tự động đo nét bằng **ray-intersection**, cân bằng chiều cao kết hợp `CapHeight + xHeight`, căn giữa tâm dọc theo nhóm `'한/가/글'`, và bảo vệ độ đậm Bold (`1.28x–1.32x`, lệch tâm `≤ 0.5–1px` khi đo GDI thực tế):

![Bảng đối chiếu GDI ClearType thực tế trên 8 tổ hợp chéo Latin x Hàn](docs/custom-mix-matrix.png)

![So sánh trước và sau](docs/before-after.png)

## Danh mục font mô-đun (12 Latin/Việt × 8 Tiếng Hàn)

- **12 họ font Latin/Việt (100% đủ dấu tiếng Việt phức tạp `ắ, ệ, ộ, ử, ỹ, Ể, Ứ, Ự`):**
  `Inter` · `Plus Jakarta Sans` · `Lexend` · `Be Vietnam Pro` · `Pretendard GOV` · `IBM Plex Sans` · `Roboto` · `Noto Sans` · `Manrope` · `Nunito Sans` · `Open Sans` · `Source Sans 3`
- **8 gói font tiếng Hàn (100% đủ Hangul `가–힣` + Jamo) + tùy chọn Latin-Only:**
  `SUIT` · `Wanted Sans` · `Pretendard GOV` · `IBM Plex Sans KR` · `Spoqa Han Sans Neo` · `LINE Seed KR` · `NanumSquare Neo` · `Noto Sans KR` · *(hoặc None / Latin Only)*

## Cách dùng

1. Tải file zip ở [Releases](https://github.com/duongtx1604/System-Font-Switcher/releases/latest) và **giải nén** cả thư mục.
2. Mở **`SystemFontSwitcher.exe`** (giao diện GUI Dark/Light phong cách Modern Ditto — hoặc mở `Switch_System_Font.bat` nếu thích menu dòng lệnh).
3. Chọn **Quick Presets** (7 bộ gộp sẵn áp dụng 1 click) hoặc sang tab **Custom Mix** để phối bất kỳ cặp **Latin/Việt × Hàn** nào (bấm **Build & Preview Exact Mix** để xem trước đúng font đã gộp cân bằng ngay trên GUI), rồi bấm **Apply Font** và Restart.
4. Vào tab **Verify & Tests** (hoặc phím `T` trong CLI) để chạy đủ **20 bài test kiểm chứng & đo pixel GDI thật trên máy**.

Muốn quay lại mặc định: bấm **Restore Default** (hoặc phím `8`) rồi Restart.

## 7 bộ Quick Presets gộp sẵn

| Phím | Bộ font | Ghi chú |
|:---:|---|---|
| `1` | Inter + SUIT | Khuyên dùng |
| `2` | Inter + Wanted Sans | Chữ Hàn hiện đại |
| `3` | Inter Only (Windows Korean) | Chỉ đổi Latin/Việt, giữ Malgun Gothic của Windows |
| `4` | Pretendard GOV | Latin và Hàn cùng một bộ chuẩn chính phủ Hàn |
| `5` | Plus Jakarta Sans + SUIT | Bo tròn thân thiện |
| `6` | Lexend + SUIT | Khoảng cách chữ rộng, dễ đọc 1080p |
| `7` | Be Vietnam Pro + SUIT | Tối ưu dấu tiếng Việt |

![Xem trước 7 bộ font gộp sẵn](docs/preview.png)

## Công cụ thay đổi những gì & An toàn máy công ty

- **Không tiêm DLL · 0 MB RAM chạy nền:** An toàn 100% trên máy công ty chạy ESET, Fasoo DRM, MarkAny DLP và phần mềm kỹ thuật Win32/WPF.
- **Bảo vệ tuyệt đối** `Segoe Fluent Icons`, `Segoe UI Emoji` và `Malgun Gothic` (tránh lỗi ô vuông `▯▯▯` trên Notepad/Store App).
- Trạng thái gốc của máy được chụp lại tại `C:\ProgramData\SystemFontSwitcher\state.json` trước khi thay đổi; bấm **Restore Default** (hoặc phím `8`) để khôi phục nguyên trạng 100%.

> [!WARNING]
> Công cụ sửa Registry hệ thống. Hãy tạo điểm khôi phục trước khi dùng. Mới được kiểm chứng thực tế trên Windows 11 (1080p, scale 100%); Windows 10 và các mức scale khác chưa được kiểm chứng đầy đủ trên máy thật.

## Tự tạo font từ mã nguồn

```bash
pip install fonttools   # hoặc dùng: uv run --with fonttools python ...

# Build 7 preset mặc định:
python Build_Merged_Fonts.py

# Build bất kỳ tổ hợp Custom Mix nào trong 108 cặp:
python Build_Merged_Fonts.py --latin IBMPlexSans --script ko:LINESeedKR --out-name Custom_IBMPlexSans_ko_LINESeedKR
python Build_Merged_Fonts.py --latin Manrope --script ko:NanumSquareNeo --out-name Custom_Manrope_ko_NanumSquareNeo
```

## Các dự án khác cùng tác giả

- **[Modern Ditto](https://github.com/duongtx1604/modern-ditto)** ([Website](https://ditto.kapydo.me/)) — Trình quản lý clipboard hiện đại, portable cho Windows 11 với 34 giao diện, Dark Mode và hỗ trợ tiếng Việt.
- **[Jboard](https://github.com/duongtx1604/Jboard)** ([Website](https://jboard.kapydo.me/)) — Bàn phím Android siêu nhanh, 100% offline cho tiếng Anh, tiếng Việt (Telex/VNI) và tiếng Hàn, viết bằng Rust.

## Giấy phép

Script, GUI và tài liệu: [MIT](LICENSE). 19 họ font mã nguồn mở và công cụ đi kèm giữ giấy phép gốc, xem [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Dự án độc lập, không liên quan đến Microsoft. Segoe UI là nhãn hiệu của Microsoft.
