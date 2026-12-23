# 6. Minh chứng Tuần 3

Toàn bộ 11 ảnh minh chứng được chụp toàn màn hình trong 2 ngày **`22/12/2026`** (Đợt 2: Bảo mật & Mã hóa EBS) và **`23/12/2026`** (Đợt 3: CloudWatch & Xả cạn Burst Credit `gp2`), hiển thị đầy đủ Account ID `3814-9211-7644`, Region `us-east-1` và đồng hồ taskbar Windows.

## 6.1 Bảo mật Zero SSH Inbound & Kiểm chứng mã hóa KMS (`22/12/2026`)

![Security Group gỡ bỏ hoàn toàn Inbound SSH 22](../../evidence/week-03/01-sg-no-inbound-ssh-removed.png)

*Hình 6: Security Group `sg-00d8a796e07cb789b` (`ebs-bench-ec2-sg`) sau khi xóa sạch SSH 22 — hiển thị `Inbound rules count: 0 Permission entries`.*

![Kết nối Session Manager khi SG đóng 0 cổng Inbound (phần 1)](../../evidence/week-03/02-session-manager-zero-inbound-1.png)

*Hình 7a: Kết nối thành công vào EC2 `i-040c2e3e987a68cac` qua AWS Systems Manager Session Manager khi không mở cổng Inbound.*

![Đồng bộ repo và xác minh LabRole qua Session Manager (phần 2)](../../evidence/week-03/02-session-manager-zero-inbound-2.png)

*Hình 7b: Đồng bộ sạch commit `0a79a78` và xác minh `LabRole` (`Account 381492117644`) trong Session Manager.*

![Volume gp3 50 GiB bật mã hóa KMS aws/ebs](../../evidence/week-03/03-ebs-encrypted-volume-attached.png)

*Hình 8: Volume `vol-0c8fb318f76a0ca81` (`ebs-bench-gp3-50g-encrypted`, `gp3 50 GiB`, `In-use`) hiển thị rõ `Encryption: Encrypted`, KMS key alias `aws/ebs` (`4a1ede4b-a11e-4976-b28c-8efbbc3ca11f`).*

![Kết quả fio gp3_50g_encrypted đối chiếu gp3_50g_default](../../evidence/week-03/04-fio-gp3-encrypted-results.png)

*Hình 9: Tổng hợp `Parsed 36 benchmark runs`, bảng so sánh trực tiếp `gp3_50g_default` vs `gp3_50g_encrypted` (`~0%` overhead) và upload lên S3 `week-03/`.*

![Dọn dẹp và Stop EC2 sau Đợt 2](../../evidence/week-03/05-week3-batch2-cleanup-ec2-stopped.png)

*Hình 10: EC2 `i-040c2e3e987a68cac` ở trạng thái `Stopped` sau khi đã xóa sạch volume mã hóa cuối Đợt 2.*

## 6.2 Giám sát CloudWatch & Thực nghiệm xả cạn Burst Credit `gp2` (`23/12/2026`)

![Hai CloudWatch Alarm ở trạng thái OK trước khi xả burst](../../evidence/week-03/06-cloudwatch-alarms-initial-ok.png)

*Hình 11: Hai CloudWatch Alarms `ebs-bench-gp2-20g-burst-low` và `ebs-bench-gp2-100g-burst-low` (`BurstBalance < 20`) ở trạng thái `OK` trước thử nghiệm.*

![Hai CloudWatch Alarm chuyển đỏ In alarm khi BurstBalance < 20%](../../evidence/week-03/07-cloudwatch-alarms-triggered.png)

*Hình 12: Cả hai CloudWatch Alarms chuyển sang **`In alarm`** (`20 GiB` kích hoạt lúc `07:44:25 UTC`; `100 GiB` kích hoạt lúc `07:46:35 UTC`).*

![CloudWatch Dashboard ebs-benchmark-monitoring](../../evidence/week-03/08-cloudwatch-dashboard-burst-exhaustion.png)

*Hình 13: CloudWatch Dashboard `ebs-benchmark-monitoring` hiển thị đồng thời `BurstBalance` giảm tuyến tính `100% → 0%`, `VolumeReadOps` rơi từ `180k/phút` về đúng 2 mức baseline `100` vs `300 IOPS`, `VolumeReadBytes` và `VolumeQueueLength`.*

![Log terminal tổng kết 228 điểm đo xả burst gp2](../../evidence/week-03/09-fio-gp2-burst-exhaustion-terminal.png)

*Hình 14: Terminal tổng kết `228` điểm đo trong `gp2_burst_timeseries.csv`: `Burst phase (initial) ~3,099 IOPS` → `Steady baseline (final) 99,3 IOPS (20 GiB) vs 299,0 IOPS (100 GiB)`.*

![Xóa sạch 2 volume gp2 sau khi đo xả burst](../../evidence/week-03/10-week3-batch3-cleanup-volumes-deleted.png)

*Hình 15: Màn hình `EC2 → Volumes` sau Đợt 3 chỉ còn duy nhất 1 ổ root `8 GiB` (`vol-07c835bfa290b29e9`), toàn bộ test volumes đã xóa sạch.*

[Quay lại mục lục báo cáo Tuần 3](README.md)
