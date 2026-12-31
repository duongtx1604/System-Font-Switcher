# System Font Switcher

Đổi font hệ thống Windows 10/11 để giao diện **sắc nét, đẹp và dễ nhìn hơn**, đồng thời chữ **Anh, Hàn và Việt cùng kích thước, thẳng hàng và đều nét** từ một menu duy nhất.

**[⬇ Tải bản mới nhất (zip)](https://github.com/duongtx1604/System-Font-Switcher/releases/latest)** · [English](README.md)

![Giao diện GUI System Font Switcher v2.0 phong cách Modern Ditto](docs/gui-presets.png)

![So sánh trước và sau](docs/before-after.png)

## Vấn đề

Trỏ `"Segoe UI"` sang một font Latin đẹp như Inter là cách đổi font phổ biến, nhưng chữ Hàn thường nhỏ và mảnh hơn hẳn. Lý do:

- Windows tìm font theo **tên bên trong file**, không theo tên ghi trong Registry.
- Font không có chữ Hàn thì GDI lấy Malgun Gothic rồi **tự thu nhỏ khoảng 12–17%** cho vừa chiều cao dòng.
- DirectWrite và Chromium lại tự chọn font chữ Hàn theo cách khác và bỏ qua hệ số `FontLink`.

Công cụ này **gộp chữ Hàn vào cùng file với chữ Latin/Việt**, tự động chọn độ đậm khớp bề dày nét, căn sẵn tỷ lệ và tâm dọc, **không tiêm DLL (0 MB RAM nền, an toàn cho máy công ty chạy ESET/DLP/DRM)** nên Windows không còn phải ghép hai font.

## Cách dùng

1. Tải file zip ở [Releases](https://github.com/duongtx1604/System-Font-Switcher/releases/latest) và **giải nén** cả thư mục.
2. Mở **`SystemFontSwitcher.exe`** (giao diện GUI Dark/Light có xem trước trực tiếp — hoặc mở `Switch_System_Font.bat` nếu thích menu dòng lệnh).
3. Chọn **Quick Presets** (dùng nhanh 1 click) hoặc sang tab **Custom Mix** để tự chọn **Font Cơ sở (Anh/Việt)** + **Gói tiếng Hàn tùy chọn** (hoặc *Latin Only*), sau đó bấm **Apply Font** và Restart.
4. Bấm **Run Automated Test Suite** (hoặc phím `T` trong CLI) để chạy đủ **18 test kiểm chứng & đo pixel thật trên máy**.

Muốn quay lại mặc định: bấm **Restore Default** (hoặc phím `8`) rồi Restart.

## 7 bộ font

| Phím | Bộ font | Ghi chú |
|:---:|---|---|
| `1` | Inter + SUIT | Khuyên dùng |
| `2` | Inter + Wanted Sans | Chữ Hàn hiện đại |
| `3` | Inter + Malgun Gothic | Dùng chữ Hàn của Windows, phần mềm cũ có thể vẫn hiện nhỏ |
| `4` | Pretendard GOV | Latin và Hàn cùng một bộ |
| `5` | Plus Jakarta Sans + SUIT | Bo tròn |
| `6` | Lexend + SUIT | Khoảng cách chữ rộng |
| `7` | Be Vietnam Pro + SUIT | Tối ưu dấu tiếng Việt |

![Xem trước 7 bộ font](docs/preview.png)

## Công cụ thay đổi những gì

| Nơi | Thay đổi |
|---|---|
| `C:\Windows\Fonts` | Thêm các file `SFS-*`. Không xóa hay ghi đè font của Windows |
| `HKLM\...\Fonts`, `FontSubstitutes` | Trỏ Segoe UI và font hộp thoại sang font gộp (giữ nguyên `Segoe Fluent Icons`, `Emoji`, `Malgun Gothic`) |
| `HKCU\Control Panel\Desktop`, `Avalon.Graphics` | Font cửa sổ/menu, khoảng cách icon, ClearType (`1800 / 150 / 2000`) |
| `HKCU\Software\Microsoft\Accessibility` | Cỡ chữ hệ thống 108% (giữ nguyên Display Scale 100%) |

Trạng thái gốc của từng máy được lưu tại `C:\ProgramData\SystemFontSwitcher\state.json` trước khi thay đổi; phím `8` khôi phục đúng theo file này. Đừng xóa file khi còn dùng font.

> [!WARNING]
> Công cụ sửa Registry hệ thống. Hãy tạo điểm khôi phục trước khi dùng. Mới được kiểm chứng thực tế trên Windows 11 (1080p, scale 100%); Windows 10 và các mức scale khác chưa được kiểm chứng đầy đủ trên máy thật.

## Giới hạn

- Phần mềm cũ gọi đích danh Tahoma, MS Sans Serif hoặc Consolas vẫn có chữ Hàn nhỏ.
- Phần mềm và trang web mang font riêng không bị ảnh hưởng.
- Chữ rộng hơn font gốc một chút, hộp thoại cũ có thể bị cắt chữ ở nút hẹp.
- Bản cập nhật Windows lớn có thể đặt lại font; khi đó chạy lại `1` và `9`.

## Tạo lại font

`fonts/Merged` không nằm trong repo, chỉ có trong bản zip. Sau khi clone:

```bash
pip install fonttools
python Build_Merged_Fonts.py
```

Thêm cặp font mới: thêm một dòng vào `COMBOS` trong `Build_Merged_Fonts.py`, rồi thêm một mục vào menu của `Switch_System_Font.ps1`.

## Các dự án khác cùng tác giả

- **[Modern Ditto](https://github.com/duongtx1604/modern-ditto)** ([Website](https://ditto.kapydo.me/)) — Trình quản lý clipboard hiện đại, portable cho Windows 11 với 34 giao diện, Dark Mode và hỗ trợ tiếng Việt.
- **[Jboard](https://github.com/duongtx1604/Jboard)** ([Website](https://jboard.kapydo.me/)) — Bàn phím Android siêu nhanh, 100% offline cho tiếng Anh, tiếng Việt (Telex/VNI) và tiếng Hàn, viết bằng Rust.

## Giấy phép

Script và tài liệu: [MIT](LICENSE). Font và phần mềm đi kèm giữ giấy phép gốc, xem [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Dự án độc lập, không liên quan đến Microsoft. Segoe UI là nhãn hiệu của Microsoft.
