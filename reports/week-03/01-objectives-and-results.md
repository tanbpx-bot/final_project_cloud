# 1. Mục tiêu và kết quả Tuần 3

## Mục tiêu Tuần 3 (bám sát nhận xét GVHD sau Tuần 2)
1. **Bảo mật mạng & dữ liệu:** Gỡ bỏ hoàn toàn rule Inbound SSH `TCP 22` trên `sg-00d8a796e07cb789b` (chỉ giữ quản trị qua AWS Systems Manager Session Manager) và kiểm chứng định lượng mã hóa EBS (`--encrypted`, KMS `aws/ebs`) trên EC2 Nitro `m6i.large`.
2. **Giám sát CloudWatch & thực nghiệm xả cạn Burst Credit `gp2`:** Dựng CloudWatch Dashboard và CloudWatch Alarms (`BurstBalance < 20%`), chạy tải kéo dài trên `gp2 20 GiB` vs `gp2 100 GiB` để chứng minh thực nghiệm hiệu ứng dung lượng lên baseline (`100 IOPS` vs `300 IOPS`) khi cạn burst.
3. **Biểu đồ & tự động hóa:** Xây dựng script vẽ biểu đồ (`scripts/plot_charts.py`) xuất trọn bộ 5 biểu đồ PNG độ phân giải cao trong `results/charts/` và công cụ CLI tự động hóa vòng đời EBS/CloudWatch (`infra/ebs_lifecycle.py`).
4. **Rải commit theo tiến độ làm việc thực tế:** Tách commit độc lập theo từng hạng mục và ngày làm việc (`22/12` – `23/12/2026`), tránh gộp commit cùng một thời điểm.

## Kết quả hoàn thành Tuần 3
- **Tự động hóa & Biểu đồ (Commit `0a79a78` — `22/12`):** Hoàn thiện `scripts/plot_charts.py`, `scripts/run_gp2_burst_test.sh`, `infra/ebs_lifecycle.py` và xuất bộ biểu đồ so sánh vào `results/charts/`.
- **Bảo mật & Mã hóa EBS (Commit `59797e7` — `22/12`):** Đã gỡ sạch toàn bộ Inbound rules trên `sg-00d8a796e07cb789b` (`0 Permission entries`), xác nhận quản trị bình thường qua Session Manager (`LabRole`); tạo và đo 6 workload `fio` trên **`gp3_50g_encrypted`** (`vol-0c8fb318f76a0ca81`, KMS `aws/ebs`) chứng minh **overhead mã hóa trên Nitro ~0% (`< 0,4%`)**, nâng tổng dữ liệu lên **36 lượt đo trên 6 cấu hình**.
- **CloudWatch & Xả cạn Burst Credit `gp2` (Commit `bccbe44` — `23/12`):** Chạy xả burst song song 38 phút trên `gp2 20 GiB` (`vol-0c7ca88a4034cd667`) và `gp2 100 GiB` (`vol-0b7aa0409d065c28d`, đều bật `--encrypted`). Cả 2 CloudWatch Alarms chuyển từ **`OK`** sang **`In alarm`** khi `BurstBalance < 20%`; đồ thị CloudWatch Dashboard và 228 điểm đo CSV ghi nhận `gp2 20 GiB` rơi tại phút **`31,17`** từ `3,099` → **`99,3 IOPS`** (giảm `31,2×`), còn `gp2 100 GiB` rơi tại phút **`33,50`** xuống **`299,0 IOPS`** (gấp **`3,01×`** nhờ dung lượng `100 GiB` — khớp lý thuyết AWS tới `~0,5%`).
- **Dọn dẹp sau phiên đo:** Toàn bộ EBS test volumes đều được detach & xóa sạch ngay cuối mỗi phiên (chỉ còn 1 ổ root `8 GiB` `vol-07c835bfa290b29e9`) và EC2 `i-040c2e3e987a68cac` đã dừng (`Stopped`); giữ CloudWatch Dashboard và 2 Alarms để nghiệm thu và dọn tổng thể ở Tuần 4.

[Quay lại mục lục báo cáo Tuần 3](README.md)
