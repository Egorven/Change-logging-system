from accounts.forms import RegistrationForm
from accounts.models import User


def test_registration_form_accepts_new_user(db) -> None:
    form = RegistrationForm(data={
        "username": "new-pytest-user",
        "email": "new-pytest-user@example.test",
        "display_name": "Новый пользователь",
        "password1": "Unrelated-Strong-Password-837!",
        "password2": "Unrelated-Strong-Password-837!",
    })

    assert form.is_valid(), form.errors


def test_registration_form_rejects_existing_username(user: User) -> None:
    form = RegistrationForm(data={
        "username": user.username,
        "email": "another-address@example.test",
        "display_name": "Дубликат логина",
        "password1": "Unrelated-Strong-Password-837!",
        "password2": "Unrelated-Strong-Password-837!",
    })

    assert not form.is_valid()
    assert "username" in form.errors
