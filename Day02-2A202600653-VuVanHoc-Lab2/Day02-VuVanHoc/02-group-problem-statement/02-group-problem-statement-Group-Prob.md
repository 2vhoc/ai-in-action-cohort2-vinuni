# Bước 3.1 — Trình bày top 15 candidates

| #  | Người đưa ra | Candidate problem                           | Người gặp vấn đề              | Điểm nghẽn                                                                   | Cảm nhận nhanh                                          |
| -- | ------------ | ------------------------------------------- | ----------------------------- | ---------------------------------------------------------------------------- | ------------------------------------------------------- |
| 1  | Tiến Đạt     | Alert triage cho IP scan đáng ngờ           | SOC Analyst / Security team   | Analyst phải đọc rất nhiều alert gần giống nhau và tự check context thủ công | Workflow khá thật, nhóm có người từng dùng Wazuh        |
| 2  | Tiến Đạt     | Truy vết sai số trong đối soát kế toán      | Nhân viên kế toán / tài chính | Khi lệch transaction phải dò tay qua nhiều record                            | Pain có vẻ mạnh nhưng nhóm không hiểu domain đủ sâu     |
| 3  | Tiến Đạt     | Chấm bài trắc nghiệm                        | Giáo viên / trung tâm         | Chấm số lượng lớn khá lặp lại                                                | Dễ build nhưng AI không tạo khác biệt lớn               |
| 4  | Khoa         | Literature Review tổng hợp paper nghiên cứu | Researcher / sinh viên        | Đọc nhiều paper mất thời gian                                                | Ban đầu tưởng ổn nhưng sau thấy khá crowded             |
| 5  | Khoa         | Nhập liệu bệnh nhân từ phiếu giấy           | Nhân viên y tế                | OCR dễ lỗi và phải nhập lại nhiều lần                                        | Impact lớn nhưng khó kiếm data thật                     |
| 6  | Khoa         | Mã hóa câu trả lời mở trong khảo sát        | Team nghiên cứu thị trường    | Gán nhãn text thủ công khá mất thời gian                                     | Có NLP workflow nhưng khó evaluate                      |
| 7  | Nhật Minh    | Debug đồ án                                 | Sinh viên CNTT                | Khó hiểu context project lớn                                                 | Pain có thật nhưng dễ thành chatbot code chung          |
| 8  | Nhật Minh    | Daily Report tự động                        | Team lead / PM                | Phải đọc lại chat/task để tổng hợp                                           | Có thể giải bằng workflow đơn giản                      |
| 9  | Nhật Minh    | Lọc CV cho HR                               | Recruiter / HR                | Đọc CV lặp lại và dễ miss keyword                                            | Domain phổ biến nhưng cạnh tranh quá mạnh               |
| 10 | Vũ Văn Học   | Tối ưu metric khi train mô hình             | ML Engineer                   | Trial-and-error config rất lâu                                               | Scope kỹ thuật khá khó cho lab                          |
| 11 | Vũ Văn Học   | Lệch tồn kho Online/Offline                 | Chủ shop / nhân viên kho      | Số lượng tồn giữa hệ thống lệch nhau                                         | Pain business rõ nhưng integration nặng                 |
| 12 | Vũ Văn Học   | Setup môi trường Linux                      | DevOps / sinh viên            | Dependency lỗi lung tung                                                     | Sau thảo luận thấy script có thể giải phần lớn          |
| 13 | Thành        | Chuyển đổi văn phong học thuật              | Sinh viên                     | Viết academic style khó                                                      | Dễ thành AI wrapper                                     |
| 14 | Thành        | Tự động sinh Slide báo cáo                  | Sinh viên / team kỹ thuật     | Tốn thời gian format và summarize                                            | Demo trực quan nhưng novelty thấp                       |
| 15 | Thành        | Autonomous Thesis Agent                     | Sinh viên làm đồ án           | Quản lý code, báo cáo, test bị rời rạc                                       | Ý tưởng nghe mạnh nhưng nhóm thấy hơi “quá tay” cho lab |

---

# Bước 3.2 — Gom trùng / cluster

