#!/usr/bin/env python3
"""Generate AWS EBS cost-efficiency analysis (us-east-1) from benchmark results.

Reads `results/summary.csv` and `results/burst/gp2_burst_timeseries.csv`, combines
measured sustained IOPS/Throughput with official AWS us-east-1 EBS unit prices,
and exports `results/cost_analysis.csv` and `results/cost_analysis.md`.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Compute AWS EBS cost-efficiency tables.")
    parser.add_argument("--summary-csv", default="results/summary.csv")
    parser.add_argument("--burst-csv", default="results/burst/gp2_burst_timeseries.csv")
    parser.add_argument("--out-csv", default="results/cost_analysis.csv")
    parser.add_argument("--out-md", default="results/cost_analysis.md")
    args = parser.parse_args()

    summary_path = Path(args.summary_csv)
    burst_path = Path(args.burst_csv)
    if not summary_path.is_file():
        raise SystemExit(f"ERROR: summary CSV not found: {summary_path}")

    data: dict[tuple[str, str], dict] = {}
    with summary_path.open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            data[(row["profile"], row["workload"])] = row

    gp2_20_steady, gp2_100_steady = 99.3, 299.0
    if burst_path.is_file():
        with burst_path.open("r", encoding="utf-8") as fh:
            b_rows = list(csv.DictReader(fh))
        if len(b_rows) >= 6:
            tail = b_rows[-6:]
            gp2_20_steady = sum(float(r["gp2_20g_iops"]) for r in tail) / len(tail)
            gp2_100_steady = sum(float(r["gp2_100g_iops"]) for r in tail) / len(tail)

    std_iops = float(data[("standard_40g", "db_randread_4k")]["total_iops"])
    std_bw = float(data[("standard_40g", "backup_seqwrite_1m")]["total_bw_mibs"])
    gp2_20_bw = float(data[("gp2_20g", "backup_seqwrite_1m")]["total_bw_mibs"])
    gp2_100_bw = float(data[("gp2_100g", "backup_seqwrite_1m")]["total_bw_mibs"])
    gp3_def_iops = float(data[("gp3_50g_default", "db_randread_4k")]["total_iops"])
    gp3_def_bw = float(data[("gp3_50g_default", "backup_seqwrite_1m")]["total_bw_mibs"])
    gp3_enc_iops = float(data[("gp3_50g_encrypted", "db_randread_4k")]["total_iops"])
    gp3_enc_bw = float(data[("gp3_50g_encrypted", "backup_seqwrite_1m")]["total_bw_mibs"])
    raid0_iops = float(data[("raid0_2x_gp3_50g", "db_randread_4k")]["total_iops"])
    raid0_bw = float(data[("raid0_2x_gp3_50g", "backup_seqwrite_1m")]["total_bw_mibs"])

    # Official AWS us-east-1 EBS unit prices:
    # gp3: $0.08/GB-mo (includes 3,000 IOPS & 125 MiB/s); extra IOPS $0.005/IOPS-mo; extra BW $0.04/MB/s-mo
    # gp2: $0.10/GB-mo; baseline max(100, 3*GB) IOPS
    # standard (Magnetic): $0.05/GB-mo (+ $0.05 per 1M I/O requests)
    # sc1 (Cold HDD, min 125 GiB): $0.015/GB-mo
    rows = [
        {
            "config": "gp3_50g_default",
            "source": "Measured (Week 2)",
            "size_gib": 50,
            "unit_gb_usd": 0.080,
            "monthly_usd": 50 * 0.08,
            "sustained_4k_iops": round(gp3_def_iops, 1),
            "seq_1m_mibs": round(gp3_def_bw, 2),
            "usd_per_1k_iops": round((50 * 0.08) / (gp3_def_iops / 1000.0), 2),
            "usd_per_100mibs": round((50 * 0.08) / (gp3_def_bw / 100.0), 2),
            "notes": "Baseline 3,000 IOPS & 125 MiB/s miễn phí, không phụ thuộc burst",
        },
        {
            "config": "gp3_50g_encrypted",
            "source": "Measured (Week 3)",
            "size_gib": 50,
            "unit_gb_usd": 0.080,
            "monthly_usd": 50 * 0.08,
            "sustained_4k_iops": round(gp3_enc_iops, 1),
            "seq_1m_mibs": round(gp3_enc_bw, 2),
            "usd_per_1k_iops": round((50 * 0.08) / (gp3_enc_iops / 1000.0), 2),
            "usd_per_100mibs": round((50 * 0.08) / (gp3_enc_bw / 100.0), 2),
            "notes": "KMS aws/ebs AES-256: 0% phụ phí lưu trữ, overhead < 0.4%",
        },
        {
            "config": "raid0_2x_gp3_50g",
            "source": "Measured (Week 2)",
            "size_gib": 100,
            "unit_gb_usd": 0.080,
            "monthly_usd": 100 * 0.08,
            "sustained_4k_iops": round(raid0_iops, 1),
            "seq_1m_mibs": round(raid0_bw, 2),
            "usd_per_1k_iops": round((100 * 0.08) / (raid0_iops / 1000.0), 2),
            "usd_per_100mibs": round((100 * 0.08) / (raid0_bw / 100.0), 2),
            "notes": "Rẻ hơn 71.4% so với gp3 custom 100G 6K/250; cần backup/replication tầng DB",
        },
        {
            "config": "gp3_100g_custom_6k_250",
            "source": "AWS Spec Ref (SCP-blocked in Lab)",
            "size_gib": 100,
            "unit_gb_usd": 0.280,
            "monthly_usd": 100 * 0.08 + 3000 * 0.005 + 125 * 0.04,
            "sustained_4k_iops": 6000.0,
            "seq_1m_mibs": 250.00,
            "usd_per_1k_iops": round(28.0 / 6.0, 2),
            "usd_per_100mibs": round(28.0 / 2.5, 2),
            "notes": "$8 lưu trữ + $15 (3K IOPS thêm) + $5 (125 MiB/s thêm) = $28/tháng; an toàn 1 volume",
        },
        {
            "config": "gp2_20g (post-burst)",
            "source": "Measured (Week 2 + Week 3 burst)",
            "size_gib": 20,
            "unit_gb_usd": 0.100,
            "monthly_usd": 20 * 0.10,
            "sustained_4k_iops": round(gp2_20_steady, 1),
            "seq_1m_mibs": round(gp2_20_bw, 2),
            "usd_per_1k_iops": round((20 * 0.10) / (gp2_20_steady / 1000.0), 2),
            "usd_per_100mibs": round((20 * 0.10) / (gp2_20_bw / 100.0), 2),
            "notes": "Sau 31.17 phút tải liên tục tụt từ 3,099 xuống 99.3 IOPS (đắt gấp 15.1× gp3)",
        },
        {
            "config": "gp2_100g (post-burst)",
            "source": "Measured (Week 2 + Week 3 burst)",
            "size_gib": 100,
            "unit_gb_usd": 0.100,
            "monthly_usd": 100 * 0.10,
            "sustained_4k_iops": round(gp2_100_steady, 1),
            "seq_1m_mibs": round(gp2_100_bw, 2),
            "usd_per_1k_iops": round((100 * 0.10) / (gp2_100_steady / 1000.0), 2),
            "usd_per_100mibs": round((100 * 0.10) / (gp2_100_bw / 100.0), 2),
            "notes": "Sau 33.50 phút tụt xuống 299.0 IOPS; muốn 3K IOPS bền vững cần mua 1 TiB ($100/tháng)",
        },
        {
            "config": "standard_40g (HDD)",
            "source": "Measured (Week 2)",
            "size_gib": 40,
            "unit_gb_usd": 0.050,
            "monthly_usd": 40 * 0.05,
            "sustained_4k_iops": round(std_iops, 1),
            "seq_1m_mibs": round(std_bw, 2),
            "usd_per_1k_iops": round((40 * 0.05) / (std_iops / 1000.0), 2),
            "usd_per_100mibs": round((40 * 0.05) / (std_bw / 100.0), 2),
            "notes": "Chưa gồm phí $0.05 / 1M I/O requests; latency 4K 638 ms nên không dùng cho OLTP",
        },
        {
            "config": "sc1_125g (Cold HDD min)",
            "source": "AWS Spec Ref (Policy-blocked in Lab)",
            "size_gib": 125,
            "unit_gb_usd": 0.015,
            "monthly_usd": round(125 * 0.015, 2),
            "sustained_4k_iops": None,
            "seq_1m_mibs": 10.0,
            "usd_per_1k_iops": None,
            "usd_per_100mibs": 18.75,
            "notes": "Rẻ nhất theo GB ($0.015/GB-tháng, 125 GiB min: 1.5 MiB/s base / 10 MiB/s burst; 1 TiB: $15.36/tháng)",
        },
    ]

    out_csv = Path(args.out_csv)
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "config",
        "source",
        "size_gib",
        "unit_gb_usd",
        "monthly_usd",
        "sustained_4k_iops",
        "seq_1m_mibs",
        "usd_per_1k_iops",
        "usd_per_100mibs",
        "notes",
    ]
    with out_csv.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)

    lines = [
        "# Phân tích chi phí hiệu năng Amazon EBS (`us-east-1`)",
        "",
        "Tổng hợp từ đơn giá công bố chính thức của AWS tại Region `us-east-1` kết hợp số liệu đo thực tế trong [`results/summary.csv`](summary.csv) và [`results/burst/gp2_burst_timeseries.csv`](burst/gp2_burst_timeseries.csv).",
        "",
        "## 1. Bảng so sánh chi phí theo dung lượng (`$/GB-tháng`) và hiệu năng duy trì (`$/1,000 IOPS-tháng`)",
        "",
        "| Cấu hình | Nguồn dữ liệu | Dung lượng (GiB) | Đơn giá hiệu dụng (`$/GB-tháng`) | Chi phí tháng (`$/tháng`) | IOPS 4K duy trì | Throughput 1M (MiB/s) | Chi phí / `1,000 IOPS` (`$/tháng`) | Ghi chú |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for r in rows:
        iops_str = f"`{r['sustained_4k_iops']:,.1f}`" if r["sustained_4k_iops"] is not None else "N/A *(HDD lạnh)*"
        c1k_str = f"**`${r['usd_per_1k_iops']:.2f}`**" if r["usd_per_1k_iops"] is not None else "N/A"
        lines.append(
            f"| `{r['config']}` | {r['source']} | {r['size_gib']} | `${r['unit_gb_usd']:.3f}` | `${r['monthly_usd']:.2f}` | {iops_str} | `{r['seq_1m_mibs']:.2f}` | {c1k_str} | {r['notes']} |"
        )

    gp2_20_c1k = round((20 * 0.10) / (gp2_20_steady / 1000.0), 2)
    gp2_100_c1k = round((100 * 0.10) / (gp2_100_steady / 1000.0), 2)
    gp3_c1k = round((50 * 0.08) / (gp3_def_iops / 1000.0), 2)

    lines.extend(
        [
            "",
            "## 2. Kết luận tối ưu chi phí (Cost Optimization)",
            "",
            "1. **`gp3` (`--encrypted`) vượt trội tuyệt đối so với `gp2` cho workload Database & Log:**",
            "   - Đơn giá lưu trữ `gp3` (`$0.08/GB-tháng`) rẻ hơn `gp2` (`$0.10/GB-tháng`) đúng **20%**, lại đi kèm sẵn **`3,000 IOPS` & `125 MiB/s` duy trì vĩnh viễn** không phụ thuộc dung lượng và không lo cạn burst credit.",
            f"   - Sau khi cạn burst (Tuần 3), `gp2 20 GiB` tốn **`${gp2_20_c1k:.2f} / 1,000 IOPS-tháng`** và `gp2 100 GiB` tốn **`${gp2_100_c1k:.2f} / 1,000 IOPS-tháng`** — đắt gấp **`{gp2_20_c1k / gp3_c1k:.1f}×` đến `{gp2_100_c1k / gp3_c1k:.1f}×`** so với `gp3 50 GiB` (**`${gp3_c1k:.2f} / 1,000 IOPS-tháng`**). Để `gp2` duy trì được `3,000 IOPS` liên tục không cần burst, hệ thống buộc phải mua tới `1,000 GiB` (`$100/tháng`) thay vì chỉ `$4/tháng` với `gp3 50 GiB` (**tiết kiệm 96%** cho DB dung lượng nhỏ cần IOPS cao).",
            "   - Bật mã hóa **AWS KMS (`aws/ebs`)** trên `gp3` có **0% phụ phí lưu trữ** (`$4.00/tháng`) và **overhead hiệu năng `< 0,4%`** (xem [`charts/06-encryption-overhead.png`](charts/06-encryption-overhead.png)).",
            "2. **Đạt `6,000 IOPS / 250 MiB/s` với `100 GiB`: `RAID 0 (2×gp3 50 GiB)` tiết kiệm 71,4% so với `gp3` custom:**",
            "   - Một ổ đơn `gp3 100 GiB` cấu hình custom `6,000 IOPS` + `250 MiB/s` trên production tốn **`$28.00/tháng`** (`$8` lưu trữ + `$15` cho `3,000 IOPS` thêm + `$5` cho `125 MiB/s` thêm → `$4.67 / 1,000 IOPS`).",
            "   - Ghép **RAID 0 từ `2 × gp3 50 GiB`** đạt thực đo **`5,994 IOPS` & `250,3 MiB/s`** với tổng chi phí chỉ **`$8.00/tháng`** (`$1.33 / 1,000 IOPS`, **giảm `$20/tháng` = `71,4%`**) vì tận dụng miễn phí `3,000 IOPS / 125 MiB/s` mặc định của từng volume — đổi lại phải có cơ chế backup/replication ở tầng ứng dụng hoặc Database do RAID 0 không chịu lỗi đĩa đơn.",
            "3. **Lưu trữ lạnh dung lượng lớn (`Backup / Archive`):**",
            "   - `sc1` có giá **`$0.015/GB-tháng`** — rẻ hơn `gp3` **`5,33×`** và rẻ hơn `gp2` **`6,67×`** (`1 TiB` chỉ `$15.36/tháng` so với `$81.92/tháng` của `gp3`), tối ưu cho dữ liệu đọc/ghi tuần tự dung lượng lớn trên production (hoặc dùng Amazon S3 nếu truy cập dạng object).",
            "   - `standard` (Magnetic HDD) có đơn giá lưu trữ `$0.05/GB-tháng` nhưng phát sinh thêm phí **`$0.05 / 1 triệu I/O requests`** và độ trễ 4K tới `638 ms`, nên không phù hợp vận hành lâu dài cho workload I/O cao.",
            "",
            "![Biểu đồ phân tích hiệu quả chi phí Amazon EBS](charts/07-cost-efficiency.png)",
            "",
        ]
    )

    out_md = Path(args.out_md)
    out_md.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {out_csv} and {out_md}")


if __name__ == "__main__":
    main()
