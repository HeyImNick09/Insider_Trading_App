"""Initial schema

Revision ID: 001
Revises: 
Create Date: 2025-08-25

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create enum types
    op.execute("CREATE TYPE sector_enum AS ENUM ('TECHNOLOGY', 'HEALTHCARE', 'REAL_ESTATE', 'FINANCE', 'ENERGY', 'CONSUMER', 'INDUSTRIAL', 'MATERIALS', 'UTILITIES', 'OTHER')")
    op.execute("CREATE TYPE transaction_type_enum AS ENUM ('PURCHASE', 'SALE', 'OPTION_EXERCISE', 'GRANT', 'OTHER')")
    
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('full_name', sa.String(length=255), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, default=True),
        sa.Column('is_superuser', sa.Boolean(), nullable=False, default=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email')
    )
    
    # Create companies table
    op.create_table(
        'companies',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('cik', sa.String(length=20), nullable=False),
        sa.Column('ticker', sa.String(length=20), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('sector', postgresql.ENUM('TECHNOLOGY', 'HEALTHCARE', 'REAL_ESTATE', 'FINANCE', 'ENERGY', 'CONSUMER', 'INDUSTRIAL', 'MATERIALS', 'UTILITIES', 'OTHER', name='sector_enum', create_type=False), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('cik'),
        sa.UniqueConstraint('ticker')
    )
    
    # Create insiders table
    op.create_table(
        'insiders',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('cik', sa.String(length=20), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('company_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['company_id'], ['companies.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('cik')
    )
    
    # Create filings table
    op.create_table(
        'filings',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('accession_number', sa.String(length=50), nullable=False),
        sa.Column('form_type', sa.String(length=20), nullable=False),
        sa.Column('filing_date', sa.Date(), nullable=False),
        sa.Column('company_id', sa.Integer(), nullable=False),
        sa.Column('insider_id', sa.Integer(), nullable=False),
        sa.Column('url', sa.String(length=500), nullable=False),
        sa.Column('content', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['company_id'], ['companies.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['insider_id'], ['insiders.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('accession_number')
    )
    
    # Create insider_trades table
    op.create_table(
        'insider_trades',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('filing_id', sa.Integer(), nullable=False),
        sa.Column('insider_id', sa.Integer(), nullable=False),
        sa.Column('company_id', sa.Integer(), nullable=False),
        sa.Column('transaction_date', sa.Date(), nullable=False),
        sa.Column('transaction_type', postgresql.ENUM('PURCHASE', 'SALE', 'OPTION_EXERCISE', 'GRANT', 'OTHER', name='transaction_type_enum', create_type=False), nullable=False),
        sa.Column('shares', sa.Float(), nullable=False),
        sa.Column('price_per_share', sa.Float(), nullable=True),
        sa.Column('total_value', sa.Float(), nullable=True),
        sa.Column('shares_owned_after', sa.Float(), nullable=True),
        sa.Column('direct_or_indirect', sa.String(length=1), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['company_id'], ['companies.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['filing_id'], ['filings.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['insider_id'], ['insiders.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create alert_settings table
    op.create_table(
        'alert_settings',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('min_trade_value', sa.Float(), nullable=True),
        sa.Column('sectors', postgresql.ARRAY(postgresql.ENUM('TECHNOLOGY', 'HEALTHCARE', 'REAL_ESTATE', 'FINANCE', 'ENERGY', 'CONSUMER', 'INDUSTRIAL', 'MATERIALS', 'UTILITIES', 'OTHER', name='sector_enum', create_type=False)), nullable=True),
        sa.Column('email_alerts', sa.Boolean(), nullable=False, default=True),
        sa.Column('browser_alerts', sa.Boolean(), nullable=False, default=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id')
    )
    
    # Create notifications table
    op.create_table(
        'notifications',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('trade_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('is_read', sa.Boolean(), nullable=False, default=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['trade_id'], ['insider_trades.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create analytics_cache table
    op.create_table(
        'analytics_cache',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('cache_key', sa.String(length=255), nullable=False),
        sa.Column('data', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('cache_key')
    )
    
    # Create indexes
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    op.create_index(op.f('ix_companies_ticker'), 'companies', ['ticker'], unique=True)
    op.create_index(op.f('ix_companies_cik'), 'companies', ['cik'], unique=True)
    op.create_index(op.f('ix_companies_sector'), 'companies', ['sector'], unique=False)
    op.create_index(op.f('ix_insiders_cik'), 'insiders', ['cik'], unique=True)
    op.create_index(op.f('ix_insiders_company_id'), 'insiders', ['company_id'], unique=False)
    op.create_index(op.f('ix_filings_accession_number'), 'filings', ['accession_number'], unique=True)
    op.create_index(op.f('ix_filings_filing_date'), 'filings', ['filing_date'], unique=False)
    op.create_index(op.f('ix_filings_company_id'), 'filings', ['company_id'], unique=False)
    op.create_index(op.f('ix_filings_insider_id'), 'filings', ['insider_id'], unique=False)
    op.create_index(op.f('ix_insider_trades_transaction_date'), 'insider_trades', ['transaction_date'], unique=False)
    op.create_index(op.f('ix_insider_trades_transaction_type'), 'insider_trades', ['transaction_type'], unique=False)
    op.create_index(op.f('ix_insider_trades_company_id'), 'insider_trades', ['company_id'], unique=False)
    op.create_index(op.f('ix_insider_trades_insider_id'), 'insider_trades', ['insider_id'], unique=False)
    op.create_index(op.f('ix_insider_trades_filing_id'), 'insider_trades', ['filing_id'], unique=False)
    op.create_index(op.f('ix_notifications_user_id'), 'notifications', ['user_id'], unique=False)
    op.create_index(op.f('ix_notifications_trade_id'), 'notifications', ['trade_id'], unique=False)
    op.create_index(op.f('ix_analytics_cache_cache_key'), 'analytics_cache', ['cache_key'], unique=True)
    op.create_index(op.f('ix_analytics_cache_expires_at'), 'analytics_cache', ['expires_at'], unique=False)


def downgrade() -> None:
    # Drop indexes
    op.drop_index(op.f('ix_analytics_cache_expires_at'), table_name='analytics_cache')
    op.drop_index(op.f('ix_analytics_cache_cache_key'), table_name='analytics_cache')
    op.drop_index(op.f('ix_notifications_trade_id'), table_name='notifications')
    op.drop_index(op.f('ix_notifications_user_id'), table_name='notifications')
    op.drop_index(op.f('ix_insider_trades_filing_id'), table_name='insider_trades')
    op.drop_index(op.f('ix_insider_trades_insider_id'), table_name='insider_trades')
    op.drop_index(op.f('ix_insider_trades_company_id'), table_name='insider_trades')
    op.drop_index(op.f('ix_insider_trades_transaction_type'), table_name='insider_trades')
    op.drop_index(op.f('ix_insider_trades_transaction_date'), table_name='insider_trades')
    op.drop_index(op.f('ix_filings_insider_id'), table_name='filings')
    op.drop_index(op.f('ix_filings_company_id'), table_name='filings')
    op.drop_index(op.f('ix_filings_filing_date'), table_name='filings')
    op.drop_index(op.f('ix_filings_accession_number'), table_name='filings')
    op.drop_index(op.f('ix_insiders_company_id'), table_name='insiders')
    op.drop_index(op.f('ix_insiders_cik'), table_name='insiders')
    op.drop_index(op.f('ix_companies_sector'), table_name='companies')
    op.drop_index(op.f('ix_companies_cik'), table_name='companies')
    op.drop_index(op.f('ix_companies_ticker'), table_name='companies')
    op.drop_index(op.f('ix_users_email'), table_name='users')
    
    # Drop tables
    op.drop_table('analytics_cache')
    op.drop_table('notifications')
    op.drop_table('alert_settings')
    op.drop_table('insider_trades')
    op.drop_table('filings')
    op.drop_table('insiders')
    op.drop_table('companies')
    op.drop_table('users')
    
    # Drop enum types
    op.execute("DROP TYPE transaction_type_enum")
    op.execute("DROP TYPE sector_enum")
