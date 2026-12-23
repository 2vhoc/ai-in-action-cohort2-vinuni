# Tiêu Chí Chấm Điểm Bài Thực Hành: Chatbot vs Agent ReAct

Tài liệu này phác thảo các tiêu chí chấm điểm cho Bài Thực Hành 3. Mục tiêu là thể hiện sự hiểu biết sâu sắc về suy luận agentic, giám sát mạnh mẽ và cải thiện lặp lại.

## 👥 1. Điểm Nhóm (45 Điểm Cơ Bản + 15 Điểm Thưởng = Tối Đa 60)

Điểm này phản ánh kết quả chung của toàn đội. Tổng điểm nhóm (Cơ bản + Thưởng) được giới hạn ở **60 điểm**.

| Hạng mục | Mô tả | Điểm |
| :--- | :--- | :--- |
| **Chatbot Cơ Bản** | Triển khai một chatbot cơ bản sạch sẽ, tối giản. | 2 |
| **Agent v1 (Hoạt động được)** | Triển khai thành công vòng lặp ReAct (2+ công cụ). | 7 |
| **Agent v2 (Được cải tiến)** | Logic agent được cải thiện giải quyết các lỗi được xác định trong v1. | 7 |
| **Sự Phát Triển Thiết Kế Công Cụ** | Tài liệu rõ ràng về sự tiến triển của các thông số kỹ thuật của công cụ. | 4 |
| **Chất Lượng Dấu Vết (Trace)** | Tài liệu ghi nhận cả các dấu vết thành công và thất bại. | 9 |
| **Đánh Giá & Phân Tích** | So sánh dựa trên dữ liệu (Chatbot vs Agent). | 7 |
| **Lưu Đồ & Góc Nhìn** | Sơ đồ logic trực quan và những điểm học hỏi của nhóm. | 5 |
| **Chất Lượng Mã Code** | Mã sạch sẽ, tính mô-đun và tích hợp tính năng đo lường từ xa (telemetry). | 4 |

> [!TIP]
> **Nộp bài theo Nhóm**: Các nhóm phải sử dụng mẫu [TEMPLATE_GROUP_REPORT.md] trong thư mục `report/group_report/` cho bài nộp cuối cùng của họ.

### 🎁 Điểm Thưởng Cho Nhóm (Tối Đa +15)

Có thể kiếm được điểm thưởng để đạt đến **giới hạn 60 điểm** hoặc bù đắp cho những điểm cơ bản bị mất:

| Hạng mục Thưởng | Mô tả | Điểm |
| :--- | :--- | :--- |
| **Giám Sát Bổ Sung** | Thêm các chỉ số công nghiệp phức tạp (Chi phí, Tỷ lệ token, v.v.). | +3 |
| **Công Cụ Bổ Sung** | Triển khai các công cụ nâng cao (Duyệt web, Tìm kiếm, v.v.). | +2 |
| **Xử Lý Lỗi** | Logic thử lại (retry) tinh vi hoặc các hàng rào bảo vệ (guardrails). | +3 |
| **Demo Hệ Thống Trực Tiếp** | Trình diễn trực tiếp thành công cho giảng viên. | +5 |
| **Thí Nghiệm Cắt Bỏ (Ablation Experiments)** | So sánh các biến thể của prompt/công cụ. | +2 |

---

## 👤 2. Điểm Cá Nhân (40 Điểm)

Để đạt trọn 40 điểm, mỗi sinh viên phải nộp một tệp `individual_report.md` vào thư mục `report/individual_reports/`.

| Thành phần | Tiêu chí / Yêu cầu | Điểm |
| :--- | :--- | :--- |
| **I. Đóng Góp Kỹ Thuật** | Liệt kê các mô-đun mã, công cụ hoặc bài kiểm thử cụ thể đã thực hiện. Bằng chứng về chất lượng và sự rõ ràng của mã code. | 15 |
| **II. Nghiên Cứu Điển Hình Về Gỡ Lỗi** | Phân tích chi tiết về ít nhất một thất bại (ảo giác, vòng lặp, lỗi phân tích cú pháp) và cách giải quyết nó bằng cách sử dụng Telemetry/Logs. | 10 |
| **III. Góc Nhìn Cá Nhân** | Sự phản ánh sâu sắc về sự khác biệt căn bản giữa Chatbot LLM và Agent ReAct dựa trên kết quả bài thực hành. | 10 |
| **IV. Cải Tiến Trong Tương Lai** | Đề xuất để mở rộng quy mô agent này thành một hệ thống RAG hoặc đa agent cấp độ sản xuất. | 5 |

---

## 🏎️ Tính Tổng Điểm

Điểm cuối cùng cho mỗi sinh viên được tính như sau:
**Tổng cộng = MIN(60, Điểm Cơ Bản Nhóm + Thưởng Nhóm) + Điểm Cá Nhân (tối đa 40) = Tối Đa 100 Điểm**

> [!IMPORTANT]
> **Sự Minh Bạch Trong Chấm Điểm**: Có thể tìm thấy mẫu chi tiết cho báo cáo cá nhân tại `report/individual_reports/TEMPLATE_INDIVIDUAL_REPORT.md`.

> [!IMPORTANT]
> **Trách Nhiệm Giải Trình**: Trọng số cá nhân 40% được thiết kế để đảm bảo mỗi sinh viên đều có đóng góp đáng kể và hiểu được cơ chế hoạt động cơ bản của vòng lặp agentic.

---

> [!IMPORTANT]
> **"Thất bại sớm, Học hỏi nhanh"**: Chúng tôi đánh giá chất lượng **Phân tích lỗi** của bạn tương đương với sản phẩm cuối cùng hoạt động được. Một dấu vết lỗi được ghi lại tốt sẽ có giá trị hơn một hệ thống "hoàn hảo" mà không có sự giải thích.
