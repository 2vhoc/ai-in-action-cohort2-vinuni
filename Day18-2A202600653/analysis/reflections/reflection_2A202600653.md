# Individual Reflection — Lab 18

**Tên:** 2A202600653  
**Module phụ trách:** M1–M5 (full pipeline)

---

## Phần 1: Mapping bài giảng

| Lecture Concept | Module | Hàm cụ thể | Observation |
|----------------|--------|-------------|-------------|
| Semantic chunking | M1 | `chunk_semantic()` | Threshold 0.85 gộp câu cùng chủ đề, ít chunk hơn basic |
| Hierarchical chunking | M1 | `chunk_hierarchical()` | Parent-child link qua `parent_id`, child nhỏ hơn parent |
| Structure-aware chunking | M1 | `chunk_structure_aware()` | Giữ markdown headers, metadata `section` |
| BM25 + Dense fusion | M2 | `reciprocal_rank_fusion()` | RRF merge 2 ranked lists, method="hybrid" |
| Vietnamese segmentation | M2 | `segment_vietnamese()` | underthesea + replace `_` để BM25 khớp query |
| Cross-encoder reranking | M3 | `CrossEncoderReranker.rerank()` | BAAI/bge-reranker-v2-m3, top-20 → top-3 |
| RAGAS 4 metrics | M4 | `evaluate_ragas()` | faithfulness, answer_relevancy, context_precision, context_recall |
| Failure analysis | M4 | `failure_analysis()` | Diagnostic tree theo worst metric |
| Contextual embeddings | M5 | `contextual_prepend()` | Prepend context sentence trước chunk gốc |
| HyQA enrichment | M5 | `generate_hypothesis_questions()` | Sinh câu hỏi bridge vocabulary gap |
| Combined enrichment | M5 | `_enrich_single_call()` | 1 API call/chunk cho production |

## Phần 2: Khó khăn & giải quyết

- **Lỗi:** MiniMax-M3 trả về `<think>` blocks → summary quá dài, test fail
- **Fix:** Thêm `_clean_llm_response()` strip thinking tags trước khi parse
- **Lỗi:** `chunk_hierarchical()` không set `parent_id` trên Chunk object
- **Fix:** Dùng `f"parent_{n}"` và gán `parent_id=pid` cho children
- **Lỗi:** `reciprocal_rank_fusion()` trả dict thay vì `SearchResult(method="hybrid")`
- **Fix:** Map lại thành `SearchResult` với method="hybrid"

## Phần 3: Action Plan

### Hiện tại
- RAG pipeline: M1 chunking → M5 enrichment → M2 hybrid search → M3 rerank → LLM → M4 RAGAS
- Known issues: RAGAS cần OPENAI_API_KEY; cross-encoder load chậm lần đầu

### Plan áp dụng
1. [x] Chunking: hierarchical (parent-child) cho production
2. [x] Search: BM25 + Dense + RRF hybrid
3. [x] Reranking: CrossEncoder BAAI/bge-reranker-v2-m3
4. [x] Evaluation: RAGAS 4 metrics + failure analysis
5. [x] Enrichment: combined single-call mode
