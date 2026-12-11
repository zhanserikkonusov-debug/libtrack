from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("loans/", views.loan_list, name="loan_list"),
    path("loans/<int:pk>/", views.loan_detail, name="loan_detail"),
    path("analytics/", views.analytics_page, name="analytics"),
    path("charts/", views.charts_page, name="charts"),
    path("upload/", views.upload, name="upload"),
    path("about/", views.about, name="about"),
]