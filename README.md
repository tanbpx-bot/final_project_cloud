# Benchmarking EBS Block Storage: `gp2`, `gp3`, `sc1`, and RAID 0

Đồ án môn học **Cloud Computing (đợt 2 — HK1 2026–2027)**  
- **Nhóm đề tài:** Networking & Compute  
- **Giảng viên hướng dẫn (GVHD):** Huỳnh Xuân Phụng  
- **Sinh viên thực hiện:** Nguyễn Mai Nhựt Tân — MSSV: `24110322`  
- **Trạng thái:** **Hoàn thiện Phase 1 (4 tuần) — Đã dọn sạch 100% tài nguyên AWS Learner Lab (`Used $1.4 / $50`)**

## Mục tiêu & Kết quả hoàn thành (Phase 1 — 4 tuần)

Đo đạc, phân tích định lượng hiệu năng **IOPS / Throughput / Latency** và **hiệu quả chi phí (`$/GB-tháng`, `$/1,000 IOPS`)** của các loại Amazon EBS (`gp2`, `gp3`, `gp3` mã hóa KMS, `sc1` và phương án thay thế thực nghiệm `standard` Magnetic HDD do giới hạn Learner Lab), tác động của **dung lượng volume (xả cạn burst credit `gp2`)** và **RAID 0 (`2 × gp3 50 GiB`)** trên **AWS Academy Learner Lab**.

