# 6. Minh chứng Tuần 4

## 6.1 Video demo & Slide thuyết trình

- **Video demo nghiệm thu (`06 phút 08 giây`, `≤ 10 phút`):** [Xem video demo trên Google Drive](https://drive.google.com/drive/folders/1XH9HMl9fkt3_mIiwIXRkyQPv2p2Q2a4A?usp=sharing)
- **Slide thuyết trình (`10 trang` widescreen 16:9):** [`Slide-Report.pdf`](Slide-Report.pdf)

## 6.2 Bộ 10 ảnh minh chứng AWS Console & Learner Lab (`evidence/week-04/`)

Toàn bộ `10` ảnh chụp toàn màn hình (hiển thị đầy đủ Account ID `3814-9211-7644`, Region `us-east-1`, và đồng hồ/ngày hệ thống Windows trong 2 ngày `30/12` – `31/12/2026`):

### A. Chi phí thực tế AWS (`30/12/2026`)

| STT | Tên file | Nội dung xác nhận |
| :---: | --- | --- |
| 1 | [`learner-lab-credit-usage.png`](../../evidence/week-04/learner-lab-credit-usage.png) | AWS Academy Learner Lab hiển thị **`Used $1.4 of $50`** (`2,8%` ngân sách) |
| 2 | [`cost-and-usage-summary.png`](../../evidence/week-04/cost-and-usage-summary.png) | AWS Console Home — Cost and Usage hiển thị **`Current month: $1.41`** (`Dec 26`) |

![Mức credit sử dụng AWS Learner Lab](../../evidence/week-04/learner-lab-credit-usage.png)

![Tổng quan Cost and Usage trên AWS Console](../../evidence/week-04/cost-and-usage-summary.png)

### B. Xác nhận dọn dẹp 100% tài nguyên AWS (`31/12/2026`)

| STT | Tên file | Nội dung xác nhận |
| :---: | --- | --- |
| 3 | [`01-cloudwatch-alarms-deleted.png`](../../evidence/week-04/01-cloudwatch-alarms-deleted.png) | CloudWatch Alarms = **`0`** (`No alarms`) |
| 4 | [`02-cloudwatch-dashboard-deleted.png`](../../evidence/week-04/02-cloudwatch-dashboard-deleted.png) | CloudWatch Custom Dashboards = **`0`** (`No dashboards`) |
| 5 | [`03-ec2-terminated.png`](../../evidence/week-04/03-ec2-terminated.png) | EC2 `i-040c2e3e987a68cac` (`m6i.large`) trạng thái **`Terminated`** |
| 6 | [`04-ebs-zero-volumes.png`](../../evidence/week-04/04-ebs-zero-volumes.png) | EBS Volumes = **`0`** & Snapshots = **`0`** |
| 7 | [`05-zero-network-interfaces.png`](../../evidence/week-04/05-zero-network-interfaces.png) | EC2 Network Interfaces (ENIs) = **`0`** tại `us-east-1` |
| 8 | [`06-sg-deleted.png`](../../evidence/week-04/06-sg-deleted.png) | Security Group `ebs-bench-ec2-sg` đã xóa — chỉ còn `default` |
| 9 | [`07-keypair-deleted.png`](../../evidence/week-04/07-keypair-deleted.png) | Key Pair `ebs-bench-key` đã xóa — chỉ còn `vockey` mặc định của Lab |
| 10 | [`08-s3-bucket-deleted.png`](../../evidence/week-04/08-s3-bucket-deleted.png) | S3 General purpose buckets = **`0`** (`No buckets`) |

![CloudWatch Alarms đã xóa sạch](../../evidence/week-04/01-cloudwatch-alarms-deleted.png)

![CloudWatch Custom Dashboards đã xóa sạch](../../evidence/week-04/02-cloudwatch-dashboard-deleted.png)

![EC2 instance Terminated](../../evidence/week-04/03-ec2-terminated.png)

![EBS Volumes 0](../../evidence/week-04/04-ebs-zero-volumes.png)

![Network Interfaces 0](../../evidence/week-04/05-zero-network-interfaces.png)

![Security Group dự án đã xóa](../../evidence/week-04/06-sg-deleted.png)

![Key Pair dự án đã xóa](../../evidence/week-04/07-keypair-deleted.png)

![S3 Bucket đã xóa sạch](../../evidence/week-04/08-s3-bucket-deleted.png)

[Quay lại mục lục báo cáo Tuần 4](README.md)
