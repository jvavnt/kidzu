"""Seed default roles/permissions and a bootstrap admin account.

Run with: python -m scripts.seed_roles
Safe to re-run — it only creates rows that don't already exist.
"""

from sqlalchemy import select

from app.core.config import settings
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import Parent, Permission, Role

ROLES = {
    "parent": "Default role for registered parents.",
    "admin": "Full administrative access to the Kidzu AI admin panel.",
}

PERMISSIONS = {
    "admin:access": "Can access the admin panel.",
    "child:manage": "Can create/update/delete child profiles.",
}

ROLE_PERMISSIONS = {
    "admin": ["admin:access", "child:manage"],
    "parent": ["child:manage"],
}


def seed() -> None:
    db = SessionLocal()
    try:
        roles_by_name: dict[str, Role] = {}
        for name, description in ROLES.items():
            role = db.scalar(select(Role).where(Role.name == name))
            if role is None:
                role = Role(name=name, description=description)
                db.add(role)
                db.flush()
            roles_by_name[name] = role

        permissions_by_name: dict[str, Permission] = {}
        for name, description in PERMISSIONS.items():
            permission = db.scalar(select(Permission).where(Permission.name == name))
            if permission is None:
                permission = Permission(name=name, description=description)
                db.add(permission)
                db.flush()
            permissions_by_name[name] = permission

        for role_name, permission_names in ROLE_PERMISSIONS.items():
            role = roles_by_name[role_name]
            for permission_name in permission_names:
                permission = permissions_by_name[permission_name]
                if permission not in role.permissions:
                    role.permissions.append(permission)

        db.commit()

        admin_role = roles_by_name["admin"]
        existing_admin = db.scalar(select(Parent).where(Parent.email == settings.BOOTSTRAP_ADMIN_EMAIL))
        if existing_admin is None:
            admin = Parent(
                email=settings.BOOTSTRAP_ADMIN_EMAIL,
                hashed_password=hash_password(settings.BOOTSTRAP_ADMIN_PASSWORD),
                full_name="Kidzu Admin",
                is_active=True,
                is_verified=True,
                role_id=admin_role.id,
            )
            db.add(admin)
            db.commit()
            print(f"Created bootstrap admin: {settings.BOOTSTRAP_ADMIN_EMAIL}")
        else:
            print(f"Bootstrap admin already exists: {settings.BOOTSTRAP_ADMIN_EMAIL}")

        print("Roles and permissions seeded.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
