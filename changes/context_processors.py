"""Контекстные данные о полном доступе к записям изменений."""


def change_permissions(request):
    """Передать в шаблоны право пользователя управлять всеми изменениями."""
    user = request.user
    return {
        "can_manage_all_changes": (
            user.is_authenticated
            and user.has_perm("changes.manage_all_changes")
        ),
    }
