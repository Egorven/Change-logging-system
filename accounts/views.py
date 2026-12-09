from django.contrib.auth import views as auth_views
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView, UpdateView

from accounts.forms import ProfileForm, RegistrationForm
from accounts.models import User


class RegisterView(CreateView):
    form_class = RegistrationForm
    template_name = "accounts/register.html"
    success_url = reverse_lazy("accounts:registration_complete")
    extra_context = {
        "page_title": "Регистрация",
        "submit_label": "Создать аккаунт",
    }


class RegistrationCompleteView(TemplateView):
    template_name = "accounts/registration_complete.html"


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = ProfileForm
    template_name = "accounts/profile.html"
    success_url = reverse_lazy("accounts:profile")
    extra_context = {
        "page_title": "Профиль",
        "submit_label": "Сохранить профиль",
    }

    def get_object(self, queryset=None):
        if queryset is not None:
            return queryset.get(pk=self.request.user.pk)
        return self.request.user


class LoginView(auth_views.LoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True
    extra_context = {"page_title": "Вход", "submit_label": "Войти"}


class LogoutView(auth_views.LogoutView):
    next_page = reverse_lazy("homepage:index")


class PasswordChangeView(LoginRequiredMixin, auth_views.PasswordChangeView):
    template_name = "accounts/password_change.html"
    success_url = reverse_lazy("accounts:password_change_done")
    extra_context = {
        "page_title": "Изменение пароля",
        "submit_label": "Сменить пароль",
    }


class PasswordChangeDoneView(LoginRequiredMixin, TemplateView):
    template_name = "accounts/password_change_done.html"
    extra_context = {"page_title": "Пароль изменён"}


class PasswordResetView(auth_views.PasswordResetView):
    template_name = "accounts/password_reset.html"
    email_template_name = "accounts/password_reset_email.txt"
    subject_template_name = "accounts/password_reset_subject.txt"
    success_url = reverse_lazy("accounts:password_reset_done")
    extra_context = {
        "page_title": "Восстановление пароля",
        "submit_label": "Отправить ссылку",
    }


class PasswordResetDoneView(auth_views.PasswordResetDoneView):
    template_name = "accounts/password_reset_done.html"
    extra_context = {"page_title": "Письмо отправлено"}


class PasswordResetConfirmView(auth_views.PasswordResetConfirmView):
    template_name = "accounts/password_reset_confirm.html"
    success_url = reverse_lazy("accounts:password_reset_complete")
    extra_context = {
        "page_title": "Новый пароль",
        "submit_label": "Сохранить новый пароль",
    }


class PasswordResetCompleteView(auth_views.PasswordResetCompleteView):
    template_name = "accounts/password_reset_complete.html"
    extra_context = {"page_title": "Пароль восстановлен"}
