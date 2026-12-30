# Bộ script Benchmark Amazon EBS (`scripts/`)

Thư mục này chứa toàn bộ script chuẩn hóa phục vụ đo hiệu năng các loại Amazon EBS (`gp2`, `gp3` mặc định & custom, RAID 0 bằng `mdadm`, và phương án thay thế `sc1`) trên EC2 Linux (Amazon Linux 2023 hoặc Ubuntu).

## Danh sách script

| File | Vai trò |
| --- | --- |
| `setup_env.sh` | Cài đặt các công cụ `fio`, `mdadm`, `nvme-cli`, `jq`, `sysstat`, `python3`, `awscli` trên EC2. |
| `run_benchmark.sh` | Chạy chuẩn hóa 6 kịch bản `fio` thuộc 3 nhóm workload (Database, Log, Backup) với `--direct=1 --ioengine=libaio`, xuất JSON gốc kèm file metadata. Tích hợp kiểm tra an toàn chống ghi đè ổ OS root hoặc ổ đang mount. |
| `setup_raid0.sh` | Khởi tạo (`create`, stripe chunk `256 KiB`), kiểm tra (`status`) và gỡ sạch (`destroy`) mảng RAID 0 gồm 2 EBS volumes bằng `mdadm`. |
| `parse_results.py` | Đọc toàn bộ file JSON gốc trong `results/raw/` và sinh tự động `results/summary.csv` cùng bảng tổng hợp `results/summary.md` (chỉ dùng thư viện chuẩn Python 3). |
| `plot_charts.py` | Vẽ bộ 7 biểu đồ so sánh PNG độ phân giải cao (IOPS Database, Throughput tuần tự, Latency Avg/p95, Speedup RAID 0, xả burst `gp2`, overhead mã hóa KMS và hiệu quả chi phí) vào `results/charts/`. |
| `run_gp2_burst_test.sh` | Chạy tải 4K random read kéo dài (~38 phút) song song trên `gp2 20 GiB` và `gp2 100 GiB` để ghi nhận quá trình xả cạn burst credit về baseline `100` vs `300 IOPS`. |
| `cost_analysis.py` | Kết hợp đơn giá AWS `us-east-1` với dữ liệu đo thật (`summary.csv` & `gp2_burst_timeseries.csv`) xuất bảng phân tích chi phí `$/GB-tháng` và `$/1,000 IOPS` (`results/cost_analysis.csv` & `.md`). |

## Quy trình sử dụng trên EC2

```bash
# 1. Cấp quyền thực thi và cài công cụ
chmod +x scripts/*.sh
sudo ./scripts/setup_env.sh

# 2. Kiểm tra tên thiết bị block EBS mới gắn (ví dụ /dev/nvme1n1; KHÔNG chạy lên ổ root /dev/nvme0n1)
lsblk -o NAME,SIZE,TYPE,MOUNTPOINT,MODEL

# 3. Chạy benchmark cho 1 volume đơn (ví dụ gp2 20 GiB)
sudo ./scripts/run_benchmark.sh gp2_20g /dev/nvme1n1 results/raw

# 4. Hoặc dựng RAID 0 từ 2 volume (ví dụ 2 x gp3 50 GiB), đo rồi gỡ sạch
sudo ./scripts/setup_raid0.sh create /dev/nvme1n1 /dev/nvme2n1 /dev/md0
sudo ./scripts/run_benchmark.sh raid0_2x_gp3_50g /dev/md0 results/raw
sudo ./scripts/setup_raid0.sh destroy /dev/md0 /dev/nvme1n1 /dev/nvme2n1

# 5. Tổng hợp kết quả CSV & Markdown và sao lưu lên S3
python3 scripts/parse_results.py --raw-dir results/raw --out-csv results/summary.csv --out-md results/summary.md
aws s3 sync results/ s3://ebs-benchmark-tan-24110322-381492117644/week-02/results/
```

## Quy ước đặt tên `profile_name`

| Profile | Mô tả cấu hình EBS |
| --- | --- |
| `standard_40g` | `standard` Magnetic HDD 40 GiB — phương án thay thế thực nghiệm trực tiếp cho `sc1` (vì `sc1`/`st1` bị `policy/Pvoclabs2` chặn) |
| `gp2_20g` | `gp2` 20 GiB (baseline 100 IOPS, burst 3,000 IOPS) |
| `gp2_100g` | `gp2` 100 GiB (baseline 300 IOPS, burst 3,000 IOPS) |
| `gp3_50g_default` | `gp3` 50 GiB mặc định (`3,000 IOPS` / `125 MiB/s`; mức custom bị SCP `p-ccsqu1m4` chặn trên Learner Lab) |
| `gp3_50g_encrypted` | `gp3` 50 GiB bật mã hóa KMS `aws/ebs` (`--encrypted`, kiểm chứng overhead `< 0,4%` trên EC2 Nitro) |
| `raid0_2x_gp3_50g` | RAID 0 (`mdadm`, chunk 256K) ghép `2 × gp3 50 GiB` mặc định (`100 GiB` tổng, vượt trần lên `~6,000 IOPS / ~250 MiB/s`) |
