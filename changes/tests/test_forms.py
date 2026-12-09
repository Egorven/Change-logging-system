from datetime import date, timedelta

from changes.forms import ChangeForm
from changes.models import Change


def form_data(project, version, developer, **overrides) -> dict[str, object]:
    return {
        "type": Change.ADDED,
        "description": "Новое изменение",
        "author": "Тестовый автор",
        "date": date.today(),
        "project": project.pk,
        "version": version.pk,
        "developer": developer.pk,
        **overrides,
    }


def test_form_rejects_future_change_date(
    project,
    version,
    developer,
) -> None:
    form = ChangeForm(data=form_data(
        project,
        version,
        developer,
        date=date.today() + timedelta(days=1),
    ))

    assert not form.is_valid()
    assert "date" in form.errors


def test_form_rejects_duplicate_active_project_version_date(
    user,
    project,
    version,
    developer,
) -> None:
    Change.objects.create(
        type=Change.ADDED,
        description="Занятое изменение",
        author="Тестовый автор",
        date=date.today(),
        project=project,
        version=version,
        owner=user,
    )
    form = ChangeForm(data=form_data(project, version, developer))

    assert not form.is_valid()
    assert form.non_field_errors()


def test_cancelled_change_does_not_block_reuse(
    user,
    project,
    version,
    developer,
) -> None:
    cancelled = Change.objects.create(
        type=Change.ADDED,
        description="Отменённое изменение",
        author="Тестовый автор",
        date=date.today(),
        project=project,
        version=version,
        owner=user,
        status=Change.CANCELLED,
    )
    form = ChangeForm(data=form_data(project, version, developer))

    assert form.is_valid(), form.errors
    assert Change.objects.cancelled().get(pk=cancelled.pk) == cancelled


def test_editing_change_does_not_conflict_with_itself(
    user,
    project,
    version,
    developer,
) -> None:
    existing = Change.objects.create(
        type=Change.ADDED,
        description="Исходное изменение",
        author="Тестовый автор",
        date=date.today(),
        project=project,
        version=version,
        owner=user,
    )
    form = ChangeForm(
        data=form_data(project, version, developer),
        instance=existing,
    )

    assert form.is_valid(), form.errors
