# Minh chứng Tuần 3

Toàn bộ 11 ảnh chụp màn hình thực tế trong 2 ngày `22/12/2026` và `23/12/2026` (`us-east-1`, Account ID `3814-9211-7644`):

| STT | Tên file | Nội dung ghi nhận | Ngày chụp |
| --- | --- | --- | --- |
| 1 | [01-sg-no-inbound-ssh-removed.png](01-sg-no-inbound-ssh-removed.png) | Security Group `sg-00d8a796e07cb789b` gỡ sạch SSH 22 (`0 Permission entries`) | `22/12/2026` |
| 2 | [02-session-manager-zero-inbound-1.png](02-session-manager-zero-inbound-1.png) | Kết nối EC2 qua Session Manager khi SG có 0 cổng Inbound | `22/12/2026` |
| 3 | [02-session-manager-zero-inbound-2.png](02-session-manager-zero-inbound-2.png) | Đồng bộ repo `0a79a78` và xác minh `LabRole` trong Session Manager | `22/12/2026` |
| 4 | [03-ebs-encrypted-volume-attached.png](03-ebs-encrypted-volume-attached.png) | Volume `vol-0c8fb318f76a0ca81` (`gp3 50 GiB`) hiển thị `Encryption: Encrypted`, KMS `aws/ebs` | `22/12/2026` |
| 5 | [04-fio-gp3-encrypted-results.png](04-fio-gp3-encrypted-results.png) | `Parsed 36 benchmark runs`, đối chiếu `gp3_50g_default` vs `gp3_50g_encrypted` (`~0%` overhead) & upload S3 | `22/12/2026` |
| 6 | [05-week3-batch2-cleanup-ec2-stopped.png](05-week3-batch2-cleanup-ec2-stopped.png) | EC2 `i-040c2e3e987a68cac` trạng thái `Stopped` sau Đợt 2 | `22/12/2026` |
| 7 | [06-cloudwatch-alarms-initial-ok.png](06-cloudwatch-alarms-initial-ok.png) | 2 CloudWatch Alarms (`BurstBalance < 20`) ở trạng thái `OK` trước thử nghiệm | `23/12/2026` |
| 8 | [07-cloudwatch-alarms-triggered.png](07-cloudwatch-alarms-triggered.png) | Cả 2 Alarm chuyển đỏ `In alarm` (`07:44:25 UTC` cho 20G; `07:46:35 UTC` cho 100G) | `23/12/2026` |
| 9 | [08-cloudwatch-dashboard-burst-exhaustion.png](08-cloudwatch-dashboard-burst-exhaustion.png) | CloudWatch Dashboard `ebs-benchmark-monitoring`: `BurstBalance` `100% → 0%`, `VolumeReadOps` rơi về 2 bậc baseline | `23/12/2026` |
| 10 | [09-fio-gp2-burst-exhaustion-terminal.png](09-fio-gp2-burst-exhaustion-terminal.png) | Terminal tổng kết 228 điểm đo: `3,099` → `99,3 IOPS` (`20G`) vs `299,0 IOPS` (`100G`) | `23/12/2026` |
| 11 | [10-week3-batch3-cleanup-volumes-deleted.png](10-week3-batch3-cleanup-volumes-deleted.png) | `EC2 → Volumes` chỉ còn duy nhất 1 ổ root `8 GiB` (`vol-07c835bfa290b29e9`) | `23/12/2026` |
