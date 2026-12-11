from django.contrib import admin
from .models import Loan


@admin.action(description="Таңдалған берілімдерді 'Тексерілді' деп белгілеу")
def mark_as_reviewed(modeladmin, request, queryset):
    """Таңдалған жазбалардың is_reviewed өрісін True мәніне ауыстырады."""
    queryset.update(is_reviewed=True)


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = (
        "book_code",
        "reader_code",
        "genre",
        "status",
        "days",
        "fine",
        "is_reviewed",
        "issued_at",
    )
    list_filter = ("genre", "status", "is_reviewed")
    search_fields = ("book_code", "reader_code")
    list_editable = ("is_reviewed",)
    ordering = ("-issued_at",)
    actions = [mark_as_reviewed]