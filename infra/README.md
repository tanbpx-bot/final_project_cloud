# Tự động hóa hạ tầng EBS & CloudWatch (`infra/`)

Thư mục này chứa công cụ tự động hóa vòng đời tài nguyên thử nghiệm trên AWS Learner Lab (`us-east-1a`), bảo đảm tuân thủ tự động các ràng buộc của môn học (`≤ 100 GiB`/volume, chặn `io1`/`io2`, tự gắn tags `Project=ebs-benchmark` & `Owner=tan-24110322`, hỗ trợ `--encrypted`) và có thể tái sử dụng cho Phase 2.

## Công cụ: `infra/ebs_lifecycle.py`

Chỉ sử dụng thư viện chuẩn Python 3 kết hợp AWS CLI (chạy trực tiếp trên AWS CloudShell, EC2 Amazon Linux 2023 hoặc máy local).

### Các lệnh hỗ trợ

```bash
# 1. Liệt kê tất cả EBS volume gắn tag Project=ebs-benchmark
python3 infra/ebs_lifecycle.py list

# 2. Tạo volume gp3 50 GiB có mã hóa KMS (--encrypted) và tự gắn vào EC2
python3 infra/ebs_lifecycle.py create-attach \
  --name ebs-bench-gp3-50g-encrypted \
  --type gp3 --size 50 --encrypted \
  --instance-id i-040c2e3e987a68cac --device /dev/sdf

# 3. Dựng CloudWatch Dashboard (ebs-benchmark-monitoring) & 2 Alarm (BurstBalance < 20%)
python3 infra/ebs_lifecycle.py setup-cloudwatch \
  --vol-20g <VOL_GP2_20G_ID> \
  --vol-100g <VOL_GP2_100G_ID>

# 4. Gỡ và xóa sạch volume test sau khi đo
python3 infra/ebs_lifecycle.py detach-delete --volume-ids <VOL_ID_1> <VOL_ID_2>

# 5. Dọn dẹp CloudWatch Alarms & Dashboard
python3 infra/ebs_lifecycle.py cleanup-cloudwatch
```
