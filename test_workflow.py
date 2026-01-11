#!/usr/bin/env python3
"""
Simple test script to demonstrate the LangGraph workflow.

This shows how all 3 agents work together in sequence.
"""

import os
import sys
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.workflows.analysis_workflow import analyze_pr
from src.models.state import AnalysisState


def test_workflow_simple():
    """
    Simple workflow test with a mock PR URL.
    
    NOTE: This requires:
    1. OPENAI_API_KEY in environment
    2. GITHUB_TOKEN in environment (optional but recommended)
    """
    
    print("="*70)
    print("Multi-Repository Impact Analyzer - Workflow Test")
    print("="*70)
    print()
    
    # Example PR URL (you can change this to any public PR)
    pr_url = "https://github.com/octocat/Hello-World/pull/1"
    
    print(f"Analyzing PR: {pr_url}")
    print()
    print("This will:")
    print("  1. Fetch PR data from GitHub")
    print("  2. Analyze changed components with GPT-4")
    print("  3. Map dependencies across repositories")
    print("  4. Assess impact and generate recommendations")
    print()
    
    # Check for API keys
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  WARNING: OPENAI_API_KEY not set in environment")
        print("   The workflow will fail without this key.")
        print()
        return
    
    if not os.getenv("GITHUB_TOKEN"):
        print("⚠️  WARNING: GITHUB_TOKEN not set (will use unauthenticated access)")
        print("   Rate limits will be lower without authentication.")
        print()
    
    input("Press Enter to start analysis...")
    print()
    
    try:
        # Run the workflow
        final_state = analyze_pr(pr_url)
        
        print()
        print("="*70)
        print("ANALYSIS COMPLETE")
        print("="*70)
        print()
        
        # Display results
        if final_state.is_complete():
            print("✓ All agents completed successfully")
            print()
            
            # Convert to report and display
            report = final_state.to_report()
            if report:
                print(report.to_console_output())
            
            print()
            print("Detailed Results:")
            print("-" * 70)
            print(f"Changed Components: {len(final_state.change_info.changed_components)}")
            for comp in final_state.change_info.changed_components:
                print(f"  - {comp.type}: {comp.name}")
            
            print()
            print(f"Affected Repositories: {final_state.dependency_info.total_affected_repos}")
            for dep in final_state.dependency_info.reverse_dependencies:
                print(f"  - {dep.repo_name} (confidence: {dep.confidence:.2f})")
            
            print()
            print("Recommendations:")
            for i, rec in enumerate(final_state.impact_assessment.recommendations, 1):
                print(f"  {i}. {rec}")
        
        else:
            print("⚠️  Analysis incomplete")
            if final_state.errors:
                print("\nErrors:")
                for error in final_state.errors:
                    print(f"  - {error}")
        
        print()
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


def test_workflow_with_mock_data():
    """
    Test workflow with mock/simulated data (no API calls).
    Useful for testing without API keys.
    """
    print("="*70)
    print("Mock Workflow Test (No API Calls)")
    print("="*70)
    print()
    print("This test simulates the workflow without calling external APIs.")
    print("Useful for testing the workflow structure without API keys.")
    print()
    
    from src.models.state import (
        create_initial_state,
        ChangeInfo,
        ChangedComponent,
        ComponentType,
        DependencyInfo,
        Dependency,
        DependencyType,
        ImpactAssessment,
        RiskLevel,
        ImpactMetrics
    )
    
    # Create mock state
    state = create_initial_state("https://github.com/example/repo/pull/1")
    state.pr_number = 1
    state.repo_owner = "example"
    state.repo_name = "backend-api"
    state.pr_title = "Add new authentication endpoint"
    
    # Mock change info
    state.change_info = ChangeInfo(
        changed_components=[
            ChangedComponent(
                type=ComponentType.API_ENDPOINT,
                name="POST /auth/login",
                file_path="api/auth.py",
                is_breaking=True,
                description="New authentication endpoint with breaking changes"
            )
        ],
        has_breaking_changes=True,
        summary="Breaking API change"
    )
    
    # Mock dependency info
    state.dependency_info = DependencyInfo(
        reverse_dependencies=[
            Dependency(
                repo_name="frontend-app",
                dependency_type=DependencyType.RUNTIME,
                confidence=1.0,
                details="Web application"
            ),
            Dependency(
                repo_name="mobile-app",
                dependency_type=DependencyType.RUNTIME,
                confidence=1.0,
                details="Mobile application"
            )
        ],
        total_affected_repos=2
    )
    
    # Mock impact assessment
    state.impact_assessment = ImpactAssessment(
        impact_score=8.5,
        risk_level=RiskLevel.HIGH,
        affected_services=["frontend-app", "mobile-app"],
        affected_teams=["Frontend Team", "Mobile Team"],
        metrics=ImpactMetrics(
            affected_repos_count=2,
            affected_teams_count=2,
            affected_apis_count=1
        ),
        recommendations=[
            "Enable feature flag for gradual rollout",
            "Notify frontend and mobile teams",
            "Deploy during low-traffic window",
            "Prepare rollback plan"
        ],
        summary="HIGH risk | breaking changes | affects 2 repositories"
    )
    
    # Display mock results
    report = state.to_report()
    if report:
        print(report.to_console_output())


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--mock":
        test_workflow_with_mock_data()
    else:
        test_workflow_simple()

