"""
LangGraph Workflow for Multi-Repository Impact Analysis

This module orchestrates the three analysis agents:
1. Change Analyzer - Understands what changed
2. Dependency Mapper - Finds affected repositories
3. Impact Assessor - Calculates risk and generates recommendations
"""

import logging
from typing import Dict, Any
from datetime import datetime

from langgraph.graph import StateGraph, END
from src.models.state import AnalysisState, create_initial_state
from src.agents.change_analyzer import ChangeAnalyzer
from src.agents.dependency_mapper import DependencyMapper
from src.agents.impact_assessor import ImpactAssessor

logger = logging.getLogger(__name__)


class AnalysisWorkflow:
    """
    Orchestrates the multi-repo impact analysis workflow using LangGraph.
    
    The workflow connects three agents in sequence:
    PR URL → Change Analyzer → Dependency Mapper → Impact Assessor → Report
    """
    
    def __init__(
        self,
        change_analyzer: ChangeAnalyzer,
        dependency_mapper: DependencyMapper,
        impact_assessor: ImpactAssessor
    ):
        """
        Initialize the workflow with agent instances.
        
        Args:
            change_analyzer: Change analysis agent
            dependency_mapper: Dependency mapping agent
            impact_assessor: Impact assessment agent
        """
        self.change_analyzer = change_analyzer
        self.dependency_mapper = dependency_mapper
        self.impact_assessor = impact_assessor
        
        # Build the LangGraph workflow
        self.workflow = self._build_workflow()
        self.app = self.workflow.compile()
    
    def _build_workflow(self) -> StateGraph:
        """
        Build the LangGraph state graph.
        
        Returns:
            Compiled StateGraph
        """
        # Create state graph
        workflow = StateGraph(AnalysisState)
        
        # Add agent nodes
        workflow.add_node("change_analyzer", self._run_change_analyzer)
        workflow.add_node("dependency_mapper", self._run_dependency_mapper)
        workflow.add_node("impact_assessor", self._run_impact_assessor)
        
        # Define edges (sequential flow)
        workflow.add_edge("change_analyzer", "dependency_mapper")
        workflow.add_edge("dependency_mapper", "impact_assessor")
        workflow.add_edge("impact_assessor", END)
        
        # Set entry point
        workflow.set_entry_point("change_analyzer")
        
        logger.info("LangGraph workflow built successfully")
        return workflow
    
    def _run_change_analyzer(self, state: AnalysisState) -> AnalysisState:
        """
        Wrapper for Change Analyzer agent.
        
        Args:
            state: Current analysis state
        
        Returns:
            Updated state
        """
        logger.info("=" * 60)
        logger.info("Running Change Analyzer Agent")
        logger.info("=" * 60)
        
        try:
            result = self.change_analyzer.analyze(state)
            
            if result.change_info:
                logger.info(f"✓ Change analysis complete: {len(result.change_info.changed_components)} components identified")
            else:
                logger.warning("⚠ Change analysis returned no results")
            
            return result
        except Exception as e:
            logger.error(f"✗ Change analyzer failed: {e}")
            state.add_error(f"Change analyzer error: {e}")
            return state
    
    def _run_dependency_mapper(self, state: AnalysisState) -> AnalysisState:
        """
        Wrapper for Dependency Mapper agent.
        
        Args:
            state: Current analysis state
        
        Returns:
            Updated state
        """
        logger.info("=" * 60)
        logger.info("Running Dependency Mapper Agent")
        logger.info("=" * 60)
        
        try:
            result = self.dependency_mapper.analyze(state)
            
            if result.dependency_info:
                logger.info(
                    f"✓ Dependency mapping complete: "
                    f"{result.dependency_info.total_affected_repos} affected repositories"
                )
            else:
                logger.warning("⚠ Dependency mapping returned no results")
            
            return result
        except Exception as e:
            logger.error(f"✗ Dependency mapper failed: {e}")
            state.add_error(f"Dependency mapper error: {e}")
            return state
    
    def _run_impact_assessor(self, state: AnalysisState) -> AnalysisState:
        """
        Wrapper for Impact Assessor agent.
        
        Args:
            state: Current analysis state
        
        Returns:
            Updated state
        """
        logger.info("=" * 60)
        logger.info("Running Impact Assessor Agent")
        logger.info("=" * 60)
        
        try:
            result = self.impact_assessor.analyze(state)
            
            if result.impact_assessment:
                # Handle risk_level being either enum or string
                risk = (result.impact_assessment.risk_level.value 
                       if hasattr(result.impact_assessment.risk_level, 'value') 
                       else str(result.impact_assessment.risk_level))
                logger.info(
                    f"✓ Impact assessment complete: "
                    f"risk={risk}, "
                    f"score={result.impact_assessment.impact_score:.1f}"
                )
            else:
                logger.warning("⚠ Impact assessment returned no results")
            
            return result
        except Exception as e:
            logger.error(f"✗ Impact assessor failed: {e}")
            state.add_error(f"Impact assessor error: {e}")
            return state
    
    def run(self, pr_url: str) -> AnalysisState:
        """
        Run the complete analysis workflow.
        
        Args:
            pr_url: GitHub PR URL to analyze
        
        Returns:
            Final AnalysisState with all results
        """
        logger.info("="*60)
        logger.info("Starting Multi-Repository Impact Analysis")
        logger.info(f"PR URL: {pr_url}")
        logger.info("="*60)
        
        # Create initial state
        initial_state = create_initial_state(pr_url)
        
        try:
            # Run the workflow (LangGraph returns dict)
            result = self.app.invoke(initial_state)
            
            # Convert dict back to AnalysisState if needed
            if isinstance(result, dict):
                try:
                    final_state = AnalysisState(**result)
                except Exception as conv_error:
                    logger.error(f"Failed to convert result dict to AnalysisState: {conv_error}")
                    import traceback
                    traceback.print_exc()
                    # Return the result as-is and hope it works
                    final_state = result if hasattr(result, 'completed_at') else initial_state
                    final_state.add_error(f"State conversion error: {conv_error}")
            else:
                final_state = result
            
            # Mark completion time
            if hasattr(final_state, 'completed_at'):
                final_state.completed_at = datetime.now()
            
            # Log summary
            self._log_summary(final_state)
            
            return final_state
            
        except Exception as e:
            logger.error(f"Workflow execution failed: {e}")
            import traceback
            traceback.print_exc()
            initial_state.add_error(f"Workflow error: {e}")
            initial_state.completed_at = datetime.now()
            return initial_state
    
    def _log_summary(self, state: AnalysisState):
        """Log workflow execution summary"""
        logger.info("="*60)
        logger.info("Analysis Complete")
        logger.info("="*60)
        
        # Duration
        if state.started_at and state.completed_at:
            duration = (state.completed_at - state.started_at).total_seconds()
            logger.info(f"Duration: {duration:.2f} seconds")
        
        # Agents completed
        logger.info(f"Agents completed: {', '.join(state.agents_completed)}")
        
        # Errors
        if state.errors:
            logger.warning(f"Errors encountered: {len(state.errors)}")
            for error in state.errors:
                logger.warning(f"  - {error}")
        
        # Results summary
        if state.is_complete():
            logger.info("\n📊 Results:")
            logger.info(f"  - Changed components: {len(state.change_info.changed_components)}")
            logger.info(f"  - Breaking changes: {state.change_info.has_breaking_changes}")
            logger.info(f"  - Affected repositories: {state.dependency_info.total_affected_repos}")
            logger.info(f"  - Impact score: {state.impact_assessment.impact_score:.1f}/10")
            # Handle risk_level being either enum or string
            risk = (state.impact_assessment.risk_level.value 
                   if hasattr(state.impact_assessment.risk_level, 'value') 
                   else str(state.impact_assessment.risk_level))
            logger.info(f"  - Risk level: {risk.upper()}")
        else:
            logger.warning("⚠ Analysis incomplete - some agents failed")
        
        logger.info("="*60)


