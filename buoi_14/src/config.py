import os
from typing import List
from dotenv import load_dotenv

# Load local .env from buoi_14
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(BASE_DIR, ".env")
if os.path.exists(ENV_PATH):
    load_dotenv(ENV_PATH)
else:
    load_dotenv()

# System Defined Roles for RBAC
SYSTEM_ROLES = ["Admin", "HR", "Risk_Manager", "Staff", "Guest"]

# Default role assignments for security tagging logic
DEFAULT_ROLE = "Guest"

def validate_roles(roles: List[str]) -> List[str]:
    """Ensure user passed roles exist in system roles."""
    if not roles:
        return [DEFAULT_ROLE]
    valid = [r for r in roles if r in SYSTEM_ROLES]
    return valid if valid else [DEFAULT_ROLE]
