from django.urls import reverse

from changes.models import Change


def test_list_contains_only_two_current_users_changes(
    authenticated_client,
    user,
    project,
    change: Change,
    other_change: Change,
) -> None:
    second_change = Change.objects.create(
        type=Change.FIXED,
        description="Второе собственное изменение",
        author="Тестовый автор",
        date=change.date,
        project=project,
        owner=user,
    )

    response = authenticated_client.get(reverse("changes:changes"))

    assert response.status_code == 200
    assert len(response.context["changes"]) == 2
    assert change in response.context["changes"]
    assert second_change in response.context["changes"]
    assert other_change not in response.context["changes"]


def test_owner_can_open_change_and_missing_change_returns_404(
    authenticated_client,
    change: Change,
) -> None:
    response = authenticated_client.get(
        reverse("changes:change_detail", kwargs={"change_id": change.pk})
    )
    missing_response = authenticated_client.get(
        reverse("changes:change_detail", kwargs={"change_id": 999999})
    )

    assert response.status_code == 200
    assert response.context["change"] == change
    assert response.context["project_name"] == change.project.name
    assert missing_response.status_code == 404


def test_anonymous_user_is_redirected_from_list_and_detail(
    client,
    change: Change,
) -> None:
    list_response = client.get(reverse("changes:changes"))
    detail_response = client.get(
        reverse("changes:change_detail", kwargs={"change_id": change.pk})
    )

    assert list_response.status_code == 302
    assert list_response.url.startswith(reverse("accounts:login"))
    assert detail_response.status_code == 302
    assert detail_response.url.startswith(reverse("accounts:login"))
