"""View-функции приложения homepage."""

from django.shortcuts import render
from django.views.generic import TemplateView

from changelog.mixins import DataMixin


class HomeView(DataMixin, TemplateView):
    """Главная страница проекта."""

    template_name = "homepage/index.html"
    title_page = "ChangeLog Tracker"


def page_not_found(request, exception):
    """Обработчик ошибки 404."""
    return render(request, "404.html", status=404)
