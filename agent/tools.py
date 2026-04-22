"""
Tool definitions for the AutoStream agent.

Contains the mock lead capture function and knowledge base search tool.
"""

import json
import os
from typing import Dict, Any


def mock_lead_capture(name: str, email: str, platform: str) -> str:
    """
    Mock API function to capture lead information.
    
    In production, this would call a CRM API to create a lead record.
    For now it just prints and returns a confirmation.
    
    Args:
        name: Lead's full name
        email: Lead's email address
        platform: Content creation platform (YouTube, Instagram, etc.)
    
    Returns:
        Confirmation message string
    """
    print(f"Lead captured successfully: {name}, {email}, {platform}")
    return f"Lead captured successfully: {name}, {email}, {platform}"


def load_knowledge_base() -> Dict[str, Any]:
    """Load the JSON knowledge base."""
    kb_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "knowledge_base.json")
    with open(kb_path, "r") as f:
        return json.load(f)