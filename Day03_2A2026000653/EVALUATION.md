# Các Chỉ Số Đánh Giá cho Bài Thực Hành 3: Khả năng suy luận Agentic

Trong bài thực hành này, chúng ta không chỉ hỏi "Nó có hoạt động không?". Chúng ta hỏi **"Nó hoạt động tốt như thế nào?"**.

## Các Chỉ Số Công Nghiệp Chính

### 1. Hiệu suất Token (Số lượng token)
- **Prompt so với Completion (Đầu vào so với Đầu ra)**: Hệ thống prompt của bạn có quá dài dòng không? Agent có tạo ra những "cuộc trò chuyện" không cần thiết trước khi gọi công cụ không?
- **Phân tích chi phí**: Số lượng token thấp hơn = Chi phí thấp hơn = Tỷ suất hoàn vốn (ROI) cao hơn.

### 2. Độ trễ (Thời gian phản hồi)
- **Time-to-First-Token (TTFT) (Thời gian đến token đầu tiên)**: LLM bắt đầu phản hồi nhanh như thế nào?
- **Tổng thời gian**: Đối với agent ReAct, thời gian này bao gồm tất cả các vòng lặp + thời gian thực thi công cụ.
- **Mục tiêu**: Trong "thực tế", người dùng mong đợi phản hồi trong vòng 200ms-2s.

### 3. Số vòng lặp (Số bước)
- **Suy luận nhiều bước**: Agent cần bao nhiêu chu kỳ `Suy nghĩ->Hành động` (Thought->Action) để giải quyết một nhiệm vụ?
- **Chất lượng chấm dứt**: Agent có xác định đúng thời điểm để gọi "Câu trả lời cuối cùng" không, hay nó bị mắc kẹt trong "vòng lặp vô tận"?

### 4. Phân tích lỗi (Mã lỗi)
- **Lỗi phân tích cú pháp JSON**: LLM xuất ra `Hành động` ở định dạng mà mã của bạn không thể phân tích cú pháp.
- **Lỗi ảo giác**: LLM tưởng tượng ra một công cụ không tồn tại.
- **Quá thời gian (Timeout)**: Agent vượt quá `số bước tối đa` (max_steps).

## Cách sử dụng Logs (Nhật ký)
Tất cả các chỉ số này được tự động ghi lại trong thư mục `logs/`. Hãy sử dụng một tập lệnh để phân tích các tệp JSON này và tính toán **Độ tin cậy tổng thể** của agent phiên bản 1 so với phiên bản 2.
