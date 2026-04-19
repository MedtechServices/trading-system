\# Trading System



\## Überblick

Dieses System ist ein automatisiertes Trading-Backend mit:



\- TradingView Alerts

\- PostgreSQL als zentrale Datenbasis

\- Daten-Collector (OHLCV, Open Interest, Funding)

\- Entscheidungslogik (Rule Engine)

\- Cloudflare Tunnel (externer Zugriff)

\- Desktop Monitoring App



\---



\## Architektur



TradingView  

→ Cloudflare Tunnel  

→ Webhook Server  

→ PostgreSQL (signals)



→ Processor  

→ decision.decision\_log  



→ (später) execution  



→ Monitoring (Desktop App)



\---



\## Komponenten



| Komponente | Beschreibung |

|----------|-------------|

| Webhook | Empfängt TradingView Alerts |

| Processor | Bewertet Signale |

| Collector | Holt Marktdaten |

| PostgreSQL | zentrale Datenbasis |

| Monitoring | Visualisierung |



\---



\## Status



✔ Infrastruktur läuft  

✔ Datenpipeline aktiv  

✔ Entscheidungslogik aktiv  

🚧 Monitoring App im Aufbau  



\---



\## Setup



Siehe `/docs/deployment.md`

