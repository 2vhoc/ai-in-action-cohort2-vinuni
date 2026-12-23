# Individual Report: Lab 3 - Chatbot vs ReAct Agent

- **Student Name**: Nguyễn Văn A (Vui lòng đổi tên của bạn)
- **Student ID**: SE123456
- **Date**: 2024-06-01

---

## I. Technical Contribution (15 Points)

Tôi đảm nhận việc xây dựng bộ công cụ (Tools) mô phỏng dữ liệu (Mock data) và tích hợp chúng vào file `agent.py`.

- **Modules Implementated**: `src/tools/retail_tools.py` và sửa `src/agent/agent.py`.
- **Code Highlights**:
  Đã chủ động tối ưu hàm `check_inventory` để trả về cả `quantity` và `weight_kg`:
  ```python
  def check_inventory(item_name: str) -> str:
      inventory_db = {"áo thun": {"quantity": 5, "weight_kg": 0.2}}
      # ... logic
  ```
- **Documentation**: Việc gom cân nặng vào tool kiểm tra kho giúp Agent không cần phải gọi thêm một tool thứ 4 để hỏi cân nặng, từ đó giảm số vòng lặp (steps) từ 4 xuống 3, tiết kiệm token và tăng tốc độ phản hồi.

---

## II. Debugging Case Study (10 Points)

- **Problem Description**: LLM trả về `Action` bị bọc trong Markdown Code Block (Ví dụ: ````json {"item_name": "áo thun"} ````). Trình phân tích `json.loads` trong Python bị lỗi `JSONDecodeError` và văng Exception.
- **Log Source**: `TOOL_CALL Error: arguments are not valid JSON.`
- **Diagnosis**: Các mô hình LLM hiện nay được fine-tune để luôn định dạng code bằng Markdown, nên nó có xu hướng tự động chèn backtick (```) xung quanh chuỗi JSON.
- **Solution**: Tôi đã thêm đoạn code dọn dẹp dữ liệu trước khi parse trong `_execute_tool`:
  ```python
  if args_str.startswith("```json"):
      args_str = args_str.replace("```json", "").replace("```", "").strip()
  ```

---

## III. Personal Insights: Chatbot vs ReAct (10 Points)

1. **Reasoning**: Việc bắt LLM phải in ra khối `Thought:` trước khi hành động giống như "Chain of Thought", giúp LLM tự hoạch định kế hoạch rõ ràng trước khi gọi hàm.
2. **Reliability**: Agent đôi khi chậm hơn Chatbot rất nhiều. Nếu người dùng chỉ hỏi "Chào bạn", Agent vẫn mất công đi phân tích xem có nên gọi tool không, làm tăng độ trễ (latency). Chatbot bình thường sẽ tốt hơn cho các câu giao tiếp nhỏ.
3. **Observation**: Agent cực kỳ thông minh ở chỗ nếu nó gọi hàm bị lỗi (VD: sai tên tham số), Observation sẽ trả về "Error". Khi đọc được chữ "Error" này, Agent có khả năng tự nhận ra lỗi của mình và thử gọi lại hàm ở vòng lặp tiếp theo với tham số đúng đắn.

---

## IV. Future Improvements (5 Points)

- **Scalability**: Hiện tại hàm `_execute_tool` đang dùng `if/elif` để gọi hàm. Để mang lên Production, tôi sẽ áp dụng cơ chế "Dynamic Function Calling" bằng cách sử dụng `getattr(module, tool_name)` để không phải sửa file `agent.py` mỗi khi thêm tool mới.
- **Performance**: Cần cache lại giá trị của những mặt hàng phổ biến để không cần gọi database nhiều lần cho cùng một truy vấn.
