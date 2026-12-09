from datetime import date

from changes.models import Change
from django.urls import reverse


def test_change_list_displays_statistics_for_current_user(
    authenticated_client,
    change: Change,
    user,
    project,
) -> None:
    Change.objects.create(
        type=Change.FIXED,
        description="Второе изменение",
        author="Тестовый автор",
        date=date.today(),
        project=project,
        owner=user,
        status=Change.CANCELLED,
    )

    response = authenticated_client.get(reverse("changes:changes"))

    assert response.status_code == 200
    assert response.context["total_changes"] == 2
    assert response.context["active_changes"] == 1
    assert response.context["statistics"] == [
        {"label": "Добавлено", "count": 1},
        {"label": "Исправлено", "count": 1},
    ]
