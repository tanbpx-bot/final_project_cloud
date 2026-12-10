# 5. Nhật ký công việc (Worklog)

**Sinh viên thực hiện:** Nguyễn Mai Nhựt Tân — MSSV: `24110322`  
**Tổng thời gian thực hiện Tuần 1:** `8,0 giờ` *(đạt yêu cầu tối thiểu ≥ 8 giờ/tuần)*

| STT | Công việc Tuần 1 | Thời lượng (giờ) | Minh chứng / Sản phẩm |
| --- | --- | --- | --- |
| 1 | Đọc yêu cầu đề tài, tìm hiểu quy chuẩn AWS Learner Lab và nghiên cứu đặc tả kỹ thuật EBS (`gp2`, `gp3`, `sc1`), cơ chế burst credit, RAID 0 (`mdadm`), giới hạn EBS-optimized trên EC2 `.large` và công cụ `fio` | 3,0 | [02-aws-learner-lab.md](02-aws-learner-lab.md), [03-architecture.md](03-architecture.md) |
| 2 | Thiết kế kiến trúc thí nghiệm trên `us-east-1a`, vẽ sơ đồ Mermaid và xây dựng ma trận kịch bản benchmark `fio` (Database / Log / Backup) | 1,5 | [03-architecture.md](03-architecture.md) |
| 3 | Thực hành trên AWS Learner Lab (`10/12/2026`): xác minh Account ID `381492117644`, `LabRole`/`LabInstanceProfile`, chạy `--dry-run` phát hiện giới hạn `sc1` (`≥ 125 GiB` & `Pvoclabs2` deny), kiểm tra Default VPC/Subnet/IGW, tạo SG `sg-00d8a796e07cb789b` và S3 Bucket `ebs-benchmark-tan-24110322-381492117644` gắn tag `Project`/`Owner`, chụp 9 ảnh minh chứng | 1,5 | [02-aws-learner-lab.md](02-aws-learner-lab.md), [04-aws-and-git-foundation.md](04-aws-and-git-foundation.md), ảnh `01`–`09` |
| 4 | Khởi tạo GitHub repository `final_project_cloud`, tổ chức cấu trúc thư mục, đối chiếu toàn bộ ID tài nguyên với 9 ảnh minh chứng và hoàn thiện, rà soát báo cáo Tuần 1 | 2,0 | [README.md](../../README.md), [06-evidence.md](06-evidence.md), [07-week-02-plan.md](07-week-02-plan.md) |
| | **Tổng cộng** | **8,0** | |

AI hỗ trợ: tra cứu đặc tả AWS EBS/EC2, gợi ý lệnh kiểm tra `--dry-run`, dựng cấu trúc repo, vẽ sơ đồ Mermaid, đối chiếu minh chứng và biên soạn báo cáo.

[Quay lại mục lục báo cáo Tuần 1](README.md)
