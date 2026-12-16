# Minh chứng Tuần 2

Toàn bộ 18 ảnh chụp màn hình thực tế ngày `16/12/2026` từ AWS Management Console, CloudShell và AWS Systems Manager Session Manager (`us-east-1`, Account ID `381492117644`):

| STT | Tên file | Nội dung ghi nhận | Trạng thái |
| --- | --- | --- | --- |
| 1 | [01-week2-dryrun-hdd-ec2-check.png](01-week2-dryrun-hdd-ec2-check.png) | CloudShell `--dry-run`: `standard 50 GiB` được phép, `st1 125 GiB` bị `Pvoclabs2` chặn, `m6i.large`/`m5.large`/`c5.large` khả dụng tại `us-east-1a` | Hoàn tất |
| 2 | [02-week2-dryrun-gp3-scp-limit.png](02-week2-dryrun-gp3-scp-limit.png) | CloudShell `--dry-run`: `gp3 3000/125` được phép; các mức custom IOPS/Throughput bị SCP `p-ccsqu1m4` chặn (`explicit deny`) | Hoàn tất |
| 3 | [03-ec2-running-instance.png](03-ec2-running-instance.png) | EC2 `i-040c2e3e987a68cac` (`m6i.large`, `us-east-1a`, `LabRole`) ở trạng thái `Running` | Hoàn tất |
| 4 | [04-ec2-tags.png](04-ec2-tags.png) | Tab `Tags` của EC2 `i-040c2e3e987a68cac` (`Name`, `Project=ebs-benchmark`, `Owner=tan-24110322`) | Hoàn tất |
| 5 | [05-ec2-ssh-tools-installed-1.png](05-ec2-ssh-tools-installed-1.png) | Kết nối Session Manager vào EC2 và cài đặt `git` | Hoàn tất |
| 6 | [05-ec2-ssh-tools-installed-2.png](05-ec2-ssh-tools-installed-2.png) | Xác minh `aws sts get-caller-identity` dùng `LabRole` (`381492117644`) trong EC2 | Hoàn tất |
| 7 | [06-ebs-gp2-volumes-attached.png](06-ebs-gp2-volumes-attached.png) | Hai volume `gp2` `20 GiB` (`vol-067835ea784fb991d`) và `100 GiB` (`vol-05527dd27fc0ca7d8`) `In-use` | Hoàn tất |
| 8 | [07-fio-gp2-results-1.png](07-fio-gp2-results-1.png) | Kết quả chạy `fio` cho `gp2_20g` (`/dev/nvme1n1`) | Hoàn tất |
| 9 | [07-fio-gp2-results-2.png](07-fio-gp2-results-2.png) | Kết quả chạy `fio` cho `gp2_100g` (`/dev/nvme2n1`) và danh sách file JSON | Hoàn tất |
| 10 | [08-ebs-gp3-standard-attached.png](08-ebs-gp3-standard-attached.png) | Hai volume `gp3 50 GiB` (`vol-045ee3cec79490eb9`) và `standard 40 GiB` (`vol-02447075f068c763e`) `In-use` | Hoàn tất |
| 11 | [09-fio-gp3-standard-results-1.png](09-fio-gp3-standard-results-1.png) | Kết quả chạy `fio` cho `gp3_50g_default` (`/dev/nvme1n1`) | Hoàn tất |
| 12 | [09-fio-gp3-standard-results-2.png](09-fio-gp3-standard-results-2.png) | Kết quả chạy `fio` cho `standard_40g` (`/dev/nvme2n1` — HDD thay thế `sc1`) | Hoàn tất |
| 13 | [10-raid0-mdadm-created-1.png](10-raid0-mdadm-created-1.png) | Khởi tạo RAID 0 `/dev/md0` (`99.94 GiB`, chunk `256K`) từ 2 ổ `gp3 50 GiB` | Hoàn tất |
| 14 | [10-raid0-mdadm-created-2.png](10-raid0-mdadm-created-2.png) | Xác nhận `/proc/mdstat`, `mdadm --detail /dev/md0` và `lsblk` | Hoàn tất |
| 15 | [11-fio-raid0-results.png](11-fio-raid0-results.png) | Kết quả chạy `fio` cho `raid0_2x_gp3_50g` (`~5,994 IOPS`, `~250.3 MiB/s`) | Hoàn tất |
| 16 | [12-s3-results-uploaded.png](12-s3-results-uploaded.png) | S3 Bucket `ebs-benchmark-tan-24110322-381492117644/week-02/` chứa `results/` và `results_week02.tar.gz` | Hoàn tất |
| 17 | [13-ebs-test-volumes-deleted.png](13-ebs-test-volumes-deleted.png) | Màn hình `EC2 → Volumes` chỉ còn 1 ổ root `8 GiB` (`vol-07c835bfa290b29e9`), toàn bộ ổ test đã xóa sạch | Hoàn tất |
| 18 | [14-ec2-stopped.png](14-ec2-stopped.png) | Xác nhận dừng EC2 `i-040c2e3e987a68cac` (`Successfully initiated stopping`) cuối buổi | Hoàn tất |
