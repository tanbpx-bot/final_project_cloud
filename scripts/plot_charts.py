#!/usr/bin/env python3
"""Generate publication-quality PNG comparison charts from EBS benchmark results.

Reads `results/summary.csv` (and optionally `results/burst/gp2_burst_timeseries.csv`)
and writes crisp 2x-supersampled PNG charts into `results/charts/` using Pillow.

Usage:
    python3 scripts/plot_charts.py \
        --summary-csv results/summary.csv \
        --burst-csv results/burst/gp2_burst_timeseries.csv \
        --out-dir results/charts
"""

from __future__ import annotations

import argparse
import csv
import math
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PROFILE_META = {
    "standard_40g": ("standard 40G\n(HDD)", "#64748B"),
    "gp2_20g": ("gp2 20G\n(burst)", "#0284C7"),
    "gp2_100g": ("gp2 100G\n(burst)", "#0369A1"),
    "gp3_50g_default": ("gp3 50G\n(default)", "#0D9488"),
    "gp3_50g_encrypted": ("gp3 50G\n(encrypted)", "#059669"),
    "raid0_2x_gp3_50g": ("RAID 0\n(2×gp3 50G)", "#7C3AED"),
}

PROFILE_ORDER = list(PROFILE_META.keys())


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
        if bold
        else [
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    )
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def draw_dashed_h(draw: ImageDraw.ImageDraw, x1: int, x2: int, y: int, color: str, width: int = 2, dash: int = 14) -> None:
    x = x1
    while x < x2:
        draw.line([(x, y), (min(x + dash, x2), y)], fill=color, width=width)
        x += dash * 2


def draw_dashed_v(draw: ImageDraw.ImageDraw, x: int, y1: int, y2: int, color: str, width: int = 2, dash: int = 14) -> None:
    y = y1
    while y < y2:
        draw.line([(x, y), (x, min(y + dash, y2))], fill=color, width=width)
        y += dash * 2


def draw_multiline_center(draw: ImageDraw.ImageDraw, cx: int, top_y: int, text: str, font, fill: str, line_gap: int = 6) -> None:
    lines = text.split("\n")
    y = top_y
    for line in lines:
        draw.text((cx, y), line, font=font, fill=fill, anchor="ma")
        bbox = draw.textbbox((cx, y), line, font=font, anchor="ma")
        y = bbox[3] + line_gap


def new_canvas(w: int = 2400, h: int = 1360) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (w, h), "#FFFFFF")
    return img, ImageDraw.Draw(img)


def save_supersampled(img: Image.Image, out_path: Path, target_w: int = 1600) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ratio = target_w / img.width
    target_h = int(round(img.height * ratio))
    resized = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
    resized.save(out_path, "PNG", optimize=True)
    print(f"Saved chart: {out_path} ({target_w}x{target_h})")


