from datetime import date

import pytest

from changes.models import Change


@pytest.mark.parametrize(
    ("queryset_method", "expected_status"),
    [
        ("active", Change.ACTIVE),
        ("cancelled", Change.CANCELLED),
    ],
)
def test_status_querysets_return_only_matching_changes(
    queryset_method: str,
    expected_status: str,
    change: Change,
    user,
    project,
) -> None:
    cancelled = Change.objects.create(
        type=Change.FIXED,
        description="Отменённое изменение",
        author="Тестовый автор",
        date=date.today(),
        project=project,
        owner=user,
        status=Change.CANCELLED,
    )
    queryset = getattr(Change.objects, queryset_method)()

    assert list(queryset.values_list("status", flat=True)) == [expected_status]
    assert (change in queryset) is (expected_status == Change.ACTIVE)
    assert (cancelled in queryset) is (expected_status == Change.CANCELLED)
