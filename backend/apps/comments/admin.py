from django.contrib import admin

from apps.comments.models import Comment


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'content', 'parent', 'created_at')
    list_filter = ('content',)
    search_fields = ('user__username', 'content__title', 'text')
