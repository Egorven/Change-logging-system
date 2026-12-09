"""Тесты ORM-моделей проектов."""

from changes.models import Change


def test_project_version_change_relationships(
    user,
    project,
    version,
    developer,
) -> None:
    change = Change.objects.create(
        type=Change.ADDED,
        description="Связанное изменение",
        author="Тестовый автор",
        date=version.release_date,
        project=project,
        version=version,
        developer=developer,
        owner=user,
    )

    project.refresh_from_db()
    version.refresh_from_db()
    change.refresh_from_db()

    assert str(project) == "Тестовый проект"
    assert str(version) == "Тестовый проект 1.0"
    assert project.versions.get(pk=version.pk) == version
    assert project.changes.get(pk=change.pk) == change
    assert change.project == project
    assert change.version == version
    assert change.developer == developer
    assert change.owner == user