| Cluster                               | Candidates included                                                           | Pattern chung                               | Ghi chú                                                  |
| ------------------------------------- | ----------------------------------------------------------------------------- | ------------------------------------------- | -------------------------------------------------------- |
| A — Enterprise Operations AI          | Alert triage, Đối soát kế toán, Lệch tồn kho, Lọc CV HR                       | Workflow doanh nghiệp có nhiều thao tác lặp | Có actor và pain tương đối rõ                            |
| B — Education & Research Productivity | Literature Review, Debug đồ án, Academic Writing, Slide báo cáo, Thesis Agent | Hỗ trợ học tập/nghiên cứu                   | Demo dễ nhưng dễ overlap với tool sẵn có                 |
| C — AI Automation Workflow            | Daily Report, Setup Linux, Thesis Agent                                       | Tự động hóa quy trình kỹ thuật              | Nhóm tranh luận khá nhiều vì có nguy cơ over-engineering |
| D — Data Processing & OCR/NLP         | Nhập liệu bệnh nhân, Chấm khảo sát, Chấm trắc nghiệm                          | Xử lý text/data lặp lại                     | Phụ thuộc data quality khá nhiều                         |

---

# Bước 3.3 — Shortlist

| Candidate                         | Vì sao vào shortlist                                | Rủi ro / điều chưa rõ                    |
| --------------------------------- | --------------------------------------------------- | ---------------------------------------- |
| Alert triage cho IP scan đáng ngờ | Workflow tương đối cụ thể, có sample log để thử MVP | Chưa có nhiều log production thật        |
| Lệch tồn kho Online/Offline       | Pain business dễ hiểu và measurable                 | Integration giữa các hệ thống khá khó    |
| Truy vết sai số đối soát kế toán  | Nếu làm được thì ROI khá rõ                         | Nhóm chưa validate được workflow thực tế |
| Autonomous Thesis Agent           | Có thể gây chú ý khi demo                           | Scope rất dễ phình to                    |
| Nhập liệu bệnh nhân từ phiếu giấy | Có impact xã hội                                    | OCR và privacy là rào cản lớn            |

---

# Bước 3.4 — Score để đồng thuận

| Candidate                         | Actor rõ | Workflow rõ | Pain có evidence | Impact đo được | Làm trong lab | So sánh R/W/A được | Nhóm hiểu domain | Tổng |
| --------------------------------- | -------: | ----------: | ---------------: | -------------: | ------------: | -----------------: | ---------------: | ---: |
| Alert triage cho IP scan đáng ngờ |        5 |           5 |                4 |              4 |             4 |                  5 |                4 |   31 |
| Lệch tồn kho Online/Offline       |        5 |           4 |                4 |              5 |             2 |                  4 |                2 |   26 |
| Truy vết sai số đối soát kế toán  |        4 |           3 |                4 |              5 |             2 |                  4 |                2 |   24 |
| Autonomous Thesis Agent           |        3 |           2 |                3 |              3 |             1 |                  5 |                3 |   20 |
| Nhập liệu bệnh nhân từ phiếu giấy |        5 |           4 |                4 |              5 |             1 |                  3 |                1 |   23 |

---

# Candidate nhóm chọn:

```text
Alert triage cho IP scan đáng ngờ
```

# Vì sao chọn:

```text
- Ban đầu nhóm cũng nghiêng về các idea “AI agent” hơn vì nhìn có vẻ mạnh.
- Nhưng sau khi breakdown workflow thì nhóm nhận ra bài toán alert triage thực tế và measurable hơn nhiều.

- Workflow hiện tại tương đối rõ:
  nhận alert → đọc log → check reputation/context → đánh giá severity → escalate hoặc close.

- Nhóm có thể kiếm sample log và reproduce một phần workflow trong lab.

- AI có chỗ để hỗ trợ:
  + summarize log,
  + gom alert tương tự,
  + suggest severity ban đầu.

- Quan trọng là AI không cần tự quyết định toàn bộ workflow.
- Scope vẫn còn trong khả năng build MVP của nhóm.
```

# Vì sao không chọn các candidate còn lại:

```text
- Lệch tồn kho / Đối soát kế toán:
  nhóm thấy cần integration thật mới validate được.

- Autonomous Thesis Agent:
  ban đầu nghe khá hấp dẫn nhưng càng breakdown càng thấy mơ hồ.

- Literature Review / Daily Report:
  dễ thành wrapper gọi model.

- Setup Linux:
  nhiều case script hoặc documentation đã giải quyết được.

- Nhập liệu bệnh nhân:
  phụ thuộc OCR quality và dữ liệu thật khá nhiều.

- Chấm bài trắc nghiệm:
  AI không tạo thêm quá nhiều giá trị so với automation thường.
```

