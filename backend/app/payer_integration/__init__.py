"""
Payer Integration Layer - Adapter pattern for claim output formats

This module provides adapters for generating claims in various formats:
- CMS-1500 PDF (v1.0)
- EDI 837P (future)
- Direct Payer APIs (future)
"""
from .base_adapter import PayerIntegrationAdapter
from .cms1500_pdf_adapter import CMS1500PDFAdapter

__all__ = ["PayerIntegrationAdapter", "CMS1500PDFAdapter"]

