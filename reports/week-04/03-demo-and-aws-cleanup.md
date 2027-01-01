# 3. Video demo nghiệm thu (`06:08`) và dọn dẹp 100% tài nguyên AWS

## 3.1 Video demo nghiệm thu (`≤ 10 phút`)

- **Liên kết video (Google Drive — chế độ xem công khai):** [Xem video demo Benchmarking EBS trên AWS Learner Lab](https://drive.google.com/drive/folders/1XH9HMl9fkt3_mIiwIXRkyQPv2p2Q2a4A?usp=sharing)
- **Thời lượng thực tế:** **`06 phút 08 giây`** *(đạt chuẩn `≤ 10 phút`, quay trước khi xóa tài nguyên ngày `30/12/2026`)*
- **Nội dung trình diễn trực tiếp trong video:**
  1. Giới thiệu mục tiêu đề tài và cấu trúc repository GitHub (`scripts/`, `infra/`, `results/`, `reports/`, `evidence/`).
  2. Kiểm chứng bảo mật thực tế trên AWS Console: EC2 `i-040c2e3e987a68cac` (`m6i.large`, `LabRole`, `IMDSv2 Required`) và Security Group `sg-00d8a796e07cb789b` (`0 Inbound rules`, Zero SSH).
  3. Kết nối trực tiếp qua **AWS Systems Manager Session Manager** chạy các lệnh xác minh thực tế (`aws sts get-caller-identity`, `lsblk`, `python3 infra/ebs_lifecycle.py list`, đếm `42` file JSON thô, xem bảng `results/summary.md` và phút cuối chuỗi xả burst `gp2_burst_timeseries.csv`).
  4. Mở trực tiếp **CloudWatch Dashboard `ebs-benchmark-monitoring`**, **2 Alarms** (`BurstBalance < 20%`) và **S3 Bucket `ebs-benchmark-tan-24110322-381492117644`**.
  5. Trình bày trọn bộ **`7` biểu đồ PNG** (`01`–`07`), chi phí thực tế (`Used $1.4 of $50`, `Current month $1.41`) và chốt khuyến nghị lựa chọn EBS theo workload.

## 3.2 Quy trình & kiểm chứng dọn dẹp 100% tài nguyên AWS (`31/12/2026`)

Sau khi hoàn tất quay video demo, toàn bộ tài nguyên do dự án tạo ra trên Account `381492117644` (`us-east-1`) đã được xóa sạch theo đúng thứ tự phụ thuộc bằng AWS CloudShell ngày `31/12/2026` (giữ nguyên toàn bộ tài nguyên mặc định của Learner Lab gồm Default VPC/Subnet/IGW/Route Table, SG `default`, Key Pair `vockey` và `LabRole`):

| Thứ tự | Dịch vụ / Tài nguyên dự án | Hành động thực hiện | Kết quả kiểm tra CLI & Console | Ảnh minh chứng (`evidence/week-04/`) |
| :---: | --- | --- | --- | --- |
| 1 | CloudWatch Alarms (`ebs-bench-gp2-20g-burst-low`, `ebs-bench-gp2-100g-burst-low`) | `aws cloudwatch delete-alarms` | **`0` Alarms** (`No alarms`) | [`01-cloudwatch-alarms-deleted.png`](../../evidence/week-04/01-cloudwatch-alarms-deleted.png) |
| 2 | CloudWatch Dashboard (`ebs-benchmark-monitoring`) | `aws cloudwatch delete-dashboards` | **`0` Custom Dashboards** | [`02-cloudwatch-dashboard-deleted.png`](../../evidence/week-04/02-cloudwatch-dashboard-deleted.png) |
| 3 | EC2 Instance (`i-040c2e3e987a68cac`, `m6i.large`) | `aws ec2 terminate-instances` + `wait instance-terminated` | Trạng thái **`Terminated`** (`0` active) | [`03-ec2-terminated.png`](../../evidence/week-04/03-ec2-terminated.png) |
| 4 | EBS Root Volume (`vol-07c835bfa290b29e9`, `gp3 8 GiB`) & Snapshots | Tự xóa khi EC2 Terminated (`DeleteOnTermination=true`) | **`0` Volumes**, **`0` Snapshots** | [`04-ebs-zero-volumes.png`](../../evidence/week-04/04-ebs-zero-volumes.png) |
| 5 | EC2 Network Interfaces (ENIs) | Tự giải phóng cùng EC2 | **`0` Network interfaces** | [`05-zero-network-interfaces.png`](../../evidence/week-04/05-zero-network-interfaces.png) |
| 6 | Security Group (`sg-00d8a796e07cb789b` — `ebs-bench-ec2-sg`) | `aws ec2 delete-security-group` | Đã xóa — chỉ còn **`default`** (`sg-02f2bf46dad0a25c6`) | [`06-sg-deleted.png`](../../evidence/week-04/06-sg-deleted.png) |
| 7 | EC2 Key Pair (`ebs-bench-key`) | `aws ec2 delete-key-pair` | Đã xóa — chỉ còn `vockey` mặc định của Lab | [`07-keypair-deleted.png`](../../evidence/week-04/07-keypair-deleted.png) |
| 8 | S3 Bucket (`ebs-benchmark-tan-24110322-381492117644`) | `aws s3 rb ... --force` (sau khi dữ liệu đã lưu đủ trên GitHub) | **`0` Buckets** (`No buckets`) | [`08-s3-bucket-deleted.png`](../../evidence/week-04/08-s3-bucket-deleted.png) |

Cuối phiên ngày `31/12/2026`, sinh viên đã bấm **End Lab** trên AWS Academy Learner Lab — đảm bảo không còn bất kỳ chi phí phát sinh nào sau nghiệm thu.

[Quay lại mục lục báo cáo Tuần 4](README.md)
