"""initial_schema

Revision ID: cdff07a73924
Revises: 
Create Date: 2025-12-28 05:48:08.171179

Create the original schema on an empty PostgreSQL database. Existing legacy
installations already have a baseline from init_tables().
"""
from typing import Sequence, Union

from alembic import context, op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'cdff07a73924'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


BASELINE_TABLES = {
    "accounts",
    "user_settings",
    "post_history",
    "scheduled_posts",
    "feedback",
    "tickets",
    "subscriptions",
}


def upgrade() -> None:
    """Bootstrap a new database without touching an existing legacy baseline."""
    if not context.is_offline_mode():
        existing = set(sa.inspect(op.get_bind()).get_table_names())
        if existing & BASELINE_TABLES:
            return

    # Keep this snapshot at the original revision. Later revisions add the
    # persona and Paystack fields and replace the Stripe fields.
    op.execute("""
        CREATE TABLE IF NOT EXISTS accounts (
            id SERIAL PRIMARY KEY,
            user_id TEXT,
            linkedin_user_urn TEXT UNIQUE,
            access_token TEXT,
            refresh_token TEXT,
            github_username TEXT,
            github_access_token TEXT,
            expires_at BIGINT,
            scopes TEXT,
            is_encrypted INTEGER DEFAULT 0
        )
    """)
    op.execute("""
        CREATE TABLE IF NOT EXISTS user_settings (
            id SERIAL PRIMARY KEY,
            user_id TEXT UNIQUE,
            github_username TEXT,
            preferences TEXT DEFAULT '{}',
            onboarding_complete INTEGER DEFAULT 0,
            subscription_tier TEXT DEFAULT 'free',
            subscription_status TEXT DEFAULT 'active',
            subscription_expires_at BIGINT,
            created_at BIGINT,
            updated_at BIGINT
        )
    """)
    op.execute("""
        CREATE TABLE IF NOT EXISTS post_history (
            id SERIAL PRIMARY KEY,
            user_id TEXT,
            post_content TEXT,
            post_type TEXT,
            context TEXT,
            status TEXT,
            linkedin_post_id TEXT,
            engagement TEXT,
            created_at BIGINT,
            published_at BIGINT
        )
    """)
    op.execute("""
        CREATE TABLE IF NOT EXISTS scheduled_posts (
            id SERIAL PRIMARY KEY,
            user_id TEXT NOT NULL,
            post_content TEXT NOT NULL,
            image_url TEXT,
            scheduled_time BIGINT NOT NULL,
            status TEXT DEFAULT 'pending',
            error_message TEXT,
            created_at BIGINT NOT NULL,
            published_at BIGINT
        )
    """)
    op.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id SERIAL PRIMARY KEY,
            user_id TEXT NOT NULL,
            rating INTEGER,
            liked TEXT,
            improvements TEXT,
            suggestions TEXT,
            created_at BIGINT NOT NULL,
            email_sent INTEGER DEFAULT 0
        )
    """)
    op.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT,
            subject TEXT NOT NULL,
            body TEXT NOT NULL,
            recipient TEXT NOT NULL,
            status TEXT DEFAULT 'open',
            created_at BIGINT
        )
    """)
    op.execute("""
        CREATE TABLE IF NOT EXISTS subscriptions (
            id SERIAL PRIMARY KEY,
            user_id TEXT NOT NULL UNIQUE,
            stripe_customer_id VARCHAR(255),
            stripe_subscription_id VARCHAR(255),
            plan_id TEXT,
            status TEXT DEFAULT 'inactive',
            current_period_start BIGINT,
            current_period_end BIGINT,
            cancel_at_period_end INTEGER DEFAULT 0,
            created_at BIGINT,
            updated_at BIGINT
        )
    """)
    op.execute('CREATE INDEX IF NOT EXISTS idx_post_history_user ON post_history(user_id)')
    op.execute('CREATE INDEX IF NOT EXISTS idx_post_history_status ON post_history(user_id, status)')
    op.execute('CREATE INDEX IF NOT EXISTS idx_scheduled_time ON scheduled_posts(scheduled_time)')
    op.execute('CREATE INDEX IF NOT EXISTS idx_scheduled_user ON scheduled_posts(user_id)')
    op.execute('CREATE INDEX IF NOT EXISTS idx_scheduled_status ON scheduled_posts(status)')
    op.execute('CREATE INDEX IF NOT EXISTS idx_feedback_user ON feedback(user_id, created_at DESC)')
    op.execute('CREATE INDEX IF NOT EXISTS idx_subscriptions_customer ON subscriptions(stripe_customer_id)')


def downgrade() -> None:
    """
    Downgrade would drop all tables - not recommended.
    """
    pass  # Cannot undo baseline
