# 2. Kiểm tra chính sách Learner Lab và phương án thay thế `sc1`

## 2.1 Kiểm tra `--dry-run` các loại HDD thay thế, `gp3` custom và EC2 `.large`

Đầu phiên Tuần 2 (`16/12/2026`), sinh viên chạy kiểm tra `--dry-run` (chi phí `$0`) trên AWS CloudShell tại `us-east-1a` (Account ID `381492117644`) để xác định chính xác giới hạn của môi trường Learner Lab trước khi tạo tài nguyên thật:

| Hạng mục kiểm tra | Tham số `--dry-run` / CLI | Kết quả thực tế trên Learner Lab | Kết luận |
| --- | --- | --- | --- |
| `standard` (Magnetic HDD) | `--volume-type standard --size 50` | `DryRunOperation` (*Request would have succeeded*) | **Được phép** — dùng làm HDD thay thế `sc1` |
| `st1` (Throughput HDD) | `--volume-type st1 --size 125` | `UnauthorizedOperation` (*explicit deny* bởi `policy/Pvoclabs2`) | **Bị chặn** (tương tự `sc1`) |
| `gp3` mặc định | `--volume-type gp3 --size 50 --iops 3000 --throughput 125` | `DryRunOperation` (*Request would have succeeded*) | **Được phép** |
| `gp3` custom IOPS (`4000`, `6000`) | `--iops 4000 --throughput 125` và `--iops 6000 --throughput 125` | `UnauthorizedOperation` (*explicit deny* bởi SCP `p-ccsqu1m4`) | **Bị chặn ở mức tổ chức (SCP)** |
| `gp3` custom Throughput (`200`, `250`, `500`) | `--iops 3000 --throughput 200/250/500` | `UnauthorizedOperation` (*explicit deny* bởi SCP `p-ccsqu1m4`) | **Bị chặn ở mức tổ chức (SCP)** |
| EC2 `.large` tại `us-east-1a` | `describe-instance-type-offerings` | Khả dụng đủ `m6i.large`, `m5.large`, `c5.large` | Chọn **`m6i.large`** (EBS burst 10 Gbps / 40,000 IOPS) |

## 2.2 Phương án thay thế chính thức cho `sc1` và xử lý giới hạn SCP `gp3`

1. **Phương án thay thế cho `sc1` (Cold HDD):**
   - Vì cả hai dòng HDD thế hệ mới của AWS (`sc1` và `st1`) đều bắt buộc dung lượng tối thiểu `125 GiB` và bị `policy/Pvoclabs2` chặn tạo, sinh viên áp dụng phương án thay thế hai lớp:
     - **Đo thực nghiệm HDD thật trên AWS:** Sử dụng loại **`standard` (EBS Magnetic HDD — dung lượng `40 GiB ≤ 100 GiB`)** đã được Learner Lab cho phép (`DryRunOperation`) để đo thật toàn bộ 6 kịch bản `fio`, giúp có số liệu thực chứng đối chiếu trực tiếp giữa **HDD truyền thống (`standard`)** và **SSD (`gp2`/`gp3`)** trên cùng máy EC2 `m6i.large`.
     - **Đối chiếu định lượng với đặc tả `sc1`:** Kết hợp số liệu đo thật của `standard_40g` với thông số và đơn giá chính thức của AWS cho `sc1` (`12 MiB/s/TiB` baseline, `80 MiB/s/TiB` burst, trần `250 MiB/s`, tối đa `250 IOPS` ở block `1 MiB`, giá `$0.015/GB-tháng`) khi lập bảng khuyến nghị workload Backup/Archive.
2. **Xử lý giới hạn `gp3` custom dưới SCP `p-ccsqu1m4`:**
   - Do Service Control Policy `arn:aws:organizations::533267345189:policy/o-04dqyco1dh/service_control_policy/p-ccsqu1m4` chỉ cho phép tạo `gp3` ở mức free baseline (`3,000 IOPS` / `125 MiB/s`), sinh viên ghi nhận bằng chứng CLI từ chối (`02-week2-dryrun-gp3-scp-limit.png`) và sử dụng **RAID 0 ghép 2 volume `gp3 50 GiB` mặc định (`raid0_2x_gp3_50g`)** để chứng minh khả năng nhân đôi hiệu năng lên **`~6,000 IOPS` và `~250 MiB/s`** mà không cần trả phí provisioned IOPS/throughput.

[Quay lại mục lục báo cáo Tuần 2](README.md)
