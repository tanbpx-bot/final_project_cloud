# 4. Khuyến nghị lựa chọn EBS theo workload và hướng mở rộng (Phase 2 – 3)

## 4.1 Ma trận khuyến nghị hoàn chỉnh (kết hợp hiệu năng & chi phí)

| Nhóm workload | Yêu cầu I/O đặc trưng | Khuyến nghị tối ưu | Chi phí tham chiếu (`us-east-1`) | Cơ sở định lượng từ thực nghiệm (Tuần 1 – 4) |
| --- | --- | --- | --- | --- |
| **Database (OLTP)** | Random 4K/8K, cần IOPS ổn định & độ trễ thấp | **`gp3` (`--encrypted`)** làm mặc định; **`RAID 0 (2×gp3)`** khi cần `> 3,000 IOPS` *(kèm backup/replication tầng DB)* | `$0.08/GB` · **`$1.33 / 1K IOPS-tháng`** | `gp3` bền vững `2,997 IOPS` (`~42 ms`), rẻ hơn `gp2` 20%, KMS overhead `< 0,4%`. `RAID 0` đạt `5,994 IOPS` (`~21 ms`), rẻ hơn `71,4%` so với `gp3` custom `6K/250` (`$8` vs `$28/tháng`). **Tránh `gp2` nhỏ** (tụt `31,2×` xuống `99,3 IOPS` sau `31,17 phút`, `$20.13/1K IOPS`) và **tránh tuyệt đối HDD** (`196 IOPS`, `638 ms`). |
| **Log / WAL (Append)** | Sequential Write `64K–128K`, cần độ trễ đều | **`gp3` (`--encrypted`)** (`125 MiB/s`) hoặc **`RAID 0 (2×gp3)`** (`250 MiB/s`) | `$4.00/tháng` (`50 GiB`) hoặc `$8.00/tháng` (`100 GiB`) | Độ trễ ổn định `~16 ms` (đơn lẻ) và `~8 ms` (RAID 0); trên tài khoản production không bị SCP chặn có thể nâng riêng throughput `gp3` lên tới `1,000 MiB/s`. |
| **Backup / Archive** | Sequential `1M`, dung lượng lớn, ít truy cập | **`sc1`** (`≥ 125 GiB` trên production) hoặc **Amazon S3** | **`$0.015/GB-tháng`** (`1 TiB` = `$15.36/tháng`) | Thực nghiệm HDD (`standard_40g`) chứng minh ổ từ vẫn đạt `90 MiB/s` (~`72%` `gp3`) ở `1M` tuần tự; `sc1` rẻ hơn `gp3` **`5,33×`** và hỗ trợ burst tới `250 MiB/s` ở dung lượng lớn. |

## 4.2 Khuyến nghị vận hành & bảo mật AWS

- **Quản trị Zero-Trust:** Luôn đóng toàn bộ Inbound SSH `TCP 22` (`0 Inbound rules`), sử dụng **AWS Systems Manager Session Manager** kết hợp IAM Role tối thiểu quyền và bật bắt buộc **`IMDSv2`**.
- **Mã hóa mặc định (`Encryption by default`):** Bật `--encrypted` (AWS KMS `aws/ebs`) cho mọi EBS volume vì trên EC2 Nitro overhead hiệu năng `< 0,4%` và không phát sinh phụ phí lưu trữ.
- **Giám sát chủ động với CloudWatch:** Nếu hệ thống kế thừa còn sử dụng `gp2`, bắt buộc đặt CloudWatch Alarm `BurstBalance < 20%` để cảnh báo sớm ~5–6 phút trước khi IOPS rơi xuống baseline.

## 4.3 Hướng phát triển cho Phase 2 – 3 (nếu mở rộng trên AWS Production)

1. **Hạ tầng dưới dạng mã (IaC) & CI Benchmark Pipeline:** Chuyển hóa [`infra/ebs_lifecycle.py`](../../infra/ebs_lifecycle.py) thành module **Terraform / AWS CDK** tự động dựng môi trường, chạy `fio`, thu thập JSON/CSV, vẽ biểu đồ và hủy toàn bộ hạ tầng trong một quy trình khép kín.
2. **Mở rộng dải volume & loại EC2 trên tài khoản Production:** Đo trực tiếp `sc1` (`125 GiB` – `1 TiB`), `st1`, `gp3` custom (`16,000 IOPS` / `1,000 MiB/s`) và `io2 Block Express`; khảo sát điểm nghẽn băng thông EBS-optimized trên các dòng EC2 khác nhau (`t3.medium`, `m6i.large`, `c6i.2xlarge`).
3. **Benchmark mức ứng dụng thực tế:** Kết hợp `fio` mức raw block với benchmark mức cơ sở dữ liệu (**PostgreSQL `pgbench`**, **MySQL `sysbench`**) để lượng hóa tác động của filesystem (`ext4` vs `xfs`), OS page cache và RAID 0 stripe size lên TPS giao dịch thực.

[Quay lại mục lục báo cáo Tuần 4](README.md)
