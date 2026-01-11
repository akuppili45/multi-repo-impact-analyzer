#!/usr/bin/env python3
"""
Example: How to debug a specific test

This script demonstrates debugging with breakpoints.
"""

# Example 1: Add breakpoint in the source code
# Uncomment the breakpoint() line in src/agents/change_analyzer.py at line ~63

# Example 2: Add breakpoint in test
import pytest
from unittest.mock import Mock
from src.agents.change_analyzer import ChangeAnalyzer
from src.models.state import AnalysisState


def test_with_breakpoint():
    """Example test with breakpoint for debugging"""
    
    # Setup mock clients
    mock_github = Mock()
    mock_github.get_pr_metadata.return_value = {
        "pr_url": "https://github.com/owner/repo/pull/123",
        "pr_number": 123,
        "repo_owner": "owner",
        "repo_name": "repo",
        "pr_title": "Add user authentication API",
        "pr_description": "Implements new auth endpoints",
        "pr_author": "testuser",
        "additions": 150,
        "deletions": 20,
    }
    
    mock_github.get_pr_files.return_value = [
        {
            "filename": "api/auth.py",
            "status": "added",
            "additions": 100,
            "deletions": 0,
            "patch": "@@ -0,0 +1,100 @@\n+def login():\n+    pass"
        }
    ]
    
    mock_llm = Mock()
    mock_llm.simple_prompt.return_value = """[
        {
            "type": "api_endpoint",
            "name": "POST /auth/login",
            "file_path": "api/auth.py",
            "is_breaking": false,
            "description": "New login endpoint"
        }
    ]"""
    
    # Create analyzer
    analyzer = ChangeAnalyzer(mock_github, mock_llm)
    
    # Create state
    state = AnalysisState(pr_url="https://github.com/owner/repo/pull/123")
    
    # 🐛 BREAKPOINT: When this runs, you can inspect variables!
    breakpoint()  # Uncomment this to pause execution here
    
    # Run analysis
    result = analyzer.analyze(state)
    
    # 🐛 ANOTHER BREAKPOINT: Inspect the result
    # breakpoint()
    
    # Verify results
    print(f"\n✅ Analysis complete!")
    print(f"   PR Number: {result.pr_number}")
    print(f"   Title: {result.pr_title}")
    print(f"   Components changed: {len(result.change_info.changed_components)}")
    
    return result


if __name__ == "__main__":
    print("🐛 Running test with debugging enabled...")
    print("=" * 60)
    print("When the debugger pauses, try these commands:")
    print("  p state           - Print state object")
    print("  p state.pr_url    - Print PR URL")
    print("  p analyzer        - Print analyzer object")
    print("  n                 - Next line")
    print("  s                 - Step into function")
    print("  c                 - Continue execution")
    print("  l                 - List code around current line")
    print("  q                 - Quit debugger")
    print("=" * 60)
    print()
    
    result = test_with_breakpoint()
    print(f"\n✅ Test passed! PR #{result.pr_number} analyzed successfully.")

