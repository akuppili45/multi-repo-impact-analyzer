"""
Impact Assessor Agent

Evaluates the impact and risk of changes:
- Calculates impact score (0-10)
- Determines risk level (LOW, MEDIUM, HIGH, CRITICAL)
- Generates actionable recommendations
- Creates human-readable impact summary
"""

import logging
from typing import List, Dict, Any
from datetime import datetime

from src.models.state import (
    AnalysisState,
    ImpactAssessment,
    ImpactMetrics,
    HistoricalIncident,
    RiskLevel,
    calculate_risk_level,
)
from src.utils.llm_client import LLMClient

logger = logging.getLogger(__name__)


class ImpactAssessor:
    """
    Agent that assesses the impact and risk of changes.
    
    This is the final analysis agent that:
    1. Calculates quantitative impact score
    2. Determines risk level
    3. Uses LLM for qualitative assessment
    4. Generates actionable recommendations
    5. Creates human-readable summary
    """
    
    def __init__(self, llm_client: LLMClient):
        """
        Initialize the Impact Assessor agent.
        
        Args:
            llm_client: LLM client for qualitative analysis
        """
        self.llm = llm_client
        self.agent_name = "impact_assessor"
    
    def analyze(self, state: AnalysisState) -> AnalysisState:
        """
        Main entry point for impact assessment.
        
        Args:
            state: Current analysis state (should have change_info and dependency_info)
        
        Returns:
            Updated state with ImpactAssessment populated
        """
        logger.info(f"Starting {self.agent_name} for {state.repo_owner}/{state.repo_name}")
        
        try:
            # Ensure we have required data
            if state.change_info is None:
                raise ValueError("change_info must be populated before impact assessment")
            if state.dependency_info is None:
                raise ValueError("dependency_info must be populated before impact assessment")
            
            # Step 1: Calculate quantitative impact score
            impact_score = self._calculate_impact_score(state)
            
            # Step 2: Determine risk level
            risk_level = calculate_risk_level(impact_score)
            
            # Step 3: Calculate metrics
            metrics = self._calculate_metrics(state)
            
            # Step 4: Identify affected services and teams
            affected_services = self._identify_affected_services(state)
            affected_teams = self._identify_affected_teams(affected_services)
            
            # Step 5: Get similar historical incidents (mock data for POC)
            similar_incidents = self._get_similar_incidents(state, risk_level)
            
            # Step 6: Generate recommendations with LLM
            recommendations = self._generate_recommendations(state, risk_level)
            
            # Step 7: Identify potential failure modes
            failure_modes = self._identify_failure_modes(state)
            
            # Step 8: Generate summary
            summary = self._generate_summary(state, impact_score, risk_level)
            
            # Populate ImpactAssessment
            state.impact_assessment = ImpactAssessment(
                impact_score=impact_score,
                risk_level=risk_level,
                affected_services=affected_services,
                affected_teams=affected_teams,
                metrics=metrics,
                potential_failure_modes=failure_modes,
                similar_incidents=similar_incidents,
                recommendations=recommendations,
                summary=summary
            )
            
            # Mark agent as complete
            state.mark_agent_complete(self.agent_name)
            
            logger.info(
                f"{self.agent_name} complete: "
                f"score={impact_score:.1f}, "
                f"risk={risk_level.value}, "
                f"affected_repos={len(affected_services)}"
            )
            
            return state
            
        except Exception as e:
            error_msg = f"{self.agent_name} failed: {str(e)}"
            logger.error(error_msg)
            state.add_error(error_msg)
            return state
    
    def _calculate_impact_score(self, state: AnalysisState) -> float:
        """
        Calculate quantitative impact score (0-10).
        
        Formula:
        Impact Score = 
            (Dependent Repos × 2) + 
            (Breaking Changes × 5) + 
            (Critical Services × 3) + 
            (API Changes × 2)
        
        Capped at 10.0
        
        Args:
            state: Analysis state
        
        Returns:
            Impact score between 0.0 and 10.0
        """
        score = 0.0
        
        # Factor 1: Number of dependent repositories
        dependent_repos = state.dependency_info.total_affected_repos
        score += dependent_repos * 2.0
        
        # Factor 2: Breaking changes
        if state.change_info.has_breaking_changes:
            breaking_count = sum(
                1 for comp in state.change_info.changed_components 
                if comp.is_breaking
            )
            score += breaking_count * 5.0
        
        # Factor 3: Critical components changed
        from src.models.state import ComponentType
        critical_types = {
            ComponentType.API_ENDPOINT,
            ComponentType.DATABASE_SCHEMA
        }
        critical_changes = sum(
            1 for comp in state.change_info.changed_components
            if comp.type in critical_types
        )
        score += critical_changes * 3.0
        
        # Factor 4: Number of changed files (minor factor)
        files_changed = len(state.change_info.changed_files)
        score += min(files_changed * 0.5, 2.0)  # Cap at 2.0
        
        # Cap at 10.0
        final_score = min(score, 10.0)
        
        logger.info(
            f"Impact score calculation: "
            f"deps={dependent_repos}, "
            f"breaking={state.change_info.has_breaking_changes}, "
            f"critical={critical_changes}, "
            f"files={files_changed}, "
            f"score={final_score:.1f}"
        )
        
        return final_score
    
    def _calculate_metrics(self, state: AnalysisState) -> ImpactMetrics:
        """
        Calculate detailed impact metrics.
        
        Args:
            state: Analysis state
        
        Returns:
            ImpactMetrics object
        """
        # Count affected repos
        affected_repos = state.dependency_info.total_affected_repos
        
        # Estimate affected teams (assume 1 team per repo, some repos share teams)
        affected_teams = max(1, int(affected_repos * 0.7))
        
        # Count affected APIs
        from src.models.state import ComponentType
        affected_apis = sum(
            1 for comp in state.change_info.changed_components
            if comp.type == ComponentType.API_ENDPOINT
        )
        
        # Estimate user impact (mock data for POC)
        user_impact = None
        if affected_repos > 5:
            user_impact = "~1M+ users"
        elif affected_repos > 2:
            user_impact = "~100k users"
        elif affected_repos > 0:
            user_impact = "~10k users"
        
        return ImpactMetrics(
            affected_repos_count=affected_repos,
            affected_teams_count=affected_teams,
            affected_apis_count=affected_apis,
            estimated_users_impacted=user_impact
        )
    
    def _identify_affected_services(self, state: AnalysisState) -> List[str]:
        """
        Identify list of affected service names.
        
        Args:
            state: Analysis state
        
        Returns:
            List of service names
        """
        services = [
            dep.repo_name 
            for dep in state.dependency_info.reverse_dependencies
        ]
        
        return sorted(services)
    
    def _identify_affected_teams(self, services: List[str]) -> List[str]:
        """
        Map services to team names (simplified for POC).
        
        Args:
            services: List of service names
        
        Returns:
            List of team names
        """
        # Simple mapping for POC
        team_mapping = {
            "frontend-app": "Frontend Team",
            "mobile-app": "Mobile Team",
            "backend-api": "Backend Team",
            "reporting-service": "Analytics Team",
            "auth-lib": "Platform Team",
            "database-schemas": "Data Team",
            "design-system": "Design Team"
        }
        
        teams = set()
        for service in services:
            team = team_mapping.get(service, f"{service.title()} Team")
            teams.add(team)
        
        return sorted(list(teams))
    
    def _get_similar_incidents(
        self,
        state: AnalysisState,
        risk_level: RiskLevel
    ) -> List[HistoricalIncident]:
        """
        Get similar historical incidents (mock data for POC).
        
        Args:
            state: Analysis state
            risk_level: Determined risk level
        
        Returns:
            List of similar incidents
        """
        # Mock historical data
        if risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            return [
                HistoricalIncident(
                    date="2024-11-15",
                    severity="major",
                    description="Similar API breaking change caused frontend failures",
                    resolution_time_minutes=45
                ),
                HistoricalIncident(
                    date="2024-10-03",
                    severity="minor",
                    description="Auth API update required coordinated deployment",
                    resolution_time_minutes=120
                )
            ]
        elif risk_level == RiskLevel.MEDIUM:
            return [
                HistoricalIncident(
                    date="2024-12-01",
                    severity="minor",
                    description="Non-breaking API change, no issues reported",
                    resolution_time_minutes=None
                )
            ]
        
        return []
    
    def _generate_recommendations(
        self,
        state: AnalysisState,
        risk_level: RiskLevel
    ) -> List[str]:
        """
        Generate actionable recommendations using LLM.
        
        Args:
            state: Analysis state
            risk_level: Determined risk level
        
        Returns:
            List of recommendation strings
        """
        logger.info("Generating recommendations with LLM...")
        
        try:
            prompt = self._build_recommendations_prompt(state, risk_level)
            
            response = self.llm.simple_prompt(
                prompt,
                system_message=(
                    "You are an expert SRE and deployment strategist. "
                    "Provide practical, actionable recommendations for safe deployment. "
                    "Be specific and concise."
                )
            )
            
            # Parse recommendations (one per line, remove numbering)
            recommendations = []
            for line in response.split('\n'):
                line = line.strip()
                if line:
                    # Remove numbering (1., 2., -, *, etc.)
                    line = line.lstrip('0123456789.-*• ')
                    if line and len(line) > 10:  # Skip very short lines
                        recommendations.append(line)
            
            # Limit to 5 recommendations
            recommendations = recommendations[:5]
            
            # Fallback if LLM fails
            if not recommendations:
                recommendations = self._fallback_recommendations(risk_level)
            
            logger.info(f"Generated {len(recommendations)} recommendations")
            return recommendations
            
        except Exception as e:
            logger.error(f"LLM recommendation generation failed: {e}")
            return self._fallback_recommendations(risk_level)
    
    def _build_recommendations_prompt(
        self,
        state: AnalysisState,
        risk_level: RiskLevel
    ) -> str:
        """Build prompt for recommendation generation"""
        
        # Summarize the situation
        breaking = "Yes" if state.change_info.has_breaking_changes else "No"
        affected = state.dependency_info.total_affected_repos
        
        components_text = "\n".join([
            f"- {comp.name} ({comp.type})"
            for comp in state.change_info.changed_components[:5]
        ])
        
        # Convert Dependency objects to repo names
        services_text = ", ".join([
            dep.repo_name if isinstance(dep, object) and hasattr(dep, 'repo_name') else str(dep)
            for dep in state.dependency_info.reverse_dependencies[:5]
        ])
        if len(state.dependency_info.reverse_dependencies) > 5:
            services_text += f" and {len(state.dependency_info.reverse_dependencies) - 5} more"
        
        # Handle risk_level being either enum or string
        risk_text = risk_level.value.upper() if hasattr(risk_level, 'value') else str(risk_level).upper()
        
        prompt = f"""A code change is being deployed with the following characteristics:

PR: {state.pr_title}
Repository: {state.repo_owner}/{state.repo_name}
Risk Level: {risk_text}
Breaking Changes: {breaking}
Affected Repositories: {affected}

Changed Components:
{components_text}

Affected Services: {services_text or 'None'}

Provide 3-5 specific, actionable recommendations for safely deploying this change.
Consider:
- Deployment strategy
- Testing requirements
- Team coordination
- Risk mitigation
- Monitoring and rollback planning

Format as a simple list, one recommendation per line."""
        
        return prompt
    
    def _fallback_recommendations(self, risk_level: RiskLevel) -> List[str]:
        """Fallback recommendations if LLM fails"""
        
        if risk_level == RiskLevel.CRITICAL:
            return [
                "Require manual approval from 2+ senior engineers",
                "Deploy during maintenance window with customer notice",
                "Prepare detailed rollback plan and test it",
                "Set up real-time monitoring dashboard",
                "Have on-call engineers ready during deployment"
            ]
        elif risk_level == RiskLevel.HIGH:
            return [
                "Enable feature flag for gradual rollout",
                "Notify all affected teams before deployment",
                "Deploy during low-traffic window",
                "Run full integration test suite",
                "Monitor error rates closely for 2 hours post-deployment"
            ]
        elif risk_level == RiskLevel.MEDIUM:
            return [
                "Run integration tests with dependent services",
                "Notify affected teams via Slack",
                "Deploy with canary strategy (10%, 50%, 100%)",
                "Monitor key metrics for 30 minutes"
            ]
        else:  # LOW
            return [
                "Standard deployment process",
                "Run basic smoke tests",
                "Monitor for 15 minutes post-deployment"
            ]
    
    def _identify_failure_modes(self, state: AnalysisState) -> List[str]:
        """
        Identify potential failure modes.
        
        Args:
            state: Analysis state
        
        Returns:
            List of potential failure scenarios
        """
        failure_modes = []
        
        # Check for breaking changes
        if state.change_info.has_breaking_changes:
            failure_modes.append("Breaking changes may cause compatibility issues in dependent services")
        
        # Check for API changes
        from src.models.state import ComponentType
        api_changes = [
            comp for comp in state.change_info.changed_components
            if comp.type == ComponentType.API_ENDPOINT
        ]
        if api_changes:
            failure_modes.append("API changes may break client applications if not backward compatible")
        
        # Check for database changes
        db_changes = [
            comp for comp in state.change_info.changed_components
            if comp.type == ComponentType.DATABASE_SCHEMA
        ]
        if db_changes:
            failure_modes.append("Database schema changes may cause data inconsistency or query failures")
        
        # Check number of affected services
        if state.dependency_info.total_affected_repos > 5:
            failure_modes.append("High number of affected services increases coordination complexity")
        
        # If no specific failure modes, add generic one
        if not failure_modes:
            failure_modes.append("Standard deployment risks (network issues, config errors)")
        
        return failure_modes
    
    def _generate_summary(
        self,
        state: AnalysisState,
        impact_score: float,
        risk_level: RiskLevel
    ) -> str:
        """
        Generate human-readable impact summary.
        
        Args:
            state: Analysis state
            impact_score: Calculated impact score
            risk_level: Determined risk level
        
        Returns:
            Summary string
        """
        parts = []
        
        # Risk level
        parts.append(f"{risk_level.value.upper()} risk change")
        
        # Breaking changes
        if state.change_info.has_breaking_changes:
            parts.append("contains breaking changes")
        
        # Affected repos
        affected = state.dependency_info.total_affected_repos
        if affected > 0:
            parts.append(f"affects {affected} dependent {'repository' if affected == 1 else 'repositories'}")
        
        # Components
        comp_count = len(state.change_info.changed_components)
        parts.append(f"modifies {comp_count} {'component' if comp_count == 1 else 'components'}")
        
        return " | ".join(parts)


def create_impact_assessor(openai_key: str = None) -> ImpactAssessor:
    """
    Factory function to create an ImpactAssessor with initialized LLM client.
    
    Args:
        openai_key: OpenAI API key
    
    Returns:
        Initialized ImpactAssessor
    """
    llm_client = LLMClient(api_key=openai_key)
    return ImpactAssessor(llm_client)

