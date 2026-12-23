# Phase 7 — Individual Reflection (Đánh giá cá nhân)

## 1. Tôi đã tham gia vào phần nào trong nhóm?

| Hoạt động | Tôi đã làm gì? | Kết quả / ảnh hưởng |
|---|---|---|
| Scan cá nhân | Brainstorm và phân tích 10 vấn đề thực tế từ kinh nghiệm làm việc (ML Engineer, Vận hành kho, DevOps). | Chuẩn bị 3 Problem Cards mang vào pitch với nhóm: Tối ưu metric, Lệch tồn kho, và Setup Linux. |
| Pitch Problem Card | Trình bày bài toán "Lệch tồn kho Online/Offline" và giải thích tại sao đây là một nút thắt cổ chai mang lại hậu quả Business rất mạnh. | Nhóm hiểu rõ business impact và đồng thuận đưa bài này vào shortlist. |
| Challenge bài của bạn khác | Đặt câu hỏi cho ý tưởng "Autonomous Thesis Agent" của **Chirikatori**: *"Ý tưởng rất mạnh nhưng scope (phạm vi) quá lớn cho lab hôm nay. Nếu Agent sinh code sai thì test kiểu gì?"* | Nhóm nhận ra rủi ro scope quá lớn và loại bài toán này khỏi danh sách chung kết. |
| Gom trùng / cluster | Đề xuất gom các bài toán thiên về "Tóm tắt / Lọc thông tin" (Literature Review của **Khoa**, Lọc CV của **Nhật Minh**) thành một nhóm. | Giúp nhóm dọn dẹp bảng 15 ý tưởng rút xuống còn 3-4 nhóm chính để dễ vote. |
| Chọn candidate problem | Bảo vệ quan điểm chọn bài "Lệch tồn kho" vì nó có quy trình rõ hơn hẳn các bài của Nhật Minh hay Khoa. | Bài toán được nhóm nhất trí chọn làm bài tập chính thức cho Phase 4-6. |
| Validation / research | Cùng nhóm search 2 tool quản lý kho hiện có trên thị trường. | Xác nhận nỗi đau là có thật và các tool hiện tại vẫn chưa xử lý tốt phần map mã SKU lộn xộn. |
| Workflow nhóm | Trực tiếp vẽ luồng Current (5 bước) và Future (4 bước) phân tách rõ ràng chỗ nào cần Rule, chỗ nào cần AI. | Giúp cả nhóm hình dung rõ ranh giới (boundary) của AI. |
| Problem Statement | Viết phần Actor, Bottleneck và Success Metric. | PS v1 rõ ràng, có chỉ số đo lường cụ thể thay vì chung chung. |
| Rule / Workflow / Agent | Tranh luận mạnh mẽ về việc nên dùng Workflow (API + AI mapping) thay vì dùng Agent tự chủ 100%. | Đảm bảo hệ thống an toàn, có người kiểm tra bước cuối, tránh rủi ro phá hỏng database. |
| Decision | Chốt "Go" nhưng bắt đầu bằng pilot nhỏ (chỉ tạo prompt map text thử nghiệm). | Nhóm có hướng đi thực tế, không bị over-engineering (làm quá lố). |

## 2. Bảng dùng AI trong quá trình làm bài

| Phase | Tôi dùng AI để làm gì? | AI hữu ích ở đâu? | AI sai/hời hợt ở đâu? | Tôi sửa gì bằng nhận định của mình? |
|---|---|---|---|---|
| Scan & Problem Card | Nhờ AI review thử 3 ý tưởng xem có bị rộng quá không, gợi ý format trình bày. | Giúp bóc tách các bước trong Workflow nhanh hơn. Viết code Python tạo sơ đồ SVG cực kỳ trực quan và đẹp mắt. | AI ban đầu khuyên nên làm Agent tự động chốt đơn và gửi hàng luôn (khá ngớ ngẩn và rủi ro). | Bỏ qua gợi ý Agent ngớ ngẩn. Giữ vững lập trường là AI chỉ làm bước phụ trợ đọc hiểu text lộn xộn, quyết định cuối phải do Rule/Con người. |
| Workflow | Gợi ý vẽ luồng tương lai. | Tạo file SVG cho sinh động. | AI vẽ luồng ban đầu không chú ý đến phương án "Quay về" (Fallback) khi AI xử lý sai. | Tôi tự thêm bước "Nhân viên kho kiểm tra file chuẩn trước khi Import" làm chốt chặn cuối. |
| Reflection | Xem lại cấu trúc nộp bài, xin gợi ý format bảng biểu. | Tạo bảng format nhanh gọn. | Viết câu trả lời khá chung chung, không phản ánh đúng tên các bạn Khoa, Nhật Minh, Chirikatori trong nhóm. | Tôi tự viết lại đoạn mô tả Challenge và Cluster để phản ánh đúng cuộc thảo luận thật của nhóm. |

## 3. Tổng kết bài học sau Lab

1. **Điều tôi tâm đắc nhất:** Tôi đã thay đổi được mindset từ *"Dùng AI để làm gì cho ngầu?"* sang *"Vấn đề này giải bằng code truyền thống (Rule) có xong không?"*. Việc đánh giá 15 ý tưởng của các bạn trong nhóm giúp tôi rèn luyện "cảm giác" nhìn đâu là bài toán đáng làm, đâu là bài toán viển vông.
2. **Nếu được làm lại, tôi sẽ thay đổi điều gì?** Tôi sẽ dành nhiều thời gian hơn ở bước Validation (Phase 4). Tôi ước gì mình có trong tay một file Excel tồn kho thực tế bị lỗi để demo cho nhóm xem AI xử lý mượt mà như thế nào, thay vì chỉ phỏng đoán.
