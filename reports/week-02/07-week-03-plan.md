# 7. Kế hoạch Tuần 3

Trong Tuần 3 (tích hợp, bảo mật, giám sát CloudWatch và tự động hóa), sinh viên dự kiến thực hiện các hạng mục sau:

1. **Giám sát CloudWatch & thực nghiệm xả cạn Burst Credit của `gp2` (chứng minh ảnh hưởng Volume Size):**
   - Khởi động lại EC2 `i-040c2e3e987a68cac` (`m6i.large`), tạo `gp2 20 GiB` (baseline `100 IOPS`) và `gp2 100 GiB` (baseline `300 IOPS`), chạy tải I/O kéo dài để ghi nhận sự suy giảm `BurstBalance` từ `100% → 0%` trên **Amazon CloudWatch** và chứng minh thực nghiệm hiệu năng tụt từ `3,000 IOPS` về đúng baseline `100 IOPS` vs `300 IOPS` (đối chiếu với `gp3` giữ nguyên `3,000 IOPS` không cần burst).
   - Thu thập biểu đồ CloudWatch Metrics (`VolumeReadOps`, `VolumeWriteOps`, `VolumeReadBytes`, `VolumeWriteBytes`, `VolumeQueueLength`, `BurstBalance`) và tạo CloudWatch Dashboard / Alarm theo dõi bất thường I/O hoặc `BurstBalance < 20%`.
2. **Thắt chặt bảo mật:**
   - Gỡ bỏ hẳn rule mở cổng Inbound SSH (`TCP 22`) trên `sg-00d8a796e07cb789b` (vì đã quản trị hoàn toàn qua **AWS Systems Manager Session Manager** qua HTTPS 443 với `LabInstanceProfile` và IMDSv2 Required).
   - Kiểm chứng mã hóa EBS (`--encrypted` / EBS default encryption) khi tạo test volumes mới.
3. **Tự động hóa quy trình & sinh biểu đồ so sánh (`infra/` & `scripts/`):**
   - Xây dựng script Python (`scripts/plot_charts.py`) tự động đọc `results/summary.csv` vẽ bộ biểu đồ trực quan so sánh IOPS, Throughput (MiB/s) và Latency (avg/p95) giữa 5 cấu hình (`standard_40g`, `gp2_20g`, `gp2_100g`, `gp3_50g_default`, `raid0_2x_gp3_50g`) phục vụ báo cáo và slide Tuần 4.
   - Xây dựng script tự động hóa vòng đời volume test (tạo volume gắn tags → attach → đo → detach → delete) bằng AWS CLI / Python (`boto3`) trong `infra/` có thể tái sử dụng cho Phase 2.
4. **Dọn dẹp sau phiên đo và cập nhật báo cáo Tuần 3:**
   - Xóa sạch toàn bộ EBS test volumes sau khi thu thập CloudWatch metrics, stop EC2 và tổng hợp báo cáo + ảnh minh chứng Tuần 3 lên GitHub.

[Quay lại mục lục báo cáo Tuần 2](README.md)
