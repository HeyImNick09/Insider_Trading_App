"""Create insider trading tables

Revision ID: 20250825_insider_trading
Revises: 
Create Date: 2025-08-25 23:15:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '20250825_insider_trading'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Create companies table
    op.create_table(
        'companies',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('cik', sa.String(length=10), nullable=False),
        sa.Column('ticker', sa.String(length=10), nullable=True),
        sa.Column('sector', sa.Enum('Technology', 'Medicine', 'Real Estate', 'Other', name='sector'), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('website', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_companies_cik'), 'companies', ['cik'], unique=True)
    op.create_index(op.f('ix_companies_name'), 'companies', ['name'], unique=False)
    op.create_index(op.f('ix_companies_sector'), 'companies', ['sector'], unique=False)
    op.create_index(op.f('ix_companies_ticker'), 'companies', ['ticker'], unique=False)

    # Create insiders table
    op.create_table(
        'insiders',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('cik', sa.String(length=10), nullable=True),
        sa.Column('title', sa.String(length=255), nullable=True),
        sa.Column('company_id', sa.Integer(), nullable=False),
        sa.Column('is_director', sa.Boolean(), nullable=True),
        sa.Column('is_officer', sa.Boolean(), nullable=True),
        sa.Column('is_ten_percent_owner', sa.Boolean(), nullable=True),
        sa.Column('is_other', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['company_id'], ['companies.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_insiders_cik'), 'insiders', ['cik'], unique=False)
    op.create_index(op.f('ix_insiders_name'), 'insiders', ['name'], unique=False)

    # Create filings table
    op.create_table(
        'filings',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('accession_number', sa.String(length=20), nullable=False),
        sa.Column('company_id', sa.Integer(), nullable=False),
        sa.Column('insider_id', sa.Integer(), nullable=False),
        sa.Column('filing_date', sa.DateTime(), nullable=False),
        sa.Column('document_url', sa.String(length=255), nullable=True),
        sa.Column('source_type', sa.String(length=10), nullable=True),
        sa.Column('processed', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['company_id'], ['companies.id'], ),
        sa.ForeignKeyConstraint(['insider_id'], ['insiders.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_filings_accession_number'), 'filings', ['accession_number'], unique=True)
    op.create_index(op.f('ix_filings_filing_date'), 'filings', ['filing_date'], unique=False)

    # Create transactions table
    op.create_table(
        'transactions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('filing_id', sa.Integer(), nullable=False),
        sa.Column('security_title', sa.String(length=255), nullable=True),
        sa.Column('transaction_date', sa.DateTime(), nullable=True),
        sa.Column('transaction_code', sa.Enum(
            'P', 'S', 'A', 'D', 'F', 'I', 'M', 'C', 'E', 'H', 'O', 'X', 'G', 'L', 'W', 'Z', 'J', 'K', 'U', 'V',
            name='transactioncode'
        ), nullable=True),
        sa.Column('shares', sa.Float(), nullable=True),
        sa.Column('price_per_share', sa.Float(), nullable=True),
        sa.Column('total_value', sa.Float(), nullable=True),
        sa.Column('direct_or_indirect', sa.String(length=1), nullable=True),
        sa.Column('shares_owned_following_transaction', sa.Float(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['filing_id'], ['filings.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_transactions_total_value'), 'transactions', ['total_value'], unique=False)
    op.create_index(op.f('ix_transactions_transaction_code'), 'transactions', ['transaction_code'], unique=False)
    op.create_index(op.f('ix_transactions_transaction_date'), 'transactions', ['transaction_date'], unique=False)

    # Create alerts table
    op.create_table(
        'alerts',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('transaction_id', sa.Integer(), nullable=False),
        sa.Column('alert_type', sa.String(length=50), nullable=True),
        sa.Column('threshold_value', sa.Float(), nullable=True),
        sa.Column('is_read', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['transaction_id'], ['transactions.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_alerts_alert_type'), 'alerts', ['alert_type'], unique=False)
    op.create_index(op.f('ix_alerts_user_id'), 'alerts', ['user_id'], unique=False)

    # Create user_preferences table
    op.create_table(
        'user_preferences',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('alert_min_transaction_value', sa.Float(), nullable=True),
        sa.Column('alert_sectors', sa.String(length=255), nullable=True),
        sa.Column('alert_transaction_codes', sa.String(length=255), nullable=True),
        sa.Column('email_alerts_enabled', sa.Boolean(), nullable=True),
        sa.Column('browser_alerts_enabled', sa.Boolean(), nullable=True),
        sa.Column('dashboard_default_view', sa.String(length=50), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_user_preferences_user_id'), 'user_preferences', ['user_id'], unique=True)


def downgrade():
    op.drop_table('user_preferences')
    op.drop_table('alerts')
    op.drop_table('transactions')
    op.drop_table('filings')
    op.drop_table('insiders')
    op.drop_table('companies')
    op.execute('DROP TYPE IF EXISTS sector')
    op.execute('DROP TYPE IF EXISTS transactioncode')
