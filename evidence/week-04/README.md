# Minh chứng Tuần 4

Toàn bộ ảnh chụp màn hình và minh chứng nghiệm thu Tuần 4 (`us-east-1`, Account ID `3814-9211-7644`):

## Video demo nghiệm thu

- **Video demo (`06 phút 08 giây`, đạt chuẩn `≤ 10 phút`):** [Xem video demo Benchmarking EBS trên AWS Learner Lab (Google Drive)](https://drive.google.com/drive/folders/1XH9HMl9fkt3_mIiwIXRkyQPv2p2Q2a4A?usp=sharing)
- Nội dung trình diễn: kiến trúc & cấu trúc repository, Security Group `0 Inbound rules` (Zero SSH), kết nối thực tế EC2 `i-040c2e3e987a68cac` qua Session Manager (`LabRole`), chạy CLI tự động hóa `infra/ebs_lifecycle.py list`, đối chiếu `42` file JSON thô (`36` lượt `fio`), chuỗi thời gian xả burst `gp2`, CloudWatch Dashboard `ebs-benchmark-monitoring` & 2 Alarms, S3 Bucket sao lưu, lướt trọn bộ `7` biểu đồ PNG (`01`–`07`) và tổng kết chi phí / khuyến nghị workload.

## Chi phí AWS (chụp ngày `30/12/2026`)

- **Mức credit trên AWS Academy Learner Lab:** [learner-lab-credit-usage.png](learner-lab-credit-usage.png) — hiển thị **`Used $1.4 of $50`** (`2,8%` ngân sách được cấp sau 3 tuần thực nghiệm nhờ luôn xóa volume test và Stop EC2 cuối mỗi phiên).
- **Tổng quan Cost and Usage trên AWS Console Home:** [cost-and-usage-summary.png](cost-and-usage-summary.png) — hiển thị **`Current month: $1.41`** (`Dec 26`, phân bổ gồm `CloudWatch`, `EC2 - Compute`, `EC2 - Other`, `Virtual Private Cloud`, `S3`; mục `Forecasted month end: Data unavailable`).
- *Lưu ý đối chiếu:* Mức credit Learner Lab (`$1.4`) và số liệu Cost and Usage tháng hiện tại (`$1.41`) là hai chỉ số thống kê độc lập phản ánh cùng quá trình sử dụng trong tháng `12/2026`, **không cộng gộp hai giá trị này**.

## Dọn dẹp 100% tài nguyên AWS

*(Sẽ bổ sung bộ ảnh xác nhận xóa sạch CloudWatch Dashboard/Alarms, Terminate EC2, `0` EBS Volumes, `0` ENIs, xóa SG, Key Pair và S3 Bucket ở đợt dọn dẹp tiếp theo sau khi đã hoàn tất quay video demo.)*
