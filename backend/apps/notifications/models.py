from django.db import models


class Notification(models.Model):
    TYPE_FRIEND_REQUEST = 'friend_request'
    TYPE_FRIEND_LIBRARY_ADD = 'friend_library_add'
    TYPE_COMMENT_REPLY = 'comment_reply'
    TYPE_CHOICES = (
        (TYPE_FRIEND_REQUEST, 'Friend Request'),
        (TYPE_FRIEND_LIBRARY_ADD, 'Friend Library Add'),
        (TYPE_COMMENT_REPLY, 'Comment Reply'),
    )

    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='notifications')
    actor_user = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='triggered_notifications',
    )
    content = models.ForeignKey(
        'catalog.ContentItem',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications',
    )
    type = models.CharField(max_length=32, choices=TYPE_CHOICES)
    related_object_id = models.IntegerField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-created_at',)
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'type', 'related_object_id'),
                name='uniq_notification_user_type_object',
            ),
        ]
