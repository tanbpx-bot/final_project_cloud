# 5. Nhật ký công việc (Worklog)

**Sinh viên thực hiện:** Nguyễn Mai Nhựt Tân — MSSV: `24110322`  
**Tổng thời gian thực hiện Tuần 2:** `8,5 giờ` *(đạt yêu cầu tối thiểu ≥ 8 giờ/tuần)*

| STT | Công việc Tuần 2 | Thời lượng (giờ) | Minh chứng / Sản phẩm |
| --- | --- | --- | --- |
| 1 | Rà soát nhận xét GVHD Tuần 1, thiết kế phương án thay thế `sc1` và viết bộ script chuẩn hóa (`setup_env.sh`, `run_benchmark.sh`, `setup_raid0.sh`, `parse_results.py`, `.gitattributes`), kiểm thử cú pháp Bash/Python | 2,5 | [`scripts/`](../../scripts/README.md), commit `f52c69e` |
| 2 | Chạy kiểm tra `--dry-run` trên CloudShell (`standard` OK, `st1` bị `Pvoclabs2` chặn, `gp3` custom bị SCP `p-ccsqu1m4` chặn, `m6i.large` khả dụng); khởi chạy EC2 `i-040c2e3e987a68cac`, xử lý kết nối an toàn qua Session Manager và cài đặt công cụ đo | 1,5 | [02-aws-learner-lab.md](02-aws-learner-lab.md), ảnh `01`–`05` |
| 3 | Thực hiện tạo, gắn, đo đủ 30 lượt `fio` trên 5 cấu hình (`gp2_20g`, `gp2_100g`, `gp3_50g_default`, `standard_40g`, `raid0_2x_gp3_50g` bằng `mdadm`), sao lưu lên S3, xóa sạch EBS test volumes và dừng EC2 cuối buổi (`16/12/2026`) | 2,5 | [`results/raw/`](../../results/raw/), ảnh `06`–`14` |
| 4 | Giải nén, vá tương thích Python 3.9 cho `parse_results.py`, sinh `summary.csv` / `summary.md`, phân tích số liệu IOPS/Throughput/Latency, biên soạn báo cáo Markdown & Word Tuần 2 và kiểm tra 18 ảnh minh chứng | 2,0 | [`results/summary.md`](../../results/summary.md), [04-benchmark-results.md](04-benchmark-results.md), [baoCaoTuan2.docx](baoCaoTuan2.docx) |
| | **Tổng cộng** | **8,5** | |

AI hỗ trợ: viết và kiểm tra bộ script `fio`/`mdadm`/parser, chẩn đoán lỗi kết nối mạng chuyển sang Session Manager, đối chiếu kết quả đo JSON với ảnh minh chứng và biên soạn báo cáo Tuần 2.

[Quay lại mục lục báo cáo Tuần 2](README.md)
