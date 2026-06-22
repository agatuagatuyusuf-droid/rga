"""Unit tests for database models."""

import pytest
from app.models.tenant import Tenant, TenantStatus
from app.models.user import User, UserStatus
from app.models.department import Department
from app.models.role import Role
from app.models.permission import Permission, PermissionAction, PermissionScope
from app.models.chat_session import ChatSession
from app.models.chat_message import ChatMessage
from app.models.chat_summary import ChatSummary
from app.models.knowledge_base import KnowledgeBase
from app.models.document import Document
from app.models.retrieval_log import RetrievalLog
from app.models.model_call_log import ModelCallLog


class TestTenantModel:
    def test_create_tenant(self, db_session):
        tenant = Tenant(
            tenant_id="test_tenant_001",
            name="测试企业",
            description="测试用企业",
            status=TenantStatus.ACTIVE,
        )
        db_session.add(tenant)
        db_session.commit()

        saved = db_session.query(Tenant).filter(
            Tenant.tenant_id == "test_tenant_001"
        ).first()
        assert saved is not None
        assert saved.name == "测试企业"
        assert saved.status == TenantStatus.ACTIVE
        assert saved.created_at is not None


class TestUserModel:
    def test_create_user(self, db_session):
        # Create tenant first
        tenant = Tenant(tenant_id="t001", name="Test")
        db_session.add(tenant)
        db_session.commit()

        user = User(
            user_id="u001",
            tenant_id="t001",
            name="张三",
            email="zhang@test.com",
            status=UserStatus.ACTIVE,
        )
        db_session.add(user)
        db_session.commit()

        saved = db_session.query(User).filter(User.user_id == "u001").first()
        assert saved is not None
        assert saved.name == "张三"
        assert saved.tenant_id == "t001"


class TestPermissionModel:
    def test_create_permission(self, db_session):
        tenant = Tenant(tenant_id="t001", name="Test")
        db_session.add(tenant)
        db_session.commit()

        perm = Permission(
            permission_id="p001",
            tenant_id="t001",
            role_id="r001",
            knowledge_base_id="kb001",
            action=PermissionAction.READ,
            scope=PermissionScope.ALL,
        )
        db_session.add(perm)
        db_session.commit()

        saved = db_session.query(Permission).filter(
            Permission.permission_id == "p001"
        ).first()
        assert saved is not None
        assert saved.action == PermissionAction.READ
        assert saved.scope == PermissionScope.ALL
