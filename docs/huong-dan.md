# Hướng dẫn sử dụng Ozigion

Windows x64 • Phiên bản 0.3.1

## 1. Chọn phạm vi bàn giao

Giải nén gói phát hành và chạy Ozigion.exe. Trong Tệp của tôi, nhấn + Thư mục cho từng vị trí cần kiểm kê, chẳng hạn Documents và Downloads. Dùng Loại trừ để bỏ qua một thư mục con. Chương trình giới hạn nguồn trong hồ sơ của tài khoản Windows hiện tại. Chỉ chọn nơi lưu bản sao được đơn vị cho phép.

Nhấn Quét và đợi số lượng tệp xuất hiện. Dừng quét giữ lại kết quả đã đọc. Kiểm tra số mục bỏ qua và mở Nhật ký phiên để xem đường dẫn gặp lỗi. Nếu đổi phạm vi hoặc chuyển màn hình, hãy quét lại để có danh sách hiện tại.

## 2. Tìm và chọn nhiều tệp

Ví dụ, để tìm tài liệu PDF vừa sửa, nhập .pdf trong ô tìm kiếm, nhập 90 ở Sửa trong số ngày rồi nhấn Lọc. Ô Từ MB giới hạn dung lượng tối thiểu. Nhấn tiêu đề cột để sắp xếp, nhấn lại để đảo thứ tự.

Dùng Ctrl để chọn từng dòng hoặc Shift để chọn một dải. Chọn tất cả kết quả áp dụng cho các dòng đang hiển thị sau khi lọc. Mở vị trí mở thư mục trong File Explorer.

Dòng Đã chọn hiển thị số tệp và tổng dung lượng, kể cả khi một dòng chứa nhiều tệp. Nhấn Bỏ chọn để bắt đầu lại. Trong hộp Xem lại lựa chọn, nhập tên hoặc một phần đường dẫn rồi nhấn Tìm tiếp hoặc Enter để chuyển đến kết quả khớp. Thao tác tìm kiếm giữ nguyên toàn bộ danh sách sẽ xử lý.

## 3. Ghi nhận lịch sử giữa hai lần quét

Sau lần quét đầu, nhấn Lưu mốc và lưu tệp JSON. Mốc chứa đường dẫn, kích thước, thời điểm sửa và mã định danh tệp. Mốc này chứa tên tài liệu và cấu trúc thư mục nên hãy chọn nơi lưu phù hợp.

Ở lần sau, quét lại cùng phạm vi và cùng danh sách loại trừ, rồi nhấn Đối chiếu mốc để mở JSON cũ. Mới thấy là đường dẫn xuất hiện trong kết quả hiện tại. Đã thay đổi nghĩa là ít nhất một thuộc tính được đối chiếu đã khác. Những đường dẫn cũ chưa thấy xuất hiện trong Nhật ký phiên. Quét dở, đổi phạm vi hoặc lỗi quyền đọc đều có thể tạo ra kết quả này.

Cột Sửa lần cuối lấy thời gian từ hệ thống tệp. Ozigion ghi nhận các mốc do bạn lưu. Muốn biết tác giả hoặc khôi phục bản cũ, cần dùng lịch sử phiên bản của hệ thống lưu tài liệu.

## 4. Rà cache và dữ liệu sau khi gỡ ứng dụng

Mở Dọn ứng dụng và nhấn Quét. Mỗi dòng đại diện cho các tệp nằm trực tiếp trong một thư mục. Dung lượng là tổng kích thước các tệp đó. Sửa lần cuối là thời gian sửa mới nhất trong nhóm. Các thư mục con có tệp được liệt kê riêng.

Chọn cache đã nhận diện chọn các dòng đang hiển thị nằm trong nhánh có tên như Cache, Code Cache hoặc GPUCache. Nhãn Có thể còn sót xuất hiện khi tên thư mục ứng dụng không khớp với tên hiển thị trong danh sách gỡ cài đặt Windows được kiểm tra. Ứng dụng vẫn đang dùng có thể mang nhãn này.

Ví dụ, khi thấy cả Cache và Drafts, dùng Mở vị trí để kiểm tra bản nháp và chỉ chọn Cache nếu mục tiêu là dọn bộ nhớ đệm. Đóng ứng dụng liên quan trước khi dọn. Các thư mục vốn đã trống không xuất hiện trong danh sách.

## 5. Chọn thao tác và kiểm tra kết quả

Sao lưu tạo thư mục Ozigion-… trong nơi lưu đã chọn. Bên trong, đường dẫn được giữ tương đối theo hồ sơ Windows. Hai tệp cùng tên ở hai thư mục khác nhau vẫn có vị trí riêng. Ví dụ, Documents và Downloads sẽ là hai nhánh riêng trong bản sao.

Chỉ dọn xóa vĩnh viễn từng tệp được xác nhận. Sao lưu rồi dọn kiểm tra mã SHA-256 của bản sao và kiểm tra lại nguồn trước khi xóa. Đọc toàn bộ danh sách ở hộp Xem lại lựa chọn, đặc biệt khi đã dùng Chọn tất cả kết quả. Chọn Quay lại nếu cần bỏ bớt tệp.

Mỗi tệp có kết quả riêng. Nếu một tệp lỗi, các tệp khác vẫn có thể đã được xử lý. Kiểm tra nhật ký và nơi lưu trước khi thử lại. Tổng dung lượng đã xóa được tính theo kích thước logic của các tệp.

## 6. Xuất báo cáo và xử lý tình huống thường gặp

Mở Nhật ký phiên, chọn Xuất CSV và lưu báo cáo trước khi thoát. CSV có thời gian thao tác, đường dẫn nguồn, thao tác, kết quả và SHA-256 khi sao lưu thành công. Mốc JSON dùng để đối chiếu danh mục giữa các lần quét. CSV dùng để đọc lại kết quả thao tác.

Tệp thay đổi sau khi quét: đóng chương trình đang chỉnh sửa, quét lại và kiểm tra phiên bản cần giữ. Tệp đang bị khóa hoặc thiếu quyền: xem lỗi theo đường dẫn và chỉ thử lại khi có quyền phù hợp.

Liên kết và tệp đám mây: Ozigion bỏ qua các mục Windows đánh dấu là reparse point. Chương trình chặn xóa dưới những đường dẫn OneDrive được khai báo trong biến môi trường. Với các thư mục đồng bộ khác, kiểm tra tác động của việc xóa trên dịch vụ trước khi xác nhận.

Ổ đích hết chỗ: kiểm tra bản sao và nhật ký, chọn nơi lưu đủ dung lượng rồi chạy lại với các tệp còn thiếu. Mỗi lần sao lưu có thư mục đích riêng.

## 7. Cập nhật Ozigion

Nhấn Kiểm tra cập nhật để ứng dụng tự tải gói Windows x64 mới nhất và kiểm tra SHA-256. Khi bản mới đã sẵn sàng, xác nhận để Ozigion thay tệp chạy và tự mở lại. Nếu cần xuất nhật ký, hãy hoãn khởi động lại.
