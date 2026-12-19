from config import settings

def has_any(member, role_ids):
    ids = {int(x) for x in role_ids if x}
    return any(r.id in ids for r in getattr(member, "roles", []))

def is_developer(member): return has_any(member, [settings.developer_role_id])
def is_admin(member): return has_any(member, [settings.developer_role_id, settings.admin_role_id, settings.manager_role_id, settings.deputy_role_id])
def can_review(member): return is_admin(member)
def can_manage(member): return is_admin(member)
def can_assist(member): return is_admin(member) or has_any(member, [settings.assistant_role_id])
def require_admin(interaction):
    if not is_admin(interaction.user): raise PermissionError("Недостаточно прав для этого действия.")

