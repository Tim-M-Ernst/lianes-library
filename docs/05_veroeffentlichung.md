# 5. Veröffentlichung: aktueller Stand und nächste Schritte

## Aktueller Stand

Die App ist lokal ausführbar. Eine öffentliche URL, ein fertiges GitHub-Repository für diese App und eine Cloud-Datenbank sind in diesem Projektstand nicht eingerichtet. Der lokale Start auf Port 8502 macht die App nicht für andere Personen erreichbar.

Festgehaltene Wünsche für eine spätere Veröffentlichung:

- Personen mit dem Link sollen die App öffnen können.
- In die Cloud sollen nur der Katalog und fiktive Demoausleihen gelangen.
- Es sollen keine kostenpflichtigen Dienste verwendet werden.

## Warum eine Veröffentlichung zusätzliche Arbeit braucht

Die App verbindet sich derzeit über `mysql+pymysql` mit MySQL. Ein lokaler MySQL-Server auf `127.0.0.1` ist außerhalb des Macs nicht erreichbar. Eine veröffentlichte Streamlit-App braucht daher eine von der Cloud erreichbare Datenbank, eine passende sichere Konfiguration und ein veröffentlichtes App-Repository.

Vor einer Veröffentlichung sind mindestens diese Schritte erforderlich:

1. Git-Repository für den App-Ordner erstellen und nur Quellcode/erforderliche Assets aufnehmen. `.streamlit/secrets.toml`, Passwörter und lokale personenbezogene Ausleihdaten ausschließen.
2. Eine kostenlose Cloud-Datenbank auswählen. Bei einem PostgreSQL-Anbieter müsste der Datenbanktreiber und SQLAlchemy-Verbindungsdialekt der App angepasst werden; die vorhandene App ist MySQL-spezifisch. Die Verfügbarkeit und Bedingungen kostenloser Angebote können sich ändern und müssen dann aktuell geprüft werden.
3. Nur den Katalog und eigens erzeugte fiktive Beispieldaten in die Cloud-Datenbank übernehmen. Vorhandene reale Ausleihen oder Namen nicht kopieren.
4. Streamlit-Hosting mit dem Repository verbinden, Zugangsdaten in dessen Secret-Verwaltung hinterlegen und eine Freigabe/URL konfigurieren.
5. Die veröffentlichte Instanz mit Demo-Daten prüfen und den Link an die gewünschten Personen geben.

Diese Schritte sind Planung, keine bereits erledigte Bereitstellung. Es wurden hier keine Cloud-Zugangsdaten hinterlegt und keine Daten in eine Cloud übertragen.
