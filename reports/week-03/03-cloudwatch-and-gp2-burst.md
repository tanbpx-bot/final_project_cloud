# 3. Giám sát CloudWatch và thực nghiệm xả cạn Burst Credit `gp2`

## 3.1 Thiết lập CloudWatch Dashboard & Metric Alarms

Ở Tuần 2, phép đo ngắn `30s` cho thấy `gp2 20 GiB` và `gp2 100 GiB` đều đạt `~2,996 IOPS` nhờ `5,4 triệu I/O burst credits` khởi đầu. Để chứng minh rõ **ảnh hưởng của dung lượng volume (volume size)** đối với hiệu năng duy trì dài hạn của `gp2`, ngày `23/12/2026` sinh viên tạo đồng thời 2 ổ `gp2` mã hóa (`--encrypted`) tại `us-east-1a` và dựng hạ tầng giám sát tự động bằng [`infra/ebs_lifecycle.py setup-cloudwatch`](../../infra/ebs_lifecycle.py):

- **Hai volume thử nghiệm (đã xóa ngay sau khi đo):**
  - `gp2 20 GiB`: `vol-0c7ca88a4034cd667` (`/dev/nvme1n1`, baseline `100 IOPS`, nạp `+100 credit/s`)
  - `gp2 100 GiB`: `vol-0b7aa0409d065c28d` (`/dev/nvme2n1`, baseline `300 IOPS`, nạp `+300 credit/s`)
- **CloudWatch Dashboard:** `ebs-benchmark-monitoring` gồm 4 biểu đồ (`Period = 60s`): `BurstBalance (%)`, `VolumeReadOps`, `VolumeReadBytes`, và `VolumeQueueLength`.
- **Hai CloudWatch Metric Alarms (`AWS/EBS` → `BurstBalance`):**
  - `ebs-bench-gp2-20g-burst-low` (`VolumeId=vol-0c7ca88a4034cd667`, `BurstBalance < 20` trong `1/1` chu kỳ `60s`, `TreatMissingData=notBreaching`)
  - `ebs-bench-gp2-100g-burst-low` (`VolumeId=vol-0b7aa0409d065c28d`, `BurstBalance < 20` trong `1/1` chu kỳ `60s`, `TreatMissingData=notBreaching`)

## 3.2 Kết quả xả cạn Burst Credit song song (`38 phút` — `228` điểm đo)

Chạy tải `4K randread` (`iodepth=32`, `numjobs=2`, `direct=1`, `libaio`, `runtime=2280s`, ghi log trung bình mỗi `10s`) song song trên cả 2 ổ bằng [`scripts/run_gp2_burst_test.sh`](../../scripts/run_gp2_burst_test.sh) qua `nohup`. Dữ liệu chuỗi thời gian 228 điểm được lưu tại [`results/burst/gp2_burst_timeseries.csv`](../../results/burst/gp2_burst_timeseries.csv) (cùng [`gp2_20g_burst_summary.json`](../../results/burst/gp2_20g_burst_summary.json) và [`gp2_100g_burst_summary.json`](../../results/burst/gp2_100g_burst_summary.json)).

| Chỉ số đối chiếu | `gp2 20 GiB` (`vol-0c7ca88a4034cd667`) | `gp2 100 GiB` (`vol-0b7aa0409d065c28d`) | Nhận xét |
| --- | ---: | ---: | --- |
| IOPS giai đoạn Burst ban đầu | `3,099.0 IOPS` | `3,099.3 IOPS` | Cùng chạm trần burst `~3,000 IOPS` |
| Trạng thái Alarm trước thử nghiệm | `OK` (`07:09:25 UTC`) | `OK` (`07:09:35 UTC`) | `BurstBalance = 100%` |
| Thời điểm Alarm kích hoạt (`BurstBalance < 20%`) | `07:44:25 UTC` (`In alarm`) | `07:46:35 UTC` (`In alarm`) | Ổ `20 GiB` chạm ngưỡng sớm hơn `2 phút 10 giây` |
| Thời điểm cạn burst (lý thuyết AWS `5.4M / (3000 - base)`) | `31,03 phút` (`1,862s`) | `33,33 phút` (`2,000s`) | Chênh lệch lý thuyết `2,30 phút` |
| **Thời điểm cạn burst thực đo (`< 1,500 IOPS`)** | **`31,17 phút` (`1,870s`)** | **`33,50 phút` (`2,010s`)** | **Khớp lý thuyết AWS với sai số `~0,5%`** |
| Baseline lý thuyết (`max(100, 3 × GiB)`) | `100 IOPS` | `300 IOPS` | Tỷ lệ `3,00×` |
| **Baseline thực đo cuối phiên (`Steady baseline`)** | **`99,3 IOPS`** | **`299,0 IOPS`** | **Tỷ lệ `3,01×`; `gp2 20 GiB` tụt `31,2×` khi cạn credit** |

![Biểu đồ xả cạn Burst Credit gp2 20 GiB vs 100 GiB](../../results/charts/05-gp2-burst-exhaustion.png)

*Hình 1: Đường cong xả cạn Burst Credit thực đo từ 228 điểm 10 giây (`results/charts/05-gp2-burst-exhaustion.png`). `gp2 20 GiB` (đỏ) rơi thẳng đứng từ `3,000` về `99,3 IOPS` tại phút `31,17`; `gp2 100 GiB` (xanh) rơi về `299,0 IOPS` tại phút `33,50`.*

## 3.3 Ý nghĩa vận hành thực tế

- **Bẫy hiệu năng của `gp2` dung lượng nhỏ:** Nếu đánh giá bằng bài test ngắn vài phút, `gp2 20 GiB` trông giống hệt `gp3 50 GiB` (`~3,000 IOPS`). Tuy nhiên dưới tải liên tục (như Database OLTP giờ cao điểm hoặc batch rebuild index kéo dài > 30 phút), `gp2 20 GiB` sẽ cạn sạch `BurstBalance` và **sụt hiệu năng 31 lần xuống `~100 IOPS`**, làm tăng vọt độ trễ ứng dụng.
- **Lợi thế vượt trội của `gp3`:** `gp3` cung cấp **`3,000 IOPS` ổn định vĩnh viễn không phụ thuộc dung lượng và không cần burst credit** (rẻ hơn `gp2` 20%: `$0.08` vs `$0.10/GB-tháng`). Nếu hệ thống cũ bắt buộc còn dùng `gp2`, cần gắn **CloudWatch Alarm `BurstBalance < 20%`** để cảnh báo sớm ~5–6 phút trước khi hiệu năng rơi xuống baseline.

[Quay lại mục lục báo cáo Tuần 3](README.md)
