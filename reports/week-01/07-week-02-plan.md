# 7. Kế hoạch Tuần 2

Trong Tuần 2 (triển khai chức năng lõi và kiểm thử từng thành phần), sinh viên dự kiến thực hiện các hạng mục sau:

1. **Khởi chạy và chuẩn bị môi trường EC2 benchmark:**
   - Khởi chạy 1 EC2 instance loại `m6i.large` (hoặc `m5.large`) tại subnet `subnet-017d96af3474d80c0` (`us-east-1a`), gắn `LabInstanceProfile`, Security Group `sg-00d8a796e07cb789b` (`ebs-bench-ec2-sg`, cập nhật My IP `/32` nếu IP thay đổi) và tag `Project=ebs-benchmark`, `Owner=tan-24110322`.
   - Cài đặt bộ công cụ đo và quản trị ổ đĩa: `fio`, `mdadm`, `nvme-cli`, `jq`, `sysstat` (`iostat`).
2. **Xây dựng script benchmark `fio` chuẩn hóa (`scripts/`):**
   - Viết script chạy chuẩn hóa 3 nhóm workload (Database random 4K/8K, Log sequential 128K, Backup sequential 1M), dùng `--direct=1 --ioengine=libaio` và xuất kết quả JSON/CSV đồng nhất.
   - Viết script thiết lập/gỡ mảng RAID 0 (2 volumes) bằng `mdadm`.
3. **Thực hiện đo từng cấu hình EBS và lưu kết quả (`results/`):**
   - Đo `gp2` ở hai mức dung lượng (`20 GiB` vs `100 GiB`) để chứng minh tác động của dung lượng và burst credit.
   - Đo `gp3` mặc định (`3,000 IOPS` / `125 MiB/s`) và `gp3` custom IOPS/throughput (`6,000 IOPS` / `250 MiB/s`).
   - Đo RAID 0 ghép 2 volume (`2 × gp3 50 GiB` default) và đối chiếu trực tiếp với 1 volume `gp3` custom đơn lẻ.
   - Đối với `sc1`: giữ phần phân tích đối chiếu theo đặc tả AWS do đã xác minh chính sách `Pvoclabs2` trên Learner Lab chặn tạo `sc1` ở Tuần 1 (và trao đổi xác nhận lại với GVHD tại buổi đánh giá Tuần 1).
4. **Dọn dẹp sau phiên đo và cập nhật báo cáo Tuần 2:**
   - Detach và **xóa toàn bộ EBS test volumes** ngay sau khi hoàn tất phiên đo, stop EC2 để tiết kiệm ngân sách Learner Lab.
   - Đẩy dữ liệu đo lên S3 Bucket `ebs-benchmark-tan-24110322-381492117644` và tổng hợp báo cáo + ảnh minh chứng Tuần 2 lên GitHub.

[Quay lại mục lục báo cáo Tuần 1](README.md)
