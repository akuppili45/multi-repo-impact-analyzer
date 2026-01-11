"""
Test Scenarios with Real Sample Repo Data

These tests use actual file contents from sample-repos/
to create realistic test scenarios.
"""

import pytest
from pathlib import Path
from unittest.mock import Mock

# Test data based on actual sample-repos structure
SAMPLE_REPOS_DIR = Path(__file__).parent.parent / "sample-repos"


class TestScenarioData:
    """Test data for various scenarios"""

    @staticmethod
    def get_scenario_1_data():
        """
        Scenario 1: Add optional field to User model
        Safe change - no breaking impact
        """
        return {
            "pr_data": {
                "number": 201,
                "title": "Add last_login_at field to User model",
                "body": "Track when users last logged in for analytics",
                "base_branch": "main",
                "head_branch": "feature/last-login-tracking",
                "author": "backend-dev",
            },
            "file_changes": [
                {
                    "filename": "api/users.py",
                    "status": "modified",
                    "additions": 1,
                    "deletions": 0,
                    "patch": """@@ -10,6 +10,7 @@ class UserResponse(BaseModel):
     id: int
     email: str
     created_at: datetime
+    last_login_at: Optional[datetime] = None  # NEW: Track last login
""",
                }
            ],
            "expected_impact": {
                "risk_level": "LOW",
                "breaking": False,
                "affected_repos": ["frontend-app", "mobile-app"],
                "requires_coordination": False,
            },
        }

    @staticmethod
    def get_scenario_2_data():
        """
        Scenario 2: Add required field to LoginResponse
        Breaking change - requires multi-repo coordination
        """
        return {
            "pr_data": {
                "number": 202,
                "title": "Add email verification requirement",
                "body": """
## Changes
- Added `email_verified: bool` field to LoginResponse
- All users must verify email before login

## Breaking Change
This is a BREAKING CHANGE that requires:
1. Frontend updates (TypeScript types)
2. Mobile app updates + app store submission
3. Coordinated deployment
""",
                "base_branch": "main",
                "head_branch": "feature/email-verification",
                "author": "security-team",
            },
            "file_changes": [
                {
                    "filename": "api/auth.py",
                    "status": "modified",
                    "additions": 2,
                    "deletions": 0,
                    "patch": """@@ -15,6 +15,7 @@ class LoginResponse(BaseModel):
     \"\"\"Login response model\"\"\"
     token: str
     user_id: int
+    email_verified: bool  # BREAKING: Required field!
""",
                }
            ],
            "expected_impact": {
                "risk_level": "HIGH",
                "breaking": True,
                "affected_repos": ["frontend-app", "mobile-app"],
                "requires_coordination": True,
                "mobile_specific_risks": [
                    "App store review required (1-7 days)",
                    "Cannot force user updates",
                    "Old app versions will break",
                ],
            },
        }

    @staticmethod
    def get_scenario_3_data():
        """
        Scenario 3: Internal refactoring
        No external impact
        """
        return {
            "pr_data": {
                "number": 203,
                "title": "Refactor password hashing algorithm",
                "body": "Switch from SHA256 to bcrypt for better security",
                "base_branch": "main",
                "head_branch": "refactor/bcrypt-password",
                "author": "backend-dev",
            },
            "file_changes": [
                {
                    "filename": "api/auth.py",
                    "status": "modified",
                    "additions": 5,
                    "deletions": 3,
                    "patch": """@@ -85,9 +85,11 @@ async def login(request: LoginRequest):
     return LoginResponse(token=token, user_id=user["id"])
 
 def _hash_password(password: str) -> str:
-    \"\"\"Hash password using SHA256\"\"\"
-    import hashlib
-    return hashlib.sha256(password.encode()).hexdigest()
+    \"\"\"Hash password using bcrypt\"\"\"
+    import bcrypt
+    salt = bcrypt.gensalt()
+    hashed = bcrypt.hashpw(password.encode(), salt)
+    return hashed.decode()
""",
                }
            ],
            "expected_impact": {
                "risk_level": "LOW",
                "breaking": False,
                "affected_repos": [],  # Internal change only
                "requires_coordination": False,
            },
        }

    @staticmethod
    def get_scenario_4_data():
        """
        Scenario 4: Add new endpoint (no breaking changes to existing)
        Safe addition
        """
        return {
            "pr_data": {
                "number": 204,
                "title": "Add user preferences endpoint",
                "body": "New endpoint for user preferences management",
                "base_branch": "main",
                "head_branch": "feature/user-preferences",
                "author": "backend-dev",
            },
            "file_changes": [
                {
                    "filename": "api/users.py",
                    "status": "modified",
                    "additions": 15,
                    "deletions": 0,
                    "patch": """@@ -150,3 +150,18 @@ async def delete_user(user_id: int):
     
     del USERS_DB[user_id]
     return None
+
+
+@router.get("/{user_id}/preferences")
+async def get_user_preferences(user_id: int):
+    \"\"\"Get user preferences - NEW ENDPOINT\"\"\"
+    # Implementation
+    pass
+
+@router.put("/{user_id}/preferences")
+async def update_user_preferences(user_id: int, preferences: dict):
+    \"\"\"Update user preferences - NEW ENDPOINT\"\"\"
+    # Implementation
+    pass
""",
                }
            ],
            "expected_impact": {
                "risk_level": "LOW",
                "breaking": False,
                "affected_repos": ["frontend-app", "mobile-app"],  # Could use new feature
                "requires_coordination": False,
            },
        }

    @staticmethod
    def get_scenario_5_data():
        """
        Scenario 5: Remove deprecated endpoint
        Breaking change
        """
        return {
            "pr_data": {
                "number": 205,
                "title": "Remove deprecated /users/list endpoint",
                "body": "Deprecated since v2.0, removing in v3.0",
                "base_branch": "main",
                "head_branch": "breaking/remove-deprecated",
                "author": "api-cleanup-team",
            },
            "file_changes": [
                {
                    "filename": "api/users.py",
                    "status": "modified",
                    "additions": 0,
                    "deletions": 10,
                    "patch": """@@ -50,16 +50,6 @@ async def list_users(limit: int = 10, offset: int = 0):
     return [UserResponse(**u) for u in users]
 
 
-@router.get("/list")  # DEPRECATED - use / instead
-async def list_users_deprecated(limit: int = 10):
-    \"\"\"
-    DEPRECATED: Use GET / instead
-    This endpoint will be removed in v3.0
-    \"\"\"
-    users = list(USERS_DB.values())[:limit]
-    return [UserResponse(**u) for u in users]
-
-
 @router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
 async def create_user(request: CreateUserRequest):
""",
                }
            ],
            "expected_impact": {
                "risk_level": "HIGH",
                "breaking": True,
                "affected_repos": ["frontend-app", "mobile-app"],
                "requires_coordination": True,
            },
        }


def test_scenario_data_completeness():
    """Verify all scenario data is complete"""
    scenarios = [
        TestScenarioData.get_scenario_1_data(),
        TestScenarioData.get_scenario_2_data(),
        TestScenarioData.get_scenario_3_data(),
        TestScenarioData.get_scenario_4_data(),
        TestScenarioData.get_scenario_5_data(),
    ]

    for i, scenario in enumerate(scenarios, 1):
        assert "pr_data" in scenario, f"Scenario {i} missing pr_data"
        assert "file_changes" in scenario, f"Scenario {i} missing file_changes"
        assert "expected_impact" in scenario, f"Scenario {i} missing expected_impact"

        # Verify PR data
        pr = scenario["pr_data"]
        assert "number" in pr
        assert "title" in pr
        assert "base_branch" in pr

        # Verify expected impact
        impact = scenario["expected_impact"]
        assert "risk_level" in impact
        assert "breaking" in impact


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

