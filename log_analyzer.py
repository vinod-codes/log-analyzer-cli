#!/usr/bin/env python3
"""log_analyzer.py -- analyze Nginx/Apache access logs (combined log format).

Reads an access log and prints a summary report:
  * top IP addresses and top requested URLs
  * status-code breakdown with counts and percentages
  * requests per hour
  * top user agents
  * overall error rate (share of 4xx + 5xx responses)

Malformed lines are skipped and counted -- they never crash the run.

Only the Python standard library is used.

Usage:
    python3 log_analyzer.py access.log
    python3 log_analyzer.py access.log --json
    python3 log_analyzer.py access.log --top 5
    python3 log_analyzer.py access.log --since 2026-12-02 --until 2026-12-03
"""

import argparse
import json
import re
import sys
from collections import Counter
from datetime import datetime, timedelta

# Combined log format, e.g.:
# 203.0.113.7 - - [03/Dec/2026:09:14:22 +0530] "GET /index.html HTTP/1.1"
#   200 4312 "-" "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ..."
LOG_PATTERN = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<url>\S+) [^"]*" '
    r'(?P<status>\d{3}) (?P<size>\S+) '
    r'"(?P<referer>[^"]*)" "(?P<agent>[^"]*)"'
)

TIME_FORMAT = "%d/%b/%Y:%H:%M:%S %z"


class LogEntry:
    """One successfully parsed log line."""

    __slots__ = ("ip", "time", "method", "url", "status", "size", "agent")

    def __init__(self, ip, time, method, url, status, size, agent):
        self.ip = ip
        self.time = time          # datetime, timezone-aware
        self.method = method
        self.url = url
        self.status = status      # int, e.g. 200
        self.size = size          # int bytes, or None when the log has "-"
        self.agent = agent

    def __repr__(self):
        return (f"LogEntry({self.ip} {self.time} {self.method} "
                f"{self.url} {self.status})")


