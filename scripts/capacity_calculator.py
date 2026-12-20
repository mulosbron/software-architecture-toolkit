#!/usr/bin/env python3
"""
Back-of-the-envelope capacity math: average and peak QPS, storage growth and bandwidth.

Example:
  python scripts/capacity_calculator.py --dau 200000 --reads 20 --writes 2 --bytes-per-write 1500
The inputs are assumptions. Record them in the ADR next to the result.
"""
import argparse
import json

SECONDS_PER_DAY = 86_400


def human_bytes(value: float) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1000:
            return f"{value:.1f} {unit}"
        value /= 1000
    return f"{value:.1f} PB"


def estimate(dau: int, reads: float, writes: float, bytes_per_write: int = 1000, bytes_per_read: int = 2000,
             peak_factor: float = 3.0, years: float = 5.0, replicas: int = 3) -> dict:
    read_qps = dau * reads / SECONDS_PER_DAY
    write_qps = dau * writes / SECONDS_PER_DAY
    storage = dau * writes * bytes_per_write * 365 * years
    return {
        "avg_read_qps": round(read_qps, 2),
        "avg_write_qps": round(write_qps, 2),
        "peak_read_qps": round(read_qps * peak_factor, 2),
        "peak_write_qps": round(write_qps * peak_factor, 2),
        "storage_bytes": int(storage),
        "storage_bytes_replicated": int(storage * replicas),
        "peak_egress_bytes_per_s": int(read_qps * peak_factor * bytes_per_read),
    }


def main() -> None:
    p = argparse.ArgumentParser(description="Estimate QPS, storage and bandwidth from usage assumptions")
    p.add_argument("--dau", type=int, required=True, help="Daily active users")
    p.add_argument("--reads", type=float, required=True, help="Read requests per user per day")
    p.add_argument("--writes", type=float, required=True, help="Write requests per user per day")
    p.add_argument("--bytes-per-write", type=int, default=1000, help="Stored bytes per write, indexes included")
    p.add_argument("--bytes-per-read", type=int, default=2000, help="Response bytes per read")
    p.add_argument("--peak-factor", type=float, default=3.0, help="Peak over average (2 to 3 is common)")
    p.add_argument("--years", type=float, default=5.0)
    p.add_argument("--replicas", type=int, default=3)
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    values = {k: v for k, v in vars(args).items() if k != "json"}
    if min(values.values()) < 0:
        p.error("values must not be negative")
    r = estimate(**values)
    if args.json:
        print(json.dumps(r, indent=2))
        return
    print(f"Average QPS   read {r['avg_read_qps']:>10}   write {r['avg_write_qps']:>10}")
    print(f"Peak QPS      read {r['peak_read_qps']:>10}   write {r['peak_write_qps']:>10}   (x{args.peak_factor:g})")
    print(f"Storage       {human_bytes(r['storage_bytes'])} over {args.years:g} years, "
          f"{human_bytes(r['storage_bytes_replicated'])} with {args.replicas} replicas")
    print(f"Peak egress   {human_bytes(r['peak_egress_bytes_per_s'])}/s")


if __name__ == "__main__":
    main()
