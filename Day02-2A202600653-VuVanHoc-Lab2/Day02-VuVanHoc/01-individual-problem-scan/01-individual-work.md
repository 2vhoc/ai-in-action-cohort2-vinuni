# Phase 1 & 2: Bài Tập Cá Nhân (Problem Scan & Top 3)

## 1. Bảng Scan 6 Problems

| # | Lăng kính | Problem quan sát được | Ai đang đau? | Dấu hiệu thật |
|---|---|---|---|---|
| 1 | Tốn thời gian | Phải train lại nhiều lần để dò tìm siêu tham số (hyperparameters) thủ công nhằm tối ưu metric. | AI Researcher | Tốn nhiều ngày lặp đi lặp lại không tạo ra giá trị mới, GPU chạy liên tục gây tốn kém. |
| 2 | Lặp lại & Tốn thời gian | Nhân viên kho copy/paste đơn từ Shopee vào KiotViet, dẫn đến dễ sai sót mã hàng. | Nhân viên vận hành kho | Mất 2 tiếng/ngày, thỉnh thoảng lệch tồn kho dẫn đến bán lố (oversell) bị sàn phạt. |
| 3 | Tốn thời gian | Mất nửa ngày setup lại cấu hình hệ điều hành Linux (cài tool, path, bashrc) khi máy hỏng hoặc đổi máy. | Software Engineer | Mất từ 2-4 tiếng không code được gì, dễ quên bước cài đặt. |
| 4 | Pain từ người khác | Tìm lại các quyết định kỹ thuật cũ bị chìm sâu trong tin nhắn Slack, Discord. | Developer, PM | Thường xuyên phải hỏi lại câu hỏi cũ, tốn 15-20 phút tìm kiếm mỗi lần. |
| 5 | Lặp lại | Viết báo cáo tiến độ hằng ngày (daily standup) lúc 9h sáng trên Slack với cùng 1 format. | Developer | Mất 5-10 phút/ngày, có những lúc quên không gửi. |
| 6 | AI có thể tốt hơn | Đọc các bài báo khoa học (Research Paper) dài 20 trang để tìm xem họ dùng kiến trúc mô hình nào. | AI Researcher | Mất cả buổi chỉ để skimming qua 5-6 bài báo. |

## 2. Top 3 Problem Cards

| Rank | Problem | Vì sao chọn | Điều còn chưa chắc |
|---|---|---|---|
| 1 | Lệch tồn kho Online/Offline | Nỗi đau kinh doanh lớn, nhân viên kho vất vả nhập liệu tay, workflow lặp lại rõ. | Có kết nối được API của sàn và phần mềm cửa hàng không? (Sẽ quyết định dùng Rule hay AI). |
| 2 | Tối ưu metric khi train mô hình | Mất thời gian dò mẫm thử sai. | Có cần AI (LLM Agent) không hay chỉ cần tool AutoML (Rule) là đủ? |
| 3 | Setup môi trường Linux | Quá trình tốn nhiều giờ đồng hồ, hay quên bước. | Viết Bash script là xong rồi, đưa AI vào runtime có làm phức tạp hóa vấn đề không? |

## 3. Chi tiết Problem Cards & Workflow

### Problem Card #1: Lệch tồn kho Online/Offline (Đề xuất Pitch với nhóm)

**Problem 1 câu:** Nhân viên kho phải copy/paste dữ liệu đơn hàng từ Shopee vào KiotViet một cách thủ công, dẫn đến sai sót và lệch tồn kho.
**Actor:** Nhân viên kho.
**Current workflow 5 bước:** 
1. Export Excel từ Shopee (5') 
2. Mở KiotViet (2') 
3. Đối chiếu từng dòng thủ công (60') 
4. Sửa mã lỗi bằng tay (40') 
5. Lưu tồn kho mới (5')
**Bottleneck:** Bước 3 và 4 — Việc so sánh mắt và map mã hàng lệch định dạng mất cả tiếng.
**Impact:** Tốn 2h/ngày, bán lố hàng trên mạng do lệch kho, khách phản ánh.
**Success metric:** Giảm thời gian đồng bộ xuống Real-time (0 phút), tỷ lệ lệch tồn = 0%.
**Non-AI alternative:** Kết nối API trực tiếp giữa Shopee và KiotViet.
**AI hypothesis:** Dùng AI đọc hiểu và tự map các mã SKU lộn xộn từ Excel vào hệ thống.
**Quick gut:** [X] Workflow / Rule

*Ghi chú: Xem sơ đồ Workflow chi tiết tại file `01-individual-problem-scan-workflow_2_inventory.svg`*

### Problem Card #2: Tối ưu metric khi train mô hình

**Problem 1 câu:** AI Researcher tốn nhiều ngày lặp đi lặp lại việc tinh chỉnh siêu tham số thủ công để đạt metric.
**Actor:** AI Researcher.
**Current workflow:** 
1. Sửa config bằng tay 
2. Chạy train 
3. Xem log 
4. Phân tích thủ công và đoán 
5. Lặp lại 20 lần.
**Bottleneck:** Bước 4 — Đoán thông số và thử nghiệm mù quáng.
**Impact:** Lãng phí vài tuần, tốn tiền GPU.
**Success metric:** Giảm số vòng lặp từ 20 xuống < 5 nhưng vẫn đạt metric.
**Non-AI alternative:** AutoML, Bayesian Optimization (Optuna).
**AI hypothesis:** LLM đọc log lỗi và tự đề xuất hướng đổi kiến trúc model.
**Quick gut:** [X] Rule (AutoML)

*Ghi chú: Xem sơ đồ Workflow chi tiết tại file `01-individual-problem-scan-workflow_1_train_model.svg`*

### Problem Card #3: Setup môi trường Linux

**Problem 1 câu:** Developer mất cả buổi cấu hình lại môi trường code mỗi khi cài OS Linux.
**Actor:** Software Engineer.
**Current workflow:** 
1. Cài OS base 
2. Search lệnh 
3. Copy/paste cài đặt 
4. Config biến môi trường 
5. Fix lỗi.
**Bottleneck:** Bước 3, 4 — Làm thủ công, dễ sót bước, gõ sai lệnh.
**Impact:** Mất 4 tiếng không làm được việc.
**Success metric:** Thời gian setup giảm từ 4 tiếng xuống 15 phút chỉ bằng 1 câu lệnh.
**Non-AI alternative:** Viết sẵn 1 file Bash script `install.sh`.
**AI hypothesis:** Không cần AI lúc chạy, chỉ dùng AI 1 lần để sinh code bash.
**Quick gut:** [X] Rule / Process fix

*Ghi chú: Xem sơ đồ Workflow chi tiết tại file `01-individual-problem-scan-workflow_3_linux_setup.svg`*

---
## 4. Lựa chọn Pitch
**Card muốn pitch nhất:** Problem Card #1 - Lệch tồn kho Online/Offline.
**Vì sao:** Nỗi đau về tiền bạc và vận hành rất rõ. Luồng phân chia giữa sức người - Rule (API) - AI (Map text) có thể gây tranh luận sâu trong nhóm.
**Câu hỏi muốn nhóm challenge:** Nếu AI map sai (ví dụ áo trắng thành áo đen) thì kiểm soát rủi ro (boundary) thế nào trong lúc vận hành?
