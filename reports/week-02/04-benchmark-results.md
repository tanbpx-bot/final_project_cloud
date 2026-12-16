# 4. Kết quả đo IOPS, Throughput, Latency và phân tích

Toàn bộ dữ liệu đo thô gồm **35 file JSON** được lưu tại [`results/raw/`](../../results/raw/), bảng CSV đầy đủ tại [`results/summary.csv`](../../results/summary.csv) và bảng chi tiết theo từng workload tại [`results/summary.md`](../../results/summary.md). Mọi phép đo được thực hiện trực tiếp trên EC2 **`m6i.large`** (`i-040c2e3e987a68cac`, `us-east-1a`) với `direct=1`, `ioengine=libaio`, `ramp_time=5s`, `runtime=30s`.

## 4.1 Kết quả nhóm Database (OLTP — Random I/O)

### 4K Random Read & 4K Random Write (`iodepth=32, numjobs=4`)

| Cấu hình (`profile`) | 4K RandRead IOPS | 4K RandRead Avg / p95 (ms) | 4K RandWrite IOPS | 4K RandWrite Avg / p95 (ms) | File JSON gốc |
| --- | ---: | ---: | ---: | ---: | --- |
| `standard_40g` *(HDD)* | `196.6` | `638.05 / 792.72` | `196.2` | `639.26 / 801.11` | [read](../../results/raw/standard_40g__db_randread_4k.json) · [write](../../results/raw/standard_40g__db_randwrite_4k.json) |
| `gp2_20g` *(burst)* | `2,996.4` | `42.22 / 52.17` | `2,996.5` | `42.22 / 52.69` | [read](../../results/raw/gp2_20g__db_randread_4k.json) · [write](../../results/raw/gp2_20g__db_randwrite_4k.json) |
| `gp2_100g` *(burst)* | `2,996.2` | `42.22 / 52.17` | `2,996.6` | `42.22 / 52.17` | [read](../../results/raw/gp2_100g__db_randread_4k.json) · [write](../../results/raw/gp2_100g__db_randwrite_4k.json) |
| `gp3_50g_default` | `2,996.5` | `42.23 / 52.17` | `2,996.4` | `42.22 / 52.69` | [read](../../results/raw/gp3_50g_default__db_randread_4k.json) · [write](../../results/raw/gp3_50g_default__db_randwrite_4k.json) |
| **`raid0_2x_gp3_50g`** | **`5,993.9`** | **`21.19 / 45.35`** | **`5,992.5`** | **`21.29 / 41.16`** | [read](../../results/raw/raid0_2x_gp3_50g__db_randread_4k.json) · [write](../../results/raw/raid0_2x_gp3_50g__db_randwrite_4k.json) |

### 8K Random Read/Write 70/30 (`iodepth=32, numjobs=4`)

| Cấu hình (`profile`) | Read IOPS | Write IOPS | Total IOPS | Throughput (MiB/s) | Read / Write Avg (ms) | File JSON gốc |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `standard_40g` *(HDD)* | `137.3` | `58.3` | `195.6` | `1.56` | `641.30 / 635.00` | [json](../../results/raw/standard_40g__db_randrw_8k.json) |
| `gp2_20g` *(burst)* | `2,094.9` | `901.2` | `2,996.1` | `23.44` | `42.20 / 42.29` | [json](../../results/raw/gp2_20g__db_randrw_8k.json) |
| `gp2_100g` *(burst)* | `2,098.9` | `897.7` | `2,996.6` | `23.44` | `42.18 / 42.31` | [json](../../results/raw/gp2_100g__db_randrw_8k.json) |
| `gp3_50g_default` | `2,091.9` | `904.6` | `2,996.4` | `23.44` | `42.19 / 42.28` | [json](../../results/raw/gp3_50g_default__db_randrw_8k.json) |
| **`raid0_2x_gp3_50g`** | **`4,185.3`** | **`1,799.4`** | **`5,984.6`** | **`46.79`** | **`21.11 / 21.38`** | [json](../../results/raw/raid0_2x_gp3_50g__db_randrw_8k.json) |