def create_workflow(
    change_analyzer: ChangeAnalyzer,
    dependency_mapper: DependencyMapper,
    impact_assessor: ImpactAssessor
) -> AnalysisWorkflow:
    """
    Factory function to create an AnalysisWorkflow.
    
    Args:
        change_analyzer: Initialized ChangeAnalyzer
        dependency_mapper: Initialized DependencyMapper
        impact_assessor: Initialized ImpactAssessor
    
    Returns:
        Configured AnalysisWorkflow
    """
    return AnalysisWorkflow(change_analyzer, dependency_mapper, impact_assessor)


# Convenience function for quick workflow creation
def create_workflow_from_clients(
    github_token: str = None,
    llm_api_key: str = None,
    dependency_graph_path: str = None
) -> AnalysisWorkflow:
    """
    Create a complete workflow with all agents initialized.
    
    Args:
        github_token: GitHub API token
        llm_api_key: LLM API key (Groq or OpenAI). If None, auto-detects from env vars
        dependency_graph_path: Path to dependency graph JSON
    
    Returns:
        Ready-to-use AnalysisWorkflow
    """
    from src.agents.change_analyzer import create_change_analyzer
    from src.agents.dependency_mapper import create_dependency_mapper
    from src.agents.impact_assessor import create_impact_assessor
    
    # Create agents (pass None to let LLMClient auto-detect provider)
    change_analyzer = create_change_analyzer(github_token, llm_api_key)
    dependency_mapper = create_dependency_mapper(github_token, llm_api_key, dependency_graph_path)
    impact_assessor = create_impact_assessor(llm_api_key)
    
    # Create workflow
    return create_workflow(change_analyzer, dependency_mapper, impact_assessor)


# Simple interface for running analysis
def analyze_pr(pr_url: str, github_token: str = None, llm_api_key: str = None) -> AnalysisState:
    """
    Simple one-line interface to analyze a PR.
    
    Example:
        >>> from src.workflows.analysis_workflow import analyze_pr
        >>> state = analyze_pr("https://github.com/owner/repo/pull/123")
        >>> print(state.impact_assessment.risk_level)
        >>> report = state.to_report()
    
    Args:
        pr_url: GitHub PR URL
        github_token: GitHub API token (optional, reads from env)
        llm_api_key: LLM API key for Groq or OpenAI (optional, auto-detects from env)
    
    Returns:
        Final AnalysisState with all results
    """
    workflow = create_workflow_from_clients(github_token, llm_api_key)
    return workflow.run(pr_url)

