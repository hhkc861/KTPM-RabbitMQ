# BÀI TẬP RABBITMQ – PUBLISHER–SUBSCRIBER

- **Môn học:** Kiến trúc phần mềm
- **Lớp:** INT3105 1
- **Họ và tên:** Hà Hoàng Kim Chi
- **Mã sinh viên:** 24021393

## 1. Giới thiệu

Xây dựng hệ thống thông báo đăng ký môn học sử dụng mẫu kiến trúc **Publisher–Subscriber** với Python và RabbitMQ.

Khi sinh viên đăng ký môn học, chương trình Đăng ký phát thông báo đến RabbitMQ. Các chương trình Email, Học phí và Thời khóa biểu nhận và xử lý thông báo độc lập.

Hệ thống được mở rộng thêm chương trình Thống kê sĩ số, đồng thời thực nghiệm về khả năng phân phối thông báo, độ tin cậy và xử lý thông báo trùng lặp.

## 2. Kiến trúc hệ thống

### 2.1. Các thành phần

| Thành phần | File | Chức năng |
|---|---|---|
| Đăng ký (Publisher) | `publisher.py` | Phát và gửi lại thông báo đăng ký môn học |
| Email | `email_service.py` | Mô phỏng gửi email xác nhận đăng ký |
| Học phí | `tuition_service.py` | Tính học phí theo số tín chỉ |
| Thời khóa biểu | `schedule_service.py` | Cập nhật danh sách môn học của sinh viên |
| Thống kê | `statistics_service.py` | Thống kê sĩ số từng môn học |
| Module dùng chung | `common.py` | Kết nối RabbitMQ, khai báo exchange, queue và xử lý thông báo |

### 2.2. Sơ đồ kiến trúc

```mermaid
flowchart LR
    P[Publisher - Đăng ký] --> E[Fanout Exchange]
    E --> Q1[email_queue]
    E --> Q2[tuition_queue]
    E --> Q3[schedule_queue]
    E --> Q4[statistics_queue]
    Q1 --> S1[Email]
    Q2 --> S2[Học phí]
    Q3 --> S3[Thời khóa biểu]
    Q4 --> S4[Thống kê]
    S2 --> DB[(SQLite)]
```

Publisher không gửi thông báo trực tiếp đến các subscriber mà gửi đến exchange kiểu `fanout`. RabbitMQ sao chép thông báo đến tất cả các queue đã binding với exchange.

### 2.3. Cấu hình RabbitMQ

- Exchange chính: `registration.events`.
- Exchange dùng cho thực nghiệm hàng đợi chung: `registration.shared`.
- Loại exchange: `fanout`.
- Các queue riêng:
  - `email_queue`
  - `tuition_queue`
  - `schedule_queue`
  - `statistics_queue`
- Queue dùng chung: `shared_queue`.
- Đơn giá học phí: 500.000 VNĐ/tín chỉ.

Hệ thống sử dụng:

- **Durable Queue:** Hàng đợi bền vững, không tự động bị xóa khi consumer ngừng hoạt động.
- **Persistent Message:** Tăng khả năng lưu giữ thông báo khi RabbitMQ khởi động lại.
- **Manual Acknowledgment:** Consumer chỉ xác nhận thông báo sau khi xử lý thành công.
- **Publisher Confirm:** Publisher nhận xác nhận từ RabbitMQ khi phát thông báo.
- **Idempotency:** Sử dụng SQLite để ngăn việc tính học phí nhiều lần cho cùng một sự kiện.

### 2.4. Cấu trúc thông báo

Mỗi thông báo được biểu diễn dưới dạng JSON, ví dụ:

```json
{
    "event_id": "550e8400-e29b-41d4-a716-446655440000",
    "student_id": "SV001",
    "course_id": "INT3105",
    "credits": 3
}
```

Trong đó:

- `event_id`: Mã định danh duy nhất của sự kiện, được tạo bằng UUID.
- `student_id`: Mã sinh viên.
- `course_id`: Mã môn học.
- `credits`: Số tín chỉ của môn học.

Các sự kiện đã tạo được lưu trong `events.json` để hỗ trợ gửi lại thông báo.

## 3. Cấu trúc thư mục

```text
KTPM-RabbitMQ/
├── common.py
├── publisher.py
├── email_service.py
├── tuition_service.py
├── schedule_service.py
├── statistics_service.py
├── requirements.txt
├── .gitignore
├── README.md
└── screenshots/
    ├── cau1.png
    ├── cau2.png
    ├── cau3-before.png
    ├── cau3-after.png
    ├── cau4.png
    ├── cau4-bindings.png
    ├── cau5-before.png
    └── cau5-after.png
```

Các file cơ sở dữ liệu SQLite và `events.json` được tạo trong quá trình chạy chương trình.

## 4. Hướng dẫn cài đặt và chạy

### 4.1. Yêu cầu môi trường

- Python 3
- Docker Desktop
- RabbitMQ
- Thư viện `pika`
- SQLite

### 4.2. Khởi động RabbitMQ

