"""
Unit tests for data models
"""

import pytest
from datetime import datetime
from src.models.state import (
    AnalysisState,
    ChangeInfo,
    DependencyInfo,
    ImpactAssessment,
    ImpactReport,
    ChangedComponent,
    Dependency,
    ChangeType,
    RiskLevel,
    ComponentType,
    DependencyType,
    calculate_risk_level,
    create_initial_state
)


class TestAnalysisState:
    """Tests for AnalysisState model"""
    
    def test_create_initial_state(self):
        """Test creating initial state"""
        pr_url = "https://github.com/owner/repo/pull/123"
        state = create_initial_state(pr_url)
        
        assert state.pr_url == pr_url
        assert state.change_info is None
        assert state.dependency_info is None
        assert state.impact_assessment is None
        assert len(state.agents_completed) == 0
        assert len(state.errors) == 0
    
    def test_mark_agent_complete(self):
        """Test marking agents as complete"""
        state = create_initial_state("https://github.com/test/test/pull/1")
        
        state.mark_agent_complete("change_analyzer")
        assert "change_analyzer" in state.agents_completed
        
        # Should not add duplicates
        state.mark_agent_complete("change_analyzer")
        assert state.agents_completed.count("change_analyzer") == 1
    
    def test_is_complete(self):
        """Test checking if analysis is complete"""
        state = create_initial_state("https://github.com/test/test/pull/1")
        
        assert not state.is_complete()
        
        state.change_info = ChangeInfo()
        state.dependency_info = DependencyInfo()
        state.impact_assessment = ImpactAssessment(
            impact_score=5.0,
            risk_level=RiskLevel.MEDIUM
        )
        
        assert state.is_complete()


class TestChangeInfo:
    """Tests for ChangeInfo model"""
    
    def test_create_empty_change_info(self):
        """Test creating empty ChangeInfo"""
        info = ChangeInfo()
        
        assert len(info.changed_files) == 0
        assert len(info.changed_components) == 0
        assert not info.has_breaking_changes
        assert info.summary == ""
    
    def test_change_info_with_breaking_changes(self):
        """Test ChangeInfo with breaking changes"""
        component = ChangedComponent(
            type=ComponentType.API_ENDPOINT,
            name="/users",
            file_path="api/users.py",
            is_breaking=True,
            description="Added required field"
        )
        
        info = ChangeInfo(
            changed_components=[component],
            has_breaking_changes=True
        )
        
        assert len(info.changed_components) == 1
        assert info.has_breaking_changes
        assert info.changed_components[0].is_breaking


class TestDependencyInfo:
    """Tests for DependencyInfo model"""
    
    def test_create_empty_dependency_info(self):
        """Test creating empty DependencyInfo"""
        info = DependencyInfo()
        
        assert len(info.direct_dependencies) == 0
        assert len(info.reverse_dependencies) == 0
        assert info.total_affected_repos == 0
    
    def test_dependency_with_confidence(self):
        """Test Dependency with confidence score"""
        dep = Dependency(
            repo_name="frontend-app",
            dependency_type=DependencyType.RUNTIME,
            confidence=0.85,
            details="API call detected"
        )
        
        assert dep.repo_name == "frontend-app"
        assert dep.confidence == 0.85
        assert 0.0 <= dep.confidence <= 1.0


class TestImpactAssessment:
    """Tests for ImpactAssessment model"""
    
    def test_create_impact_assessment(self):
        """Test creating ImpactAssessment"""
        assessment = ImpactAssessment(
            impact_score=7.5,
            risk_level=RiskLevel.HIGH,
            affected_services=["service-a", "service-b"],
            recommendations=["Add feature flag", "Deploy carefully"]
        )
        
        assert assessment.impact_score == 7.5
        assert assessment.risk_level == RiskLevel.HIGH
        assert len(assessment.affected_services) == 2
        assert len(assessment.recommendations) == 2
    
    def test_impact_score_validation(self):
        """Test impact score is between 0 and 10"""
        # Valid scores
        ImpactAssessment(impact_score=0.0, risk_level=RiskLevel.LOW)
        ImpactAssessment(impact_score=5.5, risk_level=RiskLevel.MEDIUM)
        ImpactAssessment(impact_score=10.0, risk_level=RiskLevel.CRITICAL)
        
        # Invalid scores should raise validation error
        with pytest.raises(Exception):
            ImpactAssessment(impact_score=-1.0, risk_level=RiskLevel.LOW)
        
        with pytest.raises(Exception):
            ImpactAssessment(impact_score=11.0, risk_level=RiskLevel.HIGH)


class TestImpactReport:
    """Tests for ImpactReport model"""
    
    def test_create_complete_report(self):
        """Test creating a complete impact report"""
        report = ImpactReport(
            pr_url="https://github.com/test/test/pull/1",
            pr_title="Test PR",
            pr_number=1,
            repo_name="test/test",
            change_info=ChangeInfo(),
            dependency_info=DependencyInfo(),
            impact_assessment=ImpactAssessment(
                impact_score=5.0,
                risk_level=RiskLevel.MEDIUM
            )
        )
        
        assert report.pr_number == 1
        assert report.pr_title == "Test PR"
        assert report.impact_assessment.impact_score == 5.0
    
    def test_console_output(self):
        """Test console output generation"""
        report = ImpactReport(
            pr_url="https://github.com/test/test/pull/1",
            pr_title="Test PR",
            pr_number=1,
            repo_name="test/test",
            change_info=ChangeInfo(),
            dependency_info=DependencyInfo(),
            impact_assessment=ImpactAssessment(
                impact_score=8.0,
                risk_level=RiskLevel.CRITICAL,
                recommendations=["Action 1", "Action 2"]
            )
        )
        
        output = report.to_console_output()
        
        assert "IMPACT ANALYSIS REPORT" in output
        assert "Test PR" in output
        assert "CRITICAL" in output
        assert "Action 1" in output


class TestHelperFunctions:
    """Tests for helper functions"""
    
    def test_calculate_risk_level(self):
        """Test risk level calculation"""
        assert calculate_risk_level(9.5) == RiskLevel.CRITICAL
        assert calculate_risk_level(8.0) == RiskLevel.CRITICAL
        assert calculate_risk_level(7.0) == RiskLevel.HIGH
        assert calculate_risk_level(6.0) == RiskLevel.HIGH
        assert calculate_risk_level(4.5) == RiskLevel.MEDIUM
        assert calculate_risk_level(3.0) == RiskLevel.MEDIUM
        assert calculate_risk_level(2.0) == RiskLevel.LOW
        assert calculate_risk_level(0.0) == RiskLevel.LOW


