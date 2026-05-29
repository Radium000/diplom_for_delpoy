from rest_framework.permissions import SAFE_METHODS, BasePermission

from apps.users.models import User


def has_role(user, allowed_roles: tuple[str, ...]) -> bool:
    return bool(
        user
        and user.is_authenticated
        and getattr(user, 'role', None) in allowed_roles
    )


class IsUser(BasePermission):
    def has_permission(self, request, view):
        return has_role(request.user, (User.ROLE_USER, User.ROLE_EDITOR, User.ROLE_ADMIN))


class IsEditor(BasePermission):
    def has_permission(self, request, view):
        return has_role(request.user, (User.ROLE_EDITOR, User.ROLE_ADMIN))


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return has_role(request.user, (User.ROLE_ADMIN,))


class IsEditorOrAdmin(IsEditor):
    pass


class IsEditorOrAdminOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return has_role(request.user, (User.ROLE_EDITOR, User.ROLE_ADMIN))
