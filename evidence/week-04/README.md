# Minh chứng Tuần 4

Toàn bộ `10` ảnh chụp màn hình thực tế (`30/12/2026` – `31/12/2026`) và video demo nghiệm thu (`us-east-1`, Account ID `3814-9211-7644`):

## 1. Video demo & Slide thuyết trình

- **Video demo (`06 phút 08 giây`, đạt chuẩn `≤ 10 phút`):** [Xem video demo Benchmarking EBS trên AWS Learner Lab (Google Drive)](https://drive.google.com/drive/folders/1XH9HMl9fkt3_mIiwIXRkyQPv2p2Q2a4A?usp=sharing)
- **Slide thuyết trình (`10 trang`):** [Slide-Report.pdf](../../reports/week-04/Slide-Report.pdf)
- Nội dung trình diễn: kiến trúc & cấu trúc repository, Security Group `0 Inbound rules` (Zero SSH), kết nối thực tế EC2 `i-040c2e3e987a68cac` qua Session Manager (`LabRole`), chạy CLI tự động hóa `infra/ebs_lifecycle.py list`, đối chiếu `42` file JSON thô (`36` lượt `fio`), chuỗi thời gian xả burst `gp2`, CloudWatch Dashboard `ebs-benchmark-monitoring` & 2 Alarms, S3 Bucket sao lưu, lướt trọn bộ `7` biểu đồ PNG (`01`–`07`) và tổng kết chi phí / khuyến nghị workload.

## 2. Chi phí AWS (chụp ngày `30/12/2026`)

- **Mức credit trên AWS Academy Learner Lab:** [learner-lab-credit-usage.png](learner-lab-credit-usage.png) — hiển thị **`Used $1.4 of $50`** (`2,8%` ngân sách sau toàn bộ 3 tuần thực nghiệm nhờ xóa volume test và Stop EC2 cuối mỗi phiên).
- **Tổng quan Cost and Usage trên AWS Console Home:** [cost-and-usage-summary.png](cost-and-usage-summary.png) — hiển thị **`Current month: $1.41`** (`Dec 26`, phân bổ gồm `CloudWatch`, `EC2 - Compute`, `EC2 - Other`, `Virtual Private Cloud`, `S3`; mục `Forecasted month end: Data unavailable`).
- *Lưu ý đối chiếu:* Mức credit Learner Lab (`$1.4`) và số liệu Cost and Usage tháng hiện tại (`$1.41`) là hai chỉ số thống kê độc lập phản ánh cùng quá trình sử dụng trong tháng `12/2026`, **không cộng gộp hai giá trị này**.

## 3. Dọn dẹp 100% tài nguyên AWS Learner Lab (chụp ngày `31/12/2026`)

Toàn bộ tài nguyên do dự án tạo ra đã được xóa sạch theo đúng thứ tự phụ thuộc (giữ nguyên các tài nguyên mặc định của AWS Learner Lab gồm Default VPC/Subnet/IGW/Route Table, `default` SG, `vockey` và `LabRole`):

| STT | Tên file | Tài nguyên đã dọn sạch / Trạng thái xác nhận | Ngày chụp |
| --- | --- | --- | --- |
| 1 | [01-cloudwatch-alarms-deleted.png](01-cloudwatch-alarms-deleted.png) | CloudWatch Alarms = **`0`** (đã xóa `ebs-bench-gp2-20g-burst-low` & `ebs-bench-gp2-100g-burst-low`) | `31/12/2026` |
| 2 | [02-cloudwatch-dashboard-deleted.png](02-cloudwatch-dashboard-deleted.png) | CloudWatch Custom Dashboards = **`0`** (đã xóa `ebs-benchmark-monitoring`) | `31/12/2026` |
| 3 | [03-ec2-terminated.png](03-ec2-terminated.png) | EC2 `i-040c2e3e987a68cac` (`ebs-benchmark-ec2`, `m6i.large`) ở trạng thái **`Terminated`** (`0` running/stopped) | `31/12/2026` |
| 4 | [04-ebs-zero-volumes.png](04-ebs-zero-volumes.png) | EBS Volumes = **`0`** & Snapshots = **`0`** (ổ root `8 GiB` `vol-07c835bfa290b29e9` đã tự xóa cùng EC2) | `31/12/2026` |
| 5 | [05-zero-network-interfaces.png](05-zero-network-interfaces.png) | EC2 Network Interfaces (ENIs) = **`0`** tại `us-east-1` | `31/12/2026` |
| 6 | [06-sg-deleted.png](06-sg-deleted.png) | Security Group `ebs-bench-ec2-sg` (`sg-00d8a796e07cb789b`) đã xóa — chỉ còn `default` (`sg-02f2bf46dad0a25c6`) | `31/12/2026` |
| 7 | [07-keypair-deleted.png](07-keypair-deleted.png) | Key Pair `ebs-bench-key` đã xóa — chỉ còn `vockey` mặc định của Learner Lab | `31/12/2026` |
| 8 | [08-s3-bucket-deleted.png](08-s3-bucket-deleted.png) | S3 General purpose buckets = **`0`** (đã làm trống và xóa `ebs-benchmark-tan-24110322-381492117644`) | `31/12/2026` |
