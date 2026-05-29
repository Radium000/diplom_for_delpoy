from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from apps.users.models import Profile, User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = (
        "id",
        "username",
        "role",
        "is_profile_private",
        "is_premium",
        "is_active",
    )
    list_filter = (
        "role",
        "is_profile_private",
        "is_premium",
        "is_active",
        "is_staff",
        "is_superuser",
    )
    fieldsets = DjangoUserAdmin.fieldsets + (
        ("Project fields", {"fields": ("role", "is_profile_private", "is_premium")}),
    )
    add_fieldsets = DjangoUserAdmin.add_fieldsets + (
        ("Project fields", {"fields": ("role", "is_profile_private", "is_premium")}),
    )


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "created_at", "updated_at")
