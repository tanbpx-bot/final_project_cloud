# 3. Triển khai môi trường EC2, bộ script `fio` và RAID 0

## 3.1 Cấu hình EC2 Benchmark và tài nguyên đã triển khai

| Hạng mục | Cấu hình thực tế trên AWS Learner Lab (`16/12/2026`) |
| --- | --- |
| EC2 Instance | `i-040c2e3e987a68cac` (`ebs-benchmark-ec2`), loại **`m6i.large`** (2 vCPU, 8 GiB RAM, EBS-optimized) |
| Hệ điều hành (AMI) | Amazon Linux 2023 (`ami-0b371e9137cb26847`, kernel `6.18`, x86_64) |
| Mạng & AZ | `vpc-090d788cb2d34a6d9`, Subnet `subnet-017d96af3474d80c0` (`use1-az2` / `us-east-1a`), Public IP `54.89.237.241`, Private IP `172.31.93.6` |
| Security Group & Truy cập | `sg-00d8a796e07cb789b` (`ebs-bench-ec2-sg`); kết nối quản trị trực tiếp qua **AWS Systems Manager Session Manager** (HTTPS 443, không cần mở cổng SSH `0.0.0.0/0`) |
| IAM Role & S3 | Gắn `LabInstanceProfile` (`LabRole`) để đồng bộ kết quả trực tiếp lên S3 Bucket `ebs-benchmark-tan-24110322-381492117644/week-02/` |
| Ổ hệ điều hành (Root) | `vol-07c835bfa290b29e9` (`gp3`, `8 GiB`, `/dev/nvme0n1`) — tách biệt hoàn toàn với các ổ test |
| Resource Tags | `Name=ebs-benchmark-ec2`, `Project=ebs-benchmark`, `Owner=tan-24110322` (áp dụng đồng nhất cho EC2 và toàn bộ EBS test volumes) |

## 3.2 Bộ script chuẩn hóa trong [`scripts/`](../../scripts/README.md)

Toàn bộ quy trình cài đặt, đo đạc, dựng RAID 0 và tổng hợp số liệu được mã hóa thành 4 script chuẩn hóa (cấu hình chuẩn xuống dòng `LF` trong [`.gitattributes`](../../.gitattributes)):
- [`scripts/setup_env.sh`](../../scripts/setup_env.sh): Cài đặt tự động `fio`, `mdadm`, `nvme-cli`, `jq`, `sysstat`, `python3`, `awscli`.
- [`scripts/run_benchmark.sh`](../../scripts/run_benchmark.sh):
  - Có khóa an toàn tự động kiểm tra `findmnt` và `lsblk`, từ chối ghi lên ổ root (`/dev/nvme0n1`) hoặc bất kỳ thiết bị nào đang mount.
  - Ghi lại metadata EC2 qua IMDSv2 (`instance_id`, `instance_type`, `availability_zone`, dung lượng ổ, phiên bản `fio`) vào `<profile>__meta.json`.
  - Thực hiện **prefill `2 GiB`** (`bs=1m` sequential write) trước khi đo để mọi tác vụ đọc (`randread`, `randrw`, `seqread`) đọc từ các block đã cấp phát thật trên EBS.
  - Chạy tuần tự **6 kịch bản `fio`** với `--ioengine=libaio --direct=1 --group_reporting --time_based --ramp_time=5 --runtime=30 --randrepeat=0 --lat_percentiles=1 --percentile_list=50:95:99` và xuất JSON gốc.
- [`scripts/setup_raid0.sh`](../../scripts/setup_raid0.sh): Dựng mảng RAID 0 `/dev/md0` từ 2 volume `gp3 50 GiB` bằng `mdadm --level=0 --raid-devices=2 --chunk=256` (stripe chunk `256 KiB` khớp kích thước I/O tối đa của EBS), kiểm tra trạng thái và gỡ sạch (`--stop` + `--zero-superblock`) trước khi detach EBS.
- [`scripts/parse_results.py`](../../scripts/parse_results.py): Trích xuất IOPS, Throughput (`MiB/s`) và Completion Latency (`avg`, `p95`, `p99` theo `ms`) từ 30 file JSON thành [`results/summary.csv`](../../results/summary.csv) và [`results/summary.md`](../../results/summary.md).

## 3.3 Danh sách các EBS test volumes đã tạo, đo và xóa ngay sau phiên đo

| Cấu hình (`profile`) | Volume ID | Loại & Cấu hình | Dung lượng | Trạng thái cuối phiên |
| --- | --- | --- | --- | --- |
| `gp2_20g` | `vol-067835ea784fb991d` | `gp2` (baseline `100 IOPS`, burst `3,000 IOPS`) | `20 GiB` | Đã detach & xóa |
| `gp2_100g` | `vol-05527dd27fc0ca7d8` | `gp2` (baseline `300 IOPS`, burst `3,000 IOPS`) | `100 GiB` | Đã detach & xóa |
| `gp3_50g_default` | `vol-045ee3cec79490eb9` | `gp3` (`3,000 IOPS` / `125 MiB/s`) | `50 GiB` | Đã detach & xóa |
| `standard_40g` | `vol-02447075f068c763e` | `standard` Magnetic HDD *(thay thế `sc1`)* | `40 GiB` | Đã detach & xóa |
| `raid0_2x_gp3_50g` | 2 volume `ebs-bench-raid0-a/b` → `/dev/md0` (`99.94 GiB`, chunk `256K`) | RAID 0 (`2 × gp3 50 GiB`, tổng `6,000 IOPS` / `250 MiB/s`) | `2 × 50 GiB` | Đã `mdadm destroy`, detach & xóa |

[Quay lại mục lục báo cáo Tuần 2](README.md)
