# 1. Projektüberblick und Architektur

## Was die App macht

Lianes Bibliothek ist eine lokal ausführbare Web-App. Sie zeigt einen MySQL-Buchbestand, Buchcover und Kurzbeschreibungen an und ermöglicht es, Bücher und Ausleiher zu verwalten sowie Ausleihen und Rückgaben zu erfassen.

## Bausteine und Plattformen

| Baustein | Aufgabe | Datei / Plattform |
|---|---|---|
| Oberfläche und Anwendungslogik | Seiten, Formulare, SQL-Abfragen, Statusanzeige | `app.py`, Python und Streamlit |
| Datenzugriff | Baut die MySQL-Verbindung und führt parametrisierte SQL-Abfragen aus | SQLAlchemy und PyMySQL in `app.py` |
| Tabellen und persistente Datensätze | Speichert Autoren, Bücher, Ausleiher und Ausleihen | MySQL-Server; lokal geprüft/verwaltet mit MySQL Workbench |
| Konfiguration | Host, Port, Benutzer, Passwort und Datenbankname | `.streamlit/secrets.toml` oder Umgebungsvariablen |
| Gestaltung und Inhalte | Hintergrund, Schrift, Cover-IDs, Kurzbeschreibungen | `static/library_background.png` und Konstanten in `app.py` |
| Ausführung | Startet den lokalen Webserver | macOS Terminal; Anzeige im Browser über `localhost` |
| SQL-Lernmaterial | Begleitendes Notebook | `6_python_to_sql.ipynb`; es ist nicht die Laufzeit der App |

`requirements.txt` nennt die Python-Pakete, die die Anwendung benötigt. `.gitignore` schließt Zugangsdaten und erzeugte Python-Dateien aus.

## Datenfluss

```text
Browser
  ↕ Streamlit (app.py)
Python: Pandas + SQLAlchemy + PyMySQL
  ↕ SQL über lokale TCP-Verbindung (typischerweise 127.0.0.1:3306)
MySQL-Datenbank
```

Beim Neuladen liest die App Daten aus MySQL. Bei einer gespeicherten Ausleihe oder Rückgabe führt sie eine schreibende SQL-Transaktion aus. Die Statusanzeige wird anschließend erneut aus der Datenbank gelesen.

## Die vier Bereiche der Oberfläche

- **Bücherbestand:** Suche nach Titel/Autor, Statusfilter, Cover, Kurzbeschreibung, Verfügbarkeit und Einstieg in die Ausleihe.
- **Ausleihe:** Auswahl eines verfügbaren Buches und eines gespeicherten Ausleihers, Ausleihdatum und Fälligkeitsdatum.
- **Rückgabe:** Auswahl einer offenen Ausleihe und Markierung als zurückgegeben.
- **Verwaltung:** Bücher, Autoren und Ausleiher hinzufügen oder Buch- und Ausleiherdaten bearbeiten.

Die Covers werden über Open Library Covers anhand einer im Code hinterlegten Cover-ID oder einer ISBN-Adresse geladen. Dafür braucht der Browser eine Internetverbindung; die Buchdatenbank selbst bleibt davon getrennt.
