# 2. Thắt chặt bảo mật (Zero SSH Inbound) và kiểm chứng mã hóa EBS

## 2.1 Gỡ bỏ hoàn toàn Inbound SSH `TCP 22` — chỉ dùng Session Manager

- **Cấu hình trước Tuần 3:** Security Group `sg-00d8a796e07cb789b` (`ebs-bench-ec2-sg`) mở Inbound `SSH (TCP 22)` theo IP máy cá nhân (`/32`).
- **Cấu hình đã thắt chặt ngày `22/12/2026`:**
  - Xóa toàn bộ Inbound rules trên `sg-00d8a796e07cb789b` → **`Inbound rules count: 0 Permission entries`** (*Zero exposed inbound ports*, minh chứng [`01-sg-no-inbound-ssh-removed.png`](../../evidence/week-03/01-sg-no-inbound-ssh-removed.png)).
  - Toàn bộ thao tác quản trị, chạy benchmark và đồng bộ S3 trên EC2 `i-040c2e3e987a68cac` thực hiện qua **AWS Systems Manager Session Manager** (kênh mã hóa outbound `HTTPS 443`, xác thực IAM qua `LabInstanceProfile` / `LabRole`, bật bắt buộc `IMDSv2`, không cần lưu hay quản lý khóa `.pem` trên đường truyền công cộng — minh chứng [`02-session-manager-zero-inbound-2.png`](../../evidence/week-03/02-session-manager-zero-inbound-2.png)).

## 2.2 Kiểm chứng mã hóa Amazon EBS (`--encrypted` với AWS KMS)

Sử dụng công cụ tự động [`infra/ebs_lifecycle.py`](../../infra/ebs_lifecycle.py) tạo volume mã hóa gắn vào `i-040c2e3e987a68cac` (`m6i.large`, AWS Nitro System):
- **Volume ID:** `vol-0c8fb318f76a0ca81` (`ebs-bench-gp3-50g-encrypted`)
- **Loại & cấu hình:** `gp3`, `50 GiB`, `3,000 IOPS`, `125 MiB/s`, `us-east-1a`, tags `Project=ebs-benchmark`, `Owner=tan-24110322`
- **Trạng thái mã hóa:** **`Encrypted`** (AES-256)
- **AWS KMS Key:** Alias `aws/ebs` — Key ID `4a1ede4b-a11e-4976-b28c-8efbbc3ca11f` (`arn:aws:kms:us-east-1:381492117644:key/4a1ede4b-a11e-4976-b28c-8efbbc3ca11f`, minh chứng [`03-ebs-encrypted-volume-attached.png`](../../evidence/week-03/03-ebs-encrypted-volume-attached.png)).

### Đối chiếu hiệu năng: `gp3_50g_default` (Chưa mã hóa) vs `gp3_50g_encrypted` (Mã hóa KMS)

Trích trực tiếp từ [`results/summary.csv`](../../results/summary.csv) (chạy cùng bộ script `scripts/run_benchmark.sh`, `direct=1`, `libaio`, `runtime=30s`):

| Workload (`fio`) | Chỉ số chính | `gp3_50g_default` | `gp3_50g_encrypted` | Chênh lệch | Latency Avg (`default` vs `encrypted`) | File JSON gốc |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `db_randread_4k` | Total IOPS | `2,996.5` | **`2,996.8`** | `+0,01%` | `42.23` vs `42.22 ms` | [json](../../results/raw/gp3_50g_encrypted__db_randread_4k.json) |
| `db_randwrite_4k` | Total IOPS | `2,996.4` | **`2,996.3`** | `-0,00%` | `42.22` vs `42.22 ms` | [json](../../results/raw/gp3_50g_encrypted__db_randwrite_4k.json) |
| `db_randrw_8k` (70/30) | Total IOPS | `2,996.4` | **`2,996.2`** | `-0,01%` | `42.19` vs `42.20 ms` | [json](../../results/raw/gp3_50g_encrypted__db_randrw_8k.json) |
| `log_seqwrite_128k` | Throughput (MiB/s) | `125.07` | **`124.58`** | `-0,39%` | `15.98` vs `16.05 ms` | [json](../../results/raw/gp3_50g_encrypted__log_seqwrite_128k.json) |
| `backup_seqread_1m` | Throughput (MiB/s) | `125.14` | **`125.39`** | `+0,20%` | `242.83` vs `242.81 ms` | [json](../../results/raw/gp3_50g_encrypted__backup_seqread_1m.json) |
| `backup_seqwrite_1m` | Throughput (MiB/s) | `125.18` | **`125.21`** | `+0,02%` | `243.66` vs `243.44 ms` | [json](../../results/raw/gp3_50g_encrypted__backup_seqwrite_1m.json) |

**Kết luận kỹ thuật:** Trên các thế hệ EC2 Nitro (như `m6i.large`), tác vụ mã hóa/giải mã AES-256 được offload xuống phần cứng chuyên dụng của card Nitro nên **không gây suy giảm IOPS, Throughput hay Latency (sai lệch `< 0,4%`, nằm trong biên dao động đo lường)** và không tính thêm phụ phí khi dùng AWS managed key `aws/ebs`. Do đó, toàn bộ EBS volume trong môi trường thực tế (và các volume `gp2` ở Đợt 3) đều nên bật `--encrypted`.

[Quay lại mục lục báo cáo Tuần 3](README.md)
