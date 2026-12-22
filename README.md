# DDoS Guard: suspicious IP detection and automatic IP blocking

`Request -> IP monitoring -> Detection -> Automatic block -> Admin dashboard`

A final-year-project prototype built with Python 3.11, Flask, SQLite, NumPy and Chart.js
(included in `static/js`, so no internet is needed once packages are installed).

## Install and run (Windows 11)

1. Install Python 3.11 from python.org and tick **Add python.exe to PATH**.
2. Extract the ZIP, open the `ddos_guard` folder, type `cmd` in the address bar and press Enter.
3. Run:

```
py -3.11 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

(`python -m venv venv` also works if `python --version` shows 3.11. In PowerShell, if
activation is refused, use Command Prompt instead.)

4. **The first run prints the admin password in the console. Save it.**
   Forgot it? Stop the app and run `python app.py --reset-password`.
5. Website: http://127.0.0.1:5000  Dashboard: http://127.0.0.1:5000/admin

## Demo script (about 2 minutes)

1. Log in and click **Start test simulation**.
2. For about 24 s all clients behave normally (this builds the baseline).
3. `127.0.0.20` spikes. It is shown as Critical and blocked after two windows;
   its "403 blocked" counter starts rising.
4. At about 36 s `127.0.0.30` sends repeated requests and is blocked the same way.
5. The normal users `127.0.0.10` and `.11` are not blocked.
6. Each block expires after 60 s. Click **Clear expired blocks** to tidy the list.
7. Click **Stop test simulation**. (It also stops by itself after 10 minutes.)

Bursts repeat every 100 s. Manual blocking: enter an IP such as `127.0.0.50`, click
**Block IP**, then **Unblock**. To check from Command Prompt:

```
curl --interface 127.0.0.50 -i http://127.0.0.1:5000/protected
```

The simulator only ever connects to `127.0.0.1`. It uses different `127.0.0.x` source
addresses (works on Windows and Linux; macOS needs loopback aliases). If you change
`PORT`, run it from the dashboard, which uses the configured port.

**Your own browser (`127.0.0.1`) is protected and never blocked.** To demonstrate blocking
your browser, set `NEVER_BLOCK = []` in `config.py`, restart, and block `127.0.0.1`
manually. The dashboard stays usable while you are logged in.

## How detection works

Requests are counted per client IP in 3-second windows. The current count is compared with
that IP's earlier windows:

| Method | Triggers when |
|---|---|
| Z-score | (count - mean) / max(std, 1) > 3 |
| EWMA | count > EWMA mean + 3 x max(EWMA std, 1), alpha = 0.3 |
| IQR | count > Q3 + 1.5 x max(IQR, 1) |

Risk score = number of methods triggered: 0 Normal, 1 Suspicious, 2 High Risk, 3 Critical.

Safeguards against false positives:
- **Warm-up:** at least 6 past windows, 3 of them with traffic.
- **Minimum volume:** fewer than 20 requests in a window is never anomalous.
- **Confirmation:** 3/3 methods in 2 consecutive windows before an automatic block.
- **Clean baseline:** windows rated High Risk or Critical are not added to history.
- **Rate limiter:** over 150 requests in 10 s gets HTTP 429 (no block), even in warm-up.

All values are in `config.py`.

Dashboard counters are **requests**: *Normal* = no detector triggered; *Suspicious* =
allowed but flagged by at least one method, or rate-limited; *Malicious / blocked* = confirmed
and rejected, or rejected by an existing block (including manual blocks).

## Client IP and safety

- The IP is the TCP peer address. `X-Forwarded-For` is ignored unless the peer is listed in
  `TRUSTED_PROXIES`; then the chain is read right to left.
- Trusted proxies and `NEVER_BLOCK` addresses can never be blocked.
- If identity is uncertain (a forwarding header from an unknown peer), automatic blocks are
  shortened to 20 s.
- Admin password is stored as a salted hash; forms use CSRF tokens; five failed logins lock
  that IP's login for 60 s; SQL is parameterised; the dashboard never injects HTML.
- Not monitored: static files, the login/logout routes and a logged-in admin's dashboard calls.

## Files

| File | Purpose |
|---|---|
| `app.py` | Flask app, blocking middleware, login, admin API |
| `config.py` | All settings |
| `database.py` | SQLite tables: `request_history`, `ip_statistics`, `detection_results`, `blocked_ips`, `mitigation_events` |
| `detection/` | Z-score, EWMA, IQR, decision engine |
| `mitigation/` | Blocklist and rate limiter |
| `monitoring/` | Client identification and per-window traffic monitoring |
| `simulator/` | Localhost-only traffic generator |
| `tests/` | Detection and blocking tests: `python -m pytest -q` |

## Limitations (state these in your report)

- Protects **only this Flask application**. It cannot protect any other website.
- Application-level blocking still receives each request, so it cannot stop attacks that
  saturate bandwidth or the server itself.
- A distributed attack with many IPs each sending little traffic can stay under thresholds.
- A client that floods from its very first request is only rate-limited, not auto-blocked,
  until it has enough history. An attacker who ramps up slowly can shift the baseline.
- The three methods use the same request counts, so they usually agree and are not
  independent evidence. With a quiet baseline, a count crossing the 20-request minimum often
  jumps straight from Normal to Critical. A real flash crowd from one shared IP could be blocked.
- Detection history is held in memory and resets on restart; blocks and logs persist.
- Flask's built-in server is for local demonstration, not public deployment.

To start with a clean database, stop the app and delete `ddos_guard.db*`.
