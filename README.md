# AI Log Analyzer

An AI-assisted log analysis tool for SOC analysts and incident responders. It parses security-relevant events from **SSH**, **web access**, and **database** logs using regex rules, then sends the filtered events to an LLM (via Groq API) to produce a concise Turkish incident summary with remediation advice.

Built with **Python**, **Streamlit**, and the **OpenAI-compatible Groq API** (`openai/gpt-oss-20b`).

---

## Features

- **Multi-log support:** SSH (`auth.log`), Web (`access.log`), and Database (`mysql.log`) with dedicated regex patterns
- **Two operating modes:**
  - **File Analysis** — upload a log file and get an AI report
  - **Live Tail** — monitor a log file in real time (`tail -f` behavior) and analyze accumulated events
- **Log-type-aware prompts:** the LLM receives a different system prompt per log type so it interprets events in the correct context
- **Low-resource:** uses Groq's hosted inference API — no local GPU/CPU load
- **Clean Streamlit dashboard:** file uploader, log-type selector, live event panel, AI report panel

---

## Architecture

```text
ai-log-analyzer/
├── app.py                  # Streamlit UI (File Analysis + Live Tail tabs)
├── ai_client.py            # Groq API client + per-log-type system prompts
├── log_analyzer.py         # Regex patterns, file parsing, live line filtering
├── generate_live_logs.sh   # Demo log generator for testing live tail
├── requirements.txt
├── sample_logs/
│   ├── auth.log            # Sample SSH log
│   ├── access.log          # Sample web access log
│   └── database.log        # Sample database log
└── images/
    ├── file-analysis.png
    └── live-tail.png
```

Requirements
Python 3.9+

A free Groq API key — create one at console.groq.com

streamlit, openai (see requirements.txt)


