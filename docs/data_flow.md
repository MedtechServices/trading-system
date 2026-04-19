\# Data Flow



\## Signal Verarbeitung



1\. TradingView sendet Alert

2\. Webhook empfängt Request

3\. Speicherung in signals.tv\_alerts\_raw

4\. Processor liest neue Alerts

5\. Bewertung erfolgt

6\. Speicherung in decision.decision\_log

7\. optional: trading.execution\_actions



\---



\## Marktdaten



Collector holen:



\- OHLCV

\- Open Interest

\- Funding



Speicherung in entsprechenden Tabellen.



\---



\## Monitoring



Desktop-App liest Views:



\- ops.v\_service\_status\_monitor

\- ops.v\_last\_signal\_decision\_action

\- ops.v\_open\_positions\_monitor

