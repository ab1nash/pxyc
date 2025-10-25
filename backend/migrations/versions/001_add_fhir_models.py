"""Add FHIR models for Da Vinci integration

Revision ID: 001_fhir_models
Revises: 
Create Date: 2025-10-25

This migration adds tables for FHIR/Da Vinci integration:
- organizations: Healthcare facilities with NPI
- providers: Healthcare practitioners with NPI
- payers: Insurance payers with FHIR endpoints
- visit_types: Service type to CPT code mapping
- prior_authorizations: PA workflow tracking
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001_fhir_models'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Create organizations table
    op.create_table(
        'organizations',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('clinic_id', sa.String(), nullable=False),
        sa.Column('name', sa.String(200), nullable=False),
        sa.Column('npi', sa.String(10), nullable=False),
        sa.Column('tax_id', sa.String(20), nullable=True),
        sa.Column('address_street', sa.String(500), nullable=True),
        sa.Column('address_city', sa.String(100), nullable=True),
        sa.Column('address_state', sa.String(2), nullable=True),
        sa.Column('address_zip', sa.String(10), nullable=True),
        sa.Column('phone', sa.String(30), nullable=True),
        sa.Column('email', sa.String(200), nullable=True),
        sa.Column('fax', sa.String(30), nullable=True),
        sa.Column('organization_type', sa.String(50), nullable=True),
        sa.Column('is_active', sa.Boolean(), default=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_organizations_clinic_id', 'organizations', ['clinic_id'])
    op.create_index('ix_organizations_npi', 'organizations', ['npi'], unique=True)
    
    # Create providers table
    op.create_table(
        'providers',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('clinic_id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=True),
        sa.Column('first_name', sa.String(100), nullable=False),
        sa.Column('last_name', sa.String(100), nullable=False),
        sa.Column('middle_name', sa.String(100), nullable=True),
        sa.Column('npi', sa.String(10), nullable=False),
        sa.Column('taxonomy_code', sa.String(20), nullable=True),
        sa.Column('specialization', sa.String(200), nullable=True),
        sa.Column('license_number', sa.String(50), nullable=True),
        sa.Column('license_state', sa.String(2), nullable=True),
        sa.Column('is_active', sa.Boolean(), default=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_providers_clinic_id', 'providers', ['clinic_id'])
    op.create_index('ix_providers_npi', 'providers', ['npi'], unique=True)
    # Foreign key to users table (if exists)
    # op.create_foreign_key('fk_providers_user_id', 'providers', 'users', ['user_id'], ['id'])
    
    # Create payers table
    op.create_table(
        'payers',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('name', sa.String(200), nullable=False),
        sa.Column('payer_identifier', sa.String(50), nullable=True),
        sa.Column('payer_fhir_endpoint_crd', sa.String(500), nullable=True),
        sa.Column('payer_fhir_endpoint_dtr', sa.String(500), nullable=True),
        sa.Column('payer_fhir_endpoint_pas', sa.String(500), nullable=True),
        sa.Column('payer_auth_server_endpoint', sa.String(500), nullable=True),
        sa.Column('supported_workflows', sa.JSON(), nullable=True),
        sa.Column('requires_pre_auth_codes', sa.JSON(), nullable=True),
        sa.Column('is_active', sa.Boolean(), default=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_payers_payer_identifier', 'payers', ['payer_identifier'])
    
    # Create visit_types table
    op.create_table(
        'visit_types',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('name', sa.String(200), nullable=False),
        sa.Column('cpt_code', sa.String(10), nullable=False),
        sa.Column('duration_minutes', sa.Integer(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('requires_pre_auth', sa.Boolean(), default=False),
        sa.Column('is_active', sa.Boolean(), default=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_visit_types_cpt_code', 'visit_types', ['cpt_code'])
    
    # Create prior_authorizations table
    op.create_table(
        'prior_authorizations',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('clinic_id', sa.String(), nullable=False),
        sa.Column('patient_id', sa.String(), nullable=False),
        sa.Column('appointment_id', sa.String(), nullable=True),
        sa.Column('payer_id', sa.String(), nullable=False),
        sa.Column('status', sa.String(50), nullable=False, default='draft'),
        sa.Column('payer_request_id', sa.String(100), nullable=True),
        sa.Column('authorization_number', sa.String(100), nullable=True),
        sa.Column('service_type', sa.String(200), nullable=True),
        sa.Column('cpt_code', sa.String(10), nullable=True),
        sa.Column('approved_units', sa.Integer(), nullable=True),
        sa.Column('used_units', sa.Integer(), default=0),
        sa.Column('decision_date', sa.DateTime(), nullable=True),
        sa.Column('start_date', sa.Date(), nullable=True),
        sa.Column('end_date', sa.Date(), nullable=True),
        sa.Column('created_at', sa.DateTime(), default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), default=sa.func.now(), onupdate=sa.func.now()),
        sa.Column('denial_reason', sa.Text(), nullable=True),
        sa.Column('fhir_request_bundle', sa.JSON(), nullable=True),
        sa.Column('fhir_response_bundle', sa.JSON(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_prior_authorizations_clinic_id', 'prior_authorizations', ['clinic_id'])
    op.create_index('ix_prior_authorizations_patient_id', 'prior_authorizations', ['patient_id'])
    # Foreign keys (if tables exist)
    # op.create_foreign_key('fk_prior_authorizations_payer_id', 'prior_authorizations', 'payers', ['payer_id'], ['id'])
    # op.create_foreign_key('fk_prior_authorizations_appointment_id', 'prior_authorizations', 'sessions', ['appointment_id'], ['id'])


def downgrade():
    # Drop tables in reverse order
    op.drop_table('prior_authorizations')
    op.drop_table('visit_types')
    op.drop_table('payers')
    op.drop_table('providers')
    op.drop_table('organizations')

