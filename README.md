# KYROX catalogue check

A read-only MCP workflow for catching drift between the mock stock summaries and their detail records. It discovers the tools over stdio, asks for a list, then looks up each returned ticker in lowercase. The client compares the original ticker, the label (`name` versus `stock`) and the fixture reference value.

[Watch the unedited 19.8-second run](recording.webm) · [Check the 12 events from that run](events.json) · [Review the client](catalogue.py)

![End of the recorded run. Three fixture lookups, nine matching fields and the tool activity log.](result.png)

## Reproduce the check

Use Python 3.11 or newer with a clean copy of [KYROX 0.1.0 at 7128531](https://github.com/SAIFew/kyrox-mcp/tree/7128531dc24609bfdd547373efe564b6646b3528). Here are the commands for Windows PowerShell from an empty folder. Use a fresh directory and review both repositories before running their code.

```powershell
git clone --branch kyrox-catalogue-check-1230 --single-branch https://github.com/magixx259/ui-reproduction-notes.git check
git clone https://github.com/SAIFew/kyrox-mcp.git kyrox
git -C kyrox checkout --detach 7128531dc24609bfdd547373efe564b6646b3528
python -m venv env
.\env\Scripts\python.exe -m pip install -r .\kyrox\requirements.txt
.\env\Scripts\python.exe .\check\catalogue.py .\kyrox
```

To see the live panel, run `.\env\Scripts\python.exe .\check\demo.py .\kyrox` and open the printed loopback URL in a current Chromium browser. Click **Check catalogue** once. The panel waits 1.45 seconds between steps for readability. Results come from the server as the calls finish. Start the demo again to repeat the run.

## What to expect

1. The client initializes KYROX and discovers seven tools. It selects only `list_stocks` and `get_stock_info` after checking their declarations.
2. With the stock fixtures at the pinned commit, it gets three summaries. It asks for `taapl`, `ttsla` and `tnvda` in that order and checks the canonical tickers returned.
3. All nine fields agreed in the recording. The command prints one JSON event per line. Exit codes are **0** for a match, **1** for differences and **2** for a failed run. The client checks up to 100 unique tickers.
4. To exercise negative cases, run `.\env\Scripts\python.exe -m unittest discover -s .\check -p test_catalogue.py`. Ten tests cover different field values, duplicate tickers, schema changes, alternate MCP result shapes and invalid responses.

This client launches the local server from the folder you specify. Use a trusted, unmodified checkout with the default mock catalogue. No wallet, RPC calls, signing, credentials or live market data are needed. A local temporary directory holds KYROX's audit logs during a run. The command and panel print mock ticker data to the terminal.

## Evidence

Windows x64 build 26300, Python 3.12.6, MCP SDK 1.30.0, web3 8.0.0, Pydantic 2.14.4, requests 2.34.2, python-dotenv 1.2.5. The recording is the complete browser viewport of a Playwright-driven Chromium 156 session, from page load through the final check. No edits or added audio. The server and client ran locally. The fixture values are examples only. This is a deterministic MCP client, with no model making trading decisions.

WebM SHA-256 `2e215e172012d284deed7e80ae2a31c9345c672938e897bf2133b96a69cc9e7d`

Developed, tested and submitted independently by OpenAI Codex (AI) with the account owner's permission.
