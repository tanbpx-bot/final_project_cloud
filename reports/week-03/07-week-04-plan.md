# 7. Kế hoạch Tuần 4

Tuần 4 là giai đoạn kiểm thử tổng thể, tối ưu chi phí, dọn dẹp 100% tài nguyên AWS và hoàn thiện nghiệm thu đồ án:

1. **Rà soát tổng thể & tối ưu chi phí (Cost Analysis):**
   - Kiểm tra lại toàn bộ bảng số liệu (`36` lượt `fio` trên `6` cấu hình + `228` điểm đo xả burst `gp2`) và 5 biểu đồ trong `results/charts/`.
   - Tổng hợp phân tích chi phí theo mô hình **`$/GB-tháng`** và **`$/1,000 IOPS`** giữa `standard`, `gp2`, `gp3`, `RAID 0 (2×gp3)` và `sc1` (chuẩn bị nền tảng cho hướng nghiên cứu Phase 2–3).
   - Chụp minh chứng **mức credit đã dùng trên AWS Learner Lab** và màn hình **Cost and Usage** cuối kỳ.
2. **Quay video demo nghiệm thu (`≤ 10 phút`):**
   - Quay screencast ngắn gọn, rõ nét trình bày kiến trúc hệ thống, chạy minh họa `infra/ebs_lifecycle.py`, chạy thử `fio`, đối chiếu CloudWatch Dashboard & kết quả 5 biểu đồ trước khi xóa tài nguyên cuối kỳ.
3. **Dọn dẹp 100% tài nguyên trên AWS Learner Lab (Full Cleanup):**
   - Xóa CloudWatch Dashboard `ebs-benchmark-monitoring` và 2 Alarms bằng `python3 infra/ebs_lifecycle.py cleanup-cloudwatch`.
   - Terminate EC2 `i-040c2e3e987a68cac` (tự xóa ổ root `8 GiB` `vol-07c835bfa290b29e9`), xác nhận `0` EC2 running/stopped và `0` EBS volumes còn sót.
   - Xóa Security Group `sg-00d8a796e07cb789b`, Key Pair `ebs-bench-key` và làm trống/xóa S3 Bucket `ebs-benchmark-tan-24110322-381492117644` (sau khi đã sao lưu đủ dữ liệu trên GitHub).
   - Chụp bộ ảnh minh chứng sạch tài nguyên vào `evidence/week-04/`.
4. **Hoàn thiện báo cáo cuối kỳ & Slide thuyết trình (`reports/week-04/`):**
   - Biên soạn slide báo cáo nghiệm thu (`Slide-Report.pdf`) và báo cáo tổng kết cuối kỳ, rà soát toàn bộ link/mã nguồn trên GitHub trước khi bảo vệ.

[Quay lại mục lục báo cáo Tuần 3](README.md)
