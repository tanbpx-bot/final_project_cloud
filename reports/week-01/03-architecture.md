# 3. Tìm hiểu dịch vụ và thiết kế kiến trúc

## 3.1 Tổng quan các loại Amazon EBS và RAID 0

| Tiêu chí | `gp2` (General Purpose SSD — thế hệ cũ) | `gp3` (General Purpose SSD — thế hệ mới) | `sc1` (Cold HDD) | RAID 0 (2 volumes với `mdadm`) |
| --- | --- | --- | --- | --- |
| Dung lượng tối thiểu – tối đa | `1 GiB` – `16 TiB` | `1 GiB` – `64 TiB` | **`125 GiB`** – `16 TiB` | Tổng dung lượng 2 volume |
| IOPS cơ bản (Baseline) | `3 IOPS/GiB` (tối thiểu `100 IOPS` với `≤ 33 GiB`) | **`3,000 IOPS`** cố định (không phụ thuộc dung lượng) | Tối đa `250 IOPS` (tính theo block `1 MiB`) | Cộng gộp IOPS của 2 volume (bị chặn bởi giới hạn EC2) |
| Cơ chế Burst / Custom IOPS | Burst tối đa `3,000 IOPS` (cho `< 1 TiB`) dựa trên I/O credit | Cấp phát độc lập (tối đa `500 IOPS/GiB`, trần `80,000 IOPS`) | Burst theo dung lượng (`80 MiB/s/TiB`, trần `250 MiB/s`) | Tăng song song theo striping (không dư thừa dữ liệu) |
| Throughput | Tối đa `125 MiB/s` (`≤ 170 GiB`), `250 MiB/s` (`≥ 334 GiB`) | **`125 MiB/s`** mặc định; tùy chỉnh tối đa `0.25 MiB/s` mỗi IOPS | Baseline `12 MiB/s/TiB`; Burst tối đa `250 MiB/s` | Cộng gộp throughput 2 volume (tối đa tới ngưỡng EC2) |
| Trạng thái trên Learner Lab | Được phép (`DryRunOperation`) | Được phép (`DryRunOperation`) | Bị chặn (`<125 GiB`: lỗi AWS; `≥125 GiB`: `Pvoclabs2` deny) | Được phép (ghép từ 2 volume `gp2`/`gp3`) |
| Workload phù hợp | Boot volume cũ, dev/test nhỏ | Mặc định khuyến nghị cho DB, ứng dụng tổng quát | Backup, archive, dữ liệu lạnh truy cập tuần tự ít dùng | Workload cần throughput/IOPS vượt 1 volume đơn và chấp nhận mất dữ liệu khi hỏng 1 đĩa |

## 3.2 Bài toán nghẽn cổ chai ở EC2 (EBS-Optimized Bottleneck)

Hiệu năng thực tế đo được luôn bị giới hạn bởi **giá trị nhỏ hơn** giữa giới hạn của **EBS volume** và băng thông **EBS-optimized của EC2 instance**. Trong phạm vi Learner Lab (`nano` → `large`), cần chọn instance dòng `.large` có băng thông EBS đủ cao để không đo nhầm giới hạn của EC2:

| Instance Type | Baseline EBS Bandwidth / IOPS (16 KiB) | Max Burst EBS Bandwidth / IOPS (16 KiB) | Đánh giá cho thí nghiệm |
| --- | --- | --- | --- |
| `m6i.large` (ưu tiên) | `650 Mbps` (~`81.25 MB/s`) / `3,600 IOPS` | **`10 Gbps` (~`1,250 MB/s`) / `40,000 IOPS`** | Tốt nhất trong nhóm `.large`, đủ đo `gp3` custom IOPS và 2-volume RAID 0 trong thời gian burst |
| `m5.large` / `c5.large` (dự phòng) | `650 Mbps` (~`81.25 MB/s`) / `4,000 IOPS` | `4,750 Mbps` (~`593.75 MB/s`) / `20,000 IOPS` | Phù hợp nếu `m6i.large` không khả dụng ở `us-east-1a` |
| `t3.large` | `695 Mbps` (~`86.88 MB/s`) / `4,000 IOPS` | `2,780 Mbps` (~`347.50 MB/s`) / `15,700 IOPS` | Hạn chế hơn cho bài test throughput RAID 0 cao |

> **Lưu ý kiểm soát thí nghiệm:** Tất cả volume EBS phải tạo cùng Availability Zone **`us-east-1a`** (`subnet-017d96af3474d80c0`) với EC2 mới attach được; chạy `fio` với `direct=1` (bỏ qua Linux page cache) và `ioengine=libaio` để đo đúng hiệu năng tầng block storage; kết hợp theo dõi `BurstBalance` của `gp2` trên CloudWatch.

