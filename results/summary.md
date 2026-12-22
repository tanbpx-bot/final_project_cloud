# Tổng hợp kết quả Benchmark Amazon EBS

Dữ liệu được trích xuất tự động từ các file JSON gốc của `fio` trong thư mục [`raw/`](raw/) bằng script [`scripts/parse_results.py`](../scripts/parse_results.py). File dữ liệu bảng CSV: [`summary.csv`](summary.csv).

## Database OLTP — 4K Random Read (iodepth=32, numjobs=4)

| Cấu hình (`profile`) | Instance | Read IOPS | Write IOPS | Total IOPS | Total Throughput (MiB/s) | Read Avg / p95 (ms) | Write Avg / p95 (ms) | File JSON |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `standard_40g` | `m6i.large` | 196.6 | 0.0 | **196.6** | **0.78** | 638.05 / 792.72 | — | [standard_40g__db_randread_4k.json](raw/standard_40g__db_randread_4k.json) |
| `gp2_20g` | `m6i.large` | 2,996.4 | 0.0 | **2,996.4** | **11.72** | 42.22 / 52.17 | — | [gp2_20g__db_randread_4k.json](raw/gp2_20g__db_randread_4k.json) |
| `gp2_100g` | `m6i.large` | 2,996.2 | 0.0 | **2,996.2** | **11.72** | 42.22 / 52.17 | — | [gp2_100g__db_randread_4k.json](raw/gp2_100g__db_randread_4k.json) |
| `gp3_50g_default` | `m6i.large` | 2,996.5 | 0.0 | **2,996.5** | **11.72** | 42.23 / 52.17 | — | [gp3_50g_default__db_randread_4k.json](raw/gp3_50g_default__db_randread_4k.json) |
| `gp3_50g_encrypted` | `m6i.large` | 2,996.8 | 0.0 | **2,996.8** | **11.72** | 42.22 / 52.17 | — | [gp3_50g_encrypted__db_randread_4k.json](raw/gp3_50g_encrypted__db_randread_4k.json) |
| `raid0_2x_gp3_50g` | `m6i.large` | 5,993.9 | 0.0 | **5,993.9** | **23.43** | 21.19 / 45.35 | — | [raid0_2x_gp3_50g__db_randread_4k.json](raw/raid0_2x_gp3_50g__db_randread_4k.json) |

## Database OLTP — 4K Random Write (iodepth=32, numjobs=4)

| Cấu hình (`profile`) | Instance | Read IOPS | Write IOPS | Total IOPS | Total Throughput (MiB/s) | Read Avg / p95 (ms) | Write Avg / p95 (ms) | File JSON |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `standard_40g` | `m6i.large` | 0.0 | 196.2 | **196.2** | **0.78** | — | 639.26 / 801.11 | [standard_40g__db_randwrite_4k.json](raw/standard_40g__db_randwrite_4k.json) |
| `gp2_20g` | `m6i.large` | 0.0 | 2,996.5 | **2,996.5** | **11.72** | — | 42.22 / 52.69 | [gp2_20g__db_randwrite_4k.json](raw/gp2_20g__db_randwrite_4k.json) |
| `gp2_100g` | `m6i.large` | 0.0 | 2,996.6 | **2,996.6** | **11.72** | — | 42.22 / 52.17 | [gp2_100g__db_randwrite_4k.json](raw/gp2_100g__db_randwrite_4k.json) |
| `gp3_50g_default` | `m6i.large` | 0.0 | 2,996.4 | **2,996.4** | **11.72** | — | 42.22 / 52.69 | [gp3_50g_default__db_randwrite_4k.json](raw/gp3_50g_default__db_randwrite_4k.json) |
| `gp3_50g_encrypted` | `m6i.large` | 0.0 | 2,996.3 | **2,996.3** | **11.72** | — | 42.22 / 52.69 | [gp3_50g_encrypted__db_randwrite_4k.json](raw/gp3_50g_encrypted__db_randwrite_4k.json) |
| `raid0_2x_gp3_50g` | `m6i.large` | 0.0 | 5,992.5 | **5,992.5** | **23.42** | — | 21.29 / 41.16 | [raid0_2x_gp3_50g__db_randwrite_4k.json](raw/raid0_2x_gp3_50g__db_randwrite_4k.json) |