def draw_header(draw: ImageDraw.ImageDraw, w: int, title: str, subtitle: str) -> None:
    f_title = load_font(44, bold=True)
    f_sub = load_font(26, bold=False)
    draw.text((w // 2, 50), title, font=f_title, fill="#0F172A", anchor="ma")
    draw.text((w // 2, 110), subtitle, font=f_sub, fill="#475569", anchor="ma")


def draw_legend(draw: ImageDraw.ImageDraw, center_x: int, y: int, items: list[tuple[str, str]]) -> None:
    f_leg = load_font(25, bold=True)
    box_w, gap_in, gap_item = 34, 12, 46
    widths = []
    for label, _ in items:
        tb = draw.textbbox((0, 0), label, font=f_leg)
        widths.append(box_w + gap_in + (tb[2] - tb[0]))
    total_w = sum(widths) + gap_item * (len(items) - 1)
    x = center_x - total_w // 2
    for (label, color), item_w in zip(items, widths):
        draw.rounded_rectangle([x, y, x + box_w, y + 24], radius=5, fill=color)
        draw.text((x + box_w + gap_in, y + 12), label, font=f_leg, fill="#1E293B", anchor="lm")
        x += item_w + gap_item


def draw_grouped_bar_chart(
    out_path: Path,
    title: str,
    subtitle: str,
    y_label: str,
    profiles: list[str],
    series: list[tuple[str, str, list[float]]],
    y_max: float,
    y_step: float,
    ref_lines: list[tuple[float, str, str]] | None = None,
    val_fmt: str = "{:,.0f}",
) -> None:
    W, H = 2400, 1420
    img, draw = new_canvas(W, H)
    draw_header(draw, W, title, subtitle)
    draw_legend(draw, W // 2, 168, [(name, col) for name, col, _ in series])

    px1, py1, px2, py2 = 220, 240, W - 110, H - 180
    pw, ph = px2 - px1, py2 - py1
    draw.rectangle([px1, py1, px2, py2], fill="#F8FAFC", outline="#CBD5E1", width=2)

    f_axis = load_font(24, bold=False)
    f_axis_b = load_font(27, bold=True)
    f_val = load_font(22, bold=True)
    f_ref = load_font(22, bold=True)

    # Y gridlines & ticks
    ticks = int(round(y_max / y_step))
    for i in range(ticks + 1):
        val = i * y_step
        y = int(round(py2 - (val / y_max) * ph))
        if i > 0:
            draw.line([(px1, y), (px2, y)], fill="#E2E8F0", width=2)
        draw.text((px1 - 18, y), f"{val:,.0f}", font=f_axis, fill="#334155", anchor="rm")

    # Y-axis label (vertical rotated via temp image)
    lbl_img = Image.new("RGBA", (500, 60), (255, 255, 255, 0))
    ImageDraw.Draw(lbl_img).text((250, 30), y_label, font=f_axis_b, fill="#0F172A", anchor="mm")
    rot = lbl_img.rotate(90, expand=True)
    img.paste(rot, (62, py1 + (ph - rot.height) // 2), rot)

    # Reference lines
    for r_val, r_label, r_col in (ref_lines or []):
        ry = int(round(py2 - (r_val / y_max) * ph))
        draw_dashed_h(draw, px1, px2, ry, color=r_col, width=3, dash=16)
        tb = draw.textbbox((px1 + 16, ry - 12), r_label, font=f_ref, anchor="lb")
        draw.rectangle([tb[0] - 6, tb[1] - 3, tb[2] + 6, tb[3] + 3], fill="#FFFFFF")
        draw.text((px1 + 16, ry - 12), r_label, font=f_ref, fill=r_col, anchor="lb")

    # Bars
    n_groups = len(profiles)
    n_series = len(series)
    group_w = pw / n_groups
    bar_area = group_w * 0.72
    bar_gap = 12
    bar_w = (bar_area - bar_gap * (n_series - 1)) / n_series

    for g_idx, prof in enumerate(profiles):
        g_left = px1 + g_idx * group_w + (group_w - bar_area) / 2
        g_cx = int(round(px1 + (g_idx + 0.5) * group_w))
        for s_idx, (_, color, values) in enumerate(series):
            val = values[g_idx]
            bx1 = int(round(g_left + s_idx * (bar_w + bar_gap)))
            bx2 = int(round(bx1 + bar_w))
            bh = max(4, int(round((val / y_max) * ph)))
            by1 = py2 - bh
            draw.rounded_rectangle([bx1, by1, bx2, py2], radius=6, fill=color)
            draw.text(((bx1 + bx2) // 2, by1 - 10), val_fmt.format(val), font=f_val, fill="#0F172A", anchor="mb")

        label = PROFILE_META.get(prof, (prof, "#334155"))[0]
        draw_multiline_center(draw, g_cx, py2 + 18, label, f_axis_b, "#1E293B")

    # Baseline axis
    draw.line([(px1, py2), (px2, py2)], fill="#334155", width=3)
    draw.text(
        (W // 2, H - 36),
        "Nguồn: Kết quả đo thực tế bằng fio trên AWS Learner Lab (EC2 m6i.large, us-east-1a) — Nguyễn Mai Nhựt Tân (24110322)",
        font=load_font(21, bold=False),
        fill="#64748B",
        anchor="mb",
    )
    save_supersampled(img, out_path)


def draw_latency_chart(out_path: Path, profiles: list[str], data: dict[tuple[str, str], dict]) -> None:
    W, H = 2400, 1420
    img, draw = new_canvas(W, H)
    draw_header(
        draw,
        W,
        "Completion Latency Comparison — Avg & p95 Latency (ms)",
        "Lower is better | Left: Database 4K RandRead (Log scale) | Right: Log 128K SeqWrite (Linear scale)",
    )
    draw_legend(draw, W // 2, 168, [("Avg Latency (ms)", "#2563EB"), ("p95 Latency (ms)", "#F59E0B")])

    f_subt = load_font(29, bold=True)
    f_axis = load_font(22, bold=False)
    f_xlab = load_font(21, bold=True)
    f_val = load_font(19, bold=True)

    # Panel 1: 4K RandRead (log scale 1 .. 1500 ms)
    l_x1, l_y1, l_x2, l_y2 = 175, 275, 1170, H - 190
    l_w, l_h = l_x2 - l_x1, l_y2 - l_y1
    draw.text(((l_x1 + l_x2) // 2, 232), "Database 4K RandRead (Logarithmic Scale)", font=f_subt, fill="#1E3A8A", anchor="ma")
    draw.rectangle([l_x1, l_y1, l_x2, l_y2], fill="#F8FAFC", outline="#CBD5E1", width=2)

    log_min, log_max = math.log10(1.0), math.log10(1500.0)
    for tick in [1, 5, 10, 20, 50, 100, 200, 500, 1000]:
        frac = (math.log10(tick) - log_min) / (log_max - log_min)
        y = int(round(l_y2 - frac * l_h))
        draw.line([(l_x1, y), (l_x2, y)], fill="#E2E8F0", width=2)
        draw.text((l_x1 - 14, y), f"{tick}", font=f_axis, fill="#334155", anchor="rm")

    n = len(profiles)
    gw = l_w / n
    bw = (gw * 0.72 - 10) / 2
    for idx, prof in enumerate(profiles):
        row = data[(prof, "db_randread_4k")]
        avg_ms = max(1.0, float(row["read_lat_avg_ms"]))
        p95_ms = max(1.0, float(row["read_lat_p95_ms"]))
        gl = l_x1 + idx * gw + (gw * 0.14)
        for s_i, (val, col) in enumerate([(avg_ms, "#2563EB"), (p95_ms, "#F59E0B")]):
            bx1 = int(round(gl + s_i * (bw + 10)))
            bx2 = int(round(bx1 + bw))
            frac = (math.log10(val) - log_min) / (log_max - log_min)
            by1 = int(round(l_y2 - frac * l_h))
            draw.rounded_rectangle([bx1, by1, bx2, l_y2], radius=5, fill=col)
            txt = f"{val:.0f}" if val >= 100 else f"{val:.1f}"
            draw.text(((bx1 + bx2) // 2, by1 - 8), txt, font=f_val, fill="#0F172A", anchor="mb")
        lbl = PROFILE_META.get(prof, (prof, ""))[0]
        draw_multiline_center(draw, int(round(l_x1 + (idx + 0.5) * gw)), l_y2 + 16, lbl, f_xlab, "#1E293B")
    draw.line([(l_x1, l_y2), (l_x2, l_y2)], fill="#334155", width=3)

    # Panel 2: Log 128K SeqWrite (linear scale 0 .. 28 ms)
    r_x1, r_y1, r_x2, r_y2 = 1310, 275, W - 90, H - 190
    r_w, r_h = r_x2 - r_x1, r_y2 - r_y1
    draw.text(((r_x1 + r_x2) // 2, 232), "Log / WAL 128K SeqWrite (Linear Scale)", font=f_subt, fill="#1E3A8A", anchor="ma")
    draw.rectangle([r_x1, r_y1, r_x2, r_y2], fill="#F8FAFC", outline="#CBD5E1", width=2)

    y_max_r = 28.0
    for tick in [0, 5, 10, 15, 20, 25]:
        y = int(round(r_y2 - (tick / y_max_r) * r_h))
        if tick > 0:
            draw.line([(r_x1, y), (r_x2, y)], fill="#E2E8F0", width=2)
        draw.text((r_x1 - 14, y), f"{tick}", font=f_axis, fill="#334155", anchor="rm")

    gw_r = r_w / n
    bw_r = (gw_r * 0.72 - 10) / 2
    for idx, prof in enumerate(profiles):
        row = data[(prof, "log_seqwrite_128k")]
        avg_ms = float(row["write_lat_avg_ms"])
        p95_ms = float(row["write_lat_p95_ms"])
        gl = r_x1 + idx * gw_r + (gw_r * 0.14)
        for s_i, (val, col) in enumerate([(avg_ms, "#2563EB"), (p95_ms, "#F59E0B")]):
            bx1 = int(round(gl + s_i * (bw_r + 10)))
            bx2 = int(round(bx1 + bw_r))
            by1 = int(round(r_y2 - (val / y_max_r) * r_h))
            draw.rounded_rectangle([bx1, by1, bx2, r_y2], radius=5, fill=col)
            draw.text(((bx1 + bx2) // 2, by1 - 8), f"{val:.1f}", font=f_val, fill="#0F172A", anchor="mb")
        lbl = PROFILE_META.get(prof, (prof, ""))[0]
        draw_multiline_center(draw, int(round(r_x1 + (idx + 0.5) * gw_r)), r_y2 + 16, lbl, f_xlab, "#1E293B")
    draw.line([(r_x1, r_y2), (r_x2, r_y2)], fill="#334155", width=3)

    # Left vertical label
    lbl_img = Image.new("RGBA", (420, 56), (255, 255, 255, 0))
    ImageDraw.Draw(lbl_img).text((210, 28), "Completion Latency (ms)", font=load_font(26, bold=True), fill="#0F172A", anchor="mm")
    rot = lbl_img.rotate(90, expand=True)
    img.paste(rot, (46, l_y1 + (l_h - rot.height) // 2), rot)

    draw.text(
        (W // 2, H - 36),
        "Chú thích: standard 40G (HDD) có latency 4K random cao gấp ~15× SSD; RAID 0 giảm ~50% latency so với gp3 đơn lẻ.",
        font=load_font(21, bold=False),
        fill="#64748B",
        anchor="mb",
    )
    save_supersampled(img, out_path)


def draw_raid0_speedup_chart(out_path: Path, data: dict[tuple[str, str], dict]) -> None:
    if ("gp3_50g_default", "db_randread_4k") not in data or ("raid0_2x_gp3_50g", "db_randread_4k") not in data:
        return

    metrics = [
        ("DB 4K RandRead (IOPS)", "db_randread_4k", "total_iops", False, "IOPS"),
        ("DB 4K RandWrite (IOPS)", "db_randwrite_4k", "total_iops", False, "IOPS"),
        ("DB 8K RandRW 70/30 (IOPS)", "db_randrw_8k", "total_iops", False, "IOPS"),
        ("Log 128K SeqWrite (Throughput)", "log_seqwrite_128k", "total_bw_mibs", False, "MiB/s"),
        ("Backup 1M SeqRead (Throughput)", "backup_seqread_1m", "total_bw_mibs", False, "MiB/s"),
        ("Backup 1M SeqWrite (Throughput)", "backup_seqwrite_1m", "total_bw_mibs", False, "MiB/s"),
        ("DB 4K Latency Speedup (1/Avg ms)", "db_randread_4k", "read_lat_avg_ms", True, "ms"),
    ]

    W, H = 2400, 1340
    img, draw = new_canvas(W, H)
    draw_header(
        draw,
        W,
        "RAID 0 (2 × gp3 50 GiB) vs Single gp3 50 GiB — Measured Scaling Factor",
        "Linear ~2.00× IOPS/Throughput scaling & 50% latency reduction without custom IOPS fees (bypassing SCP p-ccsqu1m4)",
    )

    px1, py1, px2, py2 = 580, 210, W - 260, H - 150
    pw, ph = px2 - px1, py2 - py1
    draw.rectangle([px1, py1, px2, py2], fill="#F8FAFC", outline="#CBD5E1", width=2)

    x_max = 2.4
    f_axis = load_font(24, bold=False)
    f_lbl = load_font(25, bold=True)
    f_val = load_font(23, bold=True)

    for tick in [0.0, 0.5, 1.0, 1.5, 2.0]:
        x = int(round(px1 + (tick / x_max) * pw))
        draw.line([(x, py1), (x, py2)], fill="#E2E8F0", width=2)
        draw.text((x, py2 + 16), f"{tick:.1f}×", font=f_axis, fill="#334155", anchor="ma")

    # Key vertical dashed reference lines: 1.0x and 2.0x
    x_1 = int(round(px1 + (1.0 / x_max) * pw))
    x_2 = int(round(px1 + (2.0 / x_max) * pw))
    draw_dashed_v(draw, x_1, py1, py2, color="#64748B", width=3, dash=14)
    draw_dashed_v(draw, x_2, py1, py2, color="#16A34A", width=3, dash=14)
    draw.text((x_1, py1 - 12), "1.00× (gp3 baseline)", font=load_font(22, bold=True), fill="#475569", anchor="mb")
    draw.text((x_2, py1 - 12), "2.00× (ideal linear RAID 0)", font=load_font(22, bold=True), fill="#15803D", anchor="mb")

    row_h = ph / len(metrics)
    bar_h = int(row_h * 0.54)
    for idx, (label, wl, field, invert, unit) in enumerate(metrics):
        base = float(data[("gp3_50g_default", wl)][field])
        raid = float(data[("raid0_2x_gp3_50g", wl)][field])
        ratio = (base / raid) if invert else (raid / base)

        cy = int(round(py1 + (idx + 0.5) * row_h))
        by1, by2 = cy - bar_h // 2, cy + bar_h // 2
        bx2 = int(round(px1 + (ratio / x_max) * pw))
        color = "#059669" if invert else "#7C3AED"
        draw.rounded_rectangle([px1, by1, bx2, by2], radius=8, fill=color)
        draw.text((px1 - 22, cy), label, font=f_lbl, fill="#0F172A", anchor="rm")
        if invert:
            detail = f"{ratio:.2f}×  ({base:.1f} → {raid:.1f} {unit})"
        else:
            detail = f"{ratio:.2f}×  ({base:,.0f} → {raid:,.0f} {unit})"
        draw.text((bx2 + 16, cy), detail, font=f_val, fill="#1E293B", anchor="lm")

    draw.line([(px1, py1), (px1, py2)], fill="#334155", width=3)
    draw.text(
        (W // 2, H - 36),
        "Cấu hình RAID 0: mdadm --level=0 --raid-devices=2 --chunk=256K trên EC2 m6i.large (EBS burst 10 Gbps / 40,000 IOPS).",
        font=load_font(21, bold=False),
        fill="#64748B",
        anchor="mb",
    )
    save_supersampled(img, out_path)


def draw_gp2_burst_chart(out_path: Path, burst_csv: Path) -> None:
    if not burst_csv.is_file():
        return

    rows = []
    with burst_csv.open("r", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows.append((float(r["elapsed_min"]), float(r["gp2_20g_iops"]), float(r["gp2_100g_iops"])))
    if not rows:
        return

    W, H = 2400, 1400
    img, draw = new_canvas(W, H)
    draw_header(
        draw,
        W,
        "gp2 Burst Credit Exhaustion — Volume Size Effect (20 GiB vs 100 GiB)",
        "Parallel 4K RandRead sustained load on EC2 m6i.large | Drop from 3,000 IOPS burst to 100 IOPS (20G) vs 300 IOPS (100G)",
    )
    draw_legend(
        draw,
        W // 2,
        168,
        [
            ("gp2 20 GiB (baseline 100 IOPS)", "#DC2626"),
            ("gp2 100 GiB (baseline 300 IOPS)", "#2563EB"),
        ],
    )

    px1, py1, px2, py2 = 210, 240, W - 110, H - 170
    pw, ph = px2 - px1, py2 - py1
    draw.rectangle([px1, py1, px2, py2], fill="#F8FAFC", outline="#CBD5E1", width=2)

    x_max = max(38.0, math.ceil(max(r[0] for r in rows)))
    y_max = 3500.0
    f_axis = load_font(24, bold=False)
    f_axis_b = load_font(27, bold=True)

    for yv in range(0, 3501, 500):
        y = int(round(py2 - (yv / y_max) * ph))
        if yv > 0:
            draw.line([(px1, y), (px2, y)], fill="#E2E8F0", width=2)
        draw.text((px1 - 18, y), f"{yv:,}", font=f_axis, fill="#334155", anchor="rm")

    for xv in range(0, int(x_max) + 1, 5):
        x = int(round(px1 + (xv / x_max) * pw))
        if xv > 0:
            draw.line([(x, py1), (x, py2)], fill="#E2E8F0", width=2)
        draw.text((x, py2 + 16), f"{xv}m", font=f_axis, fill="#334155", anchor="ma")

    # Baseline dashed markers at 3000, 300 and 100 IOPS (placed cleanly away from cliff lines)
    for b_val, b_lbl, b_col, align_right in [
        (3000, "3,000 IOPS (gp2 burst cap)", "#64748B", True),
        (300, "300 IOPS — gp2 100 GiB baseline (3 IOPS/GiB)", "#1D4ED8", False),
        (100, "100 IOPS — gp2 20 GiB baseline (min 100 IOPS)", "#B91C1C", False),
    ]:
        by = int(round(py2 - (b_val / y_max) * ph))
        draw_dashed_h(draw, px1, px2, by, color=b_col, width=2, dash=14)
        f_bl = load_font(22, bold=True)
        if align_right:
            draw.text((px2 - 14, by - 10), b_lbl, font=f_bl, fill=b_col, anchor="rb")
        else:
            tb = draw.textbbox((px1 + 18, by - 10), b_lbl, font=f_bl, anchor="lb")
            draw.rectangle([tb[0] - 6, tb[1] - 3, tb[2] + 6, tb[3] + 3], fill="#F8FAFC")
            draw.text((px1 + 18, by - 10), b_lbl, font=f_bl, fill=b_col, anchor="lb")

    def to_xy(m: float, iops: float) -> tuple[int, int]:
        x = int(round(px1 + (m / x_max) * pw))
        y = int(round(py2 - (min(iops, y_max) / y_max) * ph))
        return (x, y)

    pts_20 = [to_xy(m, v20) for m, v20, _ in rows]
    pts_100 = [to_xy(m, v100) for m, _, v100 in rows]
    if len(pts_100) >= 2:
        draw.line(pts_100, fill="#2563EB", width=6)
    if len(pts_20) >= 2:
        draw.line(pts_20, fill="#DC2626", width=6)

    draw.line([(px1, py2), (px2, py2)], fill="#334155", width=3)
    draw.text(((px1 + px2) // 2, py2 + 62), "Elapsed Time (minutes)", font=f_axis_b, fill="#0F172A", anchor="ma")

    lbl_img = Image.new("RGBA", (420, 56), (255, 255, 255, 0))
    ImageDraw.Draw(lbl_img).text((210, 28), "Measured 4K Read IOPS", font=f_axis_b, fill="#0F172A", anchor="mm")
    rot = lbl_img.rotate(90, expand=True)
    img.paste(rot, (54, py1 + (ph - rot.height) // 2), rot)

    save_supersampled(img, out_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate EBS benchmark comparison PNG charts.")
    parser.add_argument("--summary-csv", default="results/summary.csv", help="Path to results/summary.csv")
    parser.add_argument("--burst-csv", default="results/burst/gp2_burst_timeseries.csv", help="Optional gp2 burst CSV")
    parser.add_argument("--out-dir", default="results/charts", help="Output directory for PNG charts")
    args = parser.parse_args()

    summary_path = Path(args.summary_csv)
    out_dir = Path(args.out_dir)
    if not summary_path.is_file():
        raise SystemExit(f"ERROR: summary CSV not found: {summary_path}")

    data: dict[tuple[str, str], dict] = {}
    seen_profiles: set[str] = set()
    with summary_path.open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            data[(row["profile"], row["workload"])] = row
            seen_profiles.add(row["profile"])

    profiles = [p for p in PROFILE_ORDER if p in seen_profiles] + sorted(p for p in seen_profiles if p not in PROFILE_ORDER)

    # 1. Database IOPS chart
    draw_grouped_bar_chart(
        out_path=out_dir / "01-iops-database.png",
        title="Database (OLTP) Performance — Random IOPS by EBS Configuration",
        subtitle="EC2 m6i.large (us-east-1a) | fio direct=1, libaio, iodepth=32, numjobs=4, runtime=30s",
        y_label="Total IOPS",
        profiles=profiles,
        series=[
            ("4K RandRead", "#1D4ED8", [float(data[(p, "db_randread_4k")]["total_iops"]) for p in profiles]),
            ("4K RandWrite", "#0D9488", [float(data[(p, "db_randwrite_4k")]["total_iops"]) for p in profiles]),
            ("8K RandRW (70/30)", "#D97706", [float(data[(p, "db_randrw_8k")]["total_iops"]) for p in profiles]),
        ],
        y_max=7000.0,
        y_step=1000.0,
        ref_lines=[
            (3000.0, "3,000 IOPS (gp3 / gp2 burst)", "#475569"),
            (6000.0, "6,000 IOPS (2×gp3 RAID 0 target)", "#7C3AED"),
        ],
        val_fmt="{:,.0f}",
    )

    # 2. Sequential Throughput chart
    draw_grouped_bar_chart(
        out_path=out_dir / "02-throughput-sequential.png",
        title="Log & Backup Performance — Sequential Throughput (MiB/s)",
        subtitle="Log 128K SeqWrite (QD16, 1 job) vs Backup 1M SeqRead & SeqWrite (QD16, 2 jobs)",
        y_label="Throughput (MiB/s)",
        profiles=profiles,
        series=[
            ("Log 128K SeqWrite", "#7C3AED", [float(data[(p, "log_seqwrite_128k")]["total_bw_mibs"]) for p in profiles]),
            ("Backup 1M SeqRead", "#0284C7", [float(data[(p, "backup_seqread_1m")]["total_bw_mibs"]) for p in profiles]),
            ("Backup 1M SeqWrite", "#16A34A", [float(data[(p, "backup_seqwrite_1m")]["total_bw_mibs"]) for p in profiles]),
        ],
        y_max=300.0,
        y_step=50.0,
        ref_lines=[
            (125.0, "125 MiB/s — gp3 default cap", "#475569"),
            (250.0, "250 MiB/s — 2×gp3 RAID 0 cap", "#7C3AED"),
        ],
        val_fmt="{:.1f}",
    )

    # 3. Latency chart
    draw_latency_chart(out_dir / "03-latency-comparison.png", profiles, data)

    # 4. RAID 0 scaling chart
    draw_raid0_speedup_chart(out_dir / "04-raid0-scaling-speedup.png", data)

    # 5. Optional gp2 burst exhaustion chart (Week 3 Batch 3)
    burst_path = Path(args.burst_csv)
    if burst_path.is_file():
        draw_gp2_burst_chart(out_dir / "05-gp2-burst-exhaustion.png", burst_path)


if __name__ == "__main__":
    main()