Khởi tạo RabbitMQ bằng Docker:

```powershell
docker run -d --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:4-management
```

Nếu đã có container RabbitMQ, chỉ cần khởi động lại container tương ứng.

Truy cập RabbitMQ Management UI:

- Địa chỉ: http://localhost:15672
- Tài khoản: `guest`
- Mật khẩu: `guest`

### 4.3. Cài đặt thư viện

```powershell
py -m pip install -r requirements.txt
```

### 4.4. Khởi chạy các subscriber

Mở các terminal riêng trong thư mục project.

**Terminal 1 – Email:**

```powershell
py email_service.py
```

**Terminal 2 – Học phí:**

```powershell
py tuition_service.py
```

**Terminal 3 – Thời khóa biểu:**

```powershell
py schedule_service.py
```

**Terminal 4 – Thống kê sĩ số (sử dụng từ câu 4):**

```powershell
py statistics_service.py
```

### 4.5. Gửi thông báo đăng ký môn học

Mở một terminal mới và chạy:

```powershell
py publisher.py send SV001 INT3105 3
```

Lệnh trên phát thông báo sinh viên SV001 đăng ký môn INT3105 với 3 tín chỉ.

Để gửi lại một thông báo đã tạo:

```powershell
py publisher.py resend EVENT_ID
```

Thay `EVENT_ID` bằng mã sự kiện thực tế được Publisher in ra.

## 5. Kết quả thực nghiệm và trả lời câu hỏi

### Câu 1. Đăng ký 1 môn: Email, Học phí, Thời khóa biểu có đều nhận được thông báo không?

**Thực nghiệm:**

Khởi chạy ba chương trình Email, Học phí và Thời khóa biểu trên các terminal riêng, sau đó gửi thông báo:

```powershell
py publisher.py send SV001 INT3105 3
```

**Kết quả:**

- Email: Nhận thông báo và mô phỏng gửi email xác nhận.
- Học phí: Cộng 1.500.000 đồng.
- Thời khóa biểu: Thêm môn INT3105 vào danh sách môn học.
- Cả ba chương trình nhận được cùng một `event_id`.

**Trả lời:**

Có. Khi sinh viên đăng ký môn học, Publisher gửi thông báo đến exchange kiểu `fanout`. RabbitMQ sao chép thông báo vào từng hàng đợi riêng của các subscriber, giúp cả ba chương trình nhận và xử lý thông báo độc lập.

![Kết quả câu 1](screenshots/cau1.png)

### Câu 2. Nếu cả 3 chương trình cùng đọc một hàng đợi thì chuyện gì xảy ra? Vì sao?

**Thực nghiệm:**

Khởi chạy ba chương trình với tùy chọn `--shared`:

```powershell
py email_service.py --shared
py tuition_service.py --shared
py schedule_service.py --shared
```

Mỗi chương trình được chạy trên một terminal riêng.

Gửi lần lượt 6 thông báo:

```powershell
1..6 | ForEach-Object {
    py publisher.py --shared send SV002 "MON$_" 2
}
```

**Kết quả:**

| Chương trình | Thông báo nhận được trong thực nghiệm |
|---|---|
| Email | MON1, MON4 |
| Học phí | MON2, MON5 |
| Thời khóa biểu | MON3, MON6 |

**Trả lời:**

Khi cả ba chương trình cùng đọc một hàng đợi, RabbitMQ phân phối các thông báo giữa các consumer thay vì gửi một bản sao cho từng consumer.

Đây là cơ chế **Competing Consumers**. Trong điều kiện xử lý tương đương, các thông báo có thể được phân phối lần lượt theo cơ chế Round-Robin.

Vì vậy, để cả ba chương trình đều nhận được cùng một thông báo, mỗi chương trình cần có một hàng đợi riêng.

![Kết quả câu 2](screenshots/cau2.png)

### Câu 3. Tắt Học phí, đăng ký 5 môn rồi bật lại: Học phí có nhận đủ 5 không? Nếu mất thì sửa thế nào?

**Thực nghiệm:**

- Khởi chạy chương trình Học phí để tạo và binding `tuition_queue`.
- Tắt chương trình Học phí bằng `Ctrl + C`.
- Gửi 5 thông báo đăng ký môn học.
- Kiểm tra số lượng thông báo trong RabbitMQ Management UI.
- Khởi động lại chương trình Học phí.

**Kết quả:**

- Khi Học phí đang tắt: `tuition_queue` chứa 5 thông báo.
- Khi bật lại: Học phí nhận và xử lý đủ 5 thông báo.
- Tổng học phí của SV003: 5.000.000 đồng.

**Trả lời:**

Có. RabbitMQ vẫn lưu giữ các thông báo trong hàng đợi ngay cả khi chương trình Học phí ngừng hoạt động.

Để tránh mất thông báo:

- Queue phải được tạo và binding trước khi Publisher gửi thông báo.
- Queue không được tự động xóa khi consumer ngắt kết nối.
- Sử dụng `durable=True` khi khai báo queue.
- Sử dụng `delivery_mode=2` khi gửi thông báo.
- Sử dụng manual acknowledgment để chỉ xác nhận sau khi xử lý thành công.

