from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import (
    AdminUserCreationForm as BaseAdminUserCreationForm,
)

from accounts.models import User
from changes.models import Change


class CustomAdminUserCreationForm(BaseAdminUserCreationForm):
    class Meta(BaseAdminUserCreationForm.Meta):
        model = User
        fields = ("username", "email", "display_name")


class ChangeInline(admin.TabularInline):
    model = Change
    fields = (
        "type",
        "description",
        "date",
        "status",
        "project",
        "version",
        "developer",
    )
    readonly_fields = ("status",)
    extra = 0
    show_change_link = True


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    add_form = CustomAdminUserCreationForm
    inlines = (ChangeInline,)
    list_display = (
        "username",
        "display_name",
        "email",
        "is_staff",
        "is_active",
    )
    search_fields = ("username", "display_name", "email")
    fieldsets = UserAdmin.fieldsets + (
        ("Профиль", {"fields": ("display_name",)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Профиль", {"fields": ("email", "display_name")}),
    )