## Database OLTP — 8K Random Read/Write 70/30 (iodepth=32, numjobs=4)

| Cấu hình (`profile`) | Instance | Read IOPS | Write IOPS | Total IOPS | Total Throughput (MiB/s) | Read Avg / p95 (ms) | Write Avg / p95 (ms) | File JSON |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `standard_40g` | `m6i.large` | 137.3 | 58.3 | **195.6** | **1.56** | 641.30 / 809.50 | 635.00 / 801.11 | [standard_40g__db_randrw_8k.json](raw/standard_40g__db_randrw_8k.json) |
| `gp2_20g` | `m6i.large` | 2,094.9 | 901.2 | **2,996.1** | **23.44** | 42.20 / 52.69 | 42.29 / 52.69 | [gp2_20g__db_randrw_8k.json](raw/gp2_20g__db_randrw_8k.json) |
| `gp2_100g` | `m6i.large` | 2,098.9 | 897.7 | **2,996.6** | **23.44** | 42.18 / 52.17 | 42.31 / 52.17 | [gp2_100g__db_randrw_8k.json](raw/gp2_100g__db_randrw_8k.json) |
| `gp3_50g_default` | `m6i.large` | 2,091.9 | 904.6 | **2,996.4** | **23.44** | 42.19 / 52.69 | 42.28 / 52.69 | [gp3_50g_default__db_randrw_8k.json](raw/gp3_50g_default__db_randrw_8k.json) |
| `gp3_50g_encrypted` | `m6i.large` | 2,101.9 | 894.4 | **2,996.2** | **23.44** | 42.20 / 52.17 | 42.28 / 52.17 | [gp3_50g_encrypted__db_randrw_8k.json](raw/gp3_50g_encrypted__db_randrw_8k.json) |
| `raid0_2x_gp3_50g` | `m6i.large` | 4,185.3 | 1,799.4 | **5,984.6** | **46.79** | 21.11 / 46.92 | 21.38 / 46.92 | [raid0_2x_gp3_50g__db_randrw_8k.json](raw/raid0_2x_gp3_50g__db_randrw_8k.json) |

## Log / WAL — 128K Sequential Write (iodepth=16, numjobs=1)

| Cấu hình (`profile`) | Instance | Read IOPS | Write IOPS | Total IOPS | Total Throughput (MiB/s) | Read Avg / p95 (ms) | Write Avg / p95 (ms) | File JSON |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `standard_40g` | `m6i.large` | 0.0 | 719.5 | **719.5** | **90.00** | — | 22.22 / 22.15 | [standard_40g__log_seqwrite_128k.json](raw/standard_40g__log_seqwrite_128k.json) |
| `gp2_20g` | `m6i.large` | 0.0 | 1,023.8 | **1,023.8** | **128.04** | — | 15.61 / 15.66 | [gp2_20g__log_seqwrite_128k.json](raw/gp2_20g__log_seqwrite_128k.json) |
| `gp2_100g` | `m6i.large` | 0.0 | 1,023.8 | **1,023.8** | **128.04** | — | 15.61 / 15.66 | [gp2_100g__log_seqwrite_128k.json](raw/gp2_100g__log_seqwrite_128k.json) |
| `gp3_50g_default` | `m6i.large` | 0.0 | 1,000.1 | **1,000.1** | **125.07** | — | 15.98 / 16.19 | [gp3_50g_default__log_seqwrite_128k.json](raw/gp3_50g_default__log_seqwrite_128k.json) |
| `gp3_50g_encrypted` | `m6i.large` | 0.0 | 996.1 | **996.1** | **124.58** | — | 16.05 / 21.36 | [gp3_50g_encrypted__log_seqwrite_128k.json](raw/gp3_50g_encrypted__log_seqwrite_128k.json) |
| `raid0_2x_gp3_50g` | `m6i.large` | 0.0 | 2,000.7 | **2,000.7** | **250.15** | — | 7.99 / 8.36 | [raid0_2x_gp3_50g__log_seqwrite_128k.json](raw/raid0_2x_gp3_50g__log_seqwrite_128k.json) |

