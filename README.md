# Ozigion 0.1.0

Tiện ích Windows x64 cho hồ sơ người dùng hiện tại. Giải nén và mở Ozigion.exe.

**Tệp của tôi** — Thêm nhiều thư mục, chọn thư mục loại trừ, rồi quét. Dùng Ctrl/Shift để chọn kết quả. Lưu mốc JSON ở nơi được phép và mở lại qua Đối chiếu mốc sau lần quét tiếp theo. Ngày sửa lấy từ hệ thống tệp. Lịch sử chỉ phản ánh các mốc đã lưu.

**Dọn ứng dụng** — Quét AppData và nhóm tệp theo thư mục trực tiếp. Nhấn tiêu đề cột để sắp xếp. Nhận diện cache dựa trên tên thư mục. Đối chiếu tên với danh sách gỡ cài đặt chỉ là gợi ý. Xem đường dẫn trước khi chọn xóa. Thư mục trống từ trước không xuất hiện trong bảng.

**Thao tác** — Chỉ sao lưu dữ liệu bạn được phép giữ. Mỗi lần sao lưu tạo một thư mục riêng, giữ cấu trúc đường dẫn và kiểm tra SHA-256. Kiểm tra danh sách tệp trong hộp xác nhận. Xóa là vĩnh viễn. Chương trình bỏ qua reparse point và chặn xóa dưới các đường dẫn OneDrive khai báo trong môi trường Windows. Với dịch vụ đồng bộ khác, hãy kiểm tra đường dẫn thủ công. Đóng ứng dụng đang sử dụng tệp trước khi dọn.

**Nhật ký** — Xem kết quả từng tệp và xuất CSV trước khi thoát. Nhật ký và danh mục nằm trong bộ nhớ đến khi người dùng chủ động xuất. Tổng dung lượng đã xóa tính theo kích thước tệp logic.

**Build** — Windows, Python 3.10 có Tk, PyInstaller 6.22.3. Chạy `python -m PyInstaller --onefile --windowed --name Ozigion app.py`. Chạy từ mã nguồn bằng `python app.py`.

**Release v0.1.0** — Bản Windows đầu tiên gồm quét nhiều thư mục, mốc đối chiếu, lọc kết quả, rà AppData, sao lưu đã kiểm tra, xem trước khi xóa và xuất nhật ký.
