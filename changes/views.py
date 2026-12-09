"""Классовые представления журнала изменений."""

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, F, Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.generic import CreateView, DetailView, ListView, UpdateView
from django.views.decorators.http import require_POST

from changelog.mixins import DataMixin
from changes.forms import ChangeFilterForm, ChangeForm
from changes.models import Change

BADGES = {
    "added": "bg-success",
    "fixed": "bg-warning",
    "removed": "bg-danger",
}
LABELS = {
    "added": "Добавлено",
    "fixed": "Исправлено",
    "removed": "Удалено",
}


def changes_for_user(user):
    """Возвращает только собственные записи, кроме пользователей с правом."""
    if user.has_perm("changes.manage_all_changes"):
        return Change.objects.all()
    return Change.objects.filter(owner=user)


class ChangeListView(LoginRequiredMixin, DataMixin, ListView):
    """Список изменений с проверенной фильтрацией и пагинацией."""

    model = Change
    template_name = "changes/change_list.html"
    context_object_name = "changes"
    title_page = "Журнал изменений"
    allow_empty = True

    def get_queryset(self):
        self.filter_form = ChangeFilterForm(self.request.GET or None)
        changes_query = (
            changes_for_user(self.request.user)
            .active()
            .select_related("project", "version", "developer")
            .annotate(project_name=F("project__name"))
        )

        if self.filter_form.is_valid():
            data = self.filter_form.cleaned_data
            if data.get("status") == "all":
                changes_query = changes_for_user(
                    self.request.user
                ).select_related(
                    "project", "version", "developer"
                ).annotate(project_name=F("project__name"))
            elif data.get("status") == "cancelled":
                changes_query = changes_for_user(self.request.user).filter(
                    status=Change.CANCELLED
                ).select_related(
                    "project", "version", "developer"
                ).annotate(project_name=F("project__name"))
            if data.get("type"):
                changes_query = changes_query.filter(type=data["type"])
            if data.get("q"):
                changes_query = changes_query.filter(
                    Q(description__icontains=data["q"])
                    | Q(author__icontains=data["q"])
                    | Q(developer__name__icontains=data["q"])
                )
            if data.get("project"):
                changes_query = changes_query.filter(project=data["project"])
            if data.get("developer"):
                changes_query = changes_query.filter(
                    developer=data["developer"]
                )
            if data.get("date_from"):
                changes_query = changes_query.filter(
                    date__gte=data["date_from"]
                )
            if data.get("date_to"):
                changes_query = changes_query.filter(
                    date__lte=data["date_to"]
                )
            sort = data.get("sort") or "date"
        else:
            sort = "date"

        sort_fields = {
            "date": "-date",
            "project": "project__name",
            "type": "type",
        }
        return changes_query.order_by(sort_fields[sort], "-pk")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        filter_form = self.filter_form
        visible_changes = changes_for_user(self.request.user)
        statistics = [
            {
                "label": LABELS.get(item["type"], "Изменено"),
                "count": item["count"],
            }
            for item in visible_changes.values("type")
            .annotate(count=Count("id"))
            .order_by("type")
        ]
        context.update({
            "badges": BADGES,
            "labels": LABELS,
            "statistics": statistics,
            "total_changes": visible_changes.aggregate(
                total=Count("id")
            )["total"],
            "active_changes": visible_changes.active().count(),
            "filter_form": filter_form,
            "selected_type": self.request.GET.get("type", ""),
            "search_text": self.request.GET.get("q", ""),
            "selected_project": self.request.GET.get("project", ""),
            "project_options": filter_form.fields["project"].queryset,
            "developer_options": filter_form.fields["developer"].queryset,
            "selected_developer": self.request.GET.get("developer", ""),
            "selected_status": self.request.GET.get("status", "active"),
            "date_from": self.request.GET.get("date_from", ""),
            "date_to": self.request.GET.get("date_to", ""),
            "sort": (
                filter_form.cleaned_data.get("sort") or "date"
                if filter_form.is_valid()
                else "date"
            ),
        })
        return context


class ChangeDetailView(LoginRequiredMixin, DataMixin, DetailView):
    """Подробная информация об одной записи журнала."""

    model = Change
    template_name = "changes/change_detail.html"
    context_object_name = "change"
    pk_url_kwarg = "change_id"

    def get_queryset(self):
        return changes_for_user(self.request.user).select_related(
            "project", "version", "developer"
        )

    def get_page_title(self):
        return f"Изменение №{self.object.pk}"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        change = self.object
        context.update({
            "author": (
                change.developer.name if change.developer else change.author
            ),
            "project_name": change.project.name if change.project else "—",
            "version_name": change.version.name if change.version else "—",
            "badge": BADGES.get(change.type, "bg-secondary"),
            "label": LABELS.get(change.type, "Изменено"),
        })
        return context


class ChangeCreateView(LoginRequiredMixin, DataMixin, CreateView):
    """Создание записи журнала с существующей формой."""

    model = Change
    form_class = ChangeForm
    template_name = "changes/change_form.html"
    title_page = "Новое изменение"

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse(
            "changes:change_detail",
            kwargs={"change_id": self.object.pk},
        )


class ChangeUpdateView(LoginRequiredMixin, DataMixin, UpdateView):
    """Редактирование записи журнала с существующей формой."""

    model = Change
    form_class = ChangeForm
    template_name = "changes/change_form.html"
    context_object_name = "change"
    pk_url_kwarg = "change_id"
    title_page = "Редактирование"

    def get_queryset(self):
        return changes_for_user(self.request.user)

    def get_success_url(self):
        return reverse(
            "changes:change_detail",
            kwargs={"change_id": self.object.pk},
        )


@require_POST
@login_required
def change_cancel(request, change_id):
    """Отменяет запись только изменяющим POST-запросом."""
    change = get_object_or_404(
        changes_for_user(request.user),
        pk=change_id,
    )
    change.cancel()
    return redirect("changes:change_detail", change_id=change.pk)
