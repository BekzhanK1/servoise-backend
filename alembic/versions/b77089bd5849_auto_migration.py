"""auto migration

Revision ID: b77089bd5849
Revises: 22b95fc27b45
Create Date: 2026-01-13 16:35:55.324296

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b77089bd5849'
down_revision: Union[str, None] = '22b95fc27b45'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Check if table exists and if columns exist before adding them
    from sqlalchemy import inspect
    
    conn = op.get_bind()
    inspector = inspect(conn)
    
    # Check if table exists
    if not inspector.has_table('users'):
        return
    
    # Get existing columns
    columns = [col['name'] for col in inspector.get_columns('users')]
    
    # Add password_hash if it doesn't exist
    if 'password_hash' not in columns:
        op.add_column('users', sa.Column('password_hash', sa.String(length=255), nullable=True))
    
    # Add role if it doesn't exist
    if 'role' not in columns:
        # SQLite doesn't support native ENUM, so we use String
        # The application will enforce enum values
        op.add_column('users', sa.Column('role', sa.String(length=20), nullable=False, server_default='agentuser'))


def downgrade() -> None:
    # Check if table exists before dropping columns
    from sqlalchemy import inspect
    
    conn = op.get_bind()
    inspector = inspect(conn)
    
    if not inspector.has_table('users'):
        return
    
    columns = [col['name'] for col in inspector.get_columns('users')]
    
    if 'role' in columns:
        op.drop_column('users', 'role')
    if 'password_hash' in columns:
        op.drop_column('users', 'password_hash')
