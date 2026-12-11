GENRE_CHOICES = [
    ("FICTION", "Көркем әдебиет"),
    ("SCIENCE", "Ғылыми әдебиет"),
    ("HISTORY", "Тарих"),
    ("IT", "Ақпараттық технологиялар"),
    ("CHILDREN", "Балалар әдебиеті"),
]

GENRE_LABELS = dict(GENRE_CHOICES)

STATUS_CHOICES = [
    ("ISSUED", "Берілді"),
    ("RETURNED", "Қайтарылды"),
    ("OVERDUE", "Мерзімі өткен"),
    ("LOST", "Жоғалған"),
]

STATUS_LABELS = dict(STATUS_CHOICES)