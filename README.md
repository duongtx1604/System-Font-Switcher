# System Font Switcher

Đổi font hệ thống Windows 10/11 để chữ **Anh, Hàn và Việt cùng kích thước, thẳng hàng và đều nét**, từ một menu duy nhất.

*Switch the Windows 10/11 system font so Latin, Vietnamese and Korean text share one size and baseline. The menu and guide are in Vietnamese.*

**[⬇ Tải bản mới nhất (zip)](../../releases/latest)**

![So sánh trước và sau](docs/before-after.png)

## Vấn đề

Trỏ "Segoe UI" sang một font Latin đẹp như Inter là cách đổi font phổ biến, nhưng chữ Hàn thường nhỏ và mảnh hơn hẳn. Lý do:

- Windows tìm font theo **tên bên trong file**, không theo tên ghi trong Registry.
- Font không có chữ Hàn thì GDI lấy Malgun Gothic rồi **tự thu nhỏ khoảng 12–17%** cho vừa chiều cao dòng.
- DirectWrite và Chromium lại tự chọn font chữ Hàn theo cách khác.

Công cụ này **gộp chữ Hàn vào cùng file với chữ Latin/Việt**, chỉnh sẵn tỷ lệ, vị trí và độ đậm, nên Windows không còn phải ghép hai font.

## Cách dùng

1. Tải file zip ở [Releases](../../releases/latest) và **giải nén** cả thư mục.
2. Mở `Switch_System_Font.bat`, đồng ý cấp quyền quản trị.
3. Bấm `1` (Inter + SUIT), lưu công việc rồi Restart.
4. Hộp thoại phần mềm cũ còn chữ Hàn nhỏ thì bấm `9` rồi Restart.
5. Bấm `T` để đo kết quả trên máy.

Muốn quay lại: bấm `8` rồi Restart.

## Các bộ font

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
| `HKLM\...\Fonts`, `FontSubstitutes` | Trỏ Segoe UI và font hộp thoại sang font gộp |
| `HKCU\Control Panel\Desktop`, `Avalon.Graphics` | Font cửa sổ/menu, khoảng cách icon, ClearType |
| `HKCU\Software\Microsoft\Accessibility` | Cỡ chữ hệ thống 108% |

Trạng thái gốc của từng máy được lưu tại `C:\ProgramData\SystemFontSwitcher\state.json` trước khi thay đổi; phím `8` khôi phục theo file này. Đừng xóa file khi còn dùng font.

> [!WARNING]
> Công cụ sửa Registry hệ thống. Hãy tạo điểm khôi phục trước khi dùng. Mới được dùng thực tế trên một máy Windows 11 (scale 100%); Windows 10 và các mức scale khác chưa được kiểm chứng trên máy thật.

## Giới hạn

- Phần mềm cũ gọi đích danh Tahoma, MS Sans Serif hoặc Consolas vẫn có chữ Hàn nhỏ.
- Phần mềm và trang web mang font riêng không bị ảnh hưởng.
- Chữ rộng hơn font gốc một chút, hộp thoại cũ có thể bị cắt chữ ở nút hẹp.
- Bản cập nhật Windows lớn có thể đặt lại font; khi đó chạy lại `1` và `9`.

## Tạo lại font

`fonts/Merged` không nằm trong repo, chỉ có trong bản zip. Sau khi clone:

```
pip install fonttools
python Build_Merged_Fonts.py
```

Thêm cặp font mới: thêm một dòng vào `COMBOS` trong `Build_Merged_Fonts.py`, rồi thêm một mục vào menu của `Switch_System_Font.ps1`.

## Giấy phép

Script và tài liệu: [MIT](LICENSE). Font và phần mềm đi kèm giữ giấy phép gốc, xem [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Dự án độc lập, không liên quan đến Microsoft. Segoe UI là nhãn hiệu của Microsoft.
