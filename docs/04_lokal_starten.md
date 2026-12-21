# 4. Lokal starten und Dateien pflegen

## Projektordner

`app.py` enthält die Streamlit-App. `requirements.txt` beschreibt die Abhängigkeiten; `static/library_background.png` ist das lokale Hintergrundbild. `.streamlit/secrets.toml` enthält lokale Datenbankzugangsdaten und ist von Git ausgeschlossen. Die Befehle in dieser Anleitung werden aus dem Projektordner ausgeführt.

## Start auf macOS

Voraussetzungen: MySQL-Server läuft, die Datenbank samt erwarteten Tabellen ist angelegt, Python-Umgebung mit Paketen aus `requirements.txt` ist vorhanden und die lokalen Secrets stimmen.

Im Terminal im Projektordner:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.port 8502 --server.address 127.0.0.1
```

Öffne anschließend `http://127.0.0.1:8502` im Browser. `127.0.0.1` bedeutet, dass der Server nur auf diesem Mac erreichbar ist. Zum Beenden den Terminalprozess mit `Ctrl+C` stoppen.

Wenn die Python-Umgebung noch nicht installiert ist, kann eine eigene virtuelle Umgebung verwendet werden:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.port 8502 --server.address 127.0.0.1
```

## Nach dem Ändern

Streamlit erkennt normalerweise gespeicherte Änderungen und lädt die Seite neu. Bei geänderter Konfiguration oder hängendem Prozess: `Ctrl+C` im Terminal, dann den Startbefehl erneut ausführen. Den Browser lokal neu laden.

## Oberfläche und technische Plattformen

- **VS Code** kann zum Bearbeiten von `app.py`, Markdown-Dokumentation und Konfiguration genutzt werden.
- **Terminal auf macOS** führt Python/Streamlit aus.
- **MySQL Workbench** dient zum Anschauen der Verbindung und zum Ausführen von SQL auf dem MySQL-Server.
- **Browser** zeigt die Weboberfläche vom lokalen Streamlit-Server.
- **Git/GitHub** wären für Versionsverlauf und Verteilung; diese Dokumentation behauptet nicht, dass bereits ein Remote-Repository oder eine öffentliche Veröffentlichung eingerichtet ist.

Die virtuelle Umgebung `.venv` enthält die Python-Abhängigkeiten für dieses Projekt. Nach der ersten Einrichtung kann die Umgebung im Projektordner aktiviert und die App mit `python -m streamlit ...` gestartet werden.
