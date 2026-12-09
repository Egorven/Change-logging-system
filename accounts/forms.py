from django import forms
from django.contrib.auth.forms import UserCreationForm

from accounts.models import User


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(label="Электронная почта")
    display_name = forms.CharField(
        label="Имя для отображения",
        max_length=150,
        required=False,
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "display_name")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "Пользователь с таким адресом уже зарегистрирован."
            )
        return email


class ProfileForm(forms.ModelForm):
    username = forms.CharField(
        label="Логин",
        disabled=True,
    )
    email = forms.EmailField(label="Электронная почта")

    class Meta:
        model = User
        fields = ("username", "display_name", "email")
        labels = {"display_name": "Имя для отображения"}

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        duplicate = User.objects.filter(email__iexact=email).exclude(
            pk=self.instance.pk
        )
        if duplicate.exists():
            raise forms.ValidationError(
                "Пользователь с таким адресом уже зарегистрирован."
            )
        return email
