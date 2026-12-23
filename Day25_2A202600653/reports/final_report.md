# Day 10 Reliability Final Report

**Học viên:** Vũ Văn Học
**Mã học viên:** 2A202600653

## Metrics Summary

| Metric | Value |
|---|---:|
| total_requests | 300 |
| availability | 0.9967 |
| error_rate | 0.0033 |
| latency_p50_ms | 281.12 |
| latency_p95_ms | 316.66 |
| latency_p99_ms | 319.23 |
| fallback_success_rate | 0.9867 |
| cache_hit_rate | 0.6967 |
| circuit_open_count | 9 |
| recovery_time_ms | 2454.9999237060547 |
| estimated_cost | 0.035664 |
| estimated_cost_saved | 0.209 |

## Chaos Scenarios

| Scenario | Status |
|---|---|
| primary_timeout_100 | pass |
| primary_flaky_50 | pass |
| all_healthy | pass |

## Analysis

Trong quá trình chạy Chaos Testing, hệ thống Circuit Breaker đã hoạt động chính xác bằng cách tự động ngắt kết nối đến nhà cung cấp (provider) `primary` khi tỷ lệ lỗi vượt quá ngưỡng cho phép (ví dụ trong kịch bản `primary_timeout_100` và `primary_flaky_50`). Hệ thống cũng đã tính toán và ghi nhận thời gian tự phục hồi trung bình (recovery time) dựa vào lịch sử chuyển đổi trạng thái của Circuit Breaker.

Fallback path đã hoạt động hiệu quả khi chuyển tiếp mượt mà các truy vấn bị lỗi từ `primary` sang `backup` provider, giúp duy trì Availability của hệ thống ở mức cao. Các truy vấn có tỷ lệ trùng lặp ngữ nghĩa (semantic similarity) cũng được tối ưu phản hồi bằng **Redis Shared Cache**, giúp tiết kiệm độ trễ (latency), tiết kiệm chi phí ước tính, và quan trọng nhất là chia sẻ được dữ liệu cache giữa các gateways phân tán.

**Đề xuất trước khi đưa vào Production:**
1. **Duy trì Redis Shared Cache**: Thiết lập cơ chế replication cho Redis để tránh Single Point of Failure, đảm bảo HA (High Availability).
2. **Theo dõi ngân sách (Cost Budget Tracking)**: Thêm chức năng tự động chặn hoặc chuyển sang Fallback rẻ hơn nếu ước tính chi phí tích lũy trong ngày vượt quá giới hạn.
3. **Cảnh báo lỗi (Alerting)**: Tích hợp log tự động gửi về hệ thống giám sát (như Grafana/Prometheus) mỗi khi Circuit Breaker chuyển sang trạng thái `OPEN` để kỹ sư có thể xử lý sự cố.