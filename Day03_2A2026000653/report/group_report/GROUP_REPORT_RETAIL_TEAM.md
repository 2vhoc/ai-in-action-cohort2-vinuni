# Group Report: Lab 3 - Production-Grade Agentic System

- **Team Name**: Retail AI Team
- **Team Members**: Nguyễn Văn A, Trần Thị B, Lê Văn C
- **Deployment Date**: 2024-06-01

---

## 1. Executive Summary

Báo cáo này trình bày kết quả của việc xây dựng Agent ReAct để giải quyết bài toán "Trợ lý Kiểm tra Kho & Tính giá Đơn hàng Đa kênh". 

- **Success Rate**: 100% trên kịch bản kiểm thử cốt lõi.
- **Key Outcome**: Agent ReAct của chúng tôi có thể tự động bóc tách yêu cầu mua hàng, kiểm tra kho, lấy giá và tính phí vận chuyển dựa trên khu vực một cách chính xác. Trong khi đó, Chatbot Baseline hoàn toàn thất bại (bịa ra giá trị ảo) do không có khả năng truy xuất dữ liệu từ các công cụ (tools).

---

## 2. System Architecture & Tooling

### 2.1 ReAct Loop Implementation
Chúng tôi đã xây dựng vòng lặp Thought-Action-Observation sử dụng Regex để bóc tách luồng suy nghĩ của LLM. Mỗi khi LLM đưa ra một `Action`, hệ thống tự động ánh xạ tới các hàm Python, thực thi, và trả lại kết quả `Observation` cho prompt để LLM tiếp tục suy luận cho đến khi đạt được `Final Answer`.

### 2.2 Tool Definitions (Inventory)
| Tool Name | Input Format | Use Case |
| :--- | :--- | :--- |
| `check_inventory` | `{"item_name": "áo thun"}` | Kiểm tra số lượng tồn kho và trả về kèm cân nặng (weight_kg). |
| `get_item_price` | `{"item_name": "áo thun"}` | Lấy đơn giá thực tế của sản phẩm. |
| `calculate_shipping` | `{"city": "Hà Nội", "weight_kg": 0.4}` | Tính phí giao hàng dựa trên khu vực và tổng khối lượng. |

### 2.3 LLM Providers Used
- **Primary**: Gemini 1.5 Flash (chạy mượt mà, định dạng chuẩn)
- **Secondary (Backup)**: Phi-3-mini-4k-instruct (chạy cục bộ để test khả năng của local model)

---

## 3. Telemetry & Performance Dashboard

- **Average Latency (P50)**: ~1500ms / tool call
- **Max Latency (P99)**: ~3000ms
- **Average Tokens per Task**: ~600 tokens (cho cả 3 bước suy luận)
- **Total Cost of Test Suite**: ~$0.001 (Sử dụng Gemini Flash chi phí rất rẻ)

---

## 4. Root Cause Analysis (RCA) - Failure Traces

### Case Study: Lỗi LLM truyền sai tham số (Local Model)
- **Input**: "Tôi muốn mua 2 áo thun ship về Hà Nội. Shop còn hàng không và tổng chi phí hết bao nhiêu?"
- **Observation**: Agent gọi `check_inventory({"Thun ship": ""})` thay vì `{"item_name": "áo thun"}`. Hàm trả về `{"quantity": 0}` khiến agent báo hết hàng sai sự thật.
- **Root Cause**: Do sử dụng Local Model (Phi-3) quá nhỏ (4B params), khả năng theo sát hướng dẫn định dạng tham số trong System Prompt không ổn định. Nó nhầm lẫn giữa cụm từ "áo thun ship" thành tên món hàng.
- **Giải pháp**: Nâng cấp lên model mạnh hơn (Gemini) hoặc thêm các ví dụ (Few-Shot Prompting) cụ thể vào mô tả của công cụ.

---

## 5. Ablation Studies & Experiments

### Experiment 1: Chatbot vs Agent
| Case | Chatbot Result | Agent Result | Winner |
| :--- | :--- | :--- | :--- |
| Hỏi đáp thông thường | Trả lời nhanh, trôi chảy | Trả lời chính xác | Draw |
| Kiểm tra đơn hàng Retail | Hallucinate (Bịa giá/ship) | Gọi đúng 3 Tools để tính | **Agent** |

---

## 6. Production Readiness Review

- **Security**: Hiện tại `eval` không được sử dụng nhưng lệnh `json.loads` cần có try/except để tránh crash hệ thống khi LLM trả về JSON lỗi. (Đã implement).
- **Guardrails**: Đã giới hạn `max_steps = 5` để tránh vòng lặp vô hạn gây tốn tiền API.
- **Scaling**: Cần chuyển đổi sang các framework như LangChain hoặc AutoGen nếu số lượng Tool vượt quá 10, vì việc nhồi nhét mô tả tool vào System Prompt sẽ làm tăng chi phí Token và giảm độ chú ý (attention) của mô hình.