### Sản phẩm chính đã nghiệm thu
- **Bộ script chuẩn hóa & phân tích chi phí:** `setup_env.sh`, `run_benchmark.sh`, `setup_raid0.sh`, `run_gp2_burst_test.sh`, `parse_results.py`, `plot_charts.py`, `cost_analysis.py` ([`scripts/`](scripts/README.md)).
- **Tự động hóa hạ tầng:** CLI Python [`infra/ebs_lifecycle.py`](infra/ebs_lifecycle.py) quản lý vòng đời EBS (`--encrypted`, tags chuẩn, guardrail `≤ 100 GiB`) và CloudWatch Dashboard/Alarms ([`infra/`](infra/README.md)).
- **Dữ liệu thực nghiệm gốc:** **36 lượt đo `fio` trên 6 cấu hình** (`42` file JSON gốc) tại [`results/summary.md`](results/summary.md) & [`results/summary.csv`](results/summary.csv), **228 điểm đo xả cạn burst `gp2`** tại [`results/burst/gp2_burst_timeseries.csv`](results/burst/gp2_burst_timeseries.csv) và **phân tích chi phí** tại [`results/cost_analysis.md`](results/cost_analysis.md).
- **Trọn bộ 7 biểu đồ PNG (`1600px`):** IOPS Database, Sequential Throughput, Latency Avg/p95, RAID 0 Speedup (`2,00×`), xả cạn burst `gp2` (`99,3` vs `299,0 IOPS`), overhead mã hóa KMS (`< 0,4%`) và hiệu quả chi phí (`$1.33` vs `$33.44 / 1K IOPS`) tại [`results/charts/`](results/charts/).
- **Nghiệm thu cuối kỳ:** [Slide thuyết trình 10 trang (`Slide-Report.pdf`)](reports/week-04/Slide-Report.pdf) · [Video demo thực tế (`06:08`, Google Drive)](https://drive.google.com/drive/folders/1XH9HMl9fkt3_mIiwIXRkyQPv2p2Q2a4A?usp=sharing) · **48 ảnh minh chứng AWS** qua 4 tuần (gồm xác nhận **dọn sạch 100% tài nguyên AWS** ngày `31/12/2026`).

## Quy chuẩn AWS Learner Lab áp dụng

| Hạng mục | Quy chuẩn áp dụng |
| --- | --- |
| Region & AZ | `us-east-1` (`us-east-1a` — `subnet-017d96af3474d80c0`) |
| IAM Role | Tái sử dụng `LabRole` / `LabInstanceProfile` (không tạo IAM user/role mới) |
| EC2 & Bảo mật | `m6i.large` (`i-040c2e3e987a68cac`, `IMDSv2 Required`); `sg-00d8a796e07cb789b` có **`0` Inbound rules** (gỡ SSH 22, quản trị 100% qua Session Manager HTTPS 443) |
| EBS & Dọn dẹp | `≤ 100 GB`/volume (không dùng `io1`/`io2`), bật mã hóa KMS `--encrypted`; đã **dọn sạch 100% tài nguyên dự án** (`0` EC2 active, `0` EBS Volumes, `0` ENIs, `0` CW Alarms/Dashboards, `0` S3 Buckets) |
| Chi phí thực tế | Learner Lab `Used $1.4 of $50` (`2,8%`); Console Cost & Usage `Current month $1.41` *(2 chỉ số độc lập, không cộng gộp)* |
| Resource Tags | `Project=ebs-benchmark`, `Owner=tan-24110322` |

## Cấu trúc thư mục

```text
final_project_cloud/
├── scripts/                # 6 script benchmark fio, RAID 0, xả burst gp2, parser, vẽ 7 biểu đồ & phân tích chi phí
├── infra/                  # Công cụ CLI tự động hóa vòng đời EBS & CloudWatch Dashboard/Alarms
├── results/
│   ├── raw/                # 42 file JSON gốc từ 36 lượt fio và metadata EC2 (6 cấu hình)
│   ├── burst/              # Dữ liệu xả cạn burst credit gp2 (228 điểm 10s + 2 JSON summary)
│   ├── charts/             # 7 biểu đồ PNG độ phân giải cao (01 IOPS .. 06 KMS Overhead .. 07 Cost Efficiency)
│   ├── summary.csv         # Bảng số liệu tổng hợp IOPS / Throughput / Latency
│   ├── summary.md          # Bảng tổng hợp Markdown theo 6 workload
│   ├── cost_analysis.csv   # Dữ liệu phân tích chi phí ($/GB-tháng & $/1,000 IOPS)
│   └── cost_analysis.md    # Báo cáo phân tích & tối ưu chi phí AWS EBS
├── reports/
│   ├── week-01/            # Báo cáo, kiến trúc, worklog & baoCaoTuan1.docx
│   ├── week-02/            # Báo cáo kết quả benchmark, phương án thay thế sc1 & baoCaoTuan2.docx
│   ├── week-03/            # Báo cáo bảo mật, mã hóa KMS, CloudWatch/xả burst gp2 & baoCaoTuan3.docx
│   └── week-04/            # Báo cáo tổng kết cuối kỳ, Slide-Report.pdf & baoCaoTuan4.docx
├── evidence/
│   ├── week-01/            # 9 ảnh minh chứng AWS Console/CLI Tuần 1
│   ├── week-02/            # 18 ảnh minh chứng benchmark & dọn dẹp Tuần 2
│   ├── week-03/            # 11 ảnh minh chứng bảo mật, mã hóa KMS & CloudWatch Tuần 3
│   └── week-04/            # 10 ảnh minh chứng chi phí & dọn sạch 100% tài nguyên AWS Tuần 4 + link video demo
├── .gitattributes          # Giữ chuẩn xuống dòng LF cho script Linux (.sh/.py)
├── .gitignore              # Loại trừ khóa SSH (.pem), credentials và file tạm
└── README.md               # Tài liệu tổng quan dự án
```

## Báo cáo tiến độ, Slide & Kết quả

- [Báo cáo Tuần 1 — Nền tảng AWS, thiết kế kiến trúc và kế hoạch benchmark](reports/week-01/README.md) · [Minh chứng Tuần 1](evidence/week-01/README.md)
- [Báo cáo Tuần 2 — Triển khai EC2, chạy benchmark `fio`/`mdadm` và phân tích kết quả](reports/week-02/README.md) · [Minh chứng Tuần 2](evidence/week-02/README.md)
- [Báo cáo Tuần 3 — Bảo mật Session Manager, mã hóa EBS, CloudWatch xả burst `gp2` và biểu đồ](reports/week-03/README.md) · [Minh chứng Tuần 3](evidence/week-03/README.md)
- [Báo cáo Tuần 4 — Phân tích chi phí, Demo, Dọn sạch 100% AWS & Tổng kết nghiệm thu](reports/week-04/README.md) · [Slide thuyết trình (`Slide-Report.pdf`)](reports/week-04/Slide-Report.pdf) · [Minh chứng Tuần 4](evidence/week-04/README.md)
- [Bảng tổng hợp kết quả (`summary.md`)](results/summary.md) · [Phân tích chi phí (`cost_analysis.md`)](results/cost_analysis.md) · [Dữ liệu xả burst `gp2`](results/burst/gp2_burst_timeseries.csv) · [Hướng dẫn `scripts/`](scripts/README.md) · [Tự động hóa `infra/`](infra/README.md)
