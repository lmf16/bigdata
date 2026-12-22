#!/usr/bin/env python3
import sys, re

log_re = re.compile(
    r'^(\S+) \S+ \S+ \[([^\]]+)\] "(\S+) (\S+) [^"]*" (\d{3}) (\S+)'
)

for line in sys.stdin:
    line = line.strip()
    m = log_re.match(line)
    if not m:
        continue
    ip, ts, method, url, status, bytes_ = m.groups()

    hm = re.search(r':(\d{2}):', ts)
    hour = hm.group(1) if hm else "00"

    print(f"ip:{ip}\t1")
    print(f"url:{url}\t1")
    print(f"status:{status}\t1")
    print(f"hour:{hour}\t1")
    print(f"pair:{ip}|{url}\t1")