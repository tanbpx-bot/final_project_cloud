# 2. Phân tích chi phí (`$/GB-tháng`, `$/1,000 IOPS`) và chi phí thực tế AWS

## 2.1 Mô hình hiệu quả chi phí Amazon EBS tại `us-east-1`

Script [`scripts/cost_analysis.py`](../../scripts/cost_analysis.py) kết hợp đơn giá công bố của AWS tại `us-east-1` (`gp3`: `$0.08/GB-tháng`, miễn phí `3,000 IOPS` & `125 MiB/s`, thêm IOPS `$0.005/IOPS-tháng`, thêm Throughput `$0.04/MB/s-tháng`; `gp2`: `$0.10/GB-tháng`; `standard`: `$0.05/GB-tháng` + `$0.05/1M I/O requests`; `sc1`: `$0.015/GB-tháng`) với hiệu năng **duy trì dài hạn thực đo** từ [`results/summary.csv`](../../results/summary.csv) và [`results/burst/gp2_burst_timeseries.csv`](../../results/burst/gp2_burst_timeseries.csv) (chi tiết xuất tại [`results/cost_analysis.csv`](../../results/cost_analysis.csv) và [`results/cost_analysis.md`](../../results/cost_analysis.md)):

| Cấu hình | Dung lượng (GiB) | Đơn giá hiệu dụng (`$/GB-tháng`) | Chi phí tháng (`$/tháng`) | IOPS 4K duy trì | Throughput 1M (MiB/s) | Chi phí / `1,000 IOPS` (`$/tháng`) | Nhận xét tối ưu chi phí |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `gp3_50g_default` | 50 | `$0.080` | `$4.00` | `2,996.5` | `125.18` | **`$1.33`** | Tối ưu nhất cho volume đơn; `3K IOPS` vĩnh viễn |
| `gp3_50g_encrypted` | 50 | `$0.080` | `$4.00` | `2,996.8` | `125.21` | **`$1.33`** | Mã hóa KMS `aws/ebs`: `0%` phụ phí lưu trữ, `< 0,4%` overhead |
| **`raid0_2x_gp3_50g`** | **100** | **`$0.080`** | **`$8.00`** | **`5,993.9`** | **`250.34`** | **`$1.33`** | **Tiết kiệm `71,4%` so với `gp3` custom `6K/250` (`$28/tháng`)** |
| `gp3_100g_custom_6k_250` *(AWS spec)* | 100 | `$0.280` | `$28.00` | `6,000.0` | `250.00` | `$4.67` | `$8` lưu trữ + `$15` IOPS + `$5` BW; an toàn lỗi đĩa đơn |
| `standard_40g` *(HDD)* | 40 | `$0.050`* | `$2.00`* | `196.6` | `90.16` | `$10.17`* | *Chưa gồm phí `$0.05 / 1M I/O requests`; latency `638 ms` |
| `gp2_20g` *(post-burst)* | 20 | `$0.100` | `$2.00` | `99.3` | `128.32` | `$20.13` | Sau `31,17 phút` đắt gấp **`15,1×`** `gp3` theo IOPS duy trì |
| `gp2_100g` *(post-burst)* | 100 | `$0.100` | `$10.00` | `299.0` | `128.14` | `$33.44` | Đắt gấp **`25,1×`** `gp3`; cần mua `1 TiB` (`$100/tháng`) để giữ `3K IOPS` |
| `sc1_125g` *(AWS spec min)* | 125 | **`$0.015`** | `$1.88` | N/A | `10.00` *(burst)* | N/A | Rẻ nhất theo GB (`5,33×` rẻ hơn `gp3`; `1 TiB` = `$15.36/tháng`) |

![Biểu đồ phân tích hiệu quả chi phí Amazon EBS](../../results/charts/07-cost-efficiency.png)

*Hình 2: So sánh đơn giá lưu trữ (`$/GB-tháng`) và chi phí trên mỗi `1,000 IOPS` duy trì (`$/1K IOPS-tháng`) tại `us-east-1` (`results/charts/07-cost-efficiency.png`).*

### Các bài học tối ưu chi phí rút ra
1. **Chuyển đổi `gp2` → `gp3` (`--encrypted`) luôn có lợi tức thì:** giảm ngay `20%` chi phí lưu trữ (`$0.08` vs `$0.10/GB`), xóa hoàn toàn rủi ro tụt hiệu năng `31×` do cạn burst và giảm tới **`96%`** chi phí nếu ứng dụng chỉ cần `50 GiB` nhưng đòi hỏi `3,000 IOPS` duy trì (`$4/tháng` trên `gp3` thay vì `$100/tháng` mua `1 TiB gp2`).
2. **Đánh đổi giữa `RAID 0 (2×gp3)` và `gp3` custom:** ở quy mô `100 GiB` cần `6,000 IOPS / 250 MiB/s`, ghép RAID 0 giảm chi phí từ `$28/tháng` xuống `$8/tháng` (**tiết kiệm `71,4%`**), rất phù hợp cho replica đọc, cache/staging hoặc Database có replication tầng ứng dụng; ngược lại các hệ thống yêu cầu đơn giản vận hành và khả năng chịu lỗi volume đơn không cần quản lý `mdadm` nên chọn 1 volume `gp3` custom.
3. **Phân tầng dữ liệu lạnh (`sc1` / S3):** dùng `sc1` (`$0.015/GB-tháng`) hoặc Amazon S3 cho dữ liệu sao lưu tuần tự dài hạn giúp cắt giảm hơn `81%` chi phí lưu trữ so với `gp3`.

## 2.2 Chi phí thực tế toàn kỳ trên AWS Learner Lab (chụp ngày `30/12/2026`)

- **Mức credit AWS Academy Learner Lab:** **`Used $1.4 of $50`** (`2,8%` hạn mức được cấp — minh chứng [`learner-lab-credit-usage.png`](../../evidence/week-04/learner-lab-credit-usage.png)).
- **Tổng quan Cost and Usage trên AWS Console Home:** **`Current month: $1.41`** (`Dec 26`, mục `Forecasted month end: Data unavailable` — minh chứng [`cost-and-usage-summary.png`](../../evidence/week-04/cost-and-usage-summary.png)).
- **Cơ cấu chi phí theo dịch vụ trên biểu đồ cột `Dec 26`:** `CloudWatch` (phần lớn nhất do duy trì Dashboard `ebs-benchmark-monitoring` & Alarms từ `23/12` đến `31/12`), tiếp đến là `EC2 - Compute` (`m6i.large` chỉ bật trong các phiên đo), `EC2 - Other` (ổ EBS test & ổ root `8 GiB`), `Virtual Private Cloud` (Public IPv4 trong thời gian chạy EC2) và `S3` (không đáng kể).
- **Lưu ý đối chiếu số liệu:** Mức credit Learner Lab (`$1.4`) và số liệu Cost and Usage tháng hiện tại (`$1.41`) là **hai chỉ số thống kê độc lập phản ánh cùng đợt sử dụng trong tháng `12/2026`, không cộng gộp hai giá trị này**.

[Quay lại mục lục báo cáo Tuần 4](README.md)
