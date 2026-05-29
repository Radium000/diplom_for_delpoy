from django.db import models


class FriendRequest(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_ACCEPTED = 'accepted'
    STATUS_REJECTED = 'rejected'
    STATUS_CHOICES = (
        (STATUS_PENDING, 'Pending'),
        (STATUS_ACCEPTED, 'Accepted'),
        (STATUS_REJECTED, 'Rejected'),
    )

    from_user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='sent_friend_requests',
    )
    to_user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='received_friend_requests',
    )
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=('from_user', 'to_user'), name='uniq_friend_request_pair'),
            models.CheckConstraint(
                condition=~models.Q(from_user=models.F('to_user')),
                name='check_friend_request_not_self',
            ),
        ]


class Friendship(models.Model):
    user1 = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='friendships_as_user1',
    )
    user2 = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='friendships_as_user2',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=('user1', 'user2'), name='uniq_friendship_pair'),
            models.CheckConstraint(
                condition=~models.Q(user1=models.F('user2')),
                name='check_friendship_not_self',
            ),
            models.CheckConstraint(
                condition=models.Q(user1_id__lt=models.F('user2_id')),
                name='check_friendship_canonical_order',
            ),
        ]
