from django.contrib import admin

from apps.library.models import UserItem


@admin.register(UserItem)
class UserItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'content', 'status', 'rating', 'visibility', 'updated_at')
    list_filter = ('status', 'visibility')
    search_fields = ('user__username', 'content__title')