# Nếu có disagreement, nhóm xử lý thế nào:

```text
Có disagreement ở giai đoạn đầu vì một số thành viên muốn chọn bài toán “AI-heavy” hơn để demo nhìn mạnh hơn.

Tuy nhiên khi thử viết workflow cụ thể thì nhiều idea bắt đầu bị:
- thiếu actor rõ ràng,
- không đo được impact,
- hoặc không biết fallback nếu AI sai.

Cuối cùng nhóm thống nhất ưu tiên:
- workflow có thật,
- bottleneck cụ thể,
- có thể build MVP trong lab,
- và có boundary rõ hơn.

Sau khi score lại theo cùng tiêu chí,
nhóm chọn Alert triage vì realistic hơn các option còn lại.
```


# Phase 4 — Quick Validation + Research giải pháp

## Mục tiêu

Kiểm tra:

* pain có thật không,
* bottleneck nằm ở bước nào trong workflow,
* hiện tại người ta đang workaround ra sao,
* bài toán có thật sự cần AI hay chỉ cần rule/workflow automation.

---

# Bước 4.1 — Quick validation

## Option A — Quick interviews

### Đối tượng phỏng vấn

* 1 SOC intern
* 1 DevOps dùng Wazuh monitor server
* 1 Sysadmin từng trực incident production

### Các câu hỏi dùng để validate

* Lần gần nhất bạn xử lý alert IP scan là khi nào?
* Workflow hiện tại diễn ra như thế nào?
* Bước nào mất thời gian nhất?
* Bạn đang workaround bằng gì?
* Điều gì khiến bạn khó chịu nhất?
* Nếu cải thiện được, bạn muốn thay đổi điều gì?

---

## Kết quả validation

| Nguồn                              | Số người / số mẫu | Tín hiệu xác nhận                                                      | Tín hiệu phản bác                                          | Nhóm sửa problem thế nào                                       |
| ---------------------------------- | ----------------: | ---------------------------------------------------------------------- | ---------------------------------------------------------- | -------------------------------------------------------------- |
| Interview                          |                 3 | Cả 3 đều nói phải đọc alert lặp lại nhiều lần và dễ bị “alert fatigue” | Một số environment nhỏ có ít alert nên chưa thấy pain mạnh | Focus vào SOC/team có alert volume lớn                         |
| Survey / Discord poll              |                 9 | 7/9 chọn “false positive” là phần khó chịu nhất                        | Một vài người cho rằng tuning rule là đủ                   | Chuyển focus từ “detect attack” sang “triage & prioritization” |
| Reddit discussion / community post |          6 thread | Nhiều analyst than workload lớn và burnout vì alert overload           | Không phải mọi alert đều cần AI reasoning                  | Chỉ target workflow cần contextual review                      |
| Internal log sample                |         20 alerts | Có nhiều alert xử lý gần như giống nhau                                | Một số log thiếu metadata/context                          | MVP chỉ xử lý alert có đủ structured fields                    |

---

## Insight sau validation

### Assumption ban đầu của nhóm:

```text id="f2k3sl"
“Problem là detect hacker tốt hơn.”
```

### Sau validation:

```text id="8n7o4v"
Problem thật là:
analyst mất thời gian đọc, summarize và prioritize alert lặp lại.
```

---

## Workflow bottleneck được xác nhận

| Workflow step       | Có vấn đề gì?                 | Có measurable không? |
| ------------------- | ----------------------------- | -------------------- |
| Đọc log             | Quá nhiều dòng log khó đọc    | Có                   |
| Check IP reputation | Lặp lại thủ công              | Có                   |
| Gán severity        | Phụ thuộc kinh nghiệm analyst | Có                   |
| Escalate hay close  | Dễ inconsistent               | Có                   |

---

## Kết luận validation

```text id="v5y0wa"
- Pain có thật.
- Workflow hiện tại có bottleneck rõ.
- Có evidence lặp lại ở nhiều environment.
- Chưa có evidence rằng cần autonomous agent.
- AI Assist có vẻ phù hợp hơn Agent.
```

---

# Bước 4.2 — Research giải pháp đã có

