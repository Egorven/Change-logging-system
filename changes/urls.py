from django.urls import path
from . import views

app_name = "changes"

urlpatterns = [
    path("", views.ChangeListView.as_view(), name="changes"),
    path("create/", views.ChangeCreateView.as_view(), name="change_create"),
    path(
        "<int:change_id>/",
        views.ChangeDetailView.as_view(),
        name="change_detail",
    ),
    path(
        "<int:change_id>/edit/",
        views.ChangeUpdateView.as_view(),
        name="change_edit",
    ),
    path("<int:change_id>/cancel/", views.change_cancel, name="change_cancel"),
]
