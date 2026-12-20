#!/usr/bin/env python3
"""Time HID feature-report round trips to a puck, to measure what a USB hop
(VirtualHere / USB-IP, hubs, extenders) adds on top of a direct connection.

Each sample is one GET_FEATURE (report id 1) on a slot interface's vendor
collection. OpenPuck answers it from the slot's stored reply (puck_hid.cpp
handleGet) without touching the RF link, so probing is safe while playing.
Run it once with the puck plugged into the PC and once through the hop; half
the difference in round-trip time is roughly the added one-way input latency,
and the tail (p99/max) is the jitter you feel as stutter.

Needs: pip install hidapi
"""
import argparse
import statistics
import sys
import time

import hid

VID, PID = 0x28DE, 0x1304
VENDOR_PAGE = 0xFF00
# 1 report-id byte + 63-byte feature payload
REPORT_LEN = 64


def pucks():
	return [d for d in hid.enumerate(VID, PID)
		if d["usage_page"] == VENDOR_PAGE]


def pick(serial):
	found = pucks()
	serials = sorted({d["serial_number"] for d in found})
	if not found:
		sys.exit("no puck (28DE:1304) found -- is it attached/used?")
	if serial is None:
		if len(serials) > 1:
			sys.exit("several pucks found, pick one with --serial: " +
				 ", ".join(serials))
		serial = serials[0]
	mine = [d for d in found if d["serial_number"] == serial]
	if not mine:
		sys.exit(f"no puck with serial {serial}; found: " +
			 ", ".join(serials))
	# highest slot interface: least likely to be the one a controller uses
	return max(mine, key=lambda d: d["interface_number"])


def histogram(ms, width=40):
	edges = [0.5, 1, 2, 3, 5, 8, 12, 20, 35, 60, float("inf")]
	counts = [0] * len(edges)
	for v in ms:
		counts[next(i for i, e in enumerate(edges) if v < e)] += 1
	top = max(counts) or 1
	lo = 0.0
	for e, c in zip(edges, counts):
		label = f"{lo:>5g}-{e:<4g}" if e != float("inf") else f"{lo:>5g}+   "
		bar = "#" * round(c * width / top)
		print(f"  {label} ms {c:6d} {bar}")
		lo = e


def main():
	ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
	ap.add_argument("--serial", help="puck serial (see --list)")
	ap.add_argument("--list", action="store_true", help="list pucks and exit")
	ap.add_argument("-n", "--count", type=int, default=2000)
	ap.add_argument("--rate", type=float, default=100,
			help="requests per second (default 100)")
	a = ap.parse_args()

	if a.list:
		for d in pucks():
			print(d["serial_number"], "interface", d["interface_number"])
		return

	d = pick(a.serial)
	h = hid.device()
	h.open_path(d["path"])
	print(f"puck {d['serial_number']} interface {d['interface_number']}: "
	      f"{a.count} samples at {a.rate:g}/s (Ctrl+C stops early)")

	ms, errors = [], 0
	period = 1.0 / a.rate
	nxt = time.perf_counter()
	try:
		for i in range(a.count):
			t0 = time.perf_counter()
			try:
				ok = len(h.get_feature_report(1, REPORT_LEN)) > 0
			except OSError:
				ok = False
			if ok:
				ms.append((time.perf_counter() - t0) * 1e3)
			else:
				# OpenPuck stalls GETs while a relayed query awaits
				# the controller; count them, don't time them
				errors += 1
			if i % 100 == 99:
				print(f"\r  {i + 1}/{a.count}", end="", flush=True)
			nxt += period
			time.sleep(max(0.0, nxt - time.perf_counter()))
	except KeyboardInterrupt:
		pass
	finally:
		h.close()
	print()

	if len(ms) < 2:
		sys.exit(f"not enough samples ({len(ms)} ok, {errors} errors)")
	q = statistics.quantiles(ms, n=100)
	print(f"round trip ms: min {min(ms):.2f}  median {statistics.median(ms):.2f}"
	      f"  p95 {q[94]:.2f}  p99 {q[98]:.2f}  max {max(ms):.2f}")
	print(f"spikes: {sum(v > 10 for v in ms)} over 10 ms, "
	      f"{sum(v > 20 for v in ms)} over 20 ms; {errors} failed requests")
	histogram(ms)


if __name__ == "__main__":
	main()
