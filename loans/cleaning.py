import pandas as pd
from .constants import GENRE_LABELS, STATUS_LABELS

REQUIRED_COLS = ["book_code", "reader_code", "genre", "status", "issued_at", "days", "fine"]


def clean_loans_df(raw_df: pd.DataFrame, tz_name: str = "Asia/Almaty"):
    """Жүктелген шикі CSV деректерін тексереді, қате жолдар мен дубликаттарды тазартып, есеп қайтарады."""
    report = {
        "total_raw": len(raw_df),
        "empty_fields": 0,
        "invalid_choices": 0,
        "invalid_numbers": 0,
        "invalid_timestamps": 0,
        "duplicates": 0,
        "valid": 0,
    }

    missing = [c for c in REQUIRED_COLS if c not in raw_df.columns]
    if missing:
        raise ValueError(f"Жетіспейтін бағандар: {', '.join(missing)}")

    df = raw_df[REQUIRED_COLS].copy()
    for col in REQUIRED_COLS:
        df[col] = df[col].astype(str).str.strip()

    # 1. Міндетті бос өрістерді тексеру
    empty_mask = (df["book_code"] == "") | (df["reader_code"] == "") | (df["issued_at"] == "")
    report["empty_fields"] = int(empty_mask.sum())
    df = df[~empty_mask].copy()

    # 2. Анықтамалық (CHOICES) мәндерін тексеру
    df["genre"] = df["genre"].str.upper()
    df["status"] = df["status"].str.upper()
    valid_choices = df["genre"].isin(GENRE_LABELS) & df["status"].isin(STATUS_LABELS)
    report["invalid_choices"] = int((~valid_choices).sum())
    df = df[valid_choices].copy()

    # 3. Сандық өрістерді тексеру (days > 0, fine >= 0)
    df["days"] = pd.to_numeric(df["days"], errors="coerce")
    df["fine"] = pd.to_numeric(df["fine"], errors="coerce")
    valid_nums = df["days"].notna() & (df["days"] > 0) & df["fine"].notna() & (df["fine"] >= 0)
    report["invalid_numbers"] = int((~valid_nums).sum())
    df = df[valid_nums].copy()
    df["days"] = df["days"].astype(int)

    # 4. Уақыт форматын тексеру және уақыт белдеуін орнату
    parsed_dt = pd.to_datetime(df["issued_at"], errors="coerce")
    valid_dt = parsed_dt.notna()
    report["invalid_timestamps"] = int((~valid_dt).sum())
    df = df[valid_dt].copy()
    parsed_dt = parsed_dt[valid_dt]
    if parsed_dt.dt.tz is None:
        parsed_dt = parsed_dt.dt.tz_localize(tz_name)
    df["issued_at"] = parsed_dt

    # 5. Қайталанатын жазбаларды (дубликаттарды) алып тастау
    dup_mask = df.duplicated(subset=["book_code", "reader_code", "issued_at"], keep="first")
    report["duplicates"] = int(dup_mask.sum())
    df = df[~dup_mask].copy()

    report["valid"] = len(df)
    return df, report