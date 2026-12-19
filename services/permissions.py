from config import settings


def _member(subject):
    """Accept either discord.Member/User or discord.Interaction."""
    return getattr(subject, "user", subject)


def has_any(subject, role_ids):
    member = _member(subject)
    ids = {int(x) for x in role_ids if x}
    return any(getattr(role, "id", None) in ids for role in getattr(member, "roles", ()))


def is_admin(subject):
    return has_any(subject, settings.admin_role_ids)


def is_developer(subject):
    # The four project leadership roles have equal, unrestricted bot access.
    return is_admin(subject)


def can_review(subject):
    return is_admin(subject)


def can_manage(subject):
    return is_admin(subject)


def can_assist(subject):
    return is_admin(subject) or has_any(subject, [settings.assistant_role_id])


def require_admin(subject):
    if not is_admin(subject):
        raise PermissionError("Недостаточно прав для этого действия.")
