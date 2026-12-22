#!/usr/bin/env python3
"""Parse fio JSON outputs in results/raw/ into summary.csv and summary.md.

Zero external dependencies (Python 3 standard library only).

Usage:
    python3 scripts/parse_results.py --raw-dir results/raw --out-csv results/summary.csv --out-md results/summary.md
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

WORKLOAD_ORDER = [
    "db_randread_4k",
    "db_randwrite_4k",
    "db_randrw_8k",
    "log_seqwrite_128k",
    "backup_seqread_1m",
    "backup_seqwrite_1m",
]

WORKLOAD_LABELS = {
    "db_randread_4k": "Database OLTP — 4K Random Read (iodepth=32, numjobs=4)",
    "db_randwrite_4k": "Database OLTP — 4K Random Write (iodepth=32, numjobs=4)",
    "db_randrw_8k": "Database OLTP — 8K Random Read/Write 70/30 (iodepth=32, numjobs=4)",
    "log_seqwrite_128k": "Log / WAL — 128K Sequential Write (iodepth=16, numjobs=1)",
    "backup_seqread_1m": "Backup / Archive — 1M Sequential Read (iodepth=16, numjobs=2)",
    "backup_seqwrite_1m": "Backup / Archive — 1M Sequential Write (iodepth=16, numjobs=2)",
}

PROFILE_ORDER = [
    "standard_40g",
    "standard_50g",
    "gp2_20g",
    "gp2_100g",
    "gp3_50g_default",
    "gp3_50g_encrypted",
    "gp3_50g_custom_6000iops",
    "gp3_50g_throughput_500mbs",
    "raid0_2x_gp3_50g",
]


def bw_to_mibs(section: dict) -> float:
    """Convert fio bandwidth fields to MiB/s."""
    if "bw_bytes" in section:
        return float(section["bw_bytes"]) / (1024.0 * 1024.0)
    return float(section.get("bw", 0.0)) / 1024.0


def lat_ns_to_ms(section: dict, percentile_key: str | None = None) -> float:
    """Extract completion latency (clat_ns) mean or percentile in milliseconds."""
    clat = section.get("clat_ns") or {}
    if percentile_key is None:
        return float(clat.get("mean", 0.0)) / 1_000_000.0
    percentiles = clat.get("percentile") or {}
    return float(percentiles.get(percentile_key, 0.0)) / 1_000_000.0


def load_metadata(raw_dir: Path) -> dict[str, dict]:
    meta_map: dict[str, dict] = {}
    for path in sorted(raw_dir.glob("*__meta.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            profile = data.get("profile") or path.name.split("__meta.json")[0]
            meta_map[profile] = data
        except Exception as exc:
            print(f"Warning: could not read metadata {path.name}: {exc}")
    return meta_map


def parse_fio_file(path: Path, meta_map: dict[str, dict]) -> dict | None:
    stem = path.stem
    if "__" not in stem or stem.endswith("__meta"):
        return None
    profile, workload = stem.split("__", 1)

    data = json.loads(path.read_text(encoding="utf-8"))
    jobs = data.get("jobs") or []
    if not jobs:
        return None
    job = jobs[0]
    read_s = job.get("read") or {}
    write_s = job.get("write") or {}

    read_iops = float(read_s.get("iops", 0.0))
    write_iops = float(write_s.get("iops", 0.0))
    total_iops = read_iops + write_iops

    read_bw = bw_to_mibs(read_s)
    write_bw = bw_to_mibs(write_s)
    total_bw = read_bw + write_bw

    meta = meta_map.get(profile, {})
    return {
        "profile": profile,
        "workload": workload,
        "instance_type": meta.get("instance_type", ""),
        "device_size_gib": meta.get("device_size_gib", ""),
        "read_iops": round(read_iops, 2),
        "write_iops": round(write_iops, 2),
        "total_iops": round(total_iops, 2),
        "read_bw_mibs": round(read_bw, 2),
        "write_bw_mibs": round(write_bw, 2),
        "total_bw_mibs": round(total_bw, 2),
        "read_lat_avg_ms": round(lat_ns_to_ms(read_s), 3),
        "read_lat_p95_ms": round(lat_ns_to_ms(read_s, "95.000000"), 3),
        "read_lat_p99_ms": round(lat_ns_to_ms(read_s, "99.000000"), 3),
        "write_lat_avg_ms": round(lat_ns_to_ms(write_s), 3),
        "write_lat_p95_ms": round(lat_ns_to_ms(write_s, "95.000000"), 3),
        "write_lat_p99_ms": round(lat_ns_to_ms(write_s, "99.000000"), 3),
        "source_file": path.name,
    }


def sort_key(row: dict) -> tuple[int, str, int, str]:
    w = row["workload"]
    p = row["profile"]
    w_idx = WORKLOAD_ORDER.index(w) if w in WORKLOAD_ORDER else len(WORKLOAD_ORDER)
    p_idx = PROFILE_ORDER.index(p) if p in PROFILE_ORDER else len(PROFILE_ORDER)
    return (w_idx, w, p_idx, p)


def write_csv(rows: list[dict], out_csv: Path) -> None:
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "profile",
        "workload",
        "instance_type",
        "device_size_gib",
        "read_iops",
        "write_iops",
        "total_iops",
        "read_bw_mibs",
        "write_bw_mibs",
        "total_bw_mibs",
        "read_lat_avg_ms",
        "read_lat_p95_ms",
        "read_lat_p99_ms",
        "write_lat_avg_ms",
        "write_lat_p95_ms",
        "write_lat_p99_ms",
        "source_file",
    ]
    with out_csv.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_markdown(rows: list[dict], out_md: Path) -> None:
    out_md.parent.mkdir(parents=True, exist_ok=True)
    grouped: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        grouped[row["workload"]].append(row)

    ordered_workloads = [w for w in WORKLOAD_ORDER if w in grouped] + sorted(
        w for w in grouped if w not in WORKLOAD_ORDER
    )

    lines = [
        "# Tổng hợp kết quả Benchmark Amazon EBS",
        "",
        "Dữ liệu được trích xuất tự động từ các file JSON gốc của `fio` trong thư mục [`raw/`](raw/) bằng script [`scripts/parse_results.py`](../scripts/parse_results.py). File dữ liệu bảng CSV: [`summary.csv`](summary.csv).",
        "",
    ]

    for w in ordered_workloads:
        title = WORKLOAD_LABELS.get(w, w)
        lines.append(f"## {title}")
        lines.append("")
        lines.append(
            "| Cấu hình (`profile`) | Instance | Read IOPS | Write IOPS | Total IOPS | Total Throughput (MiB/s) | Read Avg / p95 (ms) | Write Avg / p95 (ms) | File JSON |"
        )
        lines.append("| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |")
        for r in grouped[w]:
            r_lat = f"{r['read_lat_avg_ms']:.2f} / {r['read_lat_p95_ms']:.2f}" if r["read_iops"] > 0 else "—"
            w_lat = f"{r['write_lat_avg_ms']:.2f} / {r['write_lat_p95_ms']:.2f}" if r["write_iops"] > 0 else "—"
            inst = r["instance_type"] or "—"
            lines.append(
                f"| `{r['profile']}` | `{inst}` | {r['read_iops']:,.1f} | {r['write_iops']:,.1f} | **{r['total_iops']:,.1f}** | **{r['total_bw_mibs']:,.2f}** | {r_lat} | {w_lat} | [{r['source_file']}](raw/{r['source_file']}) |"
            )
        lines.append("")

    out_md.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse fio JSON outputs into CSV and Markdown summary tables.")
    parser.add_argument("--raw-dir", default="results/raw", help="Directory containing <profile>__<workload>.json files")
    parser.add_argument("--out-csv", default="results/summary.csv", help="Output CSV path")
    parser.add_argument("--out-md", default="results/summary.md", help="Output Markdown summary path")
    args = parser.parse_args()

    raw_dir = Path(args.raw_dir)
    if not raw_dir.is_dir():
        raise SystemExit(f"ERROR: raw directory does not exist: {raw_dir}")

    meta_map = load_metadata(raw_dir)
    rows: list[dict] = []
    for path in sorted(raw_dir.glob("*.json")):
        if path.name.endswith("__meta.json"):
            continue
        row = parse_fio_file(path, meta_map)
        if row:
            rows.append(row)

    if not rows:
        raise SystemExit(f"ERROR: no fio result JSON files found in {raw_dir}")

    rows.sort(key=sort_key)
    write_csv(rows, Path(args.out_csv))
    write_markdown(rows, Path(args.out_md))
    print(f"Parsed {len(rows)} benchmark runs -> {args.out_csv} and {args.out_md}")


if __name__ == "__main__":
    main()
