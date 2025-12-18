"""Pytest Configuration"""

import pytest


@pytest.fixture
def sample_employee_message() -> str:
    """範例員工訊息"""
    return "我想請特休，要怎麼申請？"


@pytest.fixture
def sample_employee_id() -> str:
    """範例員工編號"""
    return "E001"
