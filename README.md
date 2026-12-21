# Lianes Library

Eine Streamlit-Web-App für einen privaten Buchbestand mit MySQL-Datenbank. Sie zeigt Bücher, Cover, Kurzbeschreibungen und Verfügbarkeiten und unterstützt Ausleihe, Rückgabe sowie die Verwaltung von Büchern und Ausleihern.

## Lokal starten

Voraussetzungen: Python mit Paketen aus `requirements.txt`, ein laufender MySQL-Server mit dem von der App erwarteten Schema und lokale Zugangsdaten in `.streamlit/secrets.toml`.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.port 8502 --server.address 127.0.0.1
```

Öffne danach `http://127.0.0.1:8502`. Beispiel für die lokale Konfiguration (Werte lokal einsetzen, Datei nicht veröffentlichen):

```toml
MYSQL_HOST = "127.0.0.1"
MYSQL_PORT = "3306"
MYSQL_USER = "<dein MySQL-Benutzer>"
MYSQL_PASSWORD = "<dein MySQL-Passwort>"
MYSQL_DATABASE = "LianesLibrary"
```

## Dokumentation

Die technische Projektdokumentation liegt im Ordner [`docs/`](docs/README.md). Sie erklärt Architektur, Tabellenmodell, Ausleih- und Rückgabeablauf sowie den Veröffentlichungsstand.

## Wichtiger Hinweis

Dieses Repository enthält den Quellcode und die Projektdateien. Es enthält keine Datenbank oder Zugangsdaten. Eine GitHub-Veröffentlichung allein stellt die App nicht online bereit; für einen öffentlichen Betrieb sind Hosting und eine erreichbare Datenbank nötig.
