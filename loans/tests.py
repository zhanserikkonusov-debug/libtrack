import pandas as pd
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Loan
from . import cleaning, services, analytics


class LibTrackTests(TestCase):
    def setUp(self):
        Loan.objects.create(
            book_code="BK-101",
            reader_code="RD-501",
            genre="IT",
            status="OVERDUE",
            issued_at=timezone.now(),
            days=14,
            fine=1500,
        )

    def test_cleaning_invalid_rows(self):
        """CSV тазарту кезінде қате жолдар мен дубликаттардың дұрыс сүзілуін тексереді."""
        raw = pd.DataFrame([
            {"book_code": "BK-201", "reader_code": "RD-601", "genre": "it", "status": "issued", "issued_at": "2026-12-10 10:00:00", "days": "14", "fine": "0"},
            {"book_code": "BK-201", "reader_code": "RD-601", "genre": "it", "status": "issued", "issued_at": "2026-12-10 10:00:00", "days": "14", "fine": "0"},
            {"book_code": "", "reader_code": "RD-602", "genre": "HISTORY", "status": "RETURNED", "issued_at": "2026-12-10 11:00:00", "days": "7", "fine": "0"},
            {"book_code": "BK-203", "reader_code": "RD-603", "genre": "UNKNOWN", "status": "ISSUED", "issued_at": "2026-12-10 12:00:00", "days": "14", "fine": "0"},
            {"book_code": "BK-204", "reader_code": "RD-604", "genre": "SCIENCE", "status": "ISSUED", "issued_at": "2026-12-10 13:00:00", "days": "-3", "fine": "0"},
            {"book_code": "BK-205", "reader_code": "RD-605", "genre": "CHILDREN", "status": "OVERDUE", "issued_at": "bad-date", "days": "10", "fine": "500"},
        ])
        clean_df, report = cleaning.clean_loans_df(raw)
        self.assertEqual(report["valid"], 1)
        self.assertEqual(report["duplicates"], 1)
        self.assertEqual(report["empty_fields"], 1)
        self.assertEqual(report["invalid_choices"], 1)
        self.assertEqual(report["invalid_numbers"], 1)
        self.assertEqual(report["invalid_timestamps"], 1)
        self.assertEqual(len(clean_df), 1)

    def test_pages_and_analytics(self):
        """Негізгі беттердің ашылуын және Pandas талдау нәтижелерін тексереді."""
        df = services.get_loans_dataframe()
        stats = analytics.summary(df)
        self.assertEqual(stats["total"], 1)
        self.assertEqual(stats["overdue"], 1)

        for url_name in ("home", "loan_list", "analytics", "charts", "upload", "about"):
            resp = self.client.get(reverse(url_name))
            self.assertEqual(resp.status_code, 200)