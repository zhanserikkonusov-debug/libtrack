import pandas as pd


def summary(df: pd.DataFrame) -> dict:
    """Жалпы KPI көрсеткіштерін (барлық берілім, мерзімі өткендер, айыппұл сомасы, орташа күн, оқырмандар) есептейді."""
    if df.empty:
        return {"total": 0, "overdue": 0, "total_fine": 0, "avg_days": 0, "unique_readers": 0}
    return {
        "total": int(len(df)),
        "overdue": int((df["status"] == "OVERDUE").sum()),
        "total_fine": round(float(df["fine"].sum()), 2),
        "avg_days": round(float(df["days"].mean()), 1),
        "unique_readers": int(df["reader_code"].nunique()),
    }


def by_genre(df: pd.DataFrame) -> pd.DataFrame:
    """Кітап жанрлары бойынша берілім саны мен пайыздық үлесін есептейді."""
    if df.empty:
        return pd.DataFrame(columns=["genre", "label", "count", "share"])
    vc = df["genre"].value_counts()
    labels = df.drop_duplicates("genre").set_index("genre")["genre_label"]
    res = pd.DataFrame({
        "genre": vc.index,
        "label": [labels.get(g, g) for g in vc.index],
        "count": vc.values,
        "share": (vc.values / len(df) * 100).round(1),
    })
    return res


def by_status(df: pd.DataFrame) -> pd.DataFrame:
    """Берілім мәртебелері бойынша саны мен пайыздық үлесін есептейді."""
    if df.empty:
        return pd.DataFrame(columns=["status", "label", "count", "share"])
    vc = df["status"].value_counts()
    labels = df.drop_duplicates("status").set_index("status")["status_label"]
    return pd.DataFrame({
        "status": vc.index,
        "label": [labels.get(s, s) for s in vc.index],
        "count": vc.values,
        "share": (vc.values / len(df) * 100).round(1),
    })


def overdue_loans(df: pd.DataFrame) -> pd.DataFrame:
    """Мерзімі өткен (OVERDUE) немесе айыппұлы есептелген кешіккен оқырмандар тізімін сүзіп қайтарады."""
    if df.empty:
        return pd.DataFrame(columns=["book_code", "reader_code", "genre_label", "days", "fine", "issued_str"])
    sub = df[(df["status"] == "OVERDUE") | (df["fine"] > 0)].copy()
    if sub.empty:
        return pd.DataFrame(columns=["book_code", "reader_code", "genre_label", "days", "fine", "issued_str"])
    sub["issued_str"] = pd.to_datetime(sub["issued_at"]).dt.strftime("%Y-%m-%d %H:%M")
    return sub.sort_values(by=["fine", "days"], ascending=False)[
        ["book_code", "reader_code", "genre_label", "days", "fine", "issued_str"]
    ]


def top_readers(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Ең көп кітап алған үздік N оқырманның жиынтық статистикасын (саны, жалпы күн, айыппұл) құрастырады."""
    if df.empty:
        return pd.DataFrame(columns=["reader_code", "loans_count", "total_days", "total_fine"])
    grouped = (
        df.groupby("reader_code", as_index=False)
        .agg(loans_count=("id", "count"), total_days=("days", "sum"), total_fine=("fine", "sum"))
        .sort_values(by=["loans_count", "total_days"], ascending=False)
        .head(n)
    )
    return grouped


def to_table(df: pd.DataFrame, headers: dict) -> str:
    """DataFrame кестесінің бағандарын қазақшалап, Bootstrap стиліндегі HTML кестеге айналдырады."""
    if df.empty:
        return '<p class="text-muted">Деректер жоқ.</p>'
    renamed = df[list(headers.keys())].rename(columns=headers)
    return renamed.to_html(index=False, classes="table table-hover table-sm", border=0)