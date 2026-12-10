# Minh chứng Tuần 1

Toàn bộ 9 ảnh chụp màn hình thực tế ngày `10/12/2026` từ AWS Academy Learner Lab và AWS Management Console (`us-east-1`, Account ID `381492117644`):

| STT | Tên file | Nội dung ghi nhận | Trạng thái |
| --- | --- | --- | --- |
| 1 | [01-learner-lab-status.png](01-learner-lab-status.png) | AWS Academy Learner Lab đèn xanh, ngân sách `Used $0 of $50` | Hoàn tất |
| 2 | [02-console-region-account.png](02-console-region-account.png) | AWS Console Home tại `us-east-1`, Account ID `3814-9211-7644`, chi phí `$0.00` | Hoàn tất |
| 3 | [03-cloudshell-iam-ebs-check.png](03-cloudshell-iam-ebs-check.png) | CloudShell xác minh `LabRole`, `LabInstanceProfile` và `--dry-run` cho `gp2`, `gp3`, `sc1 100 GiB` (lỗi min 125 GiB), `sc1 125 GiB` (`Pvoclabs2` deny) | Hoàn tất |
| 4 | [04-default-vpc.png](04-default-vpc.png) | Default VPC `vpc-090d788cb2d34a6d9` (`172.31.0.0/16`, `Available`) | Hoàn tất |
| 5 | [05-subnets-az.png](05-subnets-az.png) | Subnet `subnet-017d96af3474d80c0` (`172.31.80.0/20`, `us-east-1a`, public) | Hoàn tất |
| 6 | [06-route-table-igw.png](06-route-table-igw.png) | Main Route Table `rtb-0c7966ae970ad43fc` có tuyến `0.0.0.0/0` → `igw-06c855c0404e3780e` (`Active`) | Hoàn tất |
| 7 | [07-sg-create-form.png](07-sg-create-form.png) | Form tạo `ebs-bench-ec2-sg` (Inbound `SSH 22` từ `171.236.247.132/32` + tags) | Hoàn tất |
| 8 | [08-sg-created-tags.png](08-sg-created-tags.png) | `sg-00d8a796e07cb789b` đã tạo thành công, hiển thị tab `Tags` (`Project=ebs-benchmark`, `Owner=tan-24110322`) | Hoàn tất |
| 9 | [09-s3-bucket-created-tags.png](09-s3-bucket-created-tags.png) | S3 Bucket `ebs-benchmark-tan-24110322-381492117644` tại `us-east-1`, hiển thị mục `Tags` (`Project=ebs-benchmark`, `Owner=tan-24110322`) | Hoàn tất |
