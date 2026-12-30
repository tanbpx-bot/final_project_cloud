# Phân tích chi phí hiệu năng Amazon EBS (`us-east-1`)

Tổng hợp từ đơn giá công bố chính thức của AWS tại Region `us-east-1` kết hợp số liệu đo thực tế trong [`results/summary.csv`](summary.csv) và [`results/burst/gp2_burst_timeseries.csv`](burst/gp2_burst_timeseries.csv).

## 1. Bảng so sánh chi phí theo dung lượng (`$/GB-tháng`) và hiệu năng duy trì (`$/1,000 IOPS-tháng`)

| Cấu hình | Nguồn dữ liệu | Dung lượng (GiB) | Đơn giá hiệu dụng (`$/GB-tháng`) | Chi phí tháng (`$/tháng`) | IOPS 4K duy trì | Throughput 1M (MiB/s) | Chi phí / `1,000 IOPS` (`$/tháng`) | Ghi chú |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `gp3_50g_default` | Measured (Week 2) | 50 | `$0.080` | `$4.00` | `2,996.5` | `125.18` | **`$1.33`** | Baseline 3,000 IOPS & 125 MiB/s miễn phí, không phụ thuộc burst |
| `gp3_50g_encrypted` | Measured (Week 3) | 50 | `$0.080` | `$4.00` | `2,996.8` | `125.21` | **`$1.33`** | KMS aws/ebs AES-256: 0% phụ phí lưu trữ, overhead < 0.4% |
| `raid0_2x_gp3_50g` | Measured (Week 2) | 100 | `$0.080` | `$8.00` | `5,993.9` | `250.34` | **`$1.33`** | Rẻ hơn 71.4% so với gp3 custom 100G 6K/250; cần backup/replication tầng DB |
| `gp3_100g_custom_6k_250` | AWS Spec Ref (SCP-blocked in Lab) | 100 | `$0.280` | `$28.00` | `6,000.0` | `250.00` | **`$4.67`** | $8 lưu trữ + $15 (3K IOPS thêm) + $5 (125 MiB/s thêm) = $28/tháng; an toàn 1 volume |
| `gp2_20g (post-burst)` | Measured (Week 2 + Week 3 burst) | 20 | `$0.100` | `$2.00` | `99.3` | `128.32` | **`$20.13`** | Sau 31.17 phút tải liên tục tụt từ 3,099 xuống 99.3 IOPS (đắt gấp 15.1× gp3) |
| `gp2_100g (post-burst)` | Measured (Week 2 + Week 3 burst) | 100 | `$0.100` | `$10.00` | `299.0` | `128.14` | **`$33.44`** | Sau 33.50 phút tụt xuống 299.0 IOPS; muốn 3K IOPS bền vững cần mua 1 TiB ($100/tháng) |
| `standard_40g (HDD)` | Measured (Week 2) | 40 | `$0.050` | `$2.00` | `196.6` | `90.16` | **`$10.17`** | Chưa gồm phí $0.05 / 1M I/O requests; latency 4K 638 ms nên không dùng cho OLTP |
| `sc1_125g (Cold HDD min)` | AWS Spec Ref (Policy-blocked in Lab) | 125 | `$0.015` | `$1.88` | N/A *(HDD lạnh)* | `10.00` | N/A | Rẻ nhất theo GB ($0.015/GB-tháng, 125 GiB min: 1.5 MiB/s base / 10 MiB/s burst; 1 TiB: $15.36/tháng) |

## 2. Kết luận tối ưu chi phí (Cost Optimization)

1. **`gp3` (`--encrypted`) vượt trội tuyệt đối so với `gp2` cho workload Database & Log:**
   - Đơn giá lưu trữ `gp3` (`$0.08/GB-tháng`) rẻ hơn `gp2` (`$0.10/GB-tháng`) đúng **20%**, lại đi kèm sẵn **`3,000 IOPS` & `125 MiB/s` duy trì vĩnh viễn** không phụ thuộc dung lượng và không lo cạn burst credit.
   - Sau khi cạn burst (Tuần 3), `gp2 20 GiB` tốn **`$20.13 / 1,000 IOPS-tháng`** và `gp2 100 GiB` tốn **`$33.44 / 1,000 IOPS-tháng`** — đắt gấp **`15.1×` đến `25.1×`** so với `gp3 50 GiB` (**`$1.33 / 1,000 IOPS-tháng`**). Để `gp2` duy trì được `3,000 IOPS` liên tục không cần burst, hệ thống buộc phải mua tới `1,000 GiB` (`$100/tháng`) thay vì chỉ `$4/tháng` với `gp3 50 GiB` (**tiết kiệm 96%** cho DB dung lượng nhỏ cần IOPS cao).
   - Bật mã hóa **AWS KMS (`aws/ebs`)** trên `gp3` có **0% phụ phí lưu trữ** (`$4.00/tháng`) và **overhead hiệu năng `< 0,4%`** (xem [`charts/06-encryption-overhead.png`](charts/06-encryption-overhead.png)).
2. **Đạt `6,000 IOPS / 250 MiB/s` với `100 GiB`: `RAID 0 (2×gp3 50 GiB)` tiết kiệm 71,4% so với `gp3` custom:**
   - Một ổ đơn `gp3 100 GiB` cấu hình custom `6,000 IOPS` + `250 MiB/s` trên production tốn **`$28.00/tháng`** (`$8` lưu trữ + `$15` cho `3,000 IOPS` thêm + `$5` cho `125 MiB/s` thêm → `$4.67 / 1,000 IOPS`).
   - Ghép **RAID 0 từ `2 × gp3 50 GiB`** đạt thực đo **`5,994 IOPS` & `250,3 MiB/s`** với tổng chi phí chỉ **`$8.00/tháng`** (`$1.33 / 1,000 IOPS`, **giảm `$20/tháng` = `71,4%`**) vì tận dụng miễn phí `3,000 IOPS / 125 MiB/s` mặc định của từng volume — đổi lại phải có cơ chế backup/replication ở tầng ứng dụng hoặc Database do RAID 0 không chịu lỗi đĩa đơn.
3. **Lưu trữ lạnh dung lượng lớn (`Backup / Archive`):**
   - `sc1` có giá **`$0.015/GB-tháng`** — rẻ hơn `gp3` **`5,33×`** và rẻ hơn `gp2` **`6,67×`** (`1 TiB` chỉ `$15.36/tháng` so với `$81.92/tháng` của `gp3`), tối ưu cho dữ liệu đọc/ghi tuần tự dung lượng lớn trên production (hoặc dùng Amazon S3 nếu truy cập dạng object).
   - `standard` (Magnetic HDD) có đơn giá lưu trữ `$0.05/GB-tháng` nhưng phát sinh thêm phí **`$0.05 / 1 triệu I/O requests`** và độ trễ 4K tới `638 ms`, nên không phù hợp vận hành lâu dài cho workload I/O cao.

![Biểu đồ phân tích hiệu quả chi phí Amazon EBS](charts/07-cost-efficiency.png)