## 3.3 Sơ đồ kiến trúc hệ thống benchmark

```mermaid
flowchart LR
    Operator["Máy sinh viên<br/>SSH TCP 22 từ 171.236.247.132/32"]

    subgraph AWS["AWS Learner Lab | Account 381492117644 | us-east-1 | vpc-090d788cb2d34a6d9"]
        subgraph AZ["Subnet subnet-017d96af3474d80c0 (us-east-1a | 172.31.80.0/20)"]
            SG["Security Group<br/>ebs-bench-ec2-sg<br/>sg-00d8a796e07cb789b"]
            EC2["EC2 Benchmark Instance<br/>m6i.large / m5.large<br/>IAM: LabInstanceProfile<br/>Công cụ: fio, mdadm, nvme-cli"]

            GP2["EBS gp2<br/>20 GiB vs 100 GiB<br/>(kiểm chứng size & burst)"]
            GP3["EBS gp3<br/>50 GiB default & custom IOPS<br/>(3,000 vs 6,000 IOPS / 250 MiB/s)"]
            RAID["RAID 0 (/dev/md0)<br/>2 x 50 GiB EBS Volumes<br/>(striping bằng mdadm)"]

            SG --> EC2
            EC2 --- GP2
            EC2 --- GP3
            EC2 --- RAID
        end

        CW["Amazon CloudWatch<br/>EBS Metrics & BurstBalance<br/>(VolumeReadOps, WriteOps, QueueLength)"]
        S3["Amazon S3 Bucket<br/>ebs-benchmark-tan-24110322-381492117644<br/>(Lưu kết quả JSON/CSV)"]
    end

    Operator --> SG
    EC2 -->|"Upload raw JSON/CSV"| S3
    EC2 -.->|"Metrics / Agent Logs"| CW
    GP2 -.-> CW
    GP3 -.-> CW
    RAID -.-> CW
```

*Hình 1: Kiến trúc hệ thống benchmark Amazon EBS trên AWS Learner Lab (`us-east-1a`). Loại `sc1` được đối chiếu bằng phân tích đặc tả AWS do bị chính sách `Pvoclabs2` chặn tạo trên Learner Lab.*

## 3.4 Ma trận kịch bản benchmark `fio` dự kiến (Tuần 2)

Mỗi cấu hình lưu trữ được đo lặp theo cùng bộ tham số chuẩn hóa (`--direct=1 --ioengine=libaio --group_reporting --output-format=json`) mô phỏng 3 nhóm workload chính của đề tài:

| Workload mục tiêu | Kiểu I/O (`rw`) | Block Size (`bs`) | `iodepth` / `numjobs` | Chỉ số trọng tâm cần đo |
| --- | --- | --- | --- | --- |
| **Database (OLTP)** | `randread`, `randwrite`, `randrw` (`70/30`) | `4k` và `8k` | `iodepth=32`, `numjobs=4` | IOPS, độ trễ trung bình & p95/p99 latency |
| **Log / WAL (Append)** | `write` (sequential) | `64k` / `128k` | `iodepth=16`, `numjobs=1` | Throughput (MiB/s), độ ổn định latency |
| **Backup / Archive** | `read`, `write` (sequential) | `1m` | `iodepth=16`, `numjobs=2` | Throughput tối đa (MiB/s) |

**Danh sách cấu hình volume đo thực tế trên Learner Lab (mỗi volume `≤ 100 GiB`, xóa ngay sau khi đo từng nhóm):**
1. **`gp2` 20 GiB** (baseline 100 IOPS, burst 3,000 IOPS) vs **`gp2` 100 GiB** (baseline 300 IOPS, burst 3,000 IOPS) — đánh giá ảnh hưởng của *volume size* và *burst credit*.
2. **`gp3` 50 GiB (default)** (`3,000 IOPS` / `125 MiB/s`) vs **`gp3` 50 GiB (custom)** (`6,000 IOPS` / `250 MiB/s` — tuân thủ tỷ lệ tối đa `500 IOPS/GiB` và `0.25 MiB/s/IOPS`).
3. **RAID 0 (2 × `gp3` 50 GiB default)** → kỳ vọng tổng `6,000 IOPS` và `250 MiB/s` (tổng dung lượng 100 GiB, mỗi volume 50 GiB) để so sánh trực tiếp với 1 volume `gp3` custom đơn lẻ.
4. **`sc1` (Cold HDD):** Phân tích đối chiếu lý thuyết theo đặc tả AWS (`12 MiB/s/TiB` baseline, `80 MiB/s/TiB` burst, tối đa `250 MiB/s`, tối thiểu `125 GiB`) do bị chính sách `Pvoclabs2` trên Learner Lab chặn tạo.

[Quay lại mục lục báo cáo Tuần 1](README.md)
