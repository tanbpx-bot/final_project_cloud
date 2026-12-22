#!/usr/bin/env python3
"""Automate AWS EBS test volume lifecycle and CloudWatch monitoring resources.

Uses only Python 3 standard library + AWS CLI so it runs directly inside
AWS CloudShell, EC2 (Amazon Linux 2023), or local machines without extra packages.

All created EBS volumes automatically receive standard Learner Lab tags:
    Project=ebs-benchmark, Owner=tan-24110322

Examples:
    python3 infra/ebs_lifecycle.py list
    python3 infra/ebs_lifecycle.py create-attach --name ebs-bench-gp3-enc --type gp3 --size 50 --encrypted --instance-id i-040c2e3e987a68cac --device /dev/sdf
    python3 infra/ebs_lifecycle.py detach-delete --volume-ids vol-xxxxxxxxx
    python3 infra/ebs_lifecycle.py setup-cloudwatch --vol-20g vol-aaa --vol-100g vol-bbb
    python3 infra/ebs_lifecycle.py cleanup-cloudwatch
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys

DEFAULT_REGION = "us-east-1"
DEFAULT_AZ = "us-east-1a"
DEFAULT_PROJECT = "ebs-benchmark"
DEFAULT_OWNER = "tan-24110322"
DASHBOARD_NAME = "ebs-benchmark-monitoring"
ALARM_NAMES = [
    "ebs-bench-gp2-20g-burst-low",
    "ebs-bench-gp2-100g-burst-low",
]


def run_aws(args: list[str], parse_json: bool = False):
    cmd = ["aws", *args]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        sys.stderr.write(f"Command failed: {' '.join(cmd)}\n{res.stderr}\n")
        raise SystemExit(res.returncode)
    out = res.stdout.strip()
    if parse_json:
        return json.loads(out) if out else {}
    return out


def cmd_list(args: argparse.Namespace) -> None:
    data = run_aws(
        [
            "ec2",
            "describe-volumes",
            "--region",
            args.region,
            "--filters",
            f"Name=tag:Project,Values={args.project}",
            "--output",
            "json",
        ],
        parse_json=True,
    )
    vols = data.get("Volumes", [])
    if not vols:
        print(f"No volumes found with tag Project={args.project} in {args.region}.")
        return
    print(f"{'VolumeId':<22} {'Type':<9} {'Size':>5} {'Enc':<5} {'State':<10} {'Device':<10} {'Name'}")
    print("-" * 92)
    for v in vols:
        tags = {t["Key"]: t["Value"] for t in v.get("Tags", [])}
        dev = v["Attachments"][0]["Device"] if v.get("Attachments") else "-"
        print(
            f"{v['VolumeId']:<22} {v['VolumeType']:<9} {v['Size']:>4}G "
            f"{'Yes' if v.get('Encrypted') else 'No':<5} {v['State']:<10} {dev:<10} {tags.get('Name', '-')}"
        )


def cmd_create_attach(args: argparse.Namespace) -> None:
    if args.size > 100:
        raise SystemExit("SAFETY ABORT: Learner Lab policy requires each volume <= 100 GiB.")
    if args.type in ("io1", "io2"):
        raise SystemExit("SAFETY ABORT: io1/io2 volumes are prohibited by project specification.")

    tag_spec = (
        f"ResourceType=volume,Tags=["
        f"{{Key=Name,Value={args.name}}},"
        f"{{Key=Project,Value={args.project}}},"
        f"{{Key=Owner,Value={args.owner}}}]"
    )
    cli = [
        "ec2",
        "create-volume",
        "--region",
        args.region,
        "--availability-zone",
        args.az,
        "--volume-type",
        args.type,
        "--size",
        str(args.size),
        "--tag-specifications",
        tag_spec,
        "--output",
        "json",
    ]
    if args.type == "gp3":
        cli.extend(["--iops", str(args.iops), "--throughput", str(args.throughput)])
    if args.encrypted:
        cli.append("--encrypted")

    created = run_aws(cli, parse_json=True)
    vol_id = created["VolumeId"]
    print(
        f"Created {vol_id} ({args.type}, {args.size} GiB, encrypted={created.get('Encrypted')}, "
        f"kms={created.get('KmsKeyId', 'none')})"
    )

    run_aws(["ec2", "wait", "volume-available", "--region", args.region, "--volume-ids", vol_id])
    run_aws(
        [
            "ec2",
            "attach-volume",
            "--region",
            args.region,
            "--volume-id",
            vol_id,
            "--instance-id",
            args.instance_id,
            "--device",
            args.device,
        ]
    )
    run_aws(["ec2", "wait", "volume-in-use", "--region", args.region, "--volume-ids", vol_id])
    print(f"Attached {vol_id} -> {args.instance_id} at {args.device} (state: in-use).")


def cmd_detach_delete(args: argparse.Namespace) -> None:
    for vol_id in args.volume_ids:
        print(f"Detaching {vol_id} ...")
        subprocess.run(
            ["aws", "ec2", "detach-volume", "--region", args.region, "--volume-id", vol_id],
            capture_output=True,
            text=True,
        )
    run_aws(["ec2", "wait", "volume-available", "--region", args.region, "--volume-ids", *args.volume_ids])
    for vol_id in args.volume_ids:
        run_aws(["ec2", "delete-volume", "--region", args.region, "--volume-id", vol_id])
        print(f"Deleted {vol_id}.")


def cmd_setup_cloudwatch(args: argparse.Namespace) -> None:
    vol_20 = args.vol_20g
    vol_100 = args.vol_100g
    region = args.region

    dashboard_body = {
        "widgets": [
            {
                "type": "metric",
                "x": 0,
                "y": 0,
                "width": 12,
                "height": 6,
                "properties": {
                    "title": "gp2 BurstBalance (%) — 20 GiB vs 100 GiB",
                    "region": region,
                    "stat": "Average",
                    "period": 60,
                    "yAxis": {"left": {"min": 0, "max": 100}},
                    "metrics": [
                        ["AWS/EBS", "BurstBalance", "VolumeId", vol_20, {"label": f"gp2 20 GiB ({vol_20})"}],
                        ["AWS/EBS", "BurstBalance", "VolumeId", vol_100, {"label": f"gp2 100 GiB ({vol_100})"}],
                    ],
                },
            },
            {
                "type": "metric",
                "x": 12,
                "y": 0,
                "width": 12,
                "height": 6,
                "properties": {
                    "title": "EBS VolumeReadOps (per 60s) — Burst Drop to Baseline",
                    "region": region,
                    "stat": "Sum",
                    "period": 60,
                    "metrics": [
                        ["AWS/EBS", "VolumeReadOps", "VolumeId", vol_20, {"label": f"gp2 20 GiB ReadOps"}],
                        ["AWS/EBS", "VolumeReadOps", "VolumeId", vol_100, {"label": f"gp2 100 GiB ReadOps"}],
                    ],
                },
            },
            {
                "type": "metric",
                "x": 0,
                "y": 6,
                "width": 12,
                "height": 6,
                "properties": {
                    "title": "EBS VolumeReadBytes (per 60s)",
                    "region": region,
                    "stat": "Sum",
                    "period": 60,
                    "metrics": [
                        ["AWS/EBS", "VolumeReadBytes", "VolumeId", vol_20, {"label": "gp2 20 GiB ReadBytes"}],
                        ["AWS/EBS", "VolumeReadBytes", "VolumeId", vol_100, {"label": "gp2 100 GiB ReadBytes"}],
                    ],
                },
            },
            {
                "type": "metric",
                "x": 12,
                "y": 6,
                "width": 12,
                "height": 6,
                "properties": {
                    "title": "EBS VolumeQueueLength (Average)",
                    "region": region,
                    "stat": "Average",
                    "period": 60,
                    "metrics": [
                        ["AWS/EBS", "VolumeQueueLength", "VolumeId", vol_20, {"label": "gp2 20 GiB QueueLength"}],
                        ["AWS/EBS", "VolumeQueueLength", "VolumeId", vol_100, {"label": "gp2 100 GiB QueueLength"}],
                    ],
                },
            },
        ]
    }

    run_aws(
        [
            "cloudwatch",
            "put-dashboard",
            "--region",
            region,
            "--dashboard-name",
            DASHBOARD_NAME,
            "--dashboard-body",
            json.dumps(dashboard_body),
        ]
    )
    print(f"Created/updated CloudWatch Dashboard: {DASHBOARD_NAME}")

    alarm_specs = [
        (ALARM_NAMES[0], vol_20, "Alert when gp2 20 GiB BurstBalance drops below 20%"),
        (ALARM_NAMES[1], vol_100, "Alert when gp2 100 GiB BurstBalance drops below 20%"),
    ]
    for alarm_name, vol_id, desc in alarm_specs:
        run_aws(
            [
                "cloudwatch",
                "put-metric-alarm",
                "--region",
                region,
                "--alarm-name",
                alarm_name,
                "--alarm-description",
                desc,
                "--namespace",
                "AWS/EBS",
                "--metric-name",
                "BurstBalance",
                "--dimensions",
                f"Name=VolumeId,Value={vol_id}",
                "--statistic",
                "Average",
                "--period",
                "60",
                "--evaluation-periods",
                "1",
                "--threshold",
                "20",
                "--comparison-operator",
                "LessThanThreshold",
                "--treat-missing-data",
                "notBreaching",
                "--tags",
                f"Key=Project,Value={args.project}",
                f"Key=Owner,Value={args.owner}",
            ]
        )
        print(f"Created CloudWatch Alarm: {alarm_name} (VolumeId={vol_id}, BurstBalance < 20%)")


def cmd_cleanup_cloudwatch(args: argparse.Namespace) -> None:
    run_aws(["cloudwatch", "delete-alarms", "--region", args.region, "--alarm-names", *ALARM_NAMES])
    print(f"Deleted CloudWatch Alarms: {', '.join(ALARM_NAMES)}")
    run_aws(["cloudwatch", "delete-dashboards", "--region", args.region, "--dashboard-names", DASHBOARD_NAME])
    print(f"Deleted CloudWatch Dashboard: {DASHBOARD_NAME}")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Automate EBS test volume lifecycle and CloudWatch monitoring.")
    p.add_argument("--region", default=DEFAULT_REGION)
    p.add_argument("--project", default=DEFAULT_PROJECT)
    p.add_argument("--owner", default=DEFAULT_OWNER)
    sub = p.add_subparsers(dest="command", required=True)

    sp_list = sub.add_parser("list", help="List all EBS volumes tagged for this project")
    sp_list.set_defaults(func=cmd_list)

    sp_create = sub.add_parser("create-attach", help="Create a tagged EBS volume and attach it to EC2")
    sp_create.add_argument("--name", required=True)
    sp_create.add_argument("--type", required=True, choices=["gp2", "gp3", "standard"])
    sp_create.add_argument("--size", type=int, required=True)
    sp_create.add_argument("--iops", type=int, default=3000)
    sp_create.add_argument("--throughput", type=int, default=125)
    sp_create.add_argument("--encrypted", action="store_true", help="Enable EBS encryption using aws/ebs KMS key")
    sp_create.add_argument("--az", default=DEFAULT_AZ)
    sp_create.add_argument("--instance-id", required=True)
    sp_create.add_argument("--device", required=True, help="Device mapping such as /dev/sdf or /dev/sdg")
    sp_create.set_defaults(func=cmd_create_attach)

    sp_del = sub.add_parser("detach-delete", help="Detach and permanently delete EBS test volumes")
    sp_del.add_argument("--volume-ids", nargs="+", required=True)
    sp_del.set_defaults(func=cmd_detach_delete)

    sp_cw = sub.add_parser("setup-cloudwatch", help="Create CloudWatch Dashboard and BurstBalance Alarms for gp2 pair")
    sp_cw.add_argument("--vol-20g", required=True)
    sp_cw.add_argument("--vol-100g", required=True)
    sp_cw.set_defaults(func=cmd_setup_cloudwatch)

    sp_cwc = sub.add_parser("cleanup-cloudwatch", help="Delete CloudWatch Dashboard and BurstBalance Alarms")
    sp_cwc.set_defaults(func=cmd_cleanup_cloudwatch)

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
