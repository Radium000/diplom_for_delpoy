from apps.friends.models import Friendship


def get_canonical_user_pair(*, user_a, user_b) -> tuple:
    if user_a.id < user_b.id:
        return user_a, user_b
    return user_b, user_a


def friendship_exists(*, user_a, user_b) -> bool:
    left, right = get_canonical_user_pair(user_a=user_a, user_b=user_b)
    return Friendship.objects.filter(user1=left, user2=right).exists()


def create_friendship(*, user_a, user_b) -> Friendship:
    left, right = get_canonical_user_pair(user_a=user_a, user_b=user_b)
    friendship, _ = Friendship.objects.get_or_create(user1=left, user2=right)
    return friendship


def get_friend_user_ids(*, user) -> list[int]:
    friendships = Friendship.objects.filter(user1=user).values_list('user2_id', flat=True)
    reverse_friendships = Friendship.objects.filter(user2=user).values_list('user1_id', flat=True)
    return list(friendships) + list(reverse_friendships)
