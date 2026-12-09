from django.urls import resolve, reverse

from changes import views


def test_change_routes_resolve_to_expected_views() -> None:
    route_cases = (
        ("changes:changes", {}, views.ChangeListView),
        (
            "changes:change_detail",
            {"change_id": 42},
            views.ChangeDetailView,
        ),
        (
            "changes:change_edit",
            {"change_id": 42},
            views.ChangeUpdateView,
        ),
    )

    for route_name, kwargs, expected_view in route_cases:
        match = resolve(reverse(route_name, kwargs=kwargs))
        assert match.func.view_class is expected_view


def test_cancel_route_resolves_to_post_only_view() -> None:
    match = resolve(reverse("changes:change_cancel", kwargs={"change_id": 42}))

    assert match.func.__name__ == "change_cancel"
