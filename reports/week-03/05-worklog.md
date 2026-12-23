# 5. Nhật ký công việc (Worklog)

**Sinh viên thực hiện:** Nguyễn Mai Nhựt Tân — MSSV: `24110322`  
**Tổng thời gian thực hiện Tuần 3:** `9,0 giờ` *(đạt yêu cầu tối thiểu ≥ 8 giờ/tuần; commit rải theo tiến độ ngày `22/12` – `23/12/2026`)*

| STT | Công việc Tuần 3 | Thời lượng (giờ) | Minh chứng / Sản phẩm |
| --- | --- | --- | --- |
| 1 | Rà soát nhận xét GVHD Tuần 2; viết `scripts/plot_charts.py` sinh 4 biểu đồ so sánh đầu tiên, `scripts/run_gp2_burst_test.sh` và công cụ CLI tự động hóa `infra/ebs_lifecycle.py` (`22/12`) | 2,5 | [`scripts/plot_charts.py`](../../scripts/plot_charts.py), [`infra/ebs_lifecycle.py`](../../infra/ebs_lifecycle.py), commit `0a79a78` |
| 2 | Thắt chặt bảo mật: gỡ toàn bộ Inbound SSH `TCP 22` trên `sg-00d8a796e07cb789b` (chỉ giữ Session Manager), tạo & đo `gp3_50g_encrypted` (`vol-0c8fb318f76a0ca81`, KMS `aws/ebs`), cập nhật `summary.csv` & 4 biểu đồ, dọn volume + Stop EC2 (`22/12`) | 2,0 | [02-security-and-encryption.md](02-security-and-encryption.md), ảnh `01`–`05`, commit `59797e7` |
| 3 | Tạo 2 ổ `gp2` encrypted (`20 GiB` & `100 GiB`), dựng CloudWatch Dashboard `ebs-benchmark-monitoring` & 2 Alarm `BurstBalance < 20%`, chạy xả cạn burst song song 38 phút (`228` điểm đo), vẽ biểu đồ thứ 5 `05-gp2-burst-exhaustion.png`, xóa volume + Stop EC2 (`23/12`) | 2,5 | [03-cloudwatch-and-gp2-burst.md](03-cloudwatch-and-gp2-burst.md), ảnh `06`–`10`, commit `bccbe44` |
| 4 | Đối chiếu 11 ảnh minh chứng với số liệu CloudWatch & CSV, hoàn thiện bộ báo cáo Markdown Tuần 3, bảng khuyến nghị workload, bản Word `baoCaoTuan3.docx` và cập nhật `README.md` (`23/12`) | 2,0 | [README.md](README.md), [04-charts-and-automation.md](04-charts-and-automation.md), [baoCaoTuan3.docx](baoCaoTuan3.docx) |
| | **Tổng cộng** | **9,0** | |

AI hỗ trợ: viết script vẽ biểu đồ Pillow, script xả burst `gp2` và CLI tự động hóa `infra/ebs_lifecycle.py`, xử lý đồng bộ Git trên Session Manager, đối chiếu số liệu thực đo với lý thuyết AWS và biên soạn báo cáo Tuần 3.

[Quay lại mục lục báo cáo Tuần 3](README.md)
