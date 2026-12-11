from django.db import models
from .constants import GENRE_CHOICES, STATUS_CHOICES


class Loan(models.Model):
    book_code = models.CharField("Кітап коды", max_length=50)
    reader_code = models.CharField("Оқырман коды", max_length=50)
    genre = models.CharField("Жанры", max_length=20, choices=GENRE_CHOICES, default="FICTION")
    status = models.CharField("Мәртебесі", max_length=20, choices=STATUS_CHOICES, default="ISSUED")
    issued_at = models.DateTimeField("Берілген уақыты")
    days = models.IntegerField("Берілген күн саны", default=14)
    fine = models.DecimalField("Айыппұл (₸)", max_digits=10, decimal_places=2, default=0)
    is_reviewed = models.BooleanField("Тексерілді", default=False)

    class Meta:
        ordering = ["-issued_at"]
        verbose_name = "Кітап берілімі"
        verbose_name_plural = "Кітап берілімдері"

    def __str__(self):
        return f"{self.book_code} -> {self.reader_code} ({self.get_status_display()})"