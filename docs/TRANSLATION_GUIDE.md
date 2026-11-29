# Hướng dẫn Bản địa hóa & Dịch thuật (Translation Guide)

Tài liệu này hướng dẫn cách đóng góp, cập nhật và duy trì các gói ngôn ngữ trong FlatCAM, đồng thời quy chuẩn danh mục thuật ngữ kỹ thuật chuyên ngành CAD/CAM/PCB nhằm tránh lỗi dịch máy sai ngữ cảnh.

---

## 1. Cơ chế Bản địa hóa trong FlatCAM

FlatCAM sử dụng tiêu chuẩn **GNU gettext**:
- **Cấu trúc thư mục**:
  ```
  locale/
  ├── de/LC_MESSAGES/strings.po (và strings.mo)
  ├── en/LC_MESSAGES/strings.po
  ├── es/LC_MESSAGES/strings.po
  ├── fr/LC_MESSAGES/strings.po
  ├── it/LC_MESSAGES/strings.po
  ├── ru/LC_MESSAGES/strings.po
  ├── tr/LC_MESSAGES/strings.po
  └── vi/LC_MESSAGES/strings.po (và strings.mo)
  ```
- **Tệp nguồn bản dịch (`strings.po`)**: Tệp văn bản chứa các cặp `msgid` (chuỗi tiếng Anh gốc) và `msgstr` (chuỗi dịch sang ngôn ngữ đích).
- **Tệp nhị phân nạp vào bộ nhớ (`strings.mo`)**: Tệp đã biên dịch để thư viện `gettext` của Python nạp với tốc độ tức thì khi chạy ứng dụng.
- **Bộ điều phối (`appTranslation.py`)**: Tự động áp dụng ngôn ngữ người dùng chọn trong `Edit -> Preferences -> General -> Language`.

---

## 2. Quy trình Cập nhật & Thêm Bản dịch Mới

### Bước 1: Chỉnh sửa tệp `.po`
Sử dụng phần mềm chuyên dụng như [Poedit](https://poedit.net/) hoặc trình soạn thảo mã nguồn (VS Code, Notepad++).

### Bước 2: Tuân thủ các Quy tắc Bắt buộc
1. **Bảo toàn chuỗi định dạng (Format Specifiers)**:
   - Các biến định dạng như `%s`, `%d`, `%f`, `%.*f`, `%(name)s`, `{0}` **bắt buộc phải xuất hiện đầy đủ và đúng kiểu** trong `msgstr`. Thiếu hoặc thừa specifier sẽ khiến ứng dụng crash khi chạy với ngoại lệ `TypeError: not enough arguments for format string`.
2. **Ký tự thoát dòng & phím tắt**:
   - Giữ nguyên các ký tự đặc biệt: `\n` (xuống dòng), `\t` (tab), `&` (ký tự gạch chân phím tắt trên menu/nút bấm, ví dụ `&File` -> `&Tệp`).
3. **Các từ khóa nội bộ không được dịch**:
   - Tên lệnh Tcl (`isolate`, `open_gerber`, `cncjob`...).
   - Tên thuộc tính trong dữ liệu hoặc combobox logic: `'Iso'`, `'Rough'`, `'Finish'`.
   - Các đuôi mở rộng tệp: `.gbr`, `.drl`, `.dxf`, `.nc`, `.FlatPrj`.

### Bước 3: Biên dịch `.po` thành `.mo`
Bạn có thể biên dịch bằng công cụ dòng lệnh `msgfmt`:
```bash
msgfmt locale/vi/LC_MESSAGES/strings.po -o locale/vi/LC_MESSAGES/strings.mo
```
Hoặc chạy trực tiếp qua Python:
```powershell
python -c "import appTranslation; appTranslation.apply_language('vi')"
```

---

## 3. Bảng Quy chuẩn Thuật ngữ Chuyên ngành PCB/CAM (English - Vietnamese)

Bảng thuật ngữ này được chuẩn hóa đặc biệt cho ngành gia công mạch in PCB để loại bỏ các lỗi dịch máy ngô nghê:

| Thuật ngữ Tiếng Anh | Bản dịch Chuẩn xác | Lỗi dịch máy cần TRÁNH |
|---|---|---|
| **Copper Thieving** | Bù đồng / Phủ đồng cân bằng | *Trộm đồng, ăn cắp đồng* |
| **Robber Bar** | Thanh cân bằng mạ (điện phân) | *Quán bar cướp, thanh cướp* |
| **Annular Ring** | Vành khuyên pad hàn | *Vòng hình khuyên, vòng tròn* |
| **Pads** | Pad hàn / Điểm hàn | *Miếng đệm, băng đệm* |
| **Traces / Tracks** | Đường mạch / Dải dẫn đồng | *Dấu vết, đường mòn* |
| **Isolation Routing** | Phay cách ly (đường mạch) | *Định tuyến cách ly* |
| **Slots** | Rãnh phay (bầu dục/dài) | *Khe cắm, máy đánh bạc* |
| **Endmill** | Dao phay ngón (dao phay trụ) | *Máy nghiền cuối, mũi khoan cuối* |
| **V-Tip / V-Bit / Engraver** | Dao khắc chữ V / Dao phay chữ V | *Mẹo V, bit V* |
| **Teeth / Flutes** | Me cắt (số lưỡi cắt của dao phay) | *Răng, hàm răng* |
| **Fast Plunge** | Hạ dao nhanh | *Lao nhanh, nhấn chìm nhanh* |
| **Plunge Rate / Feedrate Z** | Tốc độ hạ dao (trục Z) | *Tỉ lệ lao, tốc độ lao* |
| **Passes** | Số lượt phay / Số đường chạy dao | *Lần đi qua, vượt qua* |
| **Overlap** | Độ chồng lấn (giữa các đường phay) | *Sự trùng lặp, xếp chồng* |
| **Cutout** | Cắt biên dạng bo mạch (cắt viền) | *Cắt ra, hình cắt* |
| **Panelize** | Ghép panel / Ghép mảng bo mạch | *Bảng điều khiển, ghép ô* |
| **Fiducials** | Điểm mốc định vị (thị giác máy) | *Độ tin cậy, điểm tín thác* |
| **Solder Mask** | Mặt nạ hàn (lớp phủ bảo vệ mạch) | *Mặt nạ hàn chì* |
| **Silk Screen** | Lớp in lụa (chữ/ký hiệu linh kiện) | *Màn hình lụa* |
| **Aperture** | Khẩu độ (tia vẽ Gerber) | *Độ mở ống kính, khe hở* |
| **Backdrill** | Khoan ngược (khử stub via) | *Khoan lại, khoan lùi* |
| **Non-Copper Clearing (NCC)** | Dọn đồng thừa / Phay bỏ đồng | *Xóa không đồng* |

---

## 4. Công cụ Kiểm tra Tự động (Translation Audit Tool)

Kho mã nguồn cung cấp công cụ kiểm tra tự động tại `tools/audit_vi_translation.py`:
```powershell
python tools/audit_vi_translation.py
```

Công cụ sẽ quét toàn bộ danh mục và báo cáo:
- Các chuỗi thiếu bản dịch (`msgstr ""` khi `msgid != ""`).
- Các chuỗi lệch số lượng và thứ tự của format specifier (`%s`, `%d`, `%f`...).
- Phát hiện các từ dịch máy bị cấm theo từ điển blacklist.

Để tìm hiểu chi tiết kết quả rà soát lịch sử, xem thêm tại [VI_TRANSLATION_AUDIT.md](VI_TRANSLATION_AUDIT.md).