## 4.2 Kết quả nhóm Log / WAL và Backup / Archive (Sequential I/O)

| Cấu hình (`profile`) | Log 128K SeqWrite (MiB/s / Avg ms) | Backup 1M SeqRead (MiB/s / Avg ms) | Backup 1M SeqWrite (MiB/s / Avg ms) | File JSON gốc |
| --- | ---: | ---: | ---: | --- |
| `standard_40g` *(HDD)* | `90.00` / `22.22 ms` | `90.03` / `338.79 ms` | `90.16` / `338.06 ms` | [log](../../results/raw/standard_40g__log_seqwrite_128k.json) · [r1m](../../results/raw/standard_40g__backup_seqread_1m.json) · [w1m](../../results/raw/standard_40g__backup_seqwrite_1m.json) |
| `gp2_20g` *(burst)* | `128.04` / `15.61 ms` | `128.10` / `236.76 ms` | `128.32` / `237.10 ms` | [log](../../results/raw/gp2_20g__log_seqwrite_128k.json) · [r1m](../../results/raw/gp2_20g__backup_seqread_1m.json) · [w1m](../../results/raw/gp2_20g__backup_seqwrite_1m.json) |
| `gp2_100g` *(burst)* | `128.04` / `15.61 ms` | `128.21` / `238.42 ms` | `128.14` / `237.87 ms` | [log](../../results/raw/gp2_100g__log_seqwrite_128k.json) · [r1m](../../results/raw/gp2_100g__backup_seqread_1m.json) · [w1m](../../results/raw/gp2_100g__backup_seqwrite_1m.json) |
| `gp3_50g_default` | `125.07` / `15.98 ms` | `125.14` / `242.83 ms` | `125.18` / `243.66 ms` | [log](../../results/raw/gp3_50g_default__log_seqwrite_128k.json) · [r1m](../../results/raw/gp3_50g_default__backup_seqread_1m.json) · [w1m](../../results/raw/gp3_50g_default__backup_seqwrite_1m.json) |
| **`raid0_2x_gp3_50g`** | **`250.15` / `7.99 ms`** | **`250.10` / `127.86 ms`** | **`250.34` / `127.00 ms`** | [log](../../results/raw/raid0_2x_gp3_50g__log_seqwrite_128k.json) · [r1m](../../results/raw/raid0_2x_gp3_50g__backup_seqread_1m.json) · [w1m](../../results/raw/raid0_2x_gp3_50g__backup_seqwrite_1m.json) |

## 4.3 Phân tích kỹ thuật các phát hiện chính

1. **Chênh lệch cực lớn giữa HDD (`standard_40g`) và SSD (`gp2`/`gp3`) theo bản chất workload:**
   - Ở truy cập ngẫu nhiên nhỏ (Database 4K/8K), `standard_40g` chỉ đạt **`~196 IOPS`** với độ trễ trung bình **`~638 ms`** (p95 `~800 ms`), thấp hơn **`15,2×`** so với `gp3`/`gp2` (`~2,996 IOPS`, `~42 ms`).
   - Ngược lại, ở truy cập tuần tự khối lớn (`128K` và `1M`), `standard_40g` đạt tới **`90.0 – 90.2 MiB/s`** (bằng **`72%`** băng thông của `gp3` mặc định). Điều này minh chứng trực quan lý do ổ HDD (`standard` hay `sc1` ngoài thực tế với đơn giá `$0.015/GB-tháng`, trần burst `250 MiB/s` cho volume lớn) chỉ phù hợp lưu **Backup/Archive tuần tự**, tuyệt đối không dùng cho Database OLTP.
