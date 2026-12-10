# 6. Minh chứng Tuần 1

Toàn bộ 9 ảnh minh chứng được chụp toàn màn hình ngày **`10/12/2026`** từ AWS Academy Learner Lab và AWS Management Console, hiển thị đầy đủ **Account ID `3814-9211-7644`**, **Region `us-east-1`** và **thời gian trên thanh taskbar Windows**.

![Trạng thái AWS Learner Lab và ngân sách](../../evidence/week-01/01-learner-lab-status.png)

*Hình 2: Trạng thái AWS Academy Learner Lab (đèn AWS xanh) và mức ngân sách ban đầu `Used $0 of $50`.*

![AWS Console Home, Account ID và Region us-east-1](../../evidence/week-01/02-console-region-account.png)

*Hình 3: AWS Management Console tại `United States (N. Virginia)` (`us-east-1`), hiển thị rõ Account ID `3814-9211-7644`, tài khoản `voclabs/user5703900=24110322@student.hcmute.edu.vn` và chi phí `$0.00`.*

![Kiểm tra IAM LabRole và dry-run EBS trên CloudShell](../../evidence/week-01/03-cloudshell-iam-ebs-check.png)

*Hình 4: Kết quả CloudShell xác minh `LabRole`, `LabInstanceProfile` và `--dry-run` tạo EBS: `gp2`/`gp3` (`DryRunOperation`), `sc1 100 GiB` (`InvalidParameterValue` — tối thiểu 125 GiB) và `sc1 125 GiB` (`UnauthorizedOperation` — explicit deny từ `policy/Pvoclabs2`).*

![Default VPC](../../evidence/week-01/04-default-vpc.png)

*Hình 5: Kiểm tra Default VPC `vpc-090d788cb2d34a6d9` (`172.31.0.0/16`, `Available`) trong `us-east-1`.*

![Danh sách Subnet và Availability Zones](../../evidence/week-01/05-subnets-az.png)

*Hình 6: Chọn subnet `subnet-017d96af3474d80c0` (`172.31.80.0/20`) tại `use1-az2 (us-east-1a)`, liên kết `rtb-0c7966ae970ad43fc` (`Yes (public)`).*

![Route Table và Internet Gateway](../../evidence/week-01/06-route-table-igw.png)

*Hình 7: Main Route Table `rtb-0c7966ae970ad43fc` xác nhận tuyến `0.0.0.0/0` → `igw-06c855c0404e3780e` ở trạng thái `Active`.*

![Form tạo Security Group ebs-bench-ec2-sg](../../evidence/week-01/07-sg-create-form.png)

*Hình 8: Form cấu hình `ebs-bench-ec2-sg` trong `vpc-090d788cb2d34a6d9` với Inbound `SSH (TCP 22)` từ My IP `171.236.247.132/32` và 2 tags `Project`/`Owner`.*

![Security Group đã tạo và tab Tags](../../evidence/week-01/08-sg-created-tags.png)

*Hình 9: Security Group `sg-00d8a796e07cb789b` (`ebs-bench-ec2-sg`) đã tạo thành công, hiển thị rõ tab `Tags` đã lưu `Project=ebs-benchmark` và `Owner=tan-24110322`.*

![S3 Bucket lưu kết quả benchmark và tab Tags](../../evidence/week-01/09-s3-bucket-created-tags.png)

*Hình 10: S3 Bucket `ebs-benchmark-tan-24110322-381492117644` tại `us-east-1` hiển thị rõ ARN và mục `Tags` đã lưu `Project=ebs-benchmark`, `Owner=tan-24110322`.*

[Quay lại mục lục báo cáo Tuần 1](README.md)
