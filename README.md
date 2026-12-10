# Benchmarking EBS Block Storage: `gp2`, `gp3`, `sc1`, and RAID 0

Đồ án môn học **Cloud Computing (đợt 2 — HK1 2026–2027)**  
- **Nhóm đề tài:** Networking & Compute  
- **Giảng viên hướng dẫn (GVHD):** Huỳnh Xuân Phụng  
- **Sinh viên thực hiện:** Nguyễn Mai Nhựt Tân — MSSV: `24110322`  

## Mục tiêu đề tài (Phase 1 — 4 tuần)

Đo đạc, phân tích và giải thích hiệu năng **IOPS / Throughput / Latency** của các loại Amazon EBS (`gp2`, `gp3` với cấu hình mặc định và custom IOPS/throughput, `sc1`) cũng như tác động của **dung lượng volume (volume size)** và **RAID 0 (2 volumes)** trên môi trường **AWS Academy Learner Lab**.

### Sản phẩm dự kiến
- Script benchmark `fio` chuẩn hóa, có thể tái lập và xuất dữ liệu JSON/CSV.
- Bộ kết quả đo thực tế trên `gp2`, `gp3` (default & custom IOPS), `sc1` *(phụ thuộc ràng buộc tối thiểu 125 GiB / giới hạn Learner Lab)* và RAID 0 (2 volumes).
- Biểu đồ so sánh hiệu năng (IOPS, throughput, latency) và giám sát CloudWatch Metrics.
- Bảng khuyến nghị lựa chọn cấu hình EBS theo từng loại workload (**Database**, **Log**, **Backup**).

## Quy chuẩn AWS Learner Lab áp dụng

| Hạng mục | Quy chuẩn áp dụng |
| --- | --- |
| Region | `us-east-1` (US East — N. Virginia) |
| IAM Role | Tái sử dụng `LabRole` / `LabInstanceProfile` (không tạo IAM user/role mới) |
| EC2 giới hạn | Loại `nano` → `large` (dự kiến `m6i.large` hoặc `m5.large` có EBS-optimized) |
| EBS giới hạn | `≤ 100 GB`/volume (không dùng `io1`/`io2`); xóa volume ngay sau mỗi phiên đo |
| Resource Tags | `Project=ebs-benchmark`, `Owner=tan-24110322` |

## Cấu trúc thư mục

Các thư mục được bổ sung theo tiến độ từng tuần, giữ cố định quy ước đặt tên đường dẫn ngay từ Tuần 1:

```text
final_project_cloud/
├── reports/
│   └── week-01/            # Báo cáo, sơ đồ kiến trúc và worklog Tuần 1
├── evidence/
│   └── week-01/            # Ảnh minh chứng AWS Console/CLI Tuần 1
├── .gitignore              # Loại trừ khóa SSH (.pem), credentials và file tạm
└── README.md               # Tài liệu tổng quan dự án
```

*(Các thư mục `scripts/`, `results/`, `infra/` và `reports/week-02..04`, `evidence/week-02..04` sẽ được bổ sung đúng theo tiến độ từ Tuần 2 đến Tuần 4.)*

## Báo cáo tiến độ

- [Báo cáo Tuần 1 — Nền tảng AWS, thiết kế kiến trúc và kế hoạch benchmark](reports/week-01/README.md)
- [Danh mục minh chứng Tuần 1](evidence/week-01/README.md)
