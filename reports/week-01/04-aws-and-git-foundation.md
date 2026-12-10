# 4. Nền tảng AWS và Git đã chuẩn bị

| Hạng mục | Kết quả ghi nhận thực tế (`10/12/2026`) |
| --- | --- |
| Region & Account ID | `us-east-1` (`US East — N. Virginia`) — Account ID: `381492117644` |
| IAM Role có sẵn | `arn:aws:iam::381492117644:role/LabRole` và `arn:aws:iam::381492117644:instance-profile/LabInstanceProfile` (không tạo IAM mới) |
| VPC mặc định | Tái sử dụng Default VPC `vpc-090d788cb2d34a6d9` (`172.31.0.0/16`, trạng thái `Available`) |
| Subnet & Availability Zone | Chọn subnet `subnet-017d96af3474d80c0` thuộc `use1-az2 (us-east-1a)`, CIDR `172.31.80.0/20`, `Internet access: Yes (public)` — dùng chung AZ cho cả EC2 và EBS volumes ở Tuần 2 |
| Route ra Internet | Main route table `rtb-0c7966ae970ad43fc` có route `0.0.0.0/0` → `igw-06c855c0404e3780e` trạng thái `Active` |
| Security Group `ebs-bench-ec2-sg` | ID: `sg-00d8a796e07cb789b` (trong `vpc-090d788cb2d34a6d9`). Inbound: `SSH (TCP 22)` chỉ từ IP máy sinh viên `171.236.247.132/32`. Outbound: `All traffic` → `0.0.0.0/0` |
| S3 Bucket lưu kết quả đo | Tên: `ebs-benchmark-tan-24110322-381492117644` (`arn:aws:s3:::ebs-benchmark-tan-24110322-381492117644`), Region `us-east-1`, bật **Block all public access** |
| Resource Tags | Đã gắn và xác minh trên tab Tags sau khi tạo: `Project=ebs-benchmark`, `Owner=tan-24110322` cho cả Security Group `sg-00d8a796e07cb789b` và S3 Bucket `ebs-benchmark-tan-24110322-381492117644` |
| Git & GitHub | Repository `https://github.com/tanbpx-bot/final_project_cloud`, nhánh mặc định `main`, `.gitignore` chặn commit khóa `.pem`/`.key` và credentials |

[Quay lại mục lục báo cáo Tuần 1](README.md)
