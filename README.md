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

## Requirements
Python 3.9+

A free Groq API key — create one at console.groq.com

streamlit, openai (see requirements.txt)

## Installation
```bash
git clone https://github.com/<your-username>/ai-log-analyzer.git
cd ai-log-analyzer

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
Set your API key (never commit it):
```
```bash
export GROQ_API_KEY="gsk_xxxxxxxxxxxxxxxx"
```
For persistence, add the same line to ~/.bashrc.

## Usage
Start the dashboard
```bash
streamlit run app.py
```
Open http://localhost:8501.

## Mode 1 — File Analysis
Go to the Dosya Analizi tab.

Upload a log file (e.g., sample_logs/auth.log).

Select the log type (SSH, Web, Database).

Click AI ile Analiz Et.

Review the AI-generated report.

## Mode 2 — Live Tail
In one terminal, start the demo log generator (leave it running):

```bash
touch /tmp/live_auth.log
./generate_live_logs.sh /tmp/live_auth.log ssh
```
In the dashboard, go to Canlı Takip:

Path: /tmp/live_auth.log

Log type: SSH (auth.log)

Click Canlı Takibi Başlat

Suspicious events appear as new lines are written.

Click Bu Olayları AI ile Analiz Et once enough events accumulate.

> The live panel refreshes every 2 seconds using st.fragment(run_every=2) and tracks the file offset so only new lines are processed.

Example AI Output
Given repeated Failed password for root from 192.168.1.50, the model returns a structured Turkish summary:

| Kriter        | Bilgi                                              |
|---------------|----------------------------------------------------|
| Saldırı Türü  | SSH Root Brute-Force (5 başarısız deneme)          |
| Kaynak IP     | 192.168.1.50                                       |
| Hedef         | root kullanıcısı, port 22                          |
| Öneriler      | PermitRootLogin no, Fail2Ban, anahtar tabanlı SSH  |

## Security Notes
The API key is read from the GROQ_API_KEY environment variable; it is never hardcoded.

.env and runtime artifacts are excluded via .gitignore.

Sample logs contain only synthetic data and private IP ranges (RFC 1918 / TEST-NET).

Screenshots: 

<img width="1280" height="666" alt="scren" src="https://github.com/user-attachments/assets/3898cf64-d8e4-420f-a2b2-8e3757c08658" />
<img width="1280" height="667" alt="photo_5872775656368705632_y" src="https://github.com/user-attachments/assets/351d7ae5-9a3c-47bf-accf-1726c71815e9" />
<img width="1221" height="470" alt="photo_5872775656368705627_y" src="https://github.com/user-attachments/assets/5841a78f-a44d-4e1c-96ab-dbe1294545a3" />
<img width="1280" height="619" alt="photo_5854873365095584712_y" src="https://github.com/user-attachments/assets/aee36c54-c19e-48e5-8863-1a3cafc9b05d" />



## Disclaimer
> This tool is intended for educational and authorized security monitoring purposes only. Do not upload confidential production logs to third-party APIs without organizational approval.
