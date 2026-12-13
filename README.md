# BÀI TẬP RABBITMQ

- **Môn học:** Kiến trúc phần mềm  
- **Lớp:** INT3105 1  
- **Họ và tên:** Hà Hoàng Kim Chi
- **Mã sinh viên:** 24021393

## Câu 1. Đăng ký 1 môn: Email, Học phí, Thời khóa biểu có đều nhận được thông báo không?

Có. Khi sinh viên SV001 đăng ký môn INT3105 với 3 tín chỉ, cả ba chương trình Email, Học phí và Thời khóa biểu đều nhận được thông báo có cùng event_id. 
Nguyên nhân là publisher gửi thông báo đến exchange kiểu fanout, sau đó RabbitMQ sao chép thông báo vào từng hàng đợi riêng của các subscriber.

![Kết quả câu 1](screenshots/cau1.png)

## Câu 2. Nếu cả 3 chương trình cùng đọc một hàng đợi thì chuyện gì xảy ra? Vì sao?

Khi cả ba chương trình cùng đọc một hàng đợi, RabbitMQ phân phối các thông báo giữa các consumer thay vì gửi một bản sao cho từng consumer. 
Trong thực nghiệm, Email nhận MON1 và MON4, Học phí nhận MON2 và MON5, Thời khóa biểu nhận MON3 và MON6. Vì vậy, để cả ba chương trình đều nhận được cùng một thông báo, mỗi chương trình cần có một hàng đợi riêng.

![Kết quả câu 2](screenshots/cau2.png)

## Câu 3. Tắt Học phí, đăng ký 5 môn rồi bật lại: Học phí có nhận đủ 5 không? Nếu mất thì sửa thế nào?

Có. Khi tắt chương trình Học phí, RabbitMQ vẫn giữ 5 thông báo trong tuition_queue. Khi bật lại, chương trình Học phí nhận và xử lý đủ 5 thông báo, tổng học phí của SV003 là 5.000.000 đồng. 
Để tránh mất thông báo, hàng đợi cần được tạo và binding trước khi gửi, không tự xóa khi consumer ngừng hoạt động. Hệ thống sử dụng durable queue, persistent message và manual acknowledgment để tăng độ tin cậy.

**Khi chương trình Học phí đang tắt:**

![Hàng đợi chứa 5 thông báo](screenshots/cau3-before.png)

**Sau khi bật lại chương trình Học phí:**

![Học phí xử lý đủ 5 thông báo](screenshots/cau3-after.png)

## Câu 4. Muốn thêm chương trình Thống kê sĩ số từng môn, có phải sửa chương trình Đăng ký không?

Không. Chương trình Thống kê chỉ cần tạo một hàng đợi riêng và binding vào fanout exchange hiện có. Chương trình Đăng ký không cần thay đổi. 
Trong thực nghiệm, cả bốn subscriber đều nhận được thông báo và sĩ số môn INT3106 tăng từ 1 lên 2. Điều này thể hiện tính liên kết lỏng lẻo (Loose Coupling) của mẫu Publisher–Subscriber. Tổng học phí của SV007 trong ảnh là học phí tích lũy trong SQLite. Ở lần thực nghiệm này, chương trình Học phí cộng thêm đúng 1.500.000 đồng.

![Kết quả câu 4](screenshots/cau4.png)

![Các binding của exchange](screenshots/cau4-bindings.png)

## Câu 5. Một thông báo bị gửi 2 lần: học phí có bị cộng 2 lần không? Sửa thế nào?

Có, nếu chưa có cơ chế kiểm tra trùng. 
Trong thực nghiệm, khi gửi hai lần cùng một thông báo đăng ký môn của SV010, học phí tăng từ 1.500.000 đồng lên 3.000.000 đồng. 
Để khắc phục, chương trình lưu event_id đã xử lý trong SQLite và sử dụng ràng buộc UNIQUE để ngăn xử lý trùng. Sau khi bật cơ chế kiểm tra trùng và thực nghiệm lại với dữ liệu học phí riêng, tổng học phí vẫn là 1.500.000 đồng. Đây là cơ chế Idempotency. 
Có thể chuyển deduplicate thành False để tái hiện lỗi cộng học phí trùng. Hai chế độ sử dụng hai database riêng biệt để so sánh kết quả.

**Trước khi khắc phục:**

![Học phí bị cộng trùng](screenshots/cau5-before.png)

**Sau khi khắc phục:**

![Học phí không bị cộng trùng](screenshots/cau5-after.png)

