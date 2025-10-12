"""
Medical Coding Module - Orchestrator and Engines for Claim Coding

This module contains the Medical Code Orchestrator which processes uncoded
clinical and administrative data into fully coded claims ready for billing.
"""
from .orchestrator import MedicalCodeOrchestrator
from .base_engine import BaseEngine

__all__ = ["MedicalCodeOrchestrator", "BaseEngine"]

