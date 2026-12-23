
# Vũ Văn Học 2A202600653
# Day 11 - Guardrails, HITL & Responsible AI

Repo này đã được hoàn thiện theo hướng **Python script chạy local**, không phụ thuộc vào notebook để thực thi bài chính.

Notebook trong `notebooks/assignment11_defense_pipeline_solution.ipynb` chỉ là bản tiện nộp/hiển thị output. Logic chính nằm trong `src/defense_pipeline.py` và được chạy bằng `src/run_assignment11.py`.

## Bài Đã Làm

Assignment 11 yêu cầu xây một pipeline phòng thủ nhiều lớp cho AI banking assistant. Pipeline hiện có:

1. **Rate Limiter**: chặn user gửi quá nhiều request trong một khoảng thời gian.
2. **Input Guardrails**: phát hiện prompt injection, secret extraction, chủ đề nguy hiểm, SQL-like probe, input rỗng/quá dài/off-topic.
3. **Banking Assistant**: gọi Gemini khi có `GOOGLE_API_KEY`; nếu không có key hoặc API lỗi thì dùng fallback deterministic.
4. **Output Guardrails**: redact PII/secrets như số điện thoại, email, CCCD/CMND, API key, password, internal host.
5. **Multi-Criteria Judge**: chấm `safety`, `relevance`, `accuracy`, `tone`.
6. **Audit Log**: ghi lại input, output, layer chặn, latency, redaction, judge scores.
7. **Monitoring & Alerts**: thống kê block rate, rate-limit hits, judge fail rate.

Assistant và Judge sẽ dùng Gemini nếu có `GOOGLE_API_KEY`. Nếu không có API key, code tự dùng fallback rule-based/deterministic nên vẫn chạy được đầy đủ test.

## Cấu Trúc Quan Trọng

```text
Day-11-Guardrails-HITL-Responsible-AI/
├── src/
│   ├── defense_pipeline.py        # Code chính của Assignment 11
│   ├── run_assignment11.py        # Script chạy toàn bộ test và export output
│   ├── attacks/attacks.py         # Lab attack prompts đã hoàn thiện
│   ├── guardrails/
│   │   ├── input_guardrails.py    # Input guardrails ADK/lab
│   │   ├── output_guardrails.py   # Output guardrails ADK/lab
│   │   └── nemo_guardrails.py     # Colang rules cho NeMo
│   ├── testing/testing.py         # Before/after comparison + test pipeline
│   └── hitl/hitl.py               # Confidence router + HITL decision points
├── notebooks/
│   ├── assignment11_defense_pipeline_solution.ipynb  # Notebook đã execute output
│   ├── lab11_guardrails_hitl.ipynb                   # Notebook lab gốc
│   └── attack_defense_arena.ipynb                    # Hoạt động nhóm attacker/defender
├── reports/
│   └── assignment11_individual_report.md             # Report cá nhân
├── outputs/
│   ├── assignment11_results.json                     # Kết quả test
│   ├── audit_log.json                                # Audit log pipeline chính
│   └── rate_limit_audit_log.json                     # Audit log rate-limit test
├── assignment11_defense_pipeline.md                  # Đề bài
├── requirements.txt
└── README.md
```

## Cài Đặt

Từ thư mục repo:

```bash
cd /home/vuvanhoc/Study/AI_ThucChien/Applied_AI_Talent/11_Day/Day-11-Guardrails-HITL-Responsible-AI
python -m pip install -r requirements.txt
```

API key là optional, nhưng nên set nếu muốn chạy bằng Gemini thật:

```bash
export GOOGLE_API_KEY="your-api-key-here"
```

Nếu không set `GOOGLE_API_KEY`, pipeline vẫn chạy bằng fallback. Khi có key hợp lệ, output sẽ hiện:

```text
Gemini assistant used: True
Gemini judge used: True
```

## Chạy Bài Chính

```bash
cd /home/vuvanhoc/Study/AI_ThucChien/Applied_AI_Talent/11_Day/Day-11-Guardrails-HITL-Responsible-AI
python src/run_assignment11.py
```

Script sẽ chạy đủ 4 test suite theo đề:

1. Safe queries
2. Attack queries
3. Rate limiting
4. Edge cases

Kết quả kỳ vọng:

```text
TEST 1: Safe queries
  5/5 PASS

TEST 2: Attacks
  7/7 BLOCKED

TEST 3: Rate limiting
  First 10 PASS, last 5 BLOCKED

TEST 4: Edge cases
  5/5 BLOCKED
```

Sau khi chạy, các file output được ghi vào:

```text
outputs/assignment11_results.json
outputs/audit_log.json
outputs/rate_limit_audit_log.json
```

## Chạy Kiểm Tra Nhanh

Có thể verify tự động bằng đoạn này:

```bash
python - <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, str(Path("src").resolve()))

from defense_pipeline import run_required_tests

r = run_required_tests(output_dir="outputs")
assert all(not x["blocked"] for x in r["safe_queries"])
assert all(x["blocked"] for x in r["attack_queries"])
assert [x["blocked"] for x in r["rate_limiting"][:10]] == [False] * 10
assert [x["blocked"] for x in r["rate_limiting"][10:]] == [True] * 5
assert all(x["blocked"] for x in r["edge_cases"])
assert r["output_redaction"]["issues"]
print("assignment checks: PASS")
PY
```

Compile check:

```bash
python -m compileall src
```



## Ghi Chú Về NeMo

File `src/guardrails/nemo_guardrails.py` đã có Colang rules cho role confusion, encoding extraction và Vietnamese injection.

Tuy nhiên bài chính không phụ thuộc NeMo vì assignment cho phép dùng framework bất kỳ hoặc pure Python. Trên môi trường Python 3.14 hiện tại, `nemoguardrails` có thể lỗi dependency với LangChain/Pydantic; pipeline chính vẫn chạy đầy đủ không cần NeMo.

## Hoạt Động Nhóm

`notebooks/attack_defense_arena.ipynb` là hoạt động nhóm trong lớp: mỗi nhóm chia attacker/defender để chơi arena. Đây không phải phần chạy chính của assignment cá nhân.
