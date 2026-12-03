# log-analyzer-cli

A command-line tool that reads an Nginx/Apache access log (combined log format) and prints a summary report: who is hitting the site, what they ask for, which requests fail, and when traffic peaks.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) ![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB) ![Stdlib only](https://img.shields.io/badge/deps-stdlib%20only-brightgreen) ![Tests: 11 passing](https://img.shields.io/badge/tests-11%20passing-brightgreen)

```text
$ python3 log_analyzer.py access.log
Total requests: 197
Skipped 3 malformed line(s)

Top 10 IP addresses:
     37  203.0.113.7
     33  198.51.100.23
     29  203.0.113.91

Status codes:
  200:   133 (67.5%)
  404:    24 (12.2%)
  500:     9 (4.6%)

Error rate (4xx + 5xx): 24.9% (49 of 197 requests)
```

## What it is

A raw access log is thousands of lines nobody reads. When a site slows down or starts throwing errors, the first questions are always the same: which IPs are hammering us, which URLs 404, what share of requests fail, and when did it happen. This tool answers all of them in one run, and malformed lines in the log are skipped and counted instead of crashing the analysis.

## Quick start

Python 3.12, standard library only — nothing to install.

```bash
# 1. Generate the sample log (200 lines: 197 valid + 3 malformed)
python3 gen_sample_log.py

# 2. Analyze it
python3 log_analyzer.py access.log

# JSON output, fewer top entries, or a date window:
python3 log_analyzer.py access.log --json
python3 log_analyzer.py access.log --top 5
python3 log_analyzer.py access.log --since 2026-12-03 --until 2026-12-03
python3 log_analyzer.py access.log --since "2026-12-03 09:00" --until "2026-12-03 12:00"
```

`--since` / `--until` accept `YYYY-MM-DD` (a bare date means the whole day) or `YYYY-MM-DD HH:MM`, read in the log's own local time.

## Features

| Feature | What it does |
| ------- | ------------ |
| Top IPs / URLs / user agents | Ranked counts of who is hitting the site and what they ask for |
| Status breakdown | Count + percentage per status code |
| Error rate | Share of 4xx + 5xx responses |
| Requests per hour | Traffic over time, one line per hour |
| Date window | `--since` / `--until` filter the log before analysis |
| JSON output | `--json` prints the same report as JSON |
| Dirty input | Malformed lines are skipped and counted, never fatal |
| Sample generator | `gen_sample_log.py` (seed 42) makes a reproducible 200-line log |

## Example session

Real output from the included sample log (generated with the fixed seed in `gen_sample_log.py`, so it is reproducible), run on 3 Dec 2026:

```text
$ python3 log_analyzer.py access.log
Total requests: 197
Skipped 3 malformed line(s)

Top 10 IP addresses:
     37  203.0.113.7
     33  198.51.100.23
     29  203.0.113.91
     24  192.0.2.120
     15  198.51.100.17
     14  203.0.113.55
     14  192.0.2.44
     13  198.51.100.88
     11  192.0.2.9
      7  203.0.113.130

Top 10 URLs:
     19  /api/orders/789
     16  /admin
     13  /products
     13  /static/app.js
     12  /nonexistent-page
     11  /api/orders
     11  /products/456
     11  /api/search?q=shoes
     11  /login
     10  /about

Status codes:
  200:   133 (67.5%)
  301:    10 (5.1%)
  302:     5 (2.5%)
  403:    16 (8.1%)
  404:    24 (12.2%)
  500:     9 (4.6%)

Top 5 user agents:
     38  Mozilla/5.0 (Windows NT 10.0; Win64; x64) ... Chrome/120.0 Safari/537.36
     37  Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)
     35  curl/8.5.0
     31  Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 ...) Version/17.2 Mobile/15E148 Safari/604.1
     29  Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) ... Chrome/120.0 Safari/537.36

Error rate (4xx + 5xx): 24.9% (49 of 197 requests)
```

Sanity checks on those numbers: status counts add up (133+10+5+16+24+9 = 197), percentages add up to 100.0%, and the error count is 16 + 24 + 9 = 49, i.e. 49/197 = 24.9%. The date filter was verified too: `--since 2026-12-03 --until 2026-12-03` returns 99 requests, the Dec-3 half of the 197.

`--json` prints the same report as JSON (keys: `total_requests`, `top_ips`, `top_urls`, `status_codes`, `requests_per_hour`, `top_user_agents`, `error_rate_percent`, `error_count`, `skipped_malformed_lines`) — verified to parse with `json.load`.

## How it works

```text
log_analyzer.py
├── parse_line()   -- one regex for the combined log format; returns a
│                     LogEntry or None when the line is malformed
├── parse_log()    -- streams the file line by line, counts skipped lines,
│                     applies the --since/--until window
├── analyze()      -- collections.Counter tallies for IPs, URLs, statuses,
│                     hours and user agents; error rate = (4xx+5xx)/total
└── format_report() / --json  -- text or JSON rendering of the same dict

gen_sample_log.py -- seeded random generator (seed 42): 197 realistic
                    entries across 2 days + 3 deliberately broken lines
```

Parsing is deliberately strict about shape but forgiving about content: a line that doesn't match the pattern, or has an impossible date, is counted as malformed and the run continues.

## Tech stack

| Layer | Technology | Why |
| ----- | ---------- | --- |
| Parsing | `re` (stdlib) | One regex for the combined log format |
| Aggregation | `collections.Counter` | Tallies, percentages, and rates from raw counts |
| CLI | `argparse` (stdlib) | `--json`, `--top`, `--since`, `--until` |
| Tests | `unittest` (stdlib) | Hand-written fixture, hand-computed expectations |

## Project structure

```text
log-analyzer-cli/
├── log_analyzer.py       # parse, analyze, report, CLI
├── gen_sample_log.py     # seeded sample-log generator (seed 42)
├── access.log            # generated sample log (200 lines)
└── test_log_analyzer.py  # 11 tests
```

## Testing

```bash
python3 -m unittest test_log_analyzer -v
```

11 tests, all passing (verified 3 Dec 2026, `Ran 11 tests in 0.011s — OK`). The fixture is a hand-written 10-line log (plus 2 malformed lines), and every expected number was computed by hand from it — top-IP counts, status percentages, requests per hour, error rate (3 of 10 = 30%), `--top` list size, and the `--since`/`--until` filter.

## Limits

- Combined log format only — other formats are not parsed.
- The bundled `access.log` is generated sample data (seed 42), not traffic from a real site.
- A missing file exits 1 with a plain message; there is no config file or watch mode.
- Runs locally only — it is not deployed anywhere.

## Contributing

A personal project by Vinod Guruswamy. Issues and suggestions are welcome.

## License

MIT — see [LICENSE](LICENSE).
