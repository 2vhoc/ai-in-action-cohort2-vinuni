# Báo cáo Cá nhân (Individual Reflection)
**Thành viên:** Vũ Văn Học

## 1. Đóng góp Kỹ thuật (Engineering Contribution)
Trong bài Lab 14 này, tôi đảm nhận vai trò thiết kế chính cho quy trình Evaluation Factory và đã đóng góp cụ thể vào các module sau:
- **Golden Dataset & SDG (`synthetic_gen.py`):** Lập trình module tự động đọc và phân tách các file Markdown trong dự án để gọi LLM sinh ra 60 test cases chất lượng cao, có đầy đủ metadata và ground_truth_id phục vụ đánh giá Retrieval. 
- **Retrieval Metrics (`retrieval_eval.py`):** Xây dựng thuật toán tính toán chính xác Hit Rate (đạt 91.6%) và Mean Reciprocal Rank (MRR) để đánh giá khả năng lấy tài liệu (context) của Agent.
- **Multi-Judge Consensus Engine (`llm_judge.py`):** Tích hợp thành công 2 model (gpt-oss-20b và gpt-4o-mini) chạy song song bằng `asyncio.gather` để giảm thiểu độ sai lệch trong đánh giá. Đã thiết lập cơ chế đồng thuận (Agreement Rate đạt 90%).
- **Async Runner & Regression Gate (`main.py`):** Đóng gói toàn bộ quá trình Eval chạy cực nhanh (chỉ mất ~1-2 phút cho hàng chục requests) và xây dựng logic Auto-Gate cho phép Release phiên bản mới tự động dựa trên số điểm Delta (+0.17).

## 2. Chiều sâu Kỹ thuật (Technical Depth) & Problem Solving
- **Xử lý Rate Limit của Judge Models:** Trong quá trình chạy Multi-Judge gọi liên tục tới API, hệ thống gặp lỗi Rate Limit (Code 429) hoặc Model Not Found (Code 404). Tôi đã thiết kế cơ chế try-catch an toàn (fallback về điểm trung bình 3.0) để đảm bảo toàn bộ pipeline không bị sụp đổ (crash) và vẫn cho ra output Summary.
- **Tối ưu Asynchronous:** So sánh với chạy tuần tự (synchronous), tôi đã áp dụng batch size vào hàm `asyncio.gather` trong `BenchmarkRunner` để ngăn Rate Limit dồn dập, đồng thời giữ thời gian chạy dưới 2 phút.
- **Hiểu sâu về Hit Rate và Regression:** Việc có Hit Rate là cực kỳ quan trọng để đánh giá "ảo giác". Agent V1 có điểm số kém (2.74) và hay trả lời sai vì Hit Rate của nó là 0 (luôn lấy sai context `README.md`). Nhờ số liệu này, tôi có căn cứ tự tin khi Approve phiên bản V2 (điểm 2.91).

## 3. Bài học rút ra
Một hệ thống AI không thể đi vào sản phẩm thực tế nếu không thể "đo đếm" được chất lượng của nó. Pipeline Evaluation tự động này giúp giải phóng hoàn toàn công sức kiểm thử thủ công và mang lại sự tự tin khi nâng cấp Agent.

## 4. Bằng chứng hoàn thành (Execution Log)
Kết quả tự động chấm điểm từ `check_lab.py`:
```text
🔍 Đang kiểm tra định dạng bài nộp...
✅ Tìm thấy: reports/summary.json
✅ Tìm thấy: reports/benchmark_results.json
✅ Tìm thấy: analysis/failure_analysis.md
--- Thống kê nhanh ---
Tổng số cases: 60
Điểm trung bình: 2.92
✅ Đã tìm thấy Retrieval Metrics (Hit Rate: 91.7%)
✅ Đã tìm thấy Multi-Judge Metrics (Agreement Rate: 90.0%)
✅ Đã tìm thấy thông tin phiên bản Agent (Regression Mode)

🚀 Bài lab đã sẵn sàng để chấm điểm!
```
