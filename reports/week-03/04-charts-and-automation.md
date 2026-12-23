# 4. Bộ biểu đồ so sánh, tự động hóa (`infra/`) và khuyến nghị workload

## 4.1 Bộ 5 biểu đồ so sánh tự động sinh từ dữ liệu thật (`results/charts/`)

Script [`scripts/plot_charts.py`](../../scripts/plot_charts.py) đọc trực tiếp [`results/summary.csv`](../../results/summary.csv) (36 lượt đo trên 6 cấu hình) và [`results/burst/gp2_burst_timeseries.csv`](../../results/burst/gp2_burst_timeseries.csv) (228 điểm đo xả burst), xuất 5 biểu đồ PNG độ phân giải `1600px` (supersampling 2× bằng `Pillow`):

1. **[`01-iops-database.png`](../../results/charts/01-iops-database.png):** So sánh `4K RandRead`, `4K RandWrite` và `8K RandRW (70/30)` giữa 6 cấu hình — thấy rõ `standard 40G` (`~196 IOPS`), 4 cấu hình SSD đơn (`~2,996 IOPS` gồm cả `gp3` encrypted không mất hiệu năng) và `RAID 0` (`~5,994 IOPS`).
2. **[`02-throughput-sequential.png`](../../results/charts/02-throughput-sequential.png):** So sánh `Log 128K SeqWrite`, `Backup 1M SeqRead` và `1M SeqWrite` (`90` vs `125` vs `128` vs `250 MiB/s`).
3. **[`03-latency-comparison.png`](../../results/charts/03-latency-comparison.png):** Biểu đồ 2 khung (trái: 4K RandRead thang Log từ `1–1,500 ms`; phải: Log 128K thang tuyến tính `0–28 ms`) làm rõ độ trễ HDD `638 ms` vs SSD `42 ms` vs RAID 0 `21 ms`.
4. **[`04-raid0-scaling-speedup.png`](../../results/charts/04-raid0-scaling-speedup.png):** Hệ số tăng tốc chính xác `2,00×` IOPS/Throughput và `1,99×` giảm độ trễ của RAID 0 so với `gp3` đơn lẻ.
5. **[`05-gp2-burst-exhaustion.png`](../../results/charts/05-gp2-burst-exhaustion.png):** Đường cong xả cạn Burst Credit `gp2 20 GiB` (`99,3 IOPS`) vs `100 GiB` (`299,0 IOPS`).

![So sánh IOPS Database giữa 6 cấu hình EBS](../../results/charts/01-iops-database.png)

*Hình 2: So sánh Random IOPS cho workload Database (OLTP) trên cả 6 cấu hình đo thực tế (`results/charts/01-iops-database.png`).*

![So sánh Throughput tuần tự Log và Backup](../../results/charts/02-throughput-sequential.png)

*Hình 3: So sánh Sequential Throughput cho Log 128K và Backup 1M (`results/charts/02-throughput-sequential.png`).*

![So sánh độ trễ Avg và p95](../../results/charts/03-latency-comparison.png)

*Hình 4: So sánh Completion Latency Avg & p95 (ms) — thang Log cho 4K RandRead và tuyến tính cho 128K SeqWrite (`results/charts/03-latency-comparison.png`).*

![Hệ số tăng tốc tuyến tính của RAID 0](../../results/charts/04-raid0-scaling-speedup.png)

*Hình 5: Hệ số tăng tốc `2,00×` của RAID 0 (`2 × gp3 50 GiB`) so với 1 ổ `gp3 50 GiB` (`results/charts/04-raid0-scaling-speedup.png`).*

## 4.2 Công cụ tự động hóa hạ tầng ([`infra/ebs_lifecycle.py`](../../infra/ebs_lifecycle.py))

- Xây dựng bằng thư viện chuẩn Python 3 + AWS CLI (không cần cài thư viện ngoài, chạy được trên CloudShell, EC2 Amazon Linux 2023 và Windows local, sẵn sàng tái sử dụng cho Phase 2).
- Tích hợp sẵn **guardrail tuân thủ Learner Lab**: chặn tạo volume `> 100 GiB`, chặn `io1`/`io2`, tự động gắn tags `Project=ebs-benchmark`, `Owner=tan-24110322` và hỗ trợ `--encrypted`.
- Hỗ trợ 5 lệnh chính: `list`, `create-attach`, `detach-delete`, `setup-cloudwatch` (tạo tự động Dashboard `ebs-benchmark-monitoring` + 2 Alarm `BurstBalance < 20%`), và `cleanup-cloudwatch`.

## 4.3 Bảng khuyến nghị lựa chọn cấu hình EBS hoàn chỉnh theo workload

| Nhóm workload | Yêu cầu I/O đặc trưng | Khuyến nghị thực tế | Ghi chú kỹ thuật & chi phí (từ kết quả đo Tuần 2–3) |
| --- | --- | --- | --- |
| **Database (OLTP)** | Random 4K/8K, cần IOPS ổn định & latency thấp | **`gp3` (`--encrypted`)** làm mặc định; **`RAID 0 (2×gp3)`** khi cần `> 3,000 IOPS` mà không tốn phí provisioned IOPS *(kèm replication/backup tầng DB)* | `gp3` đạt `2,997 IOPS` (`~42 ms`) bền vững, rẻ hơn `gp2` 20% (`$0.08` vs `$0.10/GB`), bật mã hóa KMS overhead `< 0,4%`. **Tránh `gp2` nhỏ** vì tụt `31×` xuống `100 IOPS` sau ~31 phút tải cao; **tránh tuyệt đối HDD** (`196 IOPS`, `638 ms`). |
| **Log / WAL (Append)** | Sequential write `64K–128K`, độ trễ đều | **`gp3` (`--encrypted`)** (`125 MiB/s`, `~16 ms`) hoặc **`RAID 0 (2×gp3)`** (`250 MiB/s`, `~8 ms`) | Tránh nghẽn khi flush log liên tục; trên production không bị SCP chặn có thể tăng riêng Throughput `gp3` lên tới `250–1,000 MiB/s`. |
| **Backup / Archive** | Sequential `1M`, dung lượng lớn, ít truy cập | **`sc1`** (`≥ 125 GiB`, `$0.015/GB-tháng` trên production) hoặc **Amazon S3** | Thực nghiệm HDD (`standard_40g`) chứng minh HDD đạt `90 MiB/s` ở 1M sequential (~72% `gp3`); trên AWS production, `sc1` rẻ hơn `gp3` `5,3×` và burst tối đa `250 MiB/s` cho ổ lớn. |

[Quay lại mục lục báo cáo Tuần 3](README.md)
