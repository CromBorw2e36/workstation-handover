<img src="assets/ozigion.png" width="96" alt="Ozigion">

# Ozigion · Workstation Handover

Ozigion giúp nhân viên chuẩn bị bàn giao máy Windows: kiểm kê tệp trong hồ sơ cá nhân, sao lưu tài liệu được phép giữ và rà soát dữ liệu ứng dụng trước khi dọn. Bạn chọn phạm vi quét, xem từng đường dẫn và xác nhận danh sách tệp cho mỗi thao tác.

**Windows x64 · Giao diện tiếng Việt · Phiên bản 0.3.1**

[Tải ứng dụng cho Windows](https://github.com/CromBorw2e36/workstation-handover/releases/download/v0.3.1/Ozigion-v0.3.1-Windows-x64.zip) · [Hướng dẫn sử dụng](docs/huong-dan.md) · [Tải hướng dẫn Word](docs/Ozigion-Huong-dan.docx)

## Bắt đầu

Trong ứng dụng, nhấn **Hướng dẫn (F1)** để đọc từng bước theo màn hình đang mở. Chọn **Tra cứu các nút** để xem công dụng của từng thao tác. Khi trỏ chuột vào nút thao tác, dòng dưới bảng kết quả sẽ giải thích nút đó.

1. Giải nén gói ZIP và mở `Ozigion.exe` bằng tài khoản Windows đang sử dụng.
2. Trong **Tệp của tôi**, nhấn **+ Thư mục**, chọn một thư mục trong hồ sơ Windows rồi nhấn **Quét**. Có thể thêm nhiều thư mục và loại trừ các nhánh không cần kiểm tra.
3. Chọn vài tệp, nhấn **Sao lưu**, chọn nơi lưu được phép và xem lại danh sách trước khi xác nhận.
4. Mở **Nhật ký phiên** để kiểm tra đường dẫn bản sao, kết quả từng tệp và mã SHA-256. Nhấn **Xuất CSV** nếu cần lưu báo cáo sau khi đóng ứng dụng.

## Chức năng

Nhấn Kiểm tra cập nhật để ứng dụng tự tải gói Windows x64 mới nhất và kiểm tra SHA-256. Khi bản mới đã sẵn sàng, xác nhận để Ozigion thay tệp chạy và tự mở lại. Nếu cần xuất nhật ký, hãy hoãn khởi động lại.

| Nhu cầu | Cách Ozigion xử lý |
| --- | --- |
| Tìm tài liệu trong nhiều thư mục | Lọc theo tên, đường dẫn, loại tệp, dung lượng tối thiểu hoặc số ngày kể từ lần sửa cuối. |
| Đối chiếu hai lần kiểm kê | Lưu mốc JSON và đối chiếu với lần quét sau. Mốc chứa thông tin tệp, thời điểm và phạm vi quét. |
| Rà dữ liệu ứng dụng | Quét Local và Roaming AppData, nhóm theo thư mục chứa tệp và đánh dấu các vị trí có tên thường dùng cho cache. |
| Sao lưu trước khi dọn | Tạo thư mục đích riêng cho mỗi lần chạy, giữ cấu trúc đường dẫn và đối chiếu SHA-256 của nguồn với bản sao. |
| Kiểm tra kết quả | Xem đường dẫn bị bỏ qua, lỗi, kết quả sao lưu và xóa trong nhật ký phiên. |

**Xóa là vĩnh viễn.** Nhãn *Có thể còn sót* cần được kiểm tra thủ công. Dùng **Mở vị trí** để kiểm tra nội dung trước khi dọn. Với tài liệu cần lưu nguyên trạng để đối chiếu về sau, chọn **Sao lưu** và giữ bản gốc theo quy định của đơn vị.

## Chạy từ mã nguồn

Trên Windows có Python 3.10 và Tkinter, chạy từ thư mục gốc của repo:

```powershell
python app.py
```

Để tạo bản thực thi bằng phiên bản PyInstaller dùng cho v0.3.1:

```powershell
python -m pip install pyinstaller==6.22.3
python -m PyInstaller --onefile --windowed --name Ozigion --icon assets/ozigion.ico --add-data "assets;assets" --add-data "docs/huong-dan.md;docs" app.py
```

Tệp kết quả nằm tại `dist/Ozigion.exe`. Giao diện và các luồng thao tác nằm trong `app.py`. Phần quét Windows, sao lưu, xác minh và xóa tệp nằm trong `storage.py`.

## Giấy phép

Mã nguồn Ozigion được phát hành theo [giấy phép MIT](LICENSE).

Chúc bạn bàn giao công việc suôn sẻ và bình an bước sang chặng đường mới. Mong rằng công việc tiếp theo sẽ thuận lợi, bạn sẽ gặp những đồng nghiệp tử tế và tìm thấy niềm vui trong những việc mình làm mỗi ngày.