**Khi chương trình Học phí đang tắt:**

![Hàng đợi chứa 5 thông báo](screenshots/cau3-before.png)

**Sau khi bật lại chương trình Học phí:**

![Học phí xử lý đủ 5 thông báo](screenshots/cau3-after.png)

### Câu 4. Muốn thêm chương trình Thống kê sĩ số từng môn, có phải sửa chương trình Đăng ký không?

**Thực nghiệm:**

Khởi chạy thêm chương trình Thống kê:

```powershell
py statistics_service.py
```

Chương trình tạo `statistics_queue` và binding vào exchange `registration.events`.

Tiếp tục gửi thông báo đăng ký môn học từ Publisher như bình thường.

**Kết quả:**

- Cả bốn subscriber đều nhận được thông báo.
- Sĩ số môn INT3106 tăng từ 1 lên 2.
- Không cần thay đổi mã nguồn Publisher.

**Trả lời:**

Không. Chương trình Thống kê chỉ cần tạo một hàng đợi riêng và binding vào fanout exchange hiện có.

Điều này thể hiện tính liên kết lỏng lẻo (**Loose Coupling**) của mẫu Publisher–Subscriber, giúp hệ thống dễ dàng mở rộng mà không cần thay đổi chương trình phát thông báo.

Tổng học phí của SV007 trong ảnh là học phí tích lũy trong SQLite. Ở lần thực nghiệm này, chương trình Học phí cộng thêm đúng 1.500.000 đồng.

![Kết quả câu 4](screenshots/cau4.png)

![Các binding của exchange](screenshots/cau4-bindings.png)

### Câu 5. Một thông báo bị gửi 2 lần: học phí có bị cộng 2 lần không? Sửa thế nào?

**Thực nghiệm trước khi khắc phục:**

Đặt cấu hình trong `tuition_service.py`:

```python
deduplicate = False
```

Khởi chạy chương trình Học phí, gửi một thông báo đăng ký môn học và sử dụng lệnh `resend` để gửi lại thông báo với cùng `event_id`.

**Kết quả:**

- Lần đầu: Học phí là 1.500.000 đồng.
- Lần thứ hai: Học phí tăng lên 3.000.000 đồng.

![Học phí bị cộng trùng](screenshots/cau5-before.png)

**Thực nghiệm sau khi khắc phục:**

Bật cơ chế kiểm tra trùng:

```python
deduplicate = True
```

Chương trình sử dụng SQLite để lưu `event_id` của các thông báo đã xử lý, tạo chỉ mục `UNIQUE` và sử dụng `INSERT OR IGNORE` để ngăn việc ghi nhận trùng lặp.

Thực nghiệm lại với dữ liệu học phí riêng.

**Kết quả:**

- Lần đầu: Học phí là 1.500.000 đồng.
- Lần thứ hai: Phát hiện thông báo trùng và bỏ qua.
- Tổng học phí vẫn là 1.500.000 đồng.

![Học phí không bị cộng trùng](screenshots/cau5-after.png)

**Trả lời:**

Có, nếu chương trình chưa có cơ chế kiểm tra trùng lặp.

Để khắc phục, mỗi thông báo cần có một `event_id` duy nhất. Chương trình Học phí kiểm tra mã sự kiện trước khi ghi nhận khoản học phí. Nếu sự kiện đã được xử lý, chương trình bỏ qua việc cộng tiền nhưng vẫn xác nhận thông báo với RabbitMQ.

Đây là cơ chế **Idempotency**, giúp việc xử lý cùng một sự kiện nhiều lần không làm thay đổi kết quả sau lần xử lý thành công đầu tiên.

Hai chế độ thực nghiệm sử dụng hai database riêng biệt để so sánh kết quả.

## 6. Tổng hợp kết quả

| Câu hỏi | Kết quả thực nghiệm | Kiến thức áp dụng |
|---|---|---|
| Câu 1 | Cả ba subscriber đều nhận thông báo | Fanout Exchange |
| Câu 2 | Thông báo được phân phối giữa các consumer | Competing Consumers |
| Câu 3 | Học phí nhận đủ 5 thông báo sau khi bật lại | Durable Queue, Persistent Message, Manual ACK |
| Câu 4 | Thêm subscriber mà không cần sửa Publisher | Loose Coupling |
| Câu 5 | Không cộng học phí trùng sau khi khắc phục | Idempotency |

## 7. Kết luận

Qua bài thực hành, hệ thống đã minh họa được cách hoạt động của mẫu kiến trúc Publisher–Subscriber sử dụng RabbitMQ.

Các chương trình có thể giao tiếp bất đồng bộ, xử lý thông báo độc lập và mở rộng thêm chức năng mà không cần thay đổi Publisher.

Việc sử dụng durable queue, persistent message, manual acknowledgment, publisher confirm và cơ chế Idempotency giúp nâng cao độ tin cậy của hệ thống.