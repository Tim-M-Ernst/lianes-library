# Technische Dokumentation – Lianes Bibliothek

Diese Dokumentation erklärt den aktuellen Stand der App, die technischen Bausteine, den Datenfluss beim Ausleihen und Zurückgeben sowie die Plattformen und Befehle, die zum Betrieb gehören.

## Kapitel

1. [Projektüberblick und Architektur](01_ueberblick.md)
2. [Datenbank und Verbindung](02_datenbank.md)
3. [Ausleihe, Rückgabe und Bestandsstatus](03_ausleihe_rueckgabe.md)
4. [Lokal starten und Dateien pflegen](04_lokal_starten.md)
5. [Veröffentlichung: aktueller Stand und nächste Schritte](05_veroeffentlichung.md)

## Schnellstart

Im Terminal im Projektordner:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.port 8502 --server.address 127.0.0.1
```

Dann im Browser `http://127.0.0.1:8502` öffnen. Der Befehl startet die lokale App; er veröffentlicht sie nicht im Internet.

## Zugangsdaten

Datenbankpasswörter gehören in `.streamlit/secrets.toml` oder in Umgebungsvariablen. Sie werden absichtlich weder in dieser Dokumentation noch in Beispielen ausgeschrieben. Die Datei mit den Zugangsdaten ist in `.gitignore` ausgeschlossen und darf nicht in GitHub hochgeladen werden.
