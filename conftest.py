# conftest.py
import pytest
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from api_client.scooters_api import ScootersApiClient

@pytest.fixture(scope="function")
def api_client():
    return ScootersApiClient()

