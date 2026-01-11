"""
Data models and state definitions for the impact analysis workflow.
These models define the shared state that flows through LangGraph agents.
"""

from typing import List, Dict, Optional, Any
from enum import Enum
from datetime import datetime
from pydantic import BaseModel, Field


# ============================================================================
# Enums
# ============================================================================

class ChangeType(str, Enum):
    """Type of change detected in the PR"""
    FEATURE = "feature"
    BUGFIX = "bugfix"
    REFACTOR = "refactor"
    BREAKING = "breaking"
    DOCUMENTATION = "documentation"
    INFRASTRUCTURE = "infrastructure"
    UNKNOWN = "unknown"


class RiskLevel(str, Enum):
    """Risk level of the change"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ComponentType(str, Enum):
    """Type of component that changed"""
    API_ENDPOINT = "api_endpoint"
    FUNCTION = "function"
    CLASS = "class"
    DATABASE_SCHEMA = "database_schema"
    CONFIG = "config"
    DEPENDENCY = "dependency"
    OTHER = "other"


class DependencyType(str, Enum):
    """Type of dependency relationship"""
    DIRECT = "direct"  # Explicit import/dependency
    INDIRECT = "indirect"  # Transitive dependency
    RUNTIME = "runtime"  # API calls, shared DB
    INFRASTRUCTURE = "infrastructure"  # Kafka, queues, etc.


# ============================================================================
# Component Models
# ============================================================================

class ChangedComponent(BaseModel):
    """Represents a single changed component in the codebase"""
    type: ComponentType
    name: str
    file_path: str
    is_breaking: bool = False
    description: str
    details: Optional[str] = None
    
    class Config:
        use_enum_values = True


class FileChange(BaseModel):
    """Represents changes to a single file"""
    file_path: str
    additions: int
    deletions: int
    diff: str
    language: Optional[str] = None


class ChangeInfo(BaseModel):
    """Information about what changed in the PR"""
    changed_files: List[FileChange] = Field(default_factory=list)
    changed_components: List[ChangedComponent] = Field(default_factory=list)
    change_types: List[ChangeType] = Field(default_factory=list)
    has_breaking_changes: bool = False
    summary: str = ""
    
    class Config:
        use_enum_values = True


# ============================================================================
# Dependency Models
# ============================================================================

class Dependency(BaseModel):
    """Represents a dependency relationship"""
    repo_name: str
    dependency_type: DependencyType
    confidence: float = Field(ge=0.0, le=1.0, default=1.0)
    details: Optional[str] = None
    affected_components: List[str] = Field(default_factory=list)
    
    class Config:
        use_enum_values = True


class DependencyInfo(BaseModel):
    """Information about discovered dependencies"""
    direct_dependencies: List[Dependency] = Field(default_factory=list)
    reverse_dependencies: List[Dependency] = Field(default_factory=list)
    total_affected_repos: int = 0
    dependency_graph: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        use_enum_values = True


# ============================================================================
# Impact Assessment Models
# ============================================================================

class HistoricalIncident(BaseModel):
    """Reference to a similar historical incident"""
    date: str
    severity: str
    description: str
    resolution_time_minutes: Optional[int] = None


class ImpactMetrics(BaseModel):
    """Quantitative impact metrics"""
    affected_repos_count: int = 0
    affected_teams_count: int = 0
    affected_apis_count: int = 0
    estimated_users_impacted: Optional[str] = None


class ImpactAssessment(BaseModel):
    """Assessment of the impact and risk"""
    impact_score: float = Field(ge=0.0, le=10.0, default=0.0)
    risk_level: RiskLevel
    affected_services: List[str] = Field(default_factory=list)
    affected_teams: List[str] = Field(default_factory=list)
    metrics: ImpactMetrics = Field(default_factory=ImpactMetrics)
    potential_failure_modes: List[str] = Field(default_factory=list)
    similar_incidents: List[HistoricalIncident] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    summary: str = ""
    
    class Config:
        use_enum_values = True


# ============================================================================
# Output Models
# ============================================================================

class ImpactReport(BaseModel):
    """Final impact analysis report"""
    pr_url: str
    pr_title: str
    pr_number: int
    repo_name: str
    analyzed_at: datetime = Field(default_factory=datetime.now)
    
    # Analysis results
    change_info: ChangeInfo
    dependency_info: DependencyInfo
    impact_assessment: ImpactAssessment
    
    # Metadata
    analysis_duration_seconds: Optional[float] = None
    llm_tokens_used: Optional[int] = None
    
    def to_console_output(self) -> str:
        """Generate human-readable console output"""
        # Use string keys since risk_level is stored as string (use_enum_values=True)
        risk_emoji = {
            "low": "🟢",
            "medium": "🟡",
            "high": "🔴",
            "critical": "🔴🔴"
        }
        
        # risk_level is stored as string, so use it directly
        risk_str = str(self.impact_assessment.risk_level).lower()
        emoji = risk_emoji.get(risk_str, "⚪")
        
        output = []
        output.append("\n" + "="*60)
        output.append(f"📊 IMPACT ANALYSIS REPORT")
        output.append("="*60)
        output.append(f"\nPR: {self.pr_title}")
        output.append(f"Repository: {self.repo_name}")
        output.append(f"PR Number: #{self.pr_number}")
        output.append(f"Analyzed: {self.analyzed_at.strftime('%Y-%m-%d %H:%M:%S')}")
        
        output.append(f"\n{emoji} RISK LEVEL: {risk_str.upper()}")
        output.append(f"Impact Score: {self.impact_assessment.impact_score:.1f}/10")
        
        output.append("\n📝 CHANGED COMPONENTS:")
        for component in self.change_info.changed_components:
            breaking = " [BREAKING]" if component.is_breaking else ""
            output.append(f"  • {component.type}: {component.name}{breaking}")
            if component.description:
                output.append(f"    {component.description}")
        
        output.append("\n🔗 AFFECTED REPOSITORIES:")
        if self.dependency_info.reverse_dependencies:
            for dep in self.dependency_info.reverse_dependencies:
                # dependency_type is stored as string (use_enum_values=True)
                dep_type = str(dep.dependency_type) if dep.dependency_type else "unknown"
                output.append(f"  • {dep.repo_name} ({dep_type})")
        else:
            output.append("  • None detected")
        
        output.append("\n💡 RECOMMENDATIONS:")
        for i, rec in enumerate(self.impact_assessment.recommendations, 1):
            output.append(f"  {i}. {rec}")
        
        if self.analysis_duration_seconds:
            output.append(f"\n⏱️  Analysis completed in {self.analysis_duration_seconds:.2f}s")
        
        output.append("\n" + "="*60)
        
        return "\n".join(output)


# ============================================================================
# Main State Object (for LangGraph)
# ============================================================================

class AnalysisState(BaseModel):
    """
    Main state object that flows through the LangGraph workflow.
    Each agent reads from and updates this state.
    """
    # Input
    pr_url: str
    pr_number: Optional[int] = None
    repo_owner: Optional[str] = None
    repo_name: Optional[str] = None
    pr_title: Optional[str] = None
    pr_description: Optional[str] = None
    pr_author: Optional[str] = None
    
    # Analysis results (populated by agents)
    change_info: Optional[ChangeInfo] = None
    dependency_info: Optional[DependencyInfo] = None
    impact_assessment: Optional[ImpactAssessment] = None
    
    # Agent execution tracking
    agents_completed: List[str] = Field(default_factory=list)
    errors: List[str] = Field(default_factory=list)
    
    # Metadata
    started_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    
    # Raw data (for debugging)
    raw_pr_data: Optional[Dict[str, Any]] = None
    raw_files_data: Optional[List[Dict[str, Any]]] = None
    
    class Config:
        arbitrary_types_allowed = True
    
    def mark_agent_complete(self, agent_name: str):
        """Mark an agent as completed"""
        if agent_name not in self.agents_completed:
            self.agents_completed.append(agent_name)
    
    def add_error(self, error: str):
        """Add an error to the state"""
        self.errors.append(error)
    
    def is_complete(self) -> bool:
        """Check if all required analysis is complete"""
        return all([
            self.change_info is not None,
            self.dependency_info is not None,
            self.impact_assessment is not None
        ])
    
    def to_report(self) -> Optional[ImpactReport]:
        """Convert state to final report"""
        if not self.is_complete():
            return None
        
        duration = None
        if self.completed_at and self.started_at:
            duration = (self.completed_at - self.started_at).total_seconds()
        
        return ImpactReport(
            pr_url=self.pr_url,
            pr_title=self.pr_title or "Unknown",
            pr_number=self.pr_number or 0,
            repo_name=f"{self.repo_owner}/{self.repo_name}" if self.repo_owner and self.repo_name else "Unknown",
            change_info=self.change_info,
            dependency_info=self.dependency_info,
            impact_assessment=self.impact_assessment,
            analysis_duration_seconds=duration
        )


# ============================================================================
# Helper Functions
# ============================================================================

def create_initial_state(pr_url: str) -> AnalysisState:
    """Create initial state from PR URL"""
    return AnalysisState(pr_url=pr_url)


def calculate_risk_level(impact_score: float) -> RiskLevel:
    """Calculate risk level from impact score"""
    if impact_score >= 8.0:
        return RiskLevel.CRITICAL
    elif impact_score >= 6.0:
        return RiskLevel.HIGH
    elif impact_score >= 3.0:
        return RiskLevel.MEDIUM
    else:
        return RiskLevel.LOW


