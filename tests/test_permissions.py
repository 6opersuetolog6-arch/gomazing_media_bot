import unittest
from types import SimpleNamespace
from unittest.mock import patch

from services import permissions


class PermissionRegressionTests(unittest.TestCase):
    def setUp(self):
        self.role_ids = (101, 102, 103, 104)
        self.settings = SimpleNamespace(admin_role_ids=self.role_ids, assistant_role_id=105)
        self.patch = patch.object(permissions, "settings", self.settings)
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def test_all_four_leadership_roles_have_full_access(self):
        for role_id in self.role_ids:
            member = SimpleNamespace(roles=[SimpleNamespace(id=role_id)])
            self.assertTrue(permissions.is_admin(member))
            self.assertTrue(permissions.can_manage(member))
            self.assertTrue(permissions.can_review(member))
            permissions.require_admin(member)

    def test_require_admin_accepts_interaction_or_user(self):
        member = SimpleNamespace(roles=[SimpleNamespace(id=101)])
        permissions.require_admin(member)
        permissions.require_admin(SimpleNamespace(user=member))

    def test_non_leadership_user_is_rejected(self):
        member = SimpleNamespace(roles=[])
        self.assertFalse(permissions.is_admin(member))
        with self.assertRaises(PermissionError):
            permissions.require_admin(member)

    def test_assistant_keeps_limited_assistance_access(self):
        assistant = SimpleNamespace(roles=[SimpleNamespace(id=105)])
        self.assertTrue(permissions.can_assist(assistant))
        self.assertFalse(permissions.is_admin(assistant))


if __name__ == "__main__":
    unittest.main()
