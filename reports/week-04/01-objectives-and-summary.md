# 1. Mục tiêu Tuần 4, khắc phục nhận xét Tuần 3 và tổng kết Phase 1

## 1.1 Bám sát & hoàn tất nhận xét GVHD sau Tuần 3

1. **Khắc phục đường dẫn & vẽ bổ sung biểu đồ overhead mã hóa EBS (Mục III.1 của GVHD):**
   - Trong báo cáo nộp web Tuần 3, liên kết bị gõ nhầm thành `results/charts/04-encryption-overhead.png` trong khi tệp số `04` trong kho thực tế là [`04-raid0-scaling-speedup.png`](../../results/charts/04-raid0-scaling-speedup.png).
   - Ở Đợt 1 Tuần 4 (commit `21dfbce`, `30/12/2026`), đã cập nhật [`scripts/plot_charts.py`](../../scripts/plot_charts.py) đọc trực tiếp [`results/summary.csv`](../../results/summary.csv) và vẽ riêng biểu đồ **[`results/charts/06-encryption-overhead.png`](../../results/charts/06-encryption-overhead.png)** đối chiếu `gp3_50g_default` vs `gp3_50g_encrypted` trên toàn bộ `6` workload (hiển thị cả giá trị tuyệt đối lẫn sai lệch tương đối từ `-0,39%` đến `+0,20%`, nằm gọn trong dải `±0,5%`, giữ nguyên số thứ tự `01`–`05` để không làm gãy bất kỳ liên kết nào của Tuần 3).

![Biểu đồ overhead mã hóa KMS AWS EBS](../../results/charts/06-encryption-overhead.png)

*Hình 1: Biểu đồ đối chiếu trực quan `gp3_50g_default` vs `gp3_50g_encrypted` (KMS `aws/ebs`) sinh tự động từ `results/summary.csv` (`results/charts/06-encryption-overhead.png`).*

2. **Phân tích & tối ưu chi phí (Commit `21dfbce` & `c7482ab` — `30/12/2026`):**
   - Xây dựng [`scripts/cost_analysis.py`](../../scripts/cost_analysis.py) sinh bảng [`results/cost_analysis.csv`](../../results/cost_analysis.csv), [`results/cost_analysis.md`](../../results/cost_analysis.md) và biểu đồ [`07-cost-efficiency.png`](../../results/charts/07-cost-efficiency.png) theo mô hình `$/GB-tháng` và `$/1,000 IOPS-tháng`.
   - Chụp minh chứng mức credit AWS Learner Lab (`Used $1.4 of $50`) và tổng quan Cost & Usage trên AWS Console (`Current month $1.41`).
3. **Quay video demo nghiệm thu (`≤ 10 phút`, Commit `c7482ab` — `30/12/2026`):**
   - Hoàn thiện video demo thực tế dài **`06 phút 08 giây`** chia sẻ công khai trên [Google Drive](https://drive.google.com/drive/folders/1XH9HMl9fkt3_mIiwIXRkyQPv2p2Q2a4A?usp=sharing), trình bày đầy đủ kiến trúc, Zero SSH + Session Manager, chạy CLI `infra/ebs_lifecycle.py`, CloudWatch Dashboard/Alarms, S3, trọn bộ `7` biểu đồ và chi phí thực tế.
4. **Dọn dẹp 100% tài nguyên AWS Learner Lab (Commit `7a8d961` — `31/12/2026`):**
   - Xóa sạch toàn bộ CloudWatch Alarms & Dashboard, Terminate EC2 `i-040c2e3e987a68cac` (tự xóa ổ root `8 GiB` và ENI), xóa Security Group `sg-00d8a796e07cb789b`, Key Pair `ebs-bench-key` và S3 Bucket `ebs-benchmark-tan-24110322-381492117644`, kèm `8` ảnh xác nhận sạch trong [`evidence/week-04/`](../../evidence/week-04/README.md).
5. **Hoàn thiện Slide thuyết trình & Báo cáo tổng kết cuối kỳ (`reports/week-04/`):**
   - Xuất slide thuyết trình 10 trang [`Slide-Report.pdf`](Slide-Report.pdf), bản báo cáo tổng hợp Word [`baoCaoTuan4.docx`](baoCaoTuan4.docx) và cập nhật [`README.md`](../../README.md).

## 1.2 Tổng kết kết quả định lượng toàn kỳ Phase 1 (4 tuần)

| Hạng mục nghiệm thu | Kết quả đạt được | Vị trí minh chứng trong repo |
| --- | --- | --- |
| Dữ liệu benchmark `fio` chuẩn hóa | **`36` lượt đo** trên **`6` cấu hình** (`42` file JSON gốc) | [`results/raw/`](../../results/raw/), [`results/summary.md`](../../results/summary.md) |
| Thử nghiệm xả cạn burst `gp2` (`20G` vs `100G`) | **`228` điểm đo** (`38 phút`): `3,099 → 99,3` (`31,17m`) vs `299,0 IOPS` (`33,50m`), sai số `< 0,5%` | [`results/burst/gp2_burst_timeseries.csv`](../../results/burst/gp2_burst_timeseries.csv) |
| Hiệu năng RAID 0 (`2 × gp3 50 GiB`) | **`5,994 IOPS` / `250,3 MiB/s`** (`2,00×`), giảm độ trễ `50%` (`42,2 → 21,2 ms`), tiết kiệm `71,4%` so với `gp3` custom | [`04-raid0-scaling-speedup.png`](../../results/charts/04-raid0-scaling-speedup.png), [`results/cost_analysis.md`](../../results/cost_analysis.md) |
| Bảo mật & mã hóa EBS | **`0` Inbound rules** (Session Manager `LabRole`, `IMDSv2`); KMS `aws/ebs` overhead **`< 0,4%`** | [`06-encryption-overhead.png`](../../results/charts/06-encryption-overhead.png), [`reports/week-03/`](../week-03/README.md) |
| Bộ biểu đồ & tự động hóa | **`7` biểu đồ PNG** (`1600px`), `6` script trong `scripts/`, CLI `infra/ebs_lifecycle.py` | [`results/charts/`](../../results/charts/), [`scripts/`](../../scripts/README.md), [`infra/`](../../infra/README.md) |
| Ảnh minh chứng thực tế AWS | **`48` ảnh** qua 4 tuần (`9` T1 + `18` T2 + `11` T3 + `10` T4) | [`evidence/`](../../evidence/week-04/README.md) |
| Chi phí & dọn dẹp tài nguyên | **`Used $1.4 of $50`** (`2,8%` ngân sách); **`0` tài nguyên dự án còn sót** | [`02-cost-analysis-and-optimization.md`](02-cost-analysis-and-optimization.md), [`03-demo-and-aws-cleanup.md`](03-demo-and-aws-cleanup.md) |
| Trình bày & Demo | Video demo **`06 phút 08 giây`** + Slide **`10 trang`** (`Slide-Report.pdf`) | [`Slide-Report.pdf`](Slide-Report.pdf), [`evidence/week-04/README.md`](../../evidence/week-04/README.md) |

[Quay lại mục lục báo cáo Tuần 4](README.md)
