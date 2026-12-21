# 3. Ausleihe, Rückgabe und Bestandsstatus

## Ausleihe aus dem Bestand starten

1. In **Bücherbestand** kann eine Person beim verfügbaren Buch auf **Ausleihen** klicken.
2. `go_to_checkout(book_id)` merkt sich die Buch-ID in Streamlits `session_state` und wählt den Bereich **Ausleihe**.
3. Das Ausleihformular lädt verfügbare Bücher und Ausleiher aus MySQL. Das gewählte Buch ist vorausgewählt.
4. Beim **Ausleihe speichern** prüft die App, dass das Fälligkeitsdatum nicht vor dem Ausleihdatum liegt.
5. In einer SQLAlchemy-Transaktion (`engine.begin()`) wird das Buch gesperrt und nochmals geprüft, ob inzwischen eine offene Ausleihe angelegt wurde. So wird eine doppelte gleichzeitige Ausleihe abgefangen.
6. Wenn noch verfügbar, wird in `Loans` eine Zeile mit Buch, Ausleiher, Ausleihdatum und Fälligkeitsdatum eingefügt; `ReturnDate` bleibt `NULL`.
7. Nach dem Commit leert die App den Bestands-Cache, zeigt eine Erfolgsmeldung und lädt die Oberfläche neu. Das Buch erscheint im Bestand als **Verliehen an [Name]** und verschwindet aus der Auswahl verfügbarer Bücher.

## Rückgabe

1. Der Bereich **Rückgabe** listet `Loans` mit `ReturnDate IS NULL`.
2. Beim Bestätigen aktualisiert die App in einer Transaktion das ausgewählte `LoanId` und setzt `ReturnDate` auf das heutige Datum.
3. Nach erfolgreichem Commit werden Cache und Oberfläche aktualisiert. Das Buch hat keine offene Ausleihe mehr und erscheint wieder als **Verfügbar**.

## Warum der Status aus `Loans` berechnet wird

`Books` speichert die bibliografischen Buchdaten. Der Verfügbarkeitsstatus ergibt sich aus einer offenen Zeile in `Loans`. Dadurch wird dieselbe Datenquelle für Ausleihmaske, Rückgabemaske und Bestandsliste verwendet; ein zweites manuell zu pflegendes Statusfeld ist nicht erforderlich.

Vereinfacht:

```sql
-- Ein Buch ist gerade ausgeliehen, wenn mindestens eine offene Ausleihe besteht.
SELECT 1
FROM Loans
WHERE BookId = :book_id AND ReturnDate IS NULL;
```

Die Bestandsabfrage in `load_books()` verknüpft die offene Ausleihe mit `Borrowers`, damit sie den Namen im Text darstellen kann.

## Behobener Transaktionsfehler

Ein früherer Ablauf löste `st.rerun()` noch innerhalb von `engine.begin()` aus. Streamlit führt den Rerun als interne Kontrollfluss-Ausnahme aus; SQLAlchemy konnte dadurch die laufende Transaktion zurückrollen, obwohl die Oberfläche eine Erfolgsmeldung zeigte. In der aktuellen Fassung liegt der Rerun nach dem Verlassen des Transaktionsblocks. Erst wird die Transaktion abgeschlossen, danach wird neu geladen.
