import html
import os
from datetime import date, timedelta

import pandas as pd
import streamlit as st
from sqlalchemy import URL, create_engine, text
from sqlalchemy.exc import SQLAlchemyError


st.set_page_config(
    page_title="Lianes Library",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      [data-testid="stAppViewContainer"] {
        background-image:
          linear-gradient(rgba(17, 17, 15, 0.48), rgba(17, 17, 15, 0.58)),
          url("/app/static/library_background.png");
        background-size: cover;
        background-position: center 42%;
        background-attachment: fixed;
      }
      .stApp, .stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label,
      .stApp button, .stApp input, .stApp textarea, .stApp select,
      .stApp [data-testid="stMarkdownContainer"] {
        font-family: "Times New Roman", Times, serif !important;
      }
      div[class*="st-key-book_title_button"] button,
      div[class*="st-key-book_title_button"] button > div,
      div[class*="st-key-book_title_button"] button p {
        font-size: 1.6rem !important;
        font-weight: 700 !important;
        line-height: 1.08 !important;
        text-align: left !important;
      }
      [data-testid="stHeader"] { background: rgba(20, 20, 18, 0.48); }
      [data-testid="stSidebar"] { background: rgba(22, 23, 20, 0.84); }
      .block-container {
        padding-top: 2.2rem;
        padding-bottom: 3rem;
        background: rgba(24, 25, 22, 0.57);
        border: 1px solid rgba(245, 242, 235, 0.14);
        border-radius: 18px;
        backdrop-filter: blur(3px);
      }
      [data-testid="stDataFrame"] { border: 1px solid #e9e3d8; border-radius: 12px; }
      h1, h2, h3, p, label { color: #f5f2eb; }
    </style>
    """,
    unsafe_allow_html=True,
)


# Cover IDs matched to the demo titles and authors in Open Library.
COVER_IDS = {
    ("Guards! Guards!", "Terry Pratchett"): 13095550,
    ("Mort", "Terry Pratchett"): 14648805,
    ("Small Gods", "Terry Pratchett"): 14648232,
    ("Murder on the Orient Express", "Agatha Christie"): 11100465,
    ("And Then There Were None", "Agatha Christie"): 11172296,
    ("Death on the Nile", "Agatha Christie"): 14066646,
    ("Die unendliche Geschichte", "Michael Ende"): 7383413,
    ("Momo", "Michael Ende"): 14099486,
    ("Jim Knopf und Lukas der Lokomotivführer", "Michael Ende"): 7879125,
    ("Pippi Langstrumpf", "Astrid Lindgren"): 11452342,
    ("Ronja Räubertochter", "Astrid Lindgren"): 1026597,
    ("Die Brüder Löwenherz", "Astrid Lindgren"): 955438,
    ("Harry Potter and the Philosopher's Stone", "J.K. Rowling"): 15155833,
    ("Harry Potter and the Prisoner of Azkaban", "J.K. Rowling"): 10580435,
    ("It", "Stephen King"): 8569284,
    ("The Shining", "Stephen King"): 12376585,
    ("Norwegian Wood", "Haruki Murakami"): 2237620,
    ("Kafka on the Shore", "Haruki Murakami"): 4982600,
    ("Das Geisterhaus", "Isabel Allende"): 3205226,
    ("Eva Luna", "Isabel Allende"): 3205240,
    ("Der Name der Rose", "Umberto Eco"): 8598263,
    ("Das Foucaultsche Pendel", "Umberto Eco"): 1002977,
    ("The Handmaid's Tale", "Margaret Atwood"): 8231851,
    ("Alias Grace", "Margaret Atwood"): 6642671,
    ("Das Parfum", "Patrick Süskind"): 10910286,
    ("Unterleuten", "Juli Zeh"): 14408266,
    ("Corpus Delicti", "Juli Zeh"): 7248161,
}

SUMMARIES = {
    "Guards! Guards!": "In Ankh-Morpork versucht eine Geheimgesellschaft, einen Drachen heraufzubeschwören und die Herrschaft an sich zu reißen. Die heruntergekommene Stadtwache und ihr Hauptmann Sam Vimes müssen die Stadt retten.",
    "Mort": "Der junge Mort wird Lehrling beim Tod höchstpersönlich. Als er sich in Prinzessin Keli verliebt und in den Lauf ihres Schicksals eingreift, gerät die Ordnung der Welt durcheinander.",
    "Small Gods": "Der Novize Brutha entdeckt, dass sein Gott Om nur noch als kleine Schildkröte erscheint. Gemeinsam geraten sie in Konflikt mit einer mächtigen, erstarrten Religionsordnung.",
    "Murder on the Orient Express": "Während ein Schneesturm den Orient-Express aufhält, wird ein Fahrgast ermordet. Hercule Poirot befragt die eingeschlossenen Reisenden und stößt auf ein ungewöhnliches Netz aus Motiven.",
    "And Then There Were None": "Zehn Fremde werden auf eine abgelegene Insel eingeladen. Als sie nacheinander sterben und niemand die Insel verlassen kann, wächst das Misstrauen unter den Überlebenden.",
    "Death on the Nile": "Auf einer Nilkreuzfahrt wird die reiche Erbin Linnet Ridgeway ermordet. Hercule Poirot sucht unter den Mitreisenden nach dem Täter und dessen Motiv.",
    "Die unendliche Geschichte": "Bastian liest von Phantásien, einem Reich, das von einer geheimnisvollen Bedrohung verschlungen wird. Bald wird er selbst Teil der Geschichte und muss der Kindlichen Kaiserin helfen.",
    "Momo": "Momo besitzt die seltene Gabe, anderen wirklich zuzuhören. Als graue Herren den Menschen ihre Zeit stehlen, stellt sie sich mit Meister Hora und der Schildkröte Kassiopeia gegen sie.",
    "Jim Knopf und Lukas der Lokomotivführer": "Jim Knopf und sein Freund Lukas verlassen die Insel Lummerland mit der Lokomotive Emma. Ihre Reise führt sie durch fremde Länder und auf die Suche nach Prinzessin Li Si.",
    "Pippi Langstrumpf": "Pippi zieht mit ihrem Pferd und dem Affen Herr Nilsson in die Villa Kunterbunt. Mit Tommy und Annika erlebt das selbstbewusste, ungewöhnlich starke Mädchen allerlei Abenteuer.",
    "Ronja Räubertochter": "Ronja wächst als Tochter eines Räuberhauptmanns in einer Burg im Wald auf. Dort freundet sie sich mit Birk an, dem Sohn der verfeindeten Räuberfamilie.",
    "Die Brüder Löwenherz": "Die Brüder Jonathan und Krümel finden sich nach dem Tod im sagenhaften Nangijala wieder. Dort müssen sie gemeinsam gegen den Tyrannen Tengil und den Drachen Katla kämpfen.",
    "Harry Potter and the Philosopher's Stone": "Harry erfährt an seinem elften Geburtstag, dass er ein Zauberer ist, und beginnt seine Ausbildung in Hogwarts. Dort entdeckt er ein Geheimnis um einen mächtigen Stein und den Zauberer Voldemort.",
    "Harry Potter and the Prisoner of Azkaban": "Ein gefährlicher Gefangener ist aus Askaban entkommen und scheint es auf Harry abgesehen zu haben. In seinem dritten Jahr in Hogwarts erfährt Harry mehr über die Vergangenheit seiner Eltern.",
    "It": "In der Stadt Derry verschwinden Kinder, und eine Gruppe Jugendlicher begegnet einem Wesen, das die Gestalt ihrer größten Ängste annimmt. Jahrzehnte später müssen sie zurückkehren, als das Grauen wieder erwacht.",
    "The Shining": "Jack Torrance übernimmt mit seiner Familie die Winteraufsicht im abgelegenen Overlook Hotel. Sein Sohn Danny besitzt eine besondere Wahrnehmung, und im leeren Hotel regt sich eine bedrohliche Vergangenheit.",
    "Norwegian Wood": "Der Student Toru Watanabe erinnert sich an seine Jugend im Tokio der 1960er Jahre. Zwischen der stillen Naoko und der lebensfrohen Midori sucht er nach Nähe, Liebe und einem eigenen Weg.",
    "Kafka on the Shore": "Der fünfzehnjährige Kafka flieht von zu Hause und reist nach Takamatsu. Parallel dazu folgt der Roman dem älteren Nakata; ihre rätselhaften Wege verbinden sich in einer Geschichte über Erinnerung und Schicksal.",
    "Das Geisterhaus": "Über mehrere Generationen erzählt der Roman von der Familie Trueba und Clara, die über hellseherische Kräfte verfügt. Liebe, familiäre Konflikte und politische Gewalt prägen die Geschichte eines Landes, das Chile ähnelt.",
    "Eva Luna": "Eva wächst als Waisenkind in einem südamerikanischen Land auf und findet in Geschichten ihre eigene Stimme. Ihr Lebensweg kreuzt sich mit dem des Filmemachers Rolf Carlé und den politischen Umbrüchen ihres Landes.",
    "Der Name der Rose": "Im Jahr 1327 untersucht der Franziskanermönch William von Baskerville mit seinem jungen Begleiter Adson eine Reihe rätselhafter Todesfälle in einer italienischen Abtei. Die Spur führt in die streng bewachte Bibliothek.",
    "Das Foucaultsche Pendel": "Drei Verlagsmitarbeiter erfinden aus historischen Fragmenten einen umfassenden Geheimplan. Als andere Menschen ihre erfundene Verschwörung ernst nehmen, geraten die Urheber selbst in Gefahr.",
    "The Handmaid's Tale": "In der Republik Gilead werden Frauen ihrer Rechte beraubt und zur Gebärfähigkeit eingeteilt. Offred erzählt von ihrem Leben als Magd, ihrer Erinnerung an früher und ihrer Hoffnung auf einen Ausweg.",
    "Alias Grace": "Die junge Dienstmagd Grace Marks wird für einen Doppelmord verurteilt. Jahre später versucht ein Arzt in Gesprächen mit ihr herauszufinden, woran sie sich erinnert und was damals geschah.",
    "Das Parfum": "Jean-Baptiste Grenouille wird mit einem außergewöhnlichen Geruchssinn geboren, besitzt selbst aber keinen Eigengeruch. Besessen davon, den vollkommenen Duft zu schaffen, begeht er grausame Verbrechen.",
    "Unterleuten": "Im brandenburgischen Dorf Unterleuten soll ein Windpark entstehen. Der Streit darum bringt alte Konflikte ans Licht und spaltet Nachbarn, Familien und Zugezogene.",
    "Corpus Delicti": "Mia Holl lebt in einem Staat, der Gesundheit zur obersten Pflicht gemacht hat. Nach dem Tod ihres Bruders beginnt sie, an diesem System zu zweifeln und gerät mit dessen Vertreter Heinrich Kramer aneinander.",
}


def setting(name: str, default: str = "") -> str:
    value = os.getenv(name)
    if value:
        return value
    try:
        return str(st.secrets.get(name, default))
    except Exception:
        return default


@st.cache_resource
def get_engine(host: str, port: int, user: str, password: str, database: str):
    url = URL.create(
        "mysql+pymysql",
        username=user,
        password=password,
        host=host,
        port=port,
        database=database,
    )
    return create_engine(
        url,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 5, "charset": "utf8mb4"},
    )


@st.cache_data(ttl=30, show_spinner=False)
def load_books(host: str, port: int, user: str, password: str, database: str):
    engine = get_engine(host, port, user, password, database)
    query = text(
        """
        SELECT
            b.BookId AS BookId,
            b.Title AS Titel,
            b.ISBN AS ISBN,
            a.AuthorName AS Autor,
            b.Genre AS Genre,
            b.YearPublished AS Erscheinungsjahr,
            CASE
                WHEN current_loan.LoanId IS NULL THEN 'Verfügbar'
                ELSE CONCAT('Verliehen an ', br.Name)
            END AS Status,
            current_loan.DueDate AS Rückgabedatum
        FROM Books AS b
        JOIN Authors AS a ON a.AuthorId = b.AuthorId
        LEFT JOIN (
            SELECT l.BookId, l.LoanId, l.BorrowerId, l.DueDate
            FROM Loans AS l
            JOIN (
                SELECT BookId, MAX(LoanId) AS LoanId
                FROM Loans
                WHERE ReturnDate IS NULL
                GROUP BY BookId
            ) AS open_loans ON open_loans.LoanId = l.LoanId
        ) AS current_loan ON current_loan.BookId = b.BookId
        LEFT JOIN Borrowers AS br ON br.BorrowerId = current_loan.BorrowerId
        ORDER BY b.Title;
        """
    )
    with engine.connect() as connection:
        return pd.read_sql(query, connection)


def read_frame(engine, query: str) -> pd.DataFrame:
    with engine.connect() as connection:
        return pd.read_sql(text(query), connection)


def show_metric(column, label: str, value: int) -> None:
    column.markdown(
        f"""
        <div style="background:#302d28;border:1px solid #514c42;color:#f5f2eb;
                    padding:1rem 1.1rem;border-radius:14px;">
          <div style="font-size:.9rem;color:#e8e3d8;">{label}</div>
          <div style="font-size:2rem;font-weight:650;color:#ffffff;">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def go_to_checkout(book_id: int) -> None:
    st.session_state["checkout_book_select"] = int(book_id)
    st.session_state["active_section"] = "Ausleihe"


st.title("📚 Willkommen in Lianes Bibliothek")
st.caption("Bücherbestand und aktuelle Ausleihen auf einen Blick")

host = setting("MYSQL_HOST", "127.0.0.1")
port = int(setting("MYSQL_PORT", "3306"))
user = setting("MYSQL_USER")
password = setting("MYSQL_PASSWORD")
database = setting("MYSQL_DATABASE", "LianesLibrary")

if not user or not password:
    st.info(
        "Für die MySQL-Verbindung fehlen noch Benutzername oder Passwort. "
        "Trage sie lokal in `.streamlit/secrets.toml` ein."
    )
    st.stop()

engine = get_engine(host, port, user, password, database)
if message := st.session_state.pop("flash_message", None):
    st.success(message)

try:
    with st.spinner("Bücherbestand wird geladen …"):
        books = load_books(host, port, user, password, database)
except SQLAlchemyError:
    st.error(
        "Die Datenbankverbindung ist fehlgeschlagen. Prüfe, ob MySQL läuft "
        "und die Zugangsdaten in `.streamlit/secrets.toml` stimmen."
    )
    st.stop()

books["Rückgabedatum"] = (
    pd.to_datetime(books["Rückgabedatum"], errors="coerce")
    .dt.strftime("%d.%m.%Y")
    .fillna("—")
)
available_count = int((books["Status"] == "Verfügbar").sum())
loaned_count = len(books) - available_count
metric_all, metric_available, metric_loaned = st.columns(3)
show_metric(metric_all, "Bücher insgesamt", len(books))
show_metric(metric_available, "Verfügbar", available_count)
show_metric(metric_loaned, "Verliehen", loaned_count)

if st.session_state.pop("return_to_inventory_after_save", False):
    st.session_state["active_section"] = "Bücherbestand"

section = st.radio(
    "Bereich",
    ["Bücherbestand", "Ausleihe", "Rückgabe", "Verwaltung"],
    horizontal=True,
    label_visibility="collapsed",
    key="active_section",
)

if section == "Bücherbestand":
    search_col, status_col = st.columns([3, 1])
    search = search_col.text_input("Suchen", placeholder="Titel oder Autor …")
    status_filter = status_col.selectbox(
        "Status", ["Alle", "Verfügbar", "Verliehen"]
    )

    visible_books = books.copy()
    if search:
        matches = (
            visible_books["Titel"].fillna("").str.contains(search, case=False)
            | visible_books["Autor"].fillna("").str.contains(search, case=False)
        )
        visible_books = visible_books[matches]
    if status_filter == "Verfügbar":
        visible_books = visible_books[visible_books["Status"] == "Verfügbar"]
    elif status_filter == "Verliehen":
        visible_books = visible_books[
            visible_books["Status"].str.startswith("Verliehen")
        ]

    def cover_url(row):
        cover_id = COVER_IDS.get((row["Titel"], row["Autor"]))
        if cover_id:
            return f"https://covers.openlibrary.org/b/id/{cover_id}-S.jpg"
        isbn = row["ISBN"]
        if pd.isna(isbn) or not str(isbn).strip():
            return None
        isbn_value = str(isbn).replace("-", "").replace(" ", "")
        return f"https://covers.openlibrary.org/b/isbn/{isbn_value}-S.jpg"

    visible_books.insert(0, "Cover", visible_books.apply(cover_url, axis=1))
    visible_books = visible_books.drop(columns=["ISBN"])

    for _, book in visible_books.iterrows():
        with st.container(border=True):
            cover_col, details_col, status_col = st.columns(
                [0.8, 5.0, 1.8], vertical_alignment="center"
            )
            if book["Cover"]:
                cover_col.image(book["Cover"], width=70)
            title = html.escape(str(book["Titel"]))
            author = html.escape(str(book["Autor"]))
            genre = html.escape(str(book["Genre"])) if pd.notna(book["Genre"]) else ""
            year = (
                str(int(book["Erscheinungsjahr"]))
                if pd.notna(book["Erscheinungsjahr"])
                else ""
            )
            details = " · ".join(part for part in [author, genre, year] if part)
            details_col.markdown(
                f"<div style='font-family:Times New Roman,Times,serif; font-size:1.05rem; "
                f"color:#e7e3db; margin-top:.25rem'>{details}</div>",
                unsafe_allow_html=True,
            )
            book_id = int(book["BookId"])
            is_selected = st.session_state.get("selected_book_id") == book_id
            button_label = ("▾ " if is_selected else "▸ ") + str(book["Titel"])
            if details_col.button(
                button_label,
                key=f"book_title_button_{book_id}",
                use_container_width=True,
            ):
                if is_selected:
                    st.session_state.pop("selected_book_id", None)
                else:
                    st.session_state["selected_book_id"] = book_id
                is_selected = not is_selected
            if is_selected:
                summary = SUMMARIES.get(
                    str(book["Titel"]), "Für dieses Buch ist noch keine Inhaltsangabe hinterlegt."
                )
                st.markdown(
                    "<div style='font-family:Times New Roman,Times,serif; font-size:1rem; "
                    "font-weight:700; color:#f5f2eb; margin-top:.4rem'>Kurzbeschreibung</div>",
                    unsafe_allow_html=True,
                )
                st.write(summary)
            status = html.escape(str(book["Status"]))
            status_color = "#b9e2bd" if book["Status"] == "Verfügbar" else "#ffd28a"
            status_col.markdown(
                f"<div style='font-family:Times New Roman,Times,serif; font-size:1.05rem; "
                f"font-weight:700; color:{status_color}'>{status}</div>",
                unsafe_allow_html=True,
            )
            if book["Status"] == "Verfügbar":
                status_col.button(
                    "Ausleihen",
                    key=f"loan_from_inventory_{book_id}",
                    on_click=go_to_checkout,
                    args=(book_id,),
                    use_container_width=True,
                )
    st.caption(f"{len(visible_books)} von {len(books)} Büchern angezeigt")

if section == "Ausleihe":
    st.subheader("Buch ausleihen")
    available_books = read_frame(
        engine,
        """
        SELECT b.BookId, b.Title
        FROM Books AS b
        WHERE NOT EXISTS (
            SELECT 1 FROM Loans AS l
            WHERE l.BookId = b.BookId AND l.ReturnDate IS NULL
        )
        ORDER BY b.Title;
        """,
    )
    borrowers = read_frame(
        engine, "SELECT BorrowerId, Name FROM Borrowers ORDER BY Name;"
    )

    if available_books.empty:
        st.info("Aktuell sind keine Bücher zur Ausleihe verfügbar.")
    elif borrowers.empty:
        st.info("Es gibt noch keine Ausleiher in der Datenbank.")
    else:
        book_labels = dict(
            zip(available_books["BookId"], available_books["Title"])
        )
        borrower_labels = dict(zip(borrowers["BorrowerId"], borrowers["Name"]))
        book_options = list(book_labels)
        if st.session_state.get("checkout_book_select") not in book_labels:
            st.session_state["checkout_book_select"] = book_options[0]
        with st.form("checkout_form"):
            selected_book = st.selectbox(
                "Buch",
                book_options,
                format_func=lambda key: book_labels[key],
                key="checkout_book_select",
            )
            selected_borrower = st.selectbox(
                "Ausleiher",
                list(borrower_labels),
                format_func=lambda key: borrower_labels[key],
            )
            date_col, due_col = st.columns(2)
            loan_date = date_col.date_input("Ausleihdatum", value=date.today())
            due_date = due_col.date_input(
                "Fällig am", value=date.today() + timedelta(days=28)
            )
            checkout_submit = st.form_submit_button(
                "Ausleihe speichern", type="primary"
            )

        if checkout_submit:
            if due_date < loan_date:
                st.error("Das Fälligkeitsdatum darf nicht vor dem Ausleihdatum liegen.")
            else:
                try:
                    already_loaned = False
                    with engine.begin() as connection:
                        connection.execute(
                            text("SELECT BookId FROM Books WHERE BookId=:book_id FOR UPDATE"),
                            {"book_id": int(selected_book)},
                        )
                        already_loaned = connection.execute(
                            text(
                                "SELECT LoanId FROM Loans "
                                "WHERE BookId=:book_id AND ReturnDate IS NULL"
                            ),
                            {"book_id": int(selected_book)},
                        ).first()
                        if already_loaned:
                            pass
                        else:
                            connection.execute(
                                text(
                                    "INSERT INTO Loans "
                                    "(BookId, BorrowerId, LoanDate, DueDate, ReturnDate) "
                                    "VALUES (:book_id, :borrower_id, :loan_date, :due_date, NULL)"
                                ),
                                {
                                    "book_id": int(selected_book),
                                    "borrower_id": int(selected_borrower),
                                    "loan_date": loan_date,
                                    "due_date": due_date,
                                },
                            )
                    # Keep rerun outside engine.begin(): Streamlit raises an
                    # internal control-flow exception for st.rerun(), which
                    # would otherwise make SQLAlchemy roll back this insert.
                    if already_loaned:
                        st.error("Dieses Buch wurde inzwischen bereits ausgeliehen.")
                    else:
                        st.session_state["flash_message"] = (
                            f"{book_labels[selected_book]} wurde an "
                            f"{borrower_labels[selected_borrower]} ausgeliehen."
                        )
                        load_books.clear()
                        st.session_state["return_to_inventory_after_save"] = True
                        st.rerun()
                except SQLAlchemyError:
                    st.error("Die Ausleihe konnte nicht gespeichert werden.")

if section == "Rückgabe":
    st.subheader("Rückgabe erfassen")
    active_loans = read_frame(
        engine,
        """
        SELECT l.LoanId, b.Title, br.Name, l.DueDate
        FROM Loans AS l
        JOIN Books AS b ON b.BookId = l.BookId
        JOIN Borrowers AS br ON br.BorrowerId = l.BorrowerId
        WHERE l.ReturnDate IS NULL
        ORDER BY l.DueDate, b.Title;
        """,
    )

    if active_loans.empty:
        st.info("Es gibt aktuell keine offenen Ausleihen.")
    else:
        loan_labels = {}
        for row in active_loans.itertuples(index=False):
            due = pd.to_datetime(row.DueDate).strftime("%d.%m.%Y")
            loan_labels[int(row.LoanId)] = (
                f"{row.Title} — {row.Name} (fällig {due})"
            )
        with st.form("return_form"):
            selected_loan = st.selectbox(
                "Offene Ausleihe",
                list(loan_labels),
                format_func=lambda key: loan_labels[key],
            )
            return_submit = st.form_submit_button(
                "Als zurückgegeben markieren", type="primary"
            )

        if return_submit:
            try:
                with engine.begin() as connection:
                    result = connection.execute(
                        text(
                            "UPDATE Loans SET ReturnDate=:return_date "
                            "WHERE LoanId=:loan_id AND ReturnDate IS NULL"
                        ),
                        {"return_date": date.today(), "loan_id": int(selected_loan)},
                    )
                if result.rowcount:
                    st.session_state["flash_message"] = "Rückgabe wurde erfasst."
                    load_books.clear()
                    st.session_state["return_to_inventory_after_save"] = True
                    st.rerun()
                else:
                    st.error("Diese Ausleihe ist bereits zurückgegeben.")
            except SQLAlchemyError:
                st.error("Die Rückgabe konnte nicht gespeichert werden.")

if section == "Verwaltung":
    st.subheader("Bücher und Ausleiher verwalten")
    add_book_tab, edit_book_tab, add_borrower_tab, edit_borrower_tab = st.tabs(
        ["Buch hinzufügen", "Buch bearbeiten", "Ausleiher hinzufügen", "Ausleiher bearbeiten"]
    )

    with add_book_tab:
        authors = read_frame(
            engine, "SELECT AuthorId, AuthorName FROM Authors ORDER BY AuthorName;"
        )
        with st.form("add_book_form"):
            title = st.text_input("Buchtitel *", max_chars=255)
            if authors.empty:
                selected_author = None
                st.info("Lege für dieses Buch einen neuen Autor oder eine neue Autorin an.")
            else:
                author_labels = dict(zip(authors["AuthorId"], authors["AuthorName"]))
                selected_author = st.selectbox(
                    "Vorhandener Autor / vorhandene Autorin",
                    list(author_labels),
                    format_func=lambda key: author_labels[key],
                )
            new_author_name = st.text_input(
                "Oder neuer Autor / neue Autorin (optional)", max_chars=255
            )
            genre = st.text_input("Genre (optional)", max_chars=100)
            isbn = st.text_input("ISBN (optional)", max_chars=20)
            year_published = st.number_input(
                "Erscheinungsjahr (optional)",
                min_value=0,
                max_value=date.today().year + 5,
                value=0,
                help="0 bedeutet: kein Erscheinungsjahr eingetragen.",
            )
            add_book_submit = st.form_submit_button("Buch speichern", type="primary")

        if add_book_submit:
            if not title.strip():
                st.error("Bitte trage einen Buchtitel ein.")
            elif not new_author_name.strip() and selected_author is None:
                st.error("Bitte wähle einen Autor oder eine Autorin aus oder lege eine neue Person an.")
            else:
                try:
                    with engine.begin() as connection:
                        if new_author_name.strip():
                            author_name = new_author_name.strip()
                            author_id = connection.execute(
                                text("SELECT AuthorId FROM Authors WHERE AuthorName=:name LIMIT 1"),
                                {"name": author_name},
                            ).scalar_one_or_none()
                            if author_id is None:
                                author_id = connection.execute(
                                    text("INSERT INTO Authors (AuthorName) VALUES (:name)"),
                                    {"name": author_name},
                                ).lastrowid
                        else:
                            author_id = int(selected_author)

                        connection.execute(
                            text(
                                "INSERT INTO Books (Title, AuthorId, Genre, ISBN, YearPublished) "
                                "VALUES (:title, :author_id, :genre, :isbn, :year_published)"
                            ),
                            {
                                "title": title.strip(),
                                "author_id": author_id,
                                "genre": genre.strip() or None,
                                "isbn": isbn.strip() or None,
                                "year_published": int(year_published) or None,
                            },
                        )
                    st.session_state["flash_message"] = f"„{title.strip()}“ wurde zum Bestand hinzugefügt."
                    load_books.clear()
                    st.rerun()
                except SQLAlchemyError as error:
                    if "Duplicate entry" in str(error):
                        st.error("Diese ISBN ist bereits im Bestand eingetragen.")
                    else:
                        st.error("Das Buch konnte nicht gespeichert werden. Prüfe die Eingaben und die Datenbankverbindung.")

    with edit_book_tab:
        editable_books = read_frame(
            engine,
            """
            SELECT b.BookId, b.Title, b.AuthorId, a.AuthorName, b.Genre,
                   b.ISBN, b.YearPublished
            FROM Books AS b
            JOIN Authors AS a ON a.AuthorId = b.AuthorId
            ORDER BY b.Title;
            """,
        )
        authors = read_frame(
            engine, "SELECT AuthorId, AuthorName FROM Authors ORDER BY AuthorName;"
        )
        if editable_books.empty:
            st.info("Es gibt noch keine Bücher zum Bearbeiten.")
        else:
            book_labels = dict(
                zip(editable_books["BookId"], editable_books["Title"])
            )
            author_labels = dict(zip(authors["AuthorId"], authors["AuthorName"]))
            with st.form("edit_book_form"):
                edit_book_id = st.selectbox(
                    "Buch auswählen",
                    list(book_labels),
                    format_func=lambda key: book_labels[key],
                )
                current_book = editable_books.loc[
                    editable_books["BookId"] == edit_book_id
                ].iloc[0]
                edit_title = st.text_input("Buchtitel *", value=current_book["Title"], max_chars=255)
                edit_author_id = st.selectbox(
                    "Autor / Autorin",
                    list(author_labels),
                    index=list(author_labels).index(current_book["AuthorId"]),
                    format_func=lambda key: author_labels[key],
                )
                edit_genre = st.text_input(
                    "Genre", value=current_book["Genre"] or "", max_chars=100
                )
                edit_isbn = st.text_input(
                    "ISBN", value=current_book["ISBN"] or "", max_chars=20
                )
                current_year = int(current_book["YearPublished"] or 0)
                edit_year = st.number_input(
                    "Erscheinungsjahr (0 = leer)",
                    min_value=0,
                    max_value=date.today().year + 5,
                    value=current_year,
                )
                edit_book_submit = st.form_submit_button(
                    "Änderungen speichern", type="primary"
                )

            if edit_book_submit:
                if not edit_title.strip():
                    st.error("Der Buchtitel darf nicht leer sein.")
                else:
                    try:
                        with engine.begin() as connection:
                            connection.execute(
                                text(
                                    "UPDATE Books SET Title=:title, AuthorId=:author_id, "
                                    "Genre=:genre, ISBN=:isbn, YearPublished=:year "
                                    "WHERE BookId=:book_id"
                                ),
                                {
                                    "title": edit_title.strip(),
                                    "author_id": int(edit_author_id),
                                    "genre": edit_genre.strip() or None,
                                    "isbn": edit_isbn.strip() or None,
                                    "year": int(edit_year) or None,
                                    "book_id": int(edit_book_id),
                                },
                            )
                        st.session_state["flash_message"] = (
                            f"„{edit_title.strip()}“ wurde aktualisiert."
                        )
                        load_books.clear()
                        st.rerun()
                    except SQLAlchemyError as error:
                        if "Duplicate entry" in str(error):
                            st.error("Diese ISBN gehört bereits zu einem anderen Buch.")
                        else:
                            st.error("Die Buchänderungen konnten nicht gespeichert werden.")

    with add_borrower_tab:
        with st.form("add_borrower_form"):
            borrower_name = st.text_input("Name *", max_chars=255)
            borrower_contact = st.text_input(
                "Kontakt (optional, z. B. E-Mail oder Telefonnummer)", max_chars=255
            )
            add_borrower_submit = st.form_submit_button(
                "Ausleiher speichern", type="primary"
            )

        if add_borrower_submit:
            if not borrower_name.strip():
                st.error("Bitte trage einen Namen ein.")
            else:
                try:
                    with engine.begin() as connection:
                        connection.execute(
                            text("INSERT INTO Borrowers (Name, Contact) VALUES (:name, :contact)"),
                            {
                                "name": borrower_name.strip(),
                                "contact": borrower_contact.strip() or None,
                            },
                        )
                    st.session_state["flash_message"] = (
                        f"{borrower_name.strip()} wurde als Ausleiher hinzugefügt."
                    )
                    st.rerun()
                except SQLAlchemyError:
                    st.error("Der Ausleiher konnte nicht gespeichert werden.")

    with edit_borrower_tab:
        editable_borrowers = read_frame(
            engine, "SELECT BorrowerId, Name, Contact FROM Borrowers ORDER BY Name;"
        )
        if editable_borrowers.empty:
            st.info("Es gibt noch keine Ausleiher zum Bearbeiten.")
        else:
            borrower_labels = dict(
                zip(editable_borrowers["BorrowerId"], editable_borrowers["Name"])
            )
            with st.form("edit_borrower_form"):
                edit_borrower_id = st.selectbox(
                    "Ausleiher auswählen",
                    list(borrower_labels),
                    format_func=lambda key: borrower_labels[key],
                )
                current_borrower = editable_borrowers.loc[
                    editable_borrowers["BorrowerId"] == edit_borrower_id
                ].iloc[0]
                edit_borrower_name = st.text_input(
                    "Name *", value=current_borrower["Name"], max_chars=255
                )
                edit_borrower_contact = st.text_input(
                    "Kontakt",
                    value=current_borrower["Contact"] or "",
                    max_chars=255,
                )
                edit_borrower_submit = st.form_submit_button(
                    "Änderungen speichern", type="primary"
                )

            if edit_borrower_submit:
                if not edit_borrower_name.strip():
                    st.error("Der Name darf nicht leer sein.")
                else:
                    try:
                        with engine.begin() as connection:
                            connection.execute(
                                text(
                                    "UPDATE Borrowers SET Name=:name, Contact=:contact "
                                    "WHERE BorrowerId=:borrower_id"
                                ),
                                {
                                    "name": edit_borrower_name.strip(),
                                    "contact": edit_borrower_contact.strip() or None,
                                    "borrower_id": int(edit_borrower_id),
                                },
                            )
                        st.session_state["flash_message"] = (
                            f"Die Daten von {edit_borrower_name.strip()} wurden aktualisiert."
                        )
                        st.rerun()
                    except SQLAlchemyError:
                        st.error("Die Ausleiherdaten konnten nicht gespeichert werden.")
