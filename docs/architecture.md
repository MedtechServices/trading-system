\# Architektur



\## Übersicht



TradingView sendet Signale über einen Webhook.



Diese werden über einen Cloudflare Tunnel an den lokalen Rechner weitergeleitet.



\## Datenfluss



TradingView  

→ Cloudflare Tunnel  

→ Webhook Server (FastAPI / Uvicorn)  

→ PostgreSQL (signals.tv\_alerts\_raw)  



→ Processor  

→ decision.decision\_log  



→ (optional) trading.execution\_actions  



→ Monitoring (Desktop App)



\---



\## Komponenten



\### Webhook

\- Port: 8000

\- Aufgabe: Empfang von Alerts



\### Processor

\- verarbeitet neue Alerts

\- schreibt Entscheidungen



\### Collector

\- OHLCV

\- Open Interest

\- Funding



\### PostgreSQL

\- zentrale Datenbasis



\### Monitoring

\- liest nur Views

\- zeigt Systemstatus

