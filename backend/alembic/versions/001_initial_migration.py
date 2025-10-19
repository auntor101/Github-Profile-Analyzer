"""Initial migration

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create analysis_cache table
    op.create_table(
        'analysis_cache',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('github_username', sa.String(length=255), nullable=False),
        sa.Column('raw_data', sa.JSON(), nullable=False),
        sa.Column('analysis_result', sa.JSON(), nullable=False),
        sa.Column('overall_score', sa.Integer(), nullable=False),
        sa.Column('badge_tier', sa.String(length=50), nullable=False),
        sa.Column('analyzed_at', sa.DateTime(), nullable=False),
        sa.Column('cache_expires_at', sa.DateTime(), nullable=False),
        sa.Column('view_count', sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_analysis_cache_github_username'), 'analysis_cache', ['github_username'], unique=True)
    op.create_index(op.f('ix_analysis_cache_id'), 'analysis_cache', ['id'], unique=False)

    # Create top_languages table
    op.create_table(
        'top_languages',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('analysis_id', sa.Integer(), nullable=False),
        sa.Column('language_name', sa.String(length=100), nullable=False),
        sa.Column('percentage', sa.Float(), nullable=False),
        sa.Column('bytes_of_code', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['analysis_id'], ['analysis_cache.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_top_languages_id'), 'top_languages', ['id'], unique=False)

    # Create top_repositories table
    op.create_table(
        'top_repositories',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('analysis_id', sa.Integer(), nullable=False),
        sa.Column('repo_name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('stars', sa.Integer(), nullable=True),
        sa.Column('forks', sa.Integer(), nullable=True),
        sa.Column('language', sa.String(length=100), nullable=True),
        sa.Column('url', sa.String(length=500), nullable=False),
        sa.ForeignKeyConstraint(['analysis_id'], ['analysis_cache.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_top_repositories_id'), 'top_repositories', ['id'], unique=False)

    # Create shareable_reports table
    op.create_table(
        'shareable_reports',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('unique_slug', sa.String(length=255), nullable=False),
        sa.Column('analysis_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('view_count', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(['analysis_id'], ['analysis_cache.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_shareable_reports_id'), 'shareable_reports', ['id'], unique=False)
    op.create_index(op.f('ix_shareable_reports_unique_slug'), 'shareable_reports', ['unique_slug'], unique=True)


def downgrade() -> None:
    op.drop_index(op.f('ix_shareable_reports_unique_slug'), table_name='shareable_reports')
    op.drop_index(op.f('ix_shareable_reports_id'), table_name='shareable_reports')
    op.drop_table('shareable_reports')
    op.drop_index(op.f('ix_top_repositories_id'), table_name='top_repositories')
    op.drop_table('top_repositories')
    op.drop_index(op.f('ix_top_languages_id'), table_name='top_languages')
    op.drop_table('top_languages')
    op.drop_index(op.f('ix_analysis_cache_id'), table_name='analysis_cache')
    op.drop_index(op.f('ix_analysis_cache_github_username'), table_name='analysis_cache')
    op.drop_table('analysis_cache')

