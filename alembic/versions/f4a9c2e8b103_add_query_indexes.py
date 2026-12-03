"""add query indexes for role, quota_date, feedback, holdings, and push sweeps

Indexes the columns filtered on every health check, admin stats query,
holdings list, feedback list, and push sweep so table scans never grow
linearly with user volume.

Revision ID: f4a9c2e8b103
Revises: e7c3b9d1a4f2
Create Date: 2026-12-03
"""
from typing import Sequence, Union

from alembic import op

revision: str = "f4a9c2e8b103"
down_revision: Union[str, None] = "e7c3b9d1a4f2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index("ix_users_role", "users", ["role"], if_not_exists=True)
    op.create_index("ix_users_quota_date", "users", ["quota_date"], if_not_exists=True)
    op.create_index("ix_feedback_created_at", "feedback", ["created_at"], if_not_exists=True)
    op.create_index(
        "ix_holdings_user_created",
        "holdings",
        ["user_id", "created_at"],
        if_not_exists=True,
    )
    op.create_index(
        "ix_push_subs_active_notified",
        "push_subscriptions",
        ["failed_at", "last_notified_at"],
        if_not_exists=True,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_push_subs_active_notified",
        table_name="push_subscriptions",
        if_exists=True,
    )
    op.drop_index("ix_holdings_user_created", table_name="holdings", if_exists=True)
    op.drop_index("ix_feedback_created_at", table_name="feedback", if_exists=True)
    op.drop_index("ix_users_quota_date", table_name="users", if_exists=True)
    op.drop_index("ix_users_role", table_name="users", if_exists=True)
