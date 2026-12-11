import io
import os
import time
import pandas as pd
from django.conf import settings
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Sum
from django.shortcuts import render, get_object_or_404

from .models import Loan
from .forms import UploadCSVForm
from . import analytics, charts, cleaning, services


def get_charts_dir():
    """Графиктер сақталатын қалта жолын қайтарады және жоқ болса құрады."""
    charts_dir = getattr(
        settings,
        "CHARTS_DIR",
        os.path.join(settings.BASE_DIR, "loans", "static", "loans", "charts"),
    )
    os.makedirs(charts_dir, exist_ok=True)
    return charts_dir


def chart_paths(files):
    """Файл аттарын {% static %} үшін 'loans/charts/...' жолдарына айналдырады."""
    return {key: f"loans/charts/{name}" for key, name in files.items()}


def home(request):
    """Басты бет — кітапхананың жиынтық басқару панелі (Dashboard)."""
    loans = Loan.objects.all()
    df = services.get_loans_dataframe()
    files = charts.build_all(df, get_charts_dir())

    total_fine = loans.aggregate(Sum("fine"))["fine__sum"] or 0

    context = {
        "total_loans": loans.count(),
        "overdue_loans": loans.filter(status="OVERDUE").count(),
        "total_fine": total_fine,
        "unique_readers": loans.order_by().values("reader_code").distinct().count(),
        "latest": loans[:5],
        "charts": chart_paths(files),
        "stamp": int(time.time()),
        "overdue_table": analytics.to_table(
            analytics.overdue_loans(df).head(5),
            {
                "book_code": "Кітап коды",
                "reader_code": "Оқырман коды",
                "genre_label": "Жанры",
                "days": "Күн саны",
                "fine": "Айыппұл (₸)",
            },
        ),
    }
    return render(request, "loans/home.html", context)


def loan_list(request):
    """Барлық кітап берілімдерінің тізімі (сүзгілеу және беттерге бөлу)."""
    loans_qs = Loan.objects.all()

    genre = request.GET.get("genre")
    status = request.GET.get("status")

    if genre:
        loans_qs = loans_qs.filter(genre=genre)
    if status:
        loans_qs = loans_qs.filter(status=status)

    paginator = Paginator(loans_qs, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "page_obj": page_obj,
        "selected_genre": genre,
        "selected_status": status,
    }
    return render(request, "loans/loan_list.html", context)


def loan_detail(request, pk):
    """Бір кітап берілімінің толық ақпарат беті."""
    loan = get_object_or_404(Loan, pk=pk)
    return render(request, "loans/loan_detail.html", {"loan": loan})


def analytics_page(request):
    """Pandas арқылы жанрлар, мәртебелер, кешіккендер және үздік оқырмандарды талдау беті."""
    df = services.get_loans_dataframe()

    context = {
        "stats": analytics.summary(df),
        "genre_table": analytics.to_table(
            analytics.by_genre(df),
            {"genre": "Код", "label": "Жанр", "count": "Саны", "share": "Үлесі (%)"},
        ),
        "status_table": analytics.to_table(
            analytics.by_status(df),
            {"status": "Код", "label": "Мәртебесі", "count": "Саны", "share": "Үлесі (%)"},
        ),
        "overdue_table": analytics.to_table(
            analytics.overdue_loans(df),
            {
                "book_code": "Кітап коды",
                "reader_code": "Оқырман коды",
                "genre_label": "Жанры",
                "days": "Күн саны",
                "fine": "Айыппұл (₸)",
                "issued_str": "Берілген уақыты",
            },
        ),
        "readers_table": analytics.to_table(
            analytics.top_readers(df, n=10),
            {
                "reader_code": "Оқырман коды",
                "loans_count": "Берілім саны",
                "total_days": "Жалпы күн",
                "total_fine": "Жалпы айыппұл (₸)",
            },
        ),
    }
    return render(request, "loans/analytics.html", context)


def charts_page(request):
    """Matplotlib графиктерін PNG форматында көрсету беті."""
    df = services.get_loans_dataframe()
    files = charts.build_all(df, get_charts_dir())

    context = {
        "charts": chart_paths(files),
        "stamp": int(time.time()),
    }
    return render(request, "loans/charts.html", context)


def upload(request):
    """CSV файл жүктеу, Pandas арқылы тазарту және дерекқорға сақтау контроллері."""
    report = None

    if request.method == "POST":
        form = UploadCSVForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded = form.cleaned_data["csv_file"]
            clear_existing = form.cleaned_data.get("clear_existing", False)

            try:
                raw_df = pd.read_csv(
                    io.BytesIO(uploaded.read()),
                    dtype=str,
                    keep_default_na=False,
                    encoding="utf-8-sig",
                )
                clean_df, report = cleaning.clean_loans_df(raw_df, settings.TIME_ZONE)

                if clear_existing:
                    Loan.objects.all().delete()

                saved_count = services.import_loans_df(clean_df)
                report["saved"] = saved_count
                messages.success(
                    request,
                    f"Сәтті жүктелді! Базаға сақталғаны: {saved_count}, Жарамды жолдар: {report['valid']}.",
                )
            except Exception as exc:
                messages.error(request, f"Файлды өңдеу қатесі: {exc}")
    else:
        form = UploadCSVForm()

    return render(request, "loans/upload.html", {"form": form, "report": report})


def about(request):
    """Жоба туралы ақпарат беті."""
    return render(request, "loans/about.html")