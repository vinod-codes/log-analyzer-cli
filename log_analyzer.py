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
