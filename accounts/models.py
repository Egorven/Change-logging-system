from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Пользователь ChangeLog с отдельным отображаемым именем."""

    display_name = models.CharField(
        max_length=150,
        blank=True,
        verbose_name="Имя для отображения",
    )
    email = models.EmailField(blank=False, verbose_name="Электронная почта")
    groups = models.ManyToManyField(
        "auth.Group",
        blank=True,
        related_name="accounts_users",
        related_query_name="accounts_user",
        verbose_name="Группы",
    )
    user_permissions = models.ManyToManyField(
        "auth.Permission",
        blank=True,
        related_name="accounts_users",
        related_query_name="accounts_user",
        verbose_name="Индивидуальные разрешения",
    )

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
