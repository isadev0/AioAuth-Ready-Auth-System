import uuid
from typing import List, Set
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from infrastructure.database.models import User, Role, Permission, user_roles, role_permissions


class RbacService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_user_permissions(self, user_id: uuid.UUID) -> Set[str]:
        """Fetch all granular permission codes granted to a user via their roles."""
        stmt = (
            select(Permission.code)
            .join(role_permissions, Permission.id == role_permissions.c.permission_id)
            .join(user_roles, role_permissions.c.role_id == user_roles.c.role_id)
            .where(user_roles.c.user_id == user_id)
        )
        res = await self.db.execute(stmt)
        return set(res.scalars().all())

    async def user_has_permission(self, user: User, required_permission: str) -> bool:
        """Check if user is admin OR possesses the required permission code."""
        if user.is_admin:
            return True
        permissions = await self.get_user_permissions(user.id)
        return required_permission in permissions

    async def assign_role_to_user(self, user_id: uuid.UUID, role_name: str):
        stmt = select(Role).where(Role.name == role_name)
        res = await self.db.execute(stmt)
        role = res.scalar_one_or_none()
        if not role:
            role = Role(name=role_name, description=f"Default {role_name} role")
            self.db.add(role)
            await self.db.flush()

        stmt_user = select(User).where(User.id == user_id).options(selectinload(User.roles))
        res_u = await self.db.execute(stmt_user)
        user = res_u.scalar_one_or_none()
        if user and role not in user.roles:
            user.roles.append(role)
            await self.db.flush()
