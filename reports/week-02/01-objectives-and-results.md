# 1. Mục tiêu và kết quả Tuần 2

## Mục tiêu Tuần 2 (bám sát lưu ý của GVHD sau Tuần 1)
Tiếp thu nhận xét của GVHD ở Tuần 1, Tuần 2 tập trung triển khai các chức năng lõi và thực hiện đo đạc thật trên AWS Learner Lab:
1. Xây dựng bộ script chuẩn hóa (`scripts/`) để cài đặt công cụ, chạy 6 kịch bản benchmark `fio` (3 nhóm workload Database / Log / Backup), dựng/gỡ RAID 0 bằng `mdadm` và tổng hợp kết quả tự động ra CSV/Markdown.
2. Xác minh khả năng thay thế thực nghiệm cho `sc1` và kiểm tra ngưỡng chính sách đối với `gp3` custom trên AWS Learner Lab bằng `--dry-run`.
3. Khởi chạy EC2 `m6i.large` tại `us-east-1a`, thực hiện đo thực tế toàn bộ các cấu hình EBS (`gp2`, `gp3`, HDD thay thế `sc1`, RAID 0), ghi kết quả IOPS/Throughput/Latency vào thư mục `results/` trong repo và đồng bộ lên S3.
4. Gỡ và **xóa toàn bộ EBS test volumes** ngay sau mỗi lượt đo, sau đó **Stop EC2** để tiết kiệm ngân sách.

## Kết quả hoàn thành Tuần 2
- Đã phát hiện và xác minh bằng `--dry-run` hai giới hạn thực tế quan trọng trên AWS Learner Lab:
  - **`standard` (EBS Magnetic HDD, `≤ 100 GiB`) được phép tạo** (`DryRunOperation`), trong khi `sc1` và `st1` (`125 GiB`) đều bị `policy/Pvoclabs2` chặn → **chốt phương án thay thế `sc1` bằng đo thực nghiệm trực tiếp ổ HDD `standard 40 GiB`** kết hợp đối chiếu đặc tả AWS cho `sc1`.
  - **`gp3` custom (`iops > 3,000` hoặc `throughput > 125 MiB/s`) bị AWS Organizations SCP `p-ccsqu1m4` chặn (`explicit deny`)** → **RAID 0 (`2 × gp3 50 GiB`)** trở thành giải pháp thực tế để nhân đôi hiệu năng lên `~6,000 IOPS` và `~250 MiB/s` trong giới hạn Learner Lab.
- Đã khởi chạy thành công EC2 `i-040c2e3e987a68cac` (`m6i.large`, `us-east-1a`, gắn `LabRole` và tags `Project`/`Owner`), kết nối an toàn qua AWS Systems Manager Session Manager và chạy hoàn chỉnh **30 lượt benchmark `fio`** trên **5 cấu hình thật**: `standard_40g`, `gp2_20g`, `gp2_100g`, `gp3_50g_default`, và `raid0_2x_gp3_50g`.
- Đã lưu toàn bộ **35 file JSON gốc** trong [`results/raw/`](../../results/raw/), tổng hợp thành [`results/summary.csv`](../../results/summary.csv) và [`results/summary.md`](../../results/summary.md), đồng thời sao lưu lên S3 Bucket `ebs-benchmark-tan-24110322-381492117644/week-02/`.
- Đã xóa sạch 100% EBS test volumes (chỉ giữ lại duy nhất ổ root `8 GiB` `vol-07c835bfa290b29e9`), thực hiện lệnh dừng EC2 `i-040c2e3e987a68cac` cuối buổi và lưu đầy đủ **18 ảnh minh chứng** ngày `16/12/2026`.

[Quay lại mục lục báo cáo Tuần 2](README.md)