2. **Tại sao `gp2_20g` và `gp2_100g` cho số liệu gần như bằng nhau trong phép đo ngắn (`30s`)?**
   - Theo cơ chế của AWS, mọi ổ `gp2` dưới `1 TiB` khi mới khởi tạo đều có sẵn **`5,4 triệu I/O burst credits`**, đủ duy trì burst **`3,000 IOPS`** liên tục trong khoảng `30 phút` trước khi tụt về baseline (`100 IOPS` cho `20 GiB` và `300 IOPS` cho `100 GiB`).
   - Vì mỗi phép đo Tuần 2 kéo dài `30s` nên cả hai ổ đều đang chạy trong vùng burst `~2,996 IOPS` và chạm trần throughput **`128 MiB/s`** (mức trần của `gp2 ≤ 170 GiB`, hơi nhỉnh hơn `125 MiB/s` của `gp3` mặc định).
   - Ở **Tuần 3**, sinh viên sẽ kết hợp giám sát **CloudWatch `BurstBalance`** chạy bài đo xả cạn credit để chứng minh trực quan sự suy giảm của `gp2 20 GiB` (`100 IOPS`) so với `gp2 100 GiB` (`300 IOPS`) và sự ổn định không cần burst của `gp3` (`3,000 IOPS`).
3. **RAID 0 (`2 × gp3 50 GiB`) nhân đôi hiệu năng tuyến tính (`2,00×`) và vượt rào giới hạn SCP:**
   - Với stripe chunk `256 KiB` trên `m6i.large` (băng thông EBS burst tới `10 Gbps` nên không nghẽn ở EC2), `/dev/md0` đạt chính xác **`5,994 IOPS`** (`2,00×` so với `2,997 IOPS` của 1 ổ `gp3`), **`250.3 MiB/s`** (`2,00×` so với `125.2 MiB/s`) và giảm một nửa độ trễ trung bình (`42.2 ms → 21.2 ms` ở 4K; `16.0 ms → 8.0 ms` ở 128K).
   - Đây là giải pháp tối ưu chi phí rõ rệt: 2 ổ `gp3 50 GiB` (`100 GiB` tổng) đạt `6,000 IOPS / 250 MiB/s` mà **không tốn phí provisioned IOPS/throughput** và vượt qua rào cản SCP `p-ccsqu1m4` trên Learner Lab (đánh đổi bằng việc không có dự phòng lỗi đĩa đơn của RAID 0).

## 4.4 Khuyến nghị sơ bộ lựa chọn EBS theo workload

| Nhóm workload | Đặc trưng I/O | Cấu hình khuyến nghị | Lý do (dựa trên số liệu đo & đặc tả AWS) |
| --- | --- | --- | --- |
| **Database (OLTP)** | Random 4K/8K, cần IOPS cao & latency thấp ổn định | **`gp3`** (hoặc **`RAID 0 gp3`** nếu có backup/replication tầng DB) | Đạt ổn định `3,000 IOPS` (`~42 ms`) không lo cạn burst như `gp2` nhỏ, rẻ hơn `gp2` 20% (`$0.08` vs `$0.10/GB`); ghép RAID 0 tăng gấp đôi lên `6,000 IOPS` (`~21 ms`). Tránh tuyệt đối HDD (`~196 IOPS`, `~638 ms`). |
| **Log / WAL (Append)** | Sequential write `64K–128K`, cần latency đều | **`gp3`** (`125 MiB/s` ổn định) hoặc **`RAID 0 gp3`** (`250 MiB/s`) | Ghi tuần tự `125 MiB/s` (`~16 ms`) ổn định liên tục; nếu ứng dụng sinh log lớn thì RAID 0 đẩy lên `250 MiB/s` (`~8 ms`). |
| **Backup / Archive** | Sequential `1M`, dung lượng lớn, ít truy cập | **`sc1`** (ngoài thực tế với volume lớn `≥ 125 GiB`) hoặc **Amazon S3** | Đo thực nghiệm trên HDD (`standard_40g`) chứng minh HDD vẫn đạt `90 MiB/s` ở 1M sequential; trên production AWS, `sc1` có giá chỉ `$0.015/GB-tháng` (rẻ hơn `gp3` `5,3×`) và burst tới `250 MiB/s` cho dữ liệu lớn. |

[Quay lại mục lục báo cáo Tuần 2](README.md)
