# 2. Kiểm tra môi trường AWS Learner Lab

## Thông tin phiên Learner Lab
- **Region sử dụng:** `us-east-1` (US East — N. Virginia)
- **Account ID:** `381492117644` (`3814-9211-7644`)
- **Federated Identity:** `arn:aws:sts::381492117644:assumed-role/voclabs/user5703900=24110322@student.hcmute.edu.vn`
- **Ngân sách hiển thị:** `Used $0 of $50` (Console Cost and Usage: `$0.00`)

## Kiểm tra IAM (`LabRole` / `LabInstanceProfile`)
- Tuân thủ quy định Learner Lab: **không tạo mới IAM user hoặc IAM role**, tái sử dụng role và instance profile có sẵn.
- Kết quả xác minh bằng AWS CloudShell (`aws sts get-caller-identity`, `aws iam get-role`, `aws iam get-instance-profile`):
  - **`LabRole` ARN:** `arn:aws:iam::381492117644:role/LabRole`
  - **`LabInstanceProfile` ARN:** `arn:aws:iam::381492117644:instance-profile/LabInstanceProfile`

## Kiểm tra quyền và giới hạn tạo EBS Volume (`--dry-run`)

Theo tài liệu chính thức của AWS, loại **Cold HDD (`sc1`) có dung lượng tối thiểu là `125 GiB`**, trong khi yêu cầu đề tài giới hạn `≤ 100 GB`/volume. Sinh viên đã chạy 4 lệnh kiểm tra `--dry-run` (không tạo tài nguyên thật, chi phí `$0`) trong CloudShell tại `us-east-1a` để xác minh cả giới hạn kỹ thuật của AWS lẫn chính sách IAM của Learner Lab:

| Loại EBS | Lệnh kiểm tra (`--dry-run`) | Kết quả thực tế trên AWS Learner Lab | Kết luận |
| --- | --- | --- | --- |
| `gp2` | `--volume-type gp2 --size 20 --dry-run` | `DryRunOperation`: *Request would have succeeded, but DryRun flag is set.* | **Được phép** |
| `gp3` | `--volume-type gp3 --size 20 --iops 3000 --throughput 125 --dry-run` | `DryRunOperation`: *Request would have succeeded, but DryRun flag is set.* | **Được phép** |
| `sc1` (100 GiB) | `--volume-type sc1 --size 100 --dry-run` | `InvalidParameterValue`: *The volume size is invalid for sc1 volumes: 100 GiB. sc1 volumes must be at least 125 GiB in size.* | **Bị AWS từ chối** (dưới ngưỡng tối thiểu 125 GiB) |
| `sc1` (125 GiB) | `--volume-type sc1 --size 125 --dry-run` | `UnauthorizedOperation`: *explicit deny in an identity-based policy: `arn:aws:iam::381492117644:policy/Pvoclabs2`* | **Bị Learner Lab chặn cứng** |

> **Kết luận về `sc1` báo cáo GVHD:** Hai kết quả trên chứng minh thực nghiệm rằng **không thể tạo bất kỳ volume `sc1` nào trong môi trường AWS Academy Learner Lab** (dưới `125 GiB` bị AWS API từ chối; từ `125 GiB` trở lên bị policy `Pvoclabs2` của Learner Lab chặn `explicit deny`). Vì vậy ở Tuần 2–3, sinh viên đề xuất đo thực nghiệm đầy đủ trên **`gp2` (nhiều mức dung lượng để thấy ảnh hưởng size & burst credit)**, **`gp3` (mặc định và custom IOPS/throughput)**, và **RAID 0 (2 volumes)**, đồng thời bổ sung phần **đối chiếu lý thuyết theo đặc tả chính thức của AWS cho `sc1`** trong bảng khuyến nghị workload Backup/Archive.

[Quay lại mục lục báo cáo Tuần 1](README.md)
