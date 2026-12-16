# Benchmarking EBS Block Storage: `gp2`, `gp3`, `sc1`, and RAID 0

Đồ án môn học **Cloud Computing (đợt 2 — HK1 2026–2027)**  
- **Nhóm đề tài:** Networking & Compute  
- **Giảng viên hướng dẫn (GVHD):** Huỳnh Xuân Phụng  
- **Sinh viên thực hiện:** Nguyễn Mai Nhựt Tân — MSSV: `24110322`  

## Mục tiêu đề tài (Phase 1 — 4 tuần)

Đo đạc, phân tích và giải thích hiệu năng **IOPS / Throughput / Latency** của các loại Amazon EBS (`gp2`, `gp3`, `sc1` và phương án thay thế thực nghiệm `standard` Magnetic HDD do giới hạn Learner Lab) cũng như tác động của **dung lượng volume (volume size)** và **RAID 0 (2 volumes)** trên môi trường **AWS Academy Learner Lab**.

### Sản phẩm dự kiến
- Script benchmark `fio` chuẩn hóa, có thể tái lập và xuất dữ liệu JSON/CSV ([`scripts/`](scripts/README.md)).
- Bộ kết quả đo thực tế trên `standard` HDD (thay thế `sc1`), `gp2` (`20 GiB` vs `100 GiB`), `gp3` (`50 GiB` mặc định; mức custom bị SCP `p-ccsqu1m4` chặn) và RAID 0 (`2 × gp3 50 GiB`) lưu tại [`results/`](results/summary.md).
- Biểu đồ so sánh hiệu năng (IOPS, throughput, latency) và giám sát CloudWatch Metrics (Tuần 3).
- Bảng khuyến nghị lựa chọn cấu hình EBS theo từng loại workload (**Database**, **Log**, **Backup**).

## Quy chuẩn AWS Learner Lab áp dụng

| Hạng mục | Quy chuẩn áp dụng |
| --- | --- |
| Region & AZ | `us-east-1` (`us-east-1a` — `subnet-017d96af3474d80c0`) |
| IAM Role | Tái sử dụng `LabRole` / `LabInstanceProfile` (không tạo IAM user/role mới) |
| EC2 giới hạn | `m6i.large` (`i-040c2e3e987a68cac`, trong giới hạn `nano` → `large`, quản trị qua Session Manager) |
| EBS giới hạn | `≤ 100 GB`/volume (không dùng `io1`/`io2`); xóa toàn bộ test volumes ngay sau mỗi phiên đo |
| Resource Tags | `Project=ebs-benchmark`, `Owner=tan-24110322` |

## Cấu trúc thư mục

```text
final_project_cloud/
├── scripts/                # Bộ script cài đặt, fio benchmark, RAID 0 (mdadm) và parser CSV/MD
├── results/
│   ├── raw/                # 35 file JSON gốc từ fio và metadata EC2
│   ├── summary.csv         # Bảng số liệu tổng hợp IOPS / Throughput / Latency
│   └── summary.md          # Bảng tổng hợp Markdown theo 6 workload
├── reports/
│   ├── week-01/            # Báo cáo, sơ đồ kiến trúc và worklog Tuần 1
│   └── week-02/            # Báo cáo kết quả benchmark, phương án thay thế sc1 và worklog Tuần 2
├── evidence/
│   ├── week-01/            # 9 ảnh minh chứng AWS Console/CLI Tuần 1
│   └── week-02/            # 18 ảnh minh chứng benchmark & dọn dẹp Tuần 2
├── .gitattributes          # Giữ chuẩn xuống dòng LF cho script Linux (.sh/.py)
├── .gitignore              # Loại trừ khóa SSH (.pem), credentials và file tạm
└── README.md               # Tài liệu tổng quan dự án
```

*(Các thư mục `infra/` và `reports/week-03..04`, `evidence/week-03..04` sẽ được bổ sung đúng theo tiến độ Tuần 3–4.)*

## Báo cáo tiến độ & Kết quả

- [Báo cáo Tuần 1 — Nền tảng AWS, thiết kế kiến trúc và kế hoạch benchmark](reports/week-01/README.md) · [Minh chứng Tuần 1](evidence/week-01/README.md)
- [Báo cáo Tuần 2 — Triển khai EC2, chạy benchmark `fio`/`mdadm` và phân tích kết quả](reports/week-02/README.md) · [Minh chứng Tuần 2](evidence/week-02/README.md)
- [Bảng tổng hợp kết quả benchmark (`summary.md`)](results/summary.md) · [Dữ liệu CSV (`summary.csv`)](results/summary.csv) · [Hướng dẫn bộ script](scripts/README.md)
