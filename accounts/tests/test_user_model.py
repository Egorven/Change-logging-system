from accounts.models import User


def test_user_password_is_stored_as_a_hash(user: User) -> None:
    raw_password = "Complex-test-password-2026!"

    assert user.password != raw_password
    assert user.check_password(raw_password)
