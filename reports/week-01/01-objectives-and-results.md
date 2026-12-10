# 1. Mục tiêu và kết quả Tuần 1

## Mục tiêu Tuần 1
- Kiểm tra môi trường AWS Academy Learner Lab (Region `us-east-1`, Account ID, ngân sách, quyền `LabRole` / `LabInstanceProfile` và giới hạn tạo các loại EBS `gp2`, `gp3`, `sc1`).
- Nghiên cứu lý thuyết về Amazon EBS (`gp2`, `gp3`, `sc1`), RAID 0 (`mdadm`), giới hạn băng thông EBS-optimized trên EC2 và công cụ benchmark `fio`.
- Thiết kế kiến trúc thí nghiệm, vẽ sơ đồ kiến trúc (Mermaid) và chốt ma trận kịch bản benchmark chuẩn hóa cho Tuần 2.
- Chuẩn bị nền tảng hạ tầng AWS miễn phí (kiểm tra Default VPC/Subnet/IGW, tạo Security Group `ebs-bench-ec2-sg`, tạo S3 bucket lưu kết quả đo, gắn đầy đủ tag `Project`/`Owner`) và khởi tạo GitHub repository.

## Phạm vi hoàn thành Tuần 1
- Đã kiểm tra và xác thực môi trường AWS Academy Learner Lab ngày `10/12/2026` tại Region `us-east-1`, Account ID `381492117644`, ngân sách tiêu thụ **`Used $0 of $50`**.
- Đã xác minh quyền sử dụng `LabRole` và `LabInstanceProfile` có sẵn (không tạo IAM user/role mới) và kiểm tra `--dry-run` tạo các loại EBS: `gp2`/`gp3` được phép (`DryRunOperation`), còn **`sc1` không thể tạo trên Learner Lab** (mức `100 GiB` bị AWS từ chối do tối thiểu `125 GiB`; mức `125 GiB` bị chính sách `arn:aws:iam::381492117644:policy/Pvoclabs2` chặn `explicit deny`).
- Đã hoàn thành tài liệu tìm hiểu dịch vụ, sơ đồ kiến trúc Mermaid và ma trận benchmark `fio` (Database / Log / Backup).
- Đã kiểm tra nền tảng mạng Default VPC (`vpc-090d788cb2d34a6d9`, subnet `subnet-017d96af3474d80c0` tại `us-east-1a`, route ra `igw-06c855c0404e3780e`), tạo Security Group `sg-00d8a796e07cb789b` (`ebs-bench-ec2-sg`) và S3 Bucket `ebs-benchmark-tan-24110322-381492117644` có gắn đầy đủ tag `Project=ebs-benchmark`, `Owner=tan-24110322` (kèm ảnh chụp tab Tags sau khi tạo).
- Đã thu thập đầy đủ **9 ảnh minh chứng toàn màn hình** (hiển thị Account ID, Region và thời gian thực tế) và tổ chức cấu trúc repository `final_project_cloud`.
- **Chưa thực hiện trong Tuần 1 (triển khai ở Tuần 2):** Khởi chạy EC2 `.large`, tạo/gắn các EBS volume đo thật bằng `fio`, dựng mảng RAID 0 (`mdadm`) và thu thập số liệu hiệu năng.

[Quay lại mục lục báo cáo Tuần 1](README.md)
