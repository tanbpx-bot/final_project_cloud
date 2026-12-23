# Benchmarking EBS Block Storage: `gp2`, `gp3`, `sc1`, and RAID 0

Đồ án môn học **Cloud Computing (đợt 2 — HK1 2026–2027)**  
- **Nhóm đề tài:** Networking & Compute  
- **Giảng viên hướng dẫn (GVHD):** Huỳnh Xuân Phụng  
- **Sinh viên thực hiện:** Nguyễn Mai Nhựt Tân — MSSV: `24110322`  

## Mục tiêu đề tài (Phase 1 — 4 tuần)

Đo đạc, phân tích và giải thích hiệu năng **IOPS / Throughput / Latency** của các loại Amazon EBS (`gp2`, `gp3`, `gp3` mã hóa KMS, `sc1` và phương án thay thế thực nghiệm `standard` Magnetic HDD do giới hạn Learner Lab) cũng như tác động của **dung lượng volume (xả cạn burst credit `gp2`)** và **RAID 0 (2 volumes)** trên môi trường **AWS Academy Learner Lab**.

### Sản phẩm chính đã hoàn thiện (Tuần 1 – Tuần 3)
- Bộ script chuẩn hóa `fio`, `mdadm`, parser CSV/Markdown và vẽ biểu đồ PNG ([`scripts/`](scripts/README.md)).
- Công cụ CLI tự động hóa vòng đời EBS (`--encrypted`, tags chuẩn) và CloudWatch Dashboard/Alarms ([`infra/`](infra/README.md)).
- **36 lượt đo `fio` trên 6 cấu hình** (`standard_40g`, `gp2_20g`, `gp2_100g`, `gp3_50g_default`, `gp3_50g_encrypted`, `raid0_2x_gp3_50g`) lưu tại [`results/summary.md`](results/summary.md) & [`results/summary.csv`](results/summary.csv), cùng **228 điểm đo chuỗi thời gian xả cạn burst `gp2`** tại [`results/burst/gp2_burst_timeseries.csv`](results/burst/gp2_burst_timeseries.csv).
- **Bộ 5 biểu đồ so sánh** trong [`results/charts/`](results/charts/) và giám sát thực tế bằng CloudWatch Dashboard & Alarms (`BurstBalance < 20%`).
- Bảng khuyến nghị lựa chọn cấu hình EBS theo từng loại workload (**Database**, **Log**, **Backup**).

## Quy chuẩn AWS Learner Lab áp dụng

| Hạng mục | Quy chuẩn áp dụng |
| --- | --- |
| Region & AZ | `us-east-1` (`us-east-1a` — `subnet-017d96af3474d80c0`) |
| IAM Role | Tái sử dụng `LabRole` / `LabInstanceProfile` (không tạo IAM user/role mới) |
| EC2 & Bảo mật | `m6i.large` (`i-040c2e3e987a68cac`, IMDSv2 Required); `sg-00d8a796e07cb789b` có **`0` Inbound rules** (đã gỡ SSH 22, quản trị 100% qua Session Manager HTTPS 443) |
| EBS giới hạn | `≤ 100 GB`/volume (không dùng `io1`/`io2`), bật mã hóa KMS `--encrypted`; xóa toàn bộ test volumes ngay sau mỗi phiên đo |
| Resource Tags | `Project=ebs-benchmark`, `Owner=tan-24110322` |

## Cấu trúc thư mục

```text
final_project_cloud/
├── scripts/                # Bộ script cài đặt, fio benchmark, xả burst gp2, RAID 0, parser & vẽ biểu đồ
├── infra/                  # Công cụ CLI tự động hóa vòng đời EBS & CloudWatch Dashboard/Alarms
├── results/
│   ├── raw/                # 42 file JSON gốc từ 36 lượt fio và metadata EC2 (6 cấu hình)
│   ├── burst/              # Dữ liệu xả cạn burst credit gp2 (228 điểm 10s + 2 JSON summary)
│   ├── charts/             # 5 biểu đồ PNG độ phân giải cao so sánh IOPS, Throughput, Latency, RAID 0 & Burst
│   ├── summary.csv         # Bảng số liệu tổng hợp IOPS / Throughput / Latency
│   └── summary.md          # Bảng tổng hợp Markdown theo 6 workload
├── reports/
│   ├── week-01/            # Báo cáo, sơ đồ kiến trúc và worklog Tuần 1
│   ├── week-02/            # Báo cáo kết quả benchmark, phương án thay thế sc1 và worklog Tuần 2
│   └── week-03/            # Báo cáo bảo mật, mã hóa KMS, CloudWatch/xả burst gp2 và biểu đồ Tuần 3
├── evidence/
│   ├── week-01/            # 9 ảnh minh chứng AWS Console/CLI Tuần 1
│   ├── week-02/            # 18 ảnh minh chứng benchmark & dọn dẹp Tuần 2
│   └── week-03/            # 11 ảnh minh chứng bảo mật, mã hóa KMS & CloudWatch Tuần 3
├── .gitattributes          # Giữ chuẩn xuống dòng LF cho script Linux (.sh/.py)
├── .gitignore              # Loại trừ khóa SSH (.pem), credentials và file tạm
└── README.md               # Tài liệu tổng quan dự án
```

*(Thư mục `reports/week-04/` và `evidence/week-04/` sẽ được bổ sung ở Tuần 4.)*

## Báo cáo tiến độ & Kết quả

- [Báo cáo Tuần 1 — Nền tảng AWS, thiết kế kiến trúc và kế hoạch benchmark](reports/week-01/README.md) · [Minh chứng Tuần 1](evidence/week-01/README.md)
- [Báo cáo Tuần 2 — Triển khai EC2, chạy benchmark `fio`/`mdadm` và phân tích kết quả](reports/week-02/README.md) · [Minh chứng Tuần 2](evidence/week-02/README.md)
- [Báo cáo Tuần 3 — Bảo mật Session Manager, mã hóa EBS, CloudWatch xả burst `gp2` và biểu đồ](reports/week-03/README.md) · [Minh chứng Tuần 3](evidence/week-03/README.md)
- [Bảng tổng hợp kết quả (`summary.md`)](results/summary.md) · [Dữ liệu CSV (`summary.csv`)](results/summary.csv) · [Dữ liệu xả burst `gp2`](results/burst/gp2_burst_timeseries.csv) · [Hướng dẫn `scripts/`](scripts/README.md) · [Tự động hóa `infra/`](infra/README.md)