## Backup / Archive — 1M Sequential Read (iodepth=16, numjobs=2)

| Cấu hình (`profile`) | Instance | Read IOPS | Write IOPS | Total IOPS | Total Throughput (MiB/s) | Read Avg / p95 (ms) | Write Avg / p95 (ms) | File JSON |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `standard_40g` | `m6i.large` | 89.0 | 0.0 | **89.0** | **90.03** | 338.79 / 442.50 | — | [standard_40g__backup_seqread_1m.json](raw/standard_40g__backup_seqread_1m.json) |
| `gp2_20g` | `m6i.large` | 127.0 | 0.0 | **127.0** | **128.10** | 236.76 / 278.92 | — | [gp2_20g__backup_seqread_1m.json](raw/gp2_20g__backup_seqread_1m.json) |
| `gp2_100g` | `m6i.large` | 127.2 | 0.0 | **127.2** | **128.21** | 238.42 / 283.12 | — | [gp2_100g__backup_seqread_1m.json](raw/gp2_100g__backup_seqread_1m.json) |
| `gp3_50g_default` | `m6i.large` | 124.1 | 0.0 | **124.1** | **125.14** | 242.83 / 278.92 | — | [gp3_50g_default__backup_seqread_1m.json](raw/gp3_50g_default__backup_seqread_1m.json) |
| `gp3_50g_encrypted` | `m6i.large` | 124.3 | 0.0 | **124.3** | **125.39** | 242.81 / 278.92 | — | [gp3_50g_encrypted__backup_seqread_1m.json](raw/gp3_50g_encrypted__backup_seqread_1m.json) |
| `raid0_2x_gp3_50g` | `m6i.large` | 249.1 | 0.0 | **249.1** | **250.10** | 127.86 / 175.11 | — | [raid0_2x_gp3_50g__backup_seqread_1m.json](raw/raid0_2x_gp3_50g__backup_seqread_1m.json) |

## Backup / Archive — 1M Sequential Write (iodepth=16, numjobs=2)

| Cấu hình (`profile`) | Instance | Read IOPS | Write IOPS | Total IOPS | Total Throughput (MiB/s) | Read Avg / p95 (ms) | Write Avg / p95 (ms) | File JSON |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `standard_40g` | `m6i.large` | 0.0 | 89.1 | **89.1** | **90.16** | — | 338.06 / 450.89 | [standard_40g__backup_seqwrite_1m.json](raw/standard_40g__backup_seqwrite_1m.json) |
| `gp2_20g` | `m6i.large` | 0.0 | 127.3 | **127.3** | **128.32** | — | 237.10 / 254.80 | [gp2_20g__backup_seqwrite_1m.json](raw/gp2_20g__backup_seqwrite_1m.json) |
| `gp2_100g` | `m6i.large` | 0.0 | 127.1 | **127.1** | **128.14** | — | 237.87 / 259.00 | [gp2_100g__backup_seqwrite_1m.json](raw/gp2_100g__backup_seqwrite_1m.json) |
| `gp3_50g_default` | `m6i.large` | 0.0 | 124.1 | **124.1** | **125.18** | — | 243.66 / 259.00 | [gp3_50g_default__backup_seqwrite_1m.json](raw/gp3_50g_default__backup_seqwrite_1m.json) |
| `gp3_50g_encrypted` | `m6i.large` | 0.0 | 124.2 | **124.2** | **125.21** | — | 243.44 / 291.50 | [gp3_50g_encrypted__backup_seqwrite_1m.json](raw/gp3_50g_encrypted__backup_seqwrite_1m.json) |
| `raid0_2x_gp3_50g` | `m6i.large` | 0.0 | 249.3 | **249.3** | **250.34** | — | 127.00 / 170.92 | [raid0_2x_gp3_50g__backup_seqwrite_1m.json](raw/raid0_2x_gp3_50g__backup_seqwrite_1m.json) |
