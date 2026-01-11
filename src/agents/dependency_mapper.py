"""
Dependency Mapper Agent

Discovers and maps dependencies across repositories:
- Direct dependencies (imports, package.json, requirements.txt)
- Runtime dependencies (API calls, shared databases)
- Reverse dependencies (who depends on this repo)
"""

import logging
import json
import os
import re
from typing import Dict, Any, List, Optional
from pathlib import Path

from src.models.state import (
    AnalysisState,
    DependencyInfo,
    Dependency,
    DependencyType,
)
from src.utils.github_client import GitHubClient
from src.utils.llm_client import LLMClient

logger = logging.getLogger(__name__)


class DependencyMapper:
    """
    Agent that discovers cross-repository dependencies.
    
    This agent:
    1. Analyzes changed files for import statements
    2. Queries mock dependency graph
    3. Uses LLM to infer implicit dependencies
    4. Finds reverse dependencies (who uses this repo)
    """
    
    def __init__(
        self,
        github_client: GitHubClient,
        llm_client: LLMClient,
        dependency_graph_path: Optional[str] = None
    ):
        """
        Initialize the Dependency Mapper agent.
        
        Args:
            github_client: GitHub API client
            llm_client: LLM client for inference
            dependency_graph_path: Path to mock dependency graph JSON
        """
        self.github = github_client
        self.llm = llm_client
        self.agent_name = "dependency_mapper"
        
        # Load mock dependency graph
        if dependency_graph_path is None:
            # Default path
            project_root = Path(__file__).parent.parent.parent
            dependency_graph_path = project_root / "data" / "mock_dependencies.json"
        
        self.dependency_graph = self._load_dependency_graph(dependency_graph_path)
    
    def _load_dependency_graph(self, path: Path) -> Dict[str, Any]:
        """Load mock dependency graph from JSON file"""
        try:
            if os.path.exists(path):
                with open(path, 'r') as f:
                    graph = json.load(f)
                logger.info(f"Loaded dependency graph with {len(graph.get('repositories', []))} repositories")
                return graph
            else:
                logger.warning(f"Dependency graph not found at {path}, using empty graph")
                return {"repositories": [], "dependency_graph": {}}
        except Exception as e:
            logger.error(f"Failed to load dependency graph: {e}")
            return {"repositories": [], "dependency_graph": {}}
    
    def analyze(self, state: AnalysisState) -> AnalysisState:
        """
        Main entry point for dependency analysis.
        
        Args:
            state: Current analysis state (should have change_info populated)
        
        Returns:
            Updated state with DependencyInfo populated
        """
        logger.info(f"Starting {self.agent_name} for {state.repo_owner}/{state.repo_name}")
        
        try:
            # Ensure we have change_info
            if state.change_info is None:
                raise ValueError("change_info must be populated before dependency mapping")
            
            # Step 1: Find direct dependencies from changed files
            direct_deps = self._find_direct_dependencies(state)
            
            # Step 2: Query dependency graph for reverse dependencies
            reverse_deps = self._find_reverse_dependencies(state)
            
            # Step 3: Use LLM to infer implicit dependencies
            inferred_deps = self._infer_dependencies_with_llm(state)
            
            # Step 4: Merge and deduplicate
            all_reverse_deps = self._merge_dependencies(reverse_deps, inferred_deps)
            
            # Step 5: Count affected repos
            total_affected = len(all_reverse_deps)
            
            # Populate DependencyInfo
            state.dependency_info = DependencyInfo(
                direct_dependencies=direct_deps,
                reverse_dependencies=all_reverse_deps,
                total_affected_repos=total_affected,
                dependency_graph=self.dependency_graph.get("dependency_graph", {})
            )
            
            # Mark agent as complete
            state.mark_agent_complete(self.agent_name)
            
            logger.info(
                f"{self.agent_name} complete: "
                f"{len(direct_deps)} direct, "
                f"{len(all_reverse_deps)} reverse dependencies"
            )
            
            return state
            
        except Exception as e:
            error_msg = f"{self.agent_name} failed: {str(e)}"
            logger.error(error_msg)
            state.add_error(error_msg)
            return state
    
    def _find_direct_dependencies(self, state: AnalysisState) -> List[Dependency]:
        """
        Find direct dependencies by analyzing changed files.
        
        Args:
            state: Analysis state with change_info
        
        Returns:
            List of direct dependencies
        """
        dependencies = []
        
        # Check for dependency file changes
        for file_change in state.change_info.changed_files:
            filename = file_change.file_path.lower()
            
            # Python dependencies
            if filename == "requirements.txt" or filename.endswith("requirements.txt"):
                deps = self._parse_requirements_txt(file_change.diff)
                dependencies.extend(deps)
            
            # JavaScript/TypeScript dependencies
            elif filename == "package.json":
                deps = self._parse_package_json(file_change.diff)
                dependencies.extend(deps)
            
            # Go dependencies
            elif filename == "go.mod":
                dependencies.append(Dependency(
                    repo_name="go-modules",
                    dependency_type=DependencyType.DIRECT,
                    confidence=0.9,
                    details="Go module dependencies updated"
                ))
            
            # Java dependencies
            elif filename == "pom.xml" or filename == "build.gradle":
                dependencies.append(Dependency(
                    repo_name="java-dependencies",
                    dependency_type=DependencyType.DIRECT,
                    confidence=0.9,
                    details="Java dependencies updated"
                ))
        
        logger.info(f"Found {len(dependencies)} direct dependencies")
        return dependencies
    
    def _parse_requirements_txt(self, diff: str) -> List[Dependency]:
        """Parse Python requirements.txt changes"""
        dependencies = []
        
        # Look for added lines (starting with +)
        for line in diff.split('\n'):
            if line.startswith('+') and not line.startswith('+++'):
                # Remove the + and whitespace
                package = line[1:].strip()
                if package and not package.startswith('#'):
                    # Extract package name (before ==, >=, etc.)
                    package_name = re.split(r'[=<>!]', package)[0].strip()
                    if package_name:
                        dependencies.append(Dependency(
                            repo_name=package_name,
                            dependency_type=DependencyType.DIRECT,
                            confidence=1.0,
                            details=f"Python package: {package}"
                        ))
        
        return dependencies
    
    def _parse_package_json(self, diff: str) -> List[Dependency]:
        """Parse package.json changes"""
        dependencies = []
        
        # Simple heuristic: look for npm package patterns in added lines
        for line in diff.split('\n'):
            if line.startswith('+') and ('"dependencies"' in line or '"devDependencies"' in line or '"@' in line):
                # Try to extract package name
                match = re.search(r'"([@\w-]+)":', line)
                if match:
                    package_name = match.group(1)
                    dependencies.append(Dependency(
                        repo_name=package_name,
                        dependency_type=DependencyType.DIRECT,
                        confidence=1.0,
                        details=f"npm package: {package_name}"
                    ))
        
        return dependencies
    
    def _find_reverse_dependencies(self, state: AnalysisState) -> List[Dependency]:
        """
        Find reverse dependencies from the dependency graph.
        
        Args:
            state: Analysis state
        
        Returns:
            List of repositories that depend on this one
        """
        repo_name = state.repo_name
        reverse_deps = []
        
        # Query the dependency graph
        graph = self.dependency_graph.get("dependency_graph", {})
        
        if repo_name in graph:
            used_by = graph[repo_name].get("used_by", [])
            
            for dependent_repo in used_by:
                # Find details about this repository
                repo_info = self._get_repo_info(dependent_repo)
                
                reverse_deps.append(Dependency(
                    repo_name=dependent_repo,
                    dependency_type=DependencyType.RUNTIME,
                    confidence=1.0,
                    details=repo_info.get("description", ""),
                    affected_components=self._find_affected_components(
                        dependent_repo,
                        state
                    )
                ))
        
        logger.info(f"Found {len(reverse_deps)} reverse dependencies from graph")
        return reverse_deps
    
    def _get_repo_info(self, repo_name: str) -> Dict[str, Any]:
        """Get repository information from dependency graph"""
        repos = self.dependency_graph.get("repositories", [])
        for repo in repos:
            if repo["name"] == repo_name:
                return repo
        return {}
    
    def _find_affected_components(
        self,
        dependent_repo: str,
        state: AnalysisState
    ) -> List[str]:
        """
        Find which components in the dependent repo are affected.
        
        Args:
            dependent_repo: Name of the dependent repository
            state: Analysis state
        
        Returns:
            List of affected component names
        """
        affected = []
        
        # Get repo info
        repo_info = self._get_repo_info(dependent_repo)
        dependencies = repo_info.get("depends_on", [])
        
        # Find dependency on current repo
        for dep in dependencies:
            if dep.get("repo") == state.repo_name:
                # Get what this repo uses
                uses = dep.get("uses", [])
                
                # Check if any changed components match what this repo uses
                for component in state.change_info.changed_components:
                    # Simple matching: if component name appears in uses list
                    for used_item in uses:
                        if component.name in used_item or used_item in component.name:
                            affected.append(used_item)
                
                # If no specific matches, return general affected items
                if not affected and uses:
                    affected = uses[:3]  # First 3 items
        
        return affected
    
    def _infer_dependencies_with_llm(self, state: AnalysisState) -> List[Dependency]:
        """
        Use LLM to infer implicit dependencies.
        
        Args:
            state: Analysis state
        
        Returns:
            List of inferred dependencies
        """
        logger.info("Inferring dependencies with LLM...")
        
        try:
            # Build prompt with change information
            prompt = self._build_dependency_inference_prompt(state)
            
            response = self.llm.simple_prompt(
                prompt,
                system_message=(
                    "You are an expert in software architecture and dependency analysis. "
                    "Identify potential cross-repository dependencies based on code changes. "
                    "Respond in valid JSON format only."
                )
            )
            
            # Parse LLM response
            inferred = self._parse_llm_dependency_response(response)
            
            logger.info(f"LLM inferred {len(inferred)} potential dependencies")
            return inferred
            
        except Exception as e:
            logger.error(f"LLM dependency inference failed: {e}")
            return []
    
    def _build_dependency_inference_prompt(self, state: AnalysisState) -> str:
        """Build prompt for LLM dependency inference"""
        
        # Summarize changes
        components_text = "\n".join([
            f"- {comp.type}: {comp.name} ({'breaking' if comp.is_breaking else 'non-breaking'})"
            for comp in state.change_info.changed_components[:5]
        ])
        
        # Get known repos from graph
        known_repos = [r["name"] for r in self.dependency_graph.get("repositories", [])]
        repos_text = ", ".join(known_repos)
        
        prompt = f"""Analyze this code change and identify which repositories might be affected.

Repository: {state.repo_owner}/{state.repo_name}
PR: {state.pr_title}

Changed Components:
{components_text}

Known Repositories in the system:
{repos_text}

Based on the changes, which repositories are likely to be affected?
Consider:
1. API consumers (frontends, mobile apps)
2. Services that share data models
3. Services that call these APIs
4. Shared libraries or utilities

Return a JSON array:
[
  {{
    "repo_name": "repository-name",
    "confidence": 0.0-1.0,
    "reason": "why this repo might be affected"
  }}
]

Return ONLY valid JSON, no other text. If no dependencies detected, return []."""
        
        return prompt
    
    def _parse_llm_dependency_response(self, response: str) -> List[Dependency]:
        """Parse LLM response into Dependency objects"""
        try:
            # Extract JSON
            json_start = response.find("[")
            json_end = response.rfind("]") + 1
            
            if json_start == -1 or json_end == 0:
                return []
            
            json_str = response[json_start:json_end]
            deps_data = json.loads(json_str)
            
            dependencies = []
            for dep_data in deps_data:
                try:
                    dep = Dependency(
                        repo_name=dep_data["repo_name"],
                        dependency_type=DependencyType.INDIRECT,
                        confidence=dep_data.get("confidence", 0.5),
                        details=dep_data.get("reason", "")
                    )
                    dependencies.append(dep)
                except Exception as e:
                    logger.warning(f"Failed to parse dependency: {e}")
                    continue
            
            return dependencies
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON from LLM: {e}")
            return []
    
    def _merge_dependencies(
        self,
        deps1: List[Dependency],
        deps2: List[Dependency]
    ) -> List[Dependency]:
        """
        Merge two lists of dependencies, removing duplicates.
        Keep higher confidence when duplicates exist.
        
        Args:
            deps1: First list of dependencies
            deps2: Second list of dependencies
        
        Returns:
            Merged list with no duplicates
        """
        # Use dict to track by repo_name
        merged = {}
        
        for dep in deps1 + deps2:
            if dep.repo_name not in merged:
                merged[dep.repo_name] = dep
            else:
                # Keep the one with higher confidence
                if dep.confidence > merged[dep.repo_name].confidence:
                    merged[dep.repo_name] = dep
        
        return list(merged.values())


def create_dependency_mapper(
    github_token: str = None,
    openai_key: str = None,
    dependency_graph_path: str = None
) -> DependencyMapper:
    """
    Factory function to create a DependencyMapper with initialized clients.
    
    Args:
        github_token: GitHub API token
        openai_key: OpenAI API key
        dependency_graph_path: Path to dependency graph JSON
    
    Returns:
        Initialized DependencyMapper
    """
    github_client = GitHubClient(access_token=github_token)
    llm_client = LLMClient(api_key=openai_key)
    
    return DependencyMapper(github_client, llm_client, dependency_graph_path)

