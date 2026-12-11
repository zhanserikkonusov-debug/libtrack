import pandas as pd
from .models import Loan
from .constants import GENRE_LABELS, STATUS_LABELS


def get_loans_dataframe() -> pd.DataFrame:
    """Дерекқордағы барлық кітап берілімдерін алып, талдауға дайын Pandas DataFrame қайтарады."""
    qs = Loan.objects.all().values(
        "id", "book_code", "reader_code", "genre", "status", "issued_at", "days", "fine", "is_reviewed"
    )
    df = pd.DataFrame(list(qs))
    if df.empty:
        return pd.DataFrame(
            columns=["id", "book_code", "reader_code", "genre", "genre_label", "status", "status_label", "issued_at", "days", "fine", "is_reviewed"]
        )
    df["fine"] = pd.to_numeric(df["fine"], errors="coerce").fillna(0.0)
    df["days"] = pd.to_numeric(df["days"], errors="coerce").fillna(0).astype(int)
    df["genre_label"] = df["genre"].map(GENRE_LABELS).fillna(df["genre"])
    df["status_label"] = df["status"].map(STATUS_LABELS).fillna(df["status"])
    return df


def import_loans_df(df: pd.DataFrame) -> int:
    """Тазартылған DataFrame жолдарын дерекқорға (Loan моделіне) жаппай сақтап, қосылған жазба санын қайтарады."""
    if df.empty:
        return 0
    objs = [
        Loan(
            book_code=row["book_code"],
            reader_code=row["reader_code"],
            genre=row["genre"],
            status=row["status"],
            issued_at=row["issued_at"],
            days=int(row["days"]),
            fine=row["fine"],
        )
        for _, row in df.iterrows()
    ]
    Loan.objects.bulk_create(objs)
    return len(objs)