# 6. Minh chứng Tuần 2

Toàn bộ 18 ảnh minh chứng được chụp toàn màn hình ngày **`16/12/2026`** từ AWS Management Console, CloudShell và AWS Systems Manager Session Manager (`us-east-1`, Account ID `3814-9211-7644`, đồng hồ taskbar Windows đầy đủ).

![Kiểm tra dry-run standard, st1 và EC2 .large](../../evidence/week-02/01-week2-dryrun-hdd-ec2-check.png)

*Hình 1: Kiểm tra `--dry-run` trên CloudShell: `standard 50 GiB` được phép (`DryRunOperation`), `st1 125 GiB` bị `policy/Pvoclabs2` chặn, và `m6i.large` / `m5.large` / `c5.large` khả dụng tại `us-east-1a`.*

![Kiểm tra giới hạn SCP cho gp3 custom](../../evidence/week-02/02-week2-dryrun-gp3-scp-limit.png)

*Hình 2: Kiểm tra ngưỡng `gp3`: mức mặc định `3000 IOPS / 125 MiB/s` được phép (`DryRunOperation`), còn các mức custom (`4000/6000 IOPS`, `200/250 MiB/s`) bị SCP `p-ccsqu1m4` chặn (`explicit deny`).*

![EC2 m6i.large Running](../../evidence/week-02/03-ec2-running-instance.png)

*Hình 3: EC2 `i-040c2e3e987a68cac` (`ebs-benchmark-ec2`, loại `m6i.large`, `us-east-1a`, gắn IAM role `LabRole`) ở trạng thái `Running`.*

![EC2 Tags](../../evidence/week-02/04-ec2-tags.png)

*Hình 4: Tab `Tags` của EC2 `i-040c2e3e987a68cac` xác nhận đầy đủ `Name=ebs-benchmark-ec2`, `Project=ebs-benchmark`, `Owner=tan-24110322`.*

![Kết nối Session Manager và cài git (phần 1)](../../evidence/week-02/05-ec2-ssh-tools-installed-1.png)

*Hình 5a: Kết nối vào EC2 `i-040c2e3e987a68cac` qua AWS Systems Manager Session Manager và cài đặt `git`.*

![Xác minh IAM LabRole trên EC2 (phần 2)](../../evidence/week-02/05-ec2-ssh-tools-installed-2.png)

*Hình 5b: Xác minh danh tính `arn:aws:sts::381492117644:assumed-role/LabRole/i-040c2e3e987a68cac` bên trong EC2.*

![2 volume gp2 đang gắn vào EC2](../../evidence/week-02/06-ebs-gp2-volumes-attached.png)

*Hình 6: Hai volume `ebs-bench-gp2-20g` (`vol-067835ea784fb991d`, `20 GiB`) và `ebs-bench-gp2-100g` (`vol-05527dd27fc0ca7d8`, `100 GiB`) ở trạng thái `In-use` tại `us-east-1a`.*

![Kết quả fio cho gp2_20g](../../evidence/week-02/07-fio-gp2-results-1.png)

*Hình 7a: Kết quả chạy `run_benchmark.sh` cho `gp2_20g` (`/dev/nvme1n1`): đạt `~2,996 IOPS` và `~128 MiB/s` trong vùng burst.*

![Kết quả fio cho gp2_100g](../../evidence/week-02/07-fio-gp2-results-2.png)

*Hình 7b: Kết quả chạy `run_benchmark.sh` cho `gp2_100g` (`/dev/nvme2n1`) và danh sách 14 file JSON đã lưu trong `results/raw/`.*

![Volume gp3 và standard HDD đang gắn](../../evidence/week-02/08-ebs-gp3-standard-attached.png)

*Hình 8: Hai volume `ebs-bench-gp3-50g-default` (`vol-045ee3cec79490eb9`, `50 GiB`) và `ebs-bench-standard-40g` (`vol-02447075f068c763e`, `40 GiB` Magnetic HDD) ở trạng thái `In-use` tại `us-east-1a`.*

![Kết quả fio cho gp3_50g_default](../../evidence/week-02/09-fio-gp3-standard-results-1.png)

*Hình 9a: Kết quả đo `gp3_50g_default` (`/dev/nvme1n1`): `~2,996 IOPS` và `~125.1 MiB/s`.*

![Kết quả fio cho standard_40g](../../evidence/week-02/09-fio-gp3-standard-results-2.png)

*Hình 9b: Kết quả đo `standard_40g` (`/dev/nvme2n1`, HDD thay thế `sc1`): random 4K/8K `~196 IOPS` (`~638 ms`), sequential 128K/1M `~90 MiB/s`.*

![Khởi tạo RAID 0 bằng mdadm (phần 1)](../../evidence/week-02/10-raid0-mdadm-created-1.png)

*Hình 10a: Thực thi `setup_raid0.sh create` ghép 2 ổ `gp3 50 GiB` (`/dev/nvme1n1`, `/dev/nvme2n1`) thành `/dev/md0` (`raid0`, `99.94 GiB`, `Chunk Size: 256K`).*

![Chi tiết mảng RAID 0 và lsblk (phần 2)](../../evidence/week-02/10-raid0-mdadm-created-2.png)

*Hình 10b: Xác nhận `/proc/mdstat`, `mdadm --detail /dev/md0` (`Active Devices: 2`) và `lsblk` hiển thị `md0 99.9G raid0`.*

![Kết quả fio cho RAID 0](../../evidence/week-02/11-fio-raid0-results.png)

*Hình 11: Kết quả đo `raid0_2x_gp3_50g` (`/dev/md0`): đạt `5,994 IOPS` (`~21.2 ms`) và `250.3 MiB/s` — gấp đôi tuyến tính so với 1 volume `gp3`.*

![Kết quả đã đồng bộ lên S3](../../evidence/week-02/12-s3-results-uploaded.png)

*Hình 12: S3 Bucket `ebs-benchmark-tan-24110322-381492117644/week-02/` chứa thư mục `results/` và gói `results_week02.tar.gz`.*

![Đã xóa sạch toàn bộ EBS test volumes](../../evidence/week-02/13-ebs-test-volumes-deleted.png)

*Hình 13: Màn hình `EC2 → Volumes` sau phiên đo chỉ còn duy nhất 1 ổ root `8 GiB` (`vol-07c835bfa290b29e9`), toàn bộ test volumes đã xóa sạch.*

![Dừng EC2 cuối buổi](../../evidence/week-02/14-ec2-stopped.png)

*Hình 14: Xác nhận thực hiện dừng EC2 `i-040c2e3e987a68cac` (`Successfully initiated stopping`) cuối buổi làm việc để tiết kiệm ngân sách.*

[Quay lại mục lục báo cáo Tuần 2](README.md)
