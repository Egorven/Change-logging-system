from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from django.contrib.admin.models import LogEntry
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from changes.models import Change
from projects.models import Project

User = get_user_model()


class AccountWorkflowTests(TestCase):
    password = "Complex-Password!2026"

    def setUp(self):
        self.user = User.objects.create_user(
            username="existing-user",
            email="existing@example.test",
            password=self.password,
            display_name="Existing User",
        )

    def test_registration_shows_validation_errors_and_success_page(self):
        url = reverse("accounts:register")
        invalid_response = self.client.post(url, {
            "username": "new-user",
            "email": "new@example.test",
            "display_name": "New User",
            "password1": self.password,
            "password2": "different-password",
        })
        self.assertEqual(invalid_response.status_code, 200)
        self.assertTrue(invalid_response.context["form"].errors)
        self.assertFalse(User.objects.filter(username="new-user").exists())

        response = self.client.post(url, {
            "username": "new-user",
            "email": "new@example.test",
            "display_name": "New User",
            "password1": self.password,
            "password2": self.password,
        })
        self.assertRedirects(
            response,
            reverse("accounts:registration_complete"),
        )
        self.assertTrue(User.objects.filter(username="new-user").exists())
        self.assertContains(
            self.client.get(response.url),
            "Регистрация завершена",
        )

    def test_login_navigation_and_post_logout(self):
        self.assertEqual(
            self.client.get(reverse("accounts:logout")).status_code,
            405,
        )
        login_response = self.client.post(
            reverse("accounts:login"),
            {"username": self.user.username, "password": self.password},
        )
        self.assertRedirects(login_response, reverse("changes:changes"))
        self.assertContains(
            self.client.get(reverse("homepage:index")),
            "Existing User",
        )
        logout_response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(logout_response, reverse("homepage:index"))
        profile_response = self.client.get(reverse("accounts:profile"))
        self.assertRedirects(
            profile_response,
            f"{reverse('accounts:login')}?next={reverse('accounts:profile')}",
        )

    def test_project_pages_remain_public(self):
        project = Project.objects.create(name="Public project")

        list_response = self.client.get(reverse("projects:projects"))
        detail_response = self.client.get(project.get_absolute_url())

        self.assertEqual(list_response.status_code, 200)
        self.assertEqual(detail_response.status_code, 200)

    def test_profile_updates_email_and_display_name_but_not_username(self):
        self.client.force_login(self.user)
        profile_response = self.client.get(reverse("accounts:profile"))
        self.assertTrue(
            profile_response.context["form"].fields["username"].disabled
        )
        response = self.client.post(reverse("accounts:profile"), {
            "username": "attempted-username-change",
            "display_name": "Updated Name",
            "email": "updated@example.test",
        })
        self.assertRedirects(response, reverse("accounts:profile"))
        self.user.refresh_from_db()
        self.assertEqual(self.user.username, "existing-user")
        self.assertEqual(self.user.display_name, "Updated Name")
        self.assertEqual(self.user.email, "updated@example.test")

    def test_password_change_updates_credentials(self):
        self.client.force_login(self.user)
        new_password = "Another-Complex-Password!2026"
        response = self.client.post(
            reverse("accounts:password_change"),
            {
                "old_password": self.password,
                "new_password1": new_password,
                "new_password2": new_password,
            },
        )
        self.assertRedirects(
            response,
            reverse("accounts:password_change_done"),
        )
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(new_password))

    def test_password_reset_writes_email_and_accepts_token_link(self):
        with TemporaryDirectory() as email_directory:
            with override_settings(
                EMAIL_BACKEND=(
                    "django.core.mail.backends.filebased.EmailBackend"
                ),
                EMAIL_FILE_PATH=email_directory,
            ):
                response = self.client.post(
                    reverse("accounts:password_reset"),
                    {"email": self.user.email},
                )
                self.assertRedirects(
                    response,
                    reverse("accounts:password_reset_done"),
                )
                email_files = list(Path(email_directory).iterdir())
                self.assertEqual(len(email_files), 1)
                email_content = email_files[0].read_text(encoding="utf-8")
                self.assertIn("/accounts/password/reset/", email_content)

                reset_uid = urlsafe_base64_encode(
                    force_bytes(self.user.pk)
                )
                token = self._extract_reset_token(email_content)
                reset_url = reverse(
                    "accounts:password_reset_confirm",
                    kwargs={"uidb64": reset_uid, "token": token},
                )
                token_response = self.client.get(reset_url)
                self.assertEqual(token_response.status_code, 302)
                new_password = "Reset-Complex-Password!2026"
                reset_response = self.client.post(
                    token_response.url,
                    {
                        "new_password1": new_password,
                        "new_password2": new_password,
                    },
                )
                self.assertRedirects(
                    reset_response,
                    reverse("accounts:password_reset_complete"),
                )
                self.user.refresh_from_db()
                self.assertTrue(self.user.check_password(new_password))

    @staticmethod
    def _extract_reset_token(email_content):
        import re

        match = re.search(
            r"/accounts/password/reset/([A-Za-z0-9_-]+)/"
            r"([A-Za-z0-9-]+)/",
            email_content,
        )
        if match is None:
            raise AssertionError("Password reset URL not found in email.")
        return match.group(2)

    def test_group_permission_is_available_through_has_perm(self):
        permission = Permission.objects.get(
            content_type__app_label="changes",
            codename="manage_all_changes",
        )
        group = Group.objects.create(name="Change managers")
        group.permissions.add(permission)
        self.user.groups.add(group)

        self.assertTrue(
            self.user.has_perm("changes.manage_all_changes")
        )

    def test_custom_user_model_is_available_in_admin(self):
        admin_user = User.objects.create_superuser(
            username="site-admin",
            email="admin@example.test",
            password=self.password,
        )
        change = Change.objects.create(
            type=Change.ADDED,
            description="Связанная запись",
            author="Existing User",
            date=date.today(),
            owner=self.user,
        )
        self.client.force_login(admin_user)

        response = self.client.get(
            reverse("admin:accounts_user_changelist")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "existing-user")
        add_response = self.client.get(
            reverse("admin:accounts_user_add")
        )
        self.assertEqual(add_response.status_code, 200)
        self.assertContains(add_response, "display_name")
        user_response = self.client.get(
            reverse("admin:accounts_user_change", args=[self.user.pk])
        )
        self.assertEqual(user_response.status_code, 200)
        self.assertContains(user_response, change.description)
        log_entry = LogEntry.objects.create(
            user=admin_user,
            object_repr="Custom-user admin action",
            action_flag=1,
        )
        self.assertEqual(log_entry.user, admin_user)