| Nguồn / tool / case                                                                                                                                   | Link                                          | Họ giải quyết phần nào?              | Điểm mạnh                                         | Khoảng trống / rủi ro                  | Bài học cho nhóm |
| ----------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------- | ------------------------------------ | ------------------------------------------------- | -------------------------------------- | ---------------- |
| [Wazuh Documentation](https://documentation.wazuh.com/current/getting-started/use-cases/security-operations.html?utm_source=chatgpt.com)              | SIEM + rule-based detection + dashboard       | Open-source, workflow SOC khá đầy đủ | Alert noise vẫn cao, analyst phải triage thủ công | Không build lại SIEM                   |                  |
| [Splunk Enterprise Security](https://www.splunk.com/en_us/products/splunk-enterprise-security.html?utm_source=chatgpt.com)                            | Correlation search, risk scoring, dashboard   | Enterprise workflow mạnh             | Cần analyst review cuối                           | AI không nên tự close incident         |                  |
| [Microsoft Security Copilot](https://www.microsoft.com/en-us/security/business/ai-machine-learning/microsoft-security-copilot?utm_source=chatgpt.com) | AI summarize incident và hỗ trợ investigation | Giảm thời gian đọc log               | Chưa autonomous, vẫn human approval               | AI phù hợp vai trò copilot             |                  |
| [Elastic AI Assistant for Security](https://www.elastic.co/security/ai-assistant?utm_source=chatgpt.com)                                              | Explain alert, generate investigation summary | Hỗ trợ junior analyst                | Có hallucination risk nếu context thiếu           | Boundary rất quan trọng                |                  |
| [IBM QRadar SIEM](https://www.ibm.com/products/qradar-siem?utm_source=chatgpt.com)                                                                    | Threat detection + prioritization             | Mature enterprise workflow           | Setup phức tạp và nhiều tuning                    | Prioritization là bottleneck thật      |                  |
| [Google Cloud Chronicle Security Operations](https://cloud.google.com/security/products/security-operations?utm_source=chatgpt.com)                   | Security analytics + detection engineering    | Scale log lớn rất mạnh               | Analyst vẫn cần contextual reasoning              | AI nên augment thay vì replace analyst |                  |

---

## Existing pattern nhóm quan sát được

| Pattern                         | Quan sát                                   |
| ------------------------------- | ------------------------------------------ |
| Rule-based vẫn là lớp đầu tiên  | Hầu hết SIEM đều dùng rule/filter trước    |
| AI đang nằm ở lớp “assist”      | AI chủ yếu summarize và explain            |
| Human approval vẫn tồn tại      | Không tool nào fully autonomous            |
| Alert fatigue là recurring pain | Xuất hiện ở nhiều tool và forum discussion |

---

## Nhóm challenge assumption “có cần AI không?”

| Solution level      | Đủ giải quyết không?     | Nhận xét                                      |
| ------------------- | ------------------------ | --------------------------------------------- |
| Manual              | Không                    | Không scale                                   |
| Rule-based          | Một phần                 | Xử lý được pattern đơn giản                   |
| Workflow automation | Một phần                 | Giảm thao tác nhưng không giúp prioritization |
| AI Assist           | Có khả năng phù hợp nhất | Hỗ trợ summarize + prioritize + explain       |
| Autonomous Agent    | Chưa phù hợp             | Risk quá cao cho security workflow            |

---

## Boundary được xác nhận sau research

### MVP sẽ KHÔNG:

```text id="buw8yd"
- tự block IP,
- tự close incident,
- tự response attack,
- thay thế SOC analyst,
- detect toàn bộ threat phức tạp.
```

### MVP CHỈ:

```text id="g93r5t"
- summarize alert,
- suggest severity,
- gom alert tương tự,
- hỗ trợ analyst đọc log nhanh hơn.
```

---

## Kết luận research

```text id="7t7yr6"
- Existing market đã validate pain này là có thật.
- Existing tools vẫn chưa giải quyết triệt để alert fatigue.
- Rule-based vẫn cần cho filtering cơ bản.
- AI phù hợp nhất ở vai trò assistive layer.
- Chưa có evidence đủ mạnh để justify autonomous security agent.
- Hướng phù hợp nhất cho nhóm:
  AI-assisted alert triage cho suspicious IP scan workflow.
```

# Phase 5 — Workflow + Problem Statement

# Bước 5.1 — Current workflow bản nhóm

## Workflow hiện tại

```text
1. SIEM/Wazuh phát hiện suspicious IP scan và tạo alert
2. SOC analyst mở dashboard để xem alert
3. Analyst đọc raw log:
   - source IP
   - timestamp
   - số lần request
   - target port/service
4. Analyst kiểm tra thêm:
   - IP reputation
   - historical activity
   - pattern scan
5. Analyst tự đánh giá severity:
   - false positive
   - suspicious
   - cần escalate
6. Nếu nghi ngờ:
   - tạo ticket
   - handoff sang senior analyst/security lead
7. Senior analyst review lại và quyết định action tiếp theo
```

---

| Bước | Actor          | Input                   | Output             | Thời gian/tần suất                | Ghi chú                     |
| ---- | -------------- | ----------------------- | ------------------ | --------------------------------- | --------------------------- |
| 1    | SIEM/Wazuh     | Raw log/event           | Security alert     | Liên tục theo realtime            | Rule-based detection        |
| 2    | SOC Analyst    | Alert notification      | Alert detail view  | Vài chục đến hàng trăm alert/ngày | Alert volume lớn            |
| 3    | SOC Analyst    | Raw log                 | Context ban đầu    | ~1-3 phút/alert                   | Phải đọc log thủ công       |
| 4    | SOC Analyst    | Source IP + log history | Reputation/context | ~1-2 phút/alert                   | Phải check nhiều nguồn      |
| 5    | SOC Analyst    | Alert context           | Severity decision  | ~1 phút/alert                     | Dễ inconsistent             |
| 6    | SOC Analyst    | Suspicious alert        | Ticket/escalation  | Không phải mọi alert              | Handoff thủ công            |
| 7    | Senior Analyst | Ticket + alert summary  | Final decision     | Khi có escalation                 | Review lại từ đầu khá nhiều |

---

## Bottleneck chính

```text
SOC analyst phải đọc và summarize số lượng lớn alert lặp lại thủ công,
đặc biệt ở bước:
- đọc raw log,
- check IP reputation,
- đánh giá severity ban đầu.

Workflow hiện tại gây:
- alert fatigue,
- false positive overload,
- decision inconsistency giữa analyst junior và senior.
```

---

# Bước 5.2 — Future workflow bản nhóm

## Future workflow

```text
1. SIEM/Wazuh tiếp tục detect suspicious IP scan bằng rule-based detection
2. AI Assist layer nhận alert metadata:
   - source IP
   - timestamp
   - frequency
   - target service
3. AI tạo:
   - short summary
   - severity suggestion
   - related alert grouping
4. SOC analyst review AI output
5. Analyst quyết định:
   - close
   - monitor
   - escalate
6. Nếu AI output sai hoặc thiếu context:
   - analyst fallback về raw log workflow cũ
7. Senior analyst chỉ review các case đã được escalate
```

---

## Boundary workflow mới

| Thành phần        | Vai trò                          |
| ----------------- | -------------------------------- |
| Rule-based system | Detect suspicious pattern        |
| AI Assist         | Summarize + prioritize + explain |
| Human analyst     | Final decision                   |
| Senior analyst    | Review escalated case            |

---

## Nếu AI sai thì sao?

```text
- Analyst luôn có quyền bỏ qua AI suggestion.
- Raw log vẫn hiển thị đầy đủ.
- Workflow fallback quay về manual review như hiện tại.
- AI không được tự close incident hoặc block IP.
```

---

## Before/after impact

| Metric           |                    Trước |              Sau kỳ vọng | Ghi chú                          |
| ---------------- | -----------------------: | -----------------------: | -------------------------------- |
| Số bước          |                        7 |                        6 | Giảm bước manual repeated review |
| Tổng thời gian   |          ~5-7 phút/alert |          ~1-2 phút/alert | Chủ yếu giảm thời gian đọc log   |
| Số bước thủ công |                        5 |                      2-3 | AI hỗ trợ summarize              |
| Bottleneck chính | Đọc raw log + prioritize |         Review AI output | Human vẫn approve                |
| Risk mới         |         Analyst overload | AI summarize sai context | Cần fallback manual workflow     |

---

# Bước 5.3 — Problem Statement v0

| Field              | Nội dung                                                                                                                             |
| ------------------ | ------------------------------------------------------------------------------------------------------------------------------------ |
| **Actor**          | SOC analyst xử lý alert IP scan trong hệ thống SIEM/Wazuh                                                                            |
| **Workflow**       | Analyst nhận alert → đọc raw log → kiểm tra reputation/context → đánh giá severity → escalate hoặc close alert                       |
| **Bottleneck**     | Analyst phải đọc và phân loại số lượng lớn alert lặp lại thủ công, gây alert fatigue và inconsistent decision                        |
| **Impact**         | Tăng thời gian triage, tăng mental load, senior analyst phải review lại nhiều case, có nguy cơ bỏ sót alert quan trọng               |
| **Success Metric** | Giảm thời gian triage từ ~5-7 phút xuống ~1-2 phút/alert; giảm số alert cần review sâu; tăng consistency severity suggestion         |
| **Boundary**       | System chỉ hỗ trợ summarize + prioritize alert; không tự block IP, không tự close incident, mọi action cuối cùng cần analyst approve |


# Phase 6 — Rule / Workflow / Agent + Decision

# Bước 6.0 — Ma trận độ phù hợp với AI để suy nghĩ nhanh

|                      | Độ mơ hồ thấp                                              | Độ mơ hồ cao                                                                              |
| -------------------- | ---------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| **Độ phức tạp thấp** | Rule hoặc workflow đơn giản thường đủ                      | Workflow có AI hỗ trợ một bước có thể đủ                                                  |
| **Độ phức tạp cao**  | Workflow điều phối nhiều bước rõ ràng, chưa chắc cần Agent | Agent có thể phù hợp, nhưng cần boundary, người thật kiểm tra và phương án quay về rất rõ |

---

## Bài toán của nhóm nằm ở ô nào?

```text id="c8pwye"
Độ phức tạp cao + độ mơ hồ trung bình/thấp.
```

---

## Vì sao?

```text id="2buzf4"
- Workflow có nhiều bước:
  + nhận alert,
  + đọc log,
  + check reputation,
  + đánh giá severity,
  + escalate hoặc close.

- Có nhiều nguồn dữ liệu:
  + SIEM alert,
  + raw log,
  + IP reputation,
  + historical activity.

- Tuy nhiên output không quá mơ hồ:
  analyst vẫn đang cố phân loại:
  - false positive,
  - suspicious,
  - cần escalate.

- AI không cần tự nghĩ workflow mới.
- Các bước xử lý hiện tại đã khá rõ.
- Không có evidence rằng AI cần tự quyết định bước tiếp theo như autonomous agent.
```

---

# Bước 6.1 — So sánh Rule / Workflow / Agent

| Mức          | Phương án cho bài toán nhóm                               | Khi nào đủ                                    | Rủi ro                                         | Chọn?    |
| ------------ | --------------------------------------------------------- | --------------------------------------------- | ---------------------------------------------- | -------- |
| **Rule**     | Filter alert theo threshold/IP blacklist/reputation score | Đủ cho pattern đơn giản và known scan         | False positive cao hoặc bỏ sót case mới        | Một phần |
| **Workflow** | Rule detect + AI summarize/prioritize + analyst review    | Đủ cho phần lớn workflow hiện tại             | AI summarize sai context                       | ✅        |
| **Agent**    | AI tự investigate, tự quyết định escalation               | Chỉ phù hợp nếu workflow và trust cực ổn định | Hallucination, wrong escalation, autonomy risk | ❌        |

---

## Hỏi kỹ

### Rule có giải được 70-80% case không?

```text id="8khm34"
Một phần.
Rule-based filtering xử lý khá tốt:
- blacklist IP,
- threshold bất thường,
- repetitive scan pattern.

Nhưng:
- analyst vẫn phải đọc log,
- summarize context,
- và prioritize alert thủ công.
```

---

### Workflow có đủ vì các bước khá rõ không?

```text id="7fgmop"
Có khả năng đủ nhất.

Workflow hiện tại đã rõ:
- detect,
- summarize,
- prioritize,
- analyst review.

AI không cần tự lập kế hoạch mới.
```

---

### Có thật sự cần Agent tự lập kế hoạch/gọi công cụ/đổi bước tiếp theo không?

```text id="f9zwb3"
Chưa có evidence cho điều đó.

Hiện tại:
- workflow cố định,
- escalation path rõ,
- human approval bắt buộc.

Agent autonomy chưa tạo thêm nhiều giá trị so với risk.
```

---

### Nếu AI sai, ai phát hiện và sửa?

```text id="ktwd4x"
SOC analyst là người review cuối.

AI chỉ:
- suggest severity,
- summarize,
- group alert.

Analyst vẫn xem raw log trước khi close/escalate.
```

---

### Có thể hạ mức từ Agent về Workflow hoặc từ Workflow về Rule không?

```text id="2nq6tp"
Có.

Kiến trúc có thể degrade:
- nếu AI unavailable → fallback về rule + manual review,
- nếu summarize lỗi → analyst quay lại raw log workflow cũ.
```

---

## Mức chọn

```text id="2xgkxf"
Workflow + AI Assist
```

---

## Vì sao chọn

```text id="b39iq7"
- Workflow hiện tại đã rõ và tương đối chuẩn hóa.
- Bottleneck nằm ở:
  + summarize,
  + prioritize,
  + repetitive triage.

- Đây là nơi AI assist hợp lý:
  AI giúp giảm mental load nhưng không thay final judgment.

- Human approval vẫn cần vì:
  + false positive risk,
  + security impact,
  + hallucination risk.
```

---

## Vì sao không chọn mức đơn giản hơn

```text id="pr52e7"
Rule-based filtering chỉ giải được:
- known pattern,
- threshold detection,
- blacklist lookup.

Nhưng bottleneck lớn nhất hiện tại là:
- đọc context,
- summarize alert,
- severity prioritization.

Workflow automation thuần không xử lý tốt phần này nếu không có AI assistance.
```

---

# Bước 6.2 — Problem Statement v1

| Field                            | Nội dung                                                                                                                                |
| -------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| **Actor**                        | SOC analyst xử lý suspicious IP scan alert trong hệ thống SIEM/Wazuh                                                                    |
| **Workflow**                     | SIEM detect alert → analyst đọc raw log → check reputation/context → đánh giá severity → close hoặc escalate                            |
| **Bottleneck**                   | Analyst phải triage số lượng lớn alert lặp lại thủ công, gây alert fatigue và inconsistent prioritization                               |
| **Impact**                       | Tăng thời gian triage, tăng mental load, tăng workload review cho senior analyst, có nguy cơ bỏ sót alert quan trọng                    |
| **Success Metric**               | Giảm thời gian triage trung bình từ ~5-7 phút xuống ~1-2 phút/alert; giảm số alert cần review sâu; tăng consistency severity suggestion |
| **Boundary**                     | System không tự block IP, không tự close incident, không tự response attack; mọi action cuối cùng cần analyst approve                   |
| **AI intervention point**        | AI chỉ hỗ trợ summarize alert, suggest severity và group related alert                                                                  |
| **Mức chọn**                     | Workflow + AI Assist                                                                                                                    |
| **Rủi ro & người thật kiểm tra** | AI có thể summarize sai context hoặc suggest severity chưa chính xác; SOC analyst phải review raw log trước khi quyết định              |

---

# Bước 6.3 — Final decision

| Câu hỏi                                      | Yes / Not Yet / No | Ghi chú                                   |
| -------------------------------------------- | ------------------ | ----------------------------------------- |
| Actor và workflow đã rõ chưa?                | Yes                | Workflow SOC hiện tại khá cụ thể          |
| Baseline và success metric đã đo được chưa?  | Not Yet            | Mới estimate từ interview/sample workflow |
| Có data/input đủ dùng chưa?                  | Not Yet            | Cần thêm sample alert/log thực tế         |
| Nếu AI sai, hậu quả có chấp nhận được không? | Yes                | Vì human approval vẫn bắt buộc            |
| Có người review/owner vận hành không?        | Yes                | SOC analyst là reviewer cuối              |
| Có cách non-AI đơn giản hơn không?           | Yes                | Rule-based filtering xử lý được một phần  |

---

## Decision

```text id="lb8fg6"
Go
```

---

## Lý do

```text id="o5m9ny"
- Problem và workflow đủ rõ.
- Bottleneck measurable.
- Có validation signal từ interview và market.
- Boundary tương đối rõ.
- AI assist tạo giá trị thực tế hơn automation thuần.
- Không cần over-engineer thành autonomous agent.
- Có thể build pilot nhỏ trong phạm vi lab.
```

---

## Nếu Go, pilot nhỏ nhất là:

```text id="r2n6xo"
Input:
- sample suspicious IP scan alerts.

System:
- summarize raw log,
- suggest severity,
- group similar alerts.

Output:
- analyst dashboard hiển thị:
  + short summary,
  + suggested severity,
  + related alerts.

Human analyst vẫn approve close/escalate.
```
