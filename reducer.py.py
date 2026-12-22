#!/usr/bin/env python3
import sys

last_key = None
total = 0

for line in sys.stdin:
    line = line.rstrip("\n")
    if not line or "\t" not in line:
        continue
    key, val = line.split("\t", 1)
    try:
        val = int(val)
    except ValueError:
        continue
    if key == last_key:
        total += val
    else:
        if last_key is not None:
            print(f"{last_key}\t{total}")
        last_key = key
        total = val

if last_key is not None:
    print(f"{last_key}\t{total}")