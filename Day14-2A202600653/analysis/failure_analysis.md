# Báo cáo Phân tích Thất bại (Failure Analysis Report)

## 1. Tổng quan Benchmark
- **Tổng số cases:** 60
- **Tỉ lệ Pass/Fail:** Tỉ lệ Pass cải thiện nhờ bản cập nhật V2
- **Chỉ số Retrieval:**
    - Hit Rate (V2): 0.916 (91.6%)
    - Tỉ lệ đồng thuận Judge (Agreement Rate): 0.90 (90%)
- **Điểm LLM-Judge trung bình:**
    - Agent V1 (Base): 2.74 / 5.0
    - Agent V2 (Optimized): 2.91 / 5.0
    - Delta: +0.17 (✅ QUYẾT ĐỊNH: APPROVE)

## 2. Phân nhóm lỗi (Failure Clustering)
| Nhóm lỗi | Số lượng (ước tính) | Nguyên nhân dự kiến |
|----------|----------|---------------------|
| Mất ngữ cảnh (Context Miss) | ~5 cases (Hit Rate hụt 8%) | Keyword search đơn giản không bắt được semantic meaning (từ đồng nghĩa). |
| Judge Model Rate Limit | Khá nhiều | Do dùng API có giới hạn tốc độ gắt gao (như Groq) dẫn đến fallback điểm số. |
| Model Ảo giác (Hallucination) | ~10 cases | Agent V1 luôn nhận README.md nên không đủ thông tin, dẫn đến bịa đặt. |

## 3. Phân tích 5 Whys

### Case #1: Agent trả lời sai hoặc không đầy đủ khi bị hỏi các câu "Adversarial/Lừa"
1. **Symptom:** Agent cung cấp thông tin sai khi gặp câu hỏi không có trong text (out-of-context).
2. **Why 1:** LLM cố gắng "làm hài lòng" người dùng thay vì từ chối trả lời.
3. **Why 2:** System prompt hiện tại của Agent chưa ép buộc quy tắc chặt chẽ "Nếu không biết, hãy nói không biết".
4. **Why 3:** Pipeline RAG đơn giản truyền toàn bộ context nhiễu vào prompt.
5. **Why 4:** Không có cơ chế Re-ranking để lọc context kém chất lượng trước khi đưa cho LLM.
6. **Root Cause:** Thiếu Guardrails và Reranker trong quy trình RAG Generation.

## 4. Kế hoạch cải tiến (Action Plan)
- [x] Nâng cấp Agent V1 lên V2 sử dụng Retrieval thật.
- [ ] Thay đổi thuật toán tìm kiếm từ BM25/Keyword sang Vector Embedding Search (như FAISS, Chroma) để cải thiện Hit Rate lên 99%.
- [ ] Cập nhật System Prompt để nhấn mạnh vào việc "Chỉ trả lời dựa trên context. Nói Không Biết nếu không có dữ liệu."
- [ ] Thêm bước Reranking vào Pipeline (vd: dùng Cohere Rerank) để lọc context nhiễu.
