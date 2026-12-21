# 2. Datenbank und Verbindung

## Tabellenmodell

Der von `app.py` verwendete Datenbankaufbau besteht aus vier Tabellen. Die App geht von diesen Tabellen- und Spaltennamen aus (Groß-/Kleinschreibung wie im SQL):

- `Authors`: `AuthorId`, `AuthorName`
- `Books`: `BookId`, `Title`, `ISBN`, `AuthorId`, `Genre`, `YearPublished`
- `Borrowers`: `BorrowerId`, `Name`, `Contact`
- `Loans`: `LoanId`, `BookId`, `BorrowerId`, `LoanDate`, `DueDate`, `ReturnDate`

Verknüpfungen: Jedes Buch gehört zu einem Autor; jede Ausleihe verweist auf ein Buch und einen Ausleiher. `ReturnDate IS NULL` kennzeichnet eine offene Ausleihe. Bei Rückgabe wird dieses Feld mit dem Rückgabedatum gefüllt. Der genaue CREATE-TABLE-Befehl ist in der App-Datei nicht abgelegt; das Schema liegt in der MySQL-Datenbank.

## MySQL Workbench und MySQL-Server

MySQL Workbench ist das grafische Werkzeug, mit dem Verbindungen und SQL-Abfragen bedient werden können. Workbench ist selbst nicht die Datenbank: Der MySQL-Server speichert die Datensätze. Die gezeigten lokalen Verbindungen verwenden Port `3306`; der konkrete Host muss mit der Konfiguration der Verbindung übereinstimmen.

Beispiel für eine lesende SQL-Abfrage in Workbench:

```sql
SELECT BookId, Title, ISBN, AuthorId, Genre, YearPublished
FROM Books
ORDER BY Title;
```

Offene Ausleihen anzeigen:

```sql
SELECT l.LoanId, b.Title, br.Name, l.LoanDate, l.DueDate
FROM Loans AS l
JOIN Books AS b ON b.BookId = l.BookId
JOIN Borrowers AS br ON br.BorrowerId = l.BorrowerId
WHERE l.ReturnDate IS NULL
ORDER BY l.DueDate;
```

## Konfiguration der App

`app.py` liest folgende Werte zuerst aus Umgebungsvariablen und andernfalls aus Streamlit-Secrets:

| Name | Zweck | Typischer lokaler Wert |
|---|---|---|
| `MYSQL_HOST` | Rechner/Adresse des MySQL-Servers | `127.0.0.1` |
| `MYSQL_PORT` | MySQL-Port | `3306` |
| `MYSQL_USER` | MySQL-Benutzer | abhängig von Workbench-Verbindung |
| `MYSQL_PASSWORD` | Passwort des MySQL-Benutzers | geheim halten |
| `MYSQL_DATABASE` | Datenbankname | `LianesLibrary` |

Die lokale Datei `.streamlit/secrets.toml` hat dieses Format; ersetze Platzhalter lokal durch die passenden Werte:

```toml
MYSQL_HOST = "127.0.0.1"
MYSQL_PORT = "3306"
MYSQL_USER = "<dein MySQL-Benutzer>"
MYSQL_PASSWORD = "<dein MySQL-Passwort>"
MYSQL_DATABASE = "LianesLibrary"
```

Die Zugangsdaten nicht in Chats, Screenshots, Quellcode oder GitHub veröffentlichen. `.gitignore` schließt `.streamlit/secrets.toml` aus.

## Technische Details im Code

`get_engine()` erzeugt mit SQLAlchemy eine `mysql+pymysql`-Verbindung. `pool_pre_ping=True` prüft die Verbindung vor Verwendung. `load_books()` liest Bestand und aktuell offene Ausleihe in einer Abfrage; `@st.cache_data(ttl=30)` hält Leseergebnisse höchstens 30 Sekunden zwischen. Nach schreibenden Vorgängen löscht die App diesen Cache explizit.
