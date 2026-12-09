"""Общие фикстуры pytest для приложений ChangeLog."""

from datetime import date

import pytest
from django.test import Client

from accounts.models import User
from changes.models import Change, Developer
from projects.models import Project, Version


@pytest.fixture
def user(db) -> User:
    return User.objects.create_user(
        username="pytest-owner",
        email="pytest-owner@example.test",
        password="Complex-test-password-2026!",
    )


@pytest.fixture
def other_user(db) -> User:
    return User.objects.create_user(
        username="pytest-other",
        email="pytest-other@example.test",
        password="Complex-test-password-2026!",
    )


@pytest.fixture
def project(db) -> Project:
    return Project.objects.create(name="Тестовый проект")


@pytest.fixture
def version(db, project) -> Version:
    return Version.objects.create(
        name="1.0",
        release_date=date.today(),
        project=project,
    )


@pytest.fixture
def developer(db) -> Developer:
    return Developer.objects.create(name="Тестовый разработчик")


@pytest.fixture
def change(db, user, project, version, developer) -> Change:
    return Change.objects.create(
        type=Change.ADDED,
        description="Тестовое изменение",
        author="Тестовый автор",
        date=date.today(),
        project=project,
        version=version,
        developer=developer,
        owner=user,
    )


@pytest.fixture
def other_change(db, other_user, project, version, developer) -> Change:
    return Change.objects.create(
        type=Change.FIXED,
        description="Изменение второго пользователя",
        author="Другой тестовый автор",
        date=date.today(),
        project=project,
        version=version,
        developer=developer,
        owner=other_user,
    )


@pytest.fixture
def authenticated_client(client: Client, user: User) -> Client:
    client.force_login(user)
    return client
