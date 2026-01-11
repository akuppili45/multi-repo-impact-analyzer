"""
Change Analyzer Agent

Analyzes code changes in a PR to identify:
- What changed (files, functions, APIs, schemas)
- Type of change (feature, bugfix, breaking, etc.)
- Breaking vs non-breaking changes
- Risk indicators
"""

import logging
import json
from typing import Dict, Any, List
from src.models.state import (
    AnalysisState,
    ChangeInfo,
    ChangedComponent,
    FileChange,
    ChangeType,
    ComponentType,
)
from src.utils.github_client import GitHubClient
from src.utils.llm_client import LLMClient

logger = logging.getLogger(__name__)


class ChangeAnalyzer:
    """
    Agent that analyzes code changes in a PR using LLM.
    
    This is the first agent in the workflow that:
    1. Fetches PR data from GitHub
    2. Analyzes diffs to understand changes
    3. Classifies change types
    4. Identifies breaking changes
    """
    
    def __init__(self, github_client: GitHubClient, llm_client: LLMClient):
        """
        Initialize the Change Analyzer agent.
        
        Args:
            github_client: GitHub API client
            llm_client: LLM client for code analysis
        """
        self.github = github_client
        self.llm = llm_client
        self.agent_name = "change_analyzer"
    
    def analyze(self, state: AnalysisState) -> AnalysisState:
        """
        Main entry point for change analysis.
        
        Args:
            state: Current analysis state
        
        Returns:
            Updated state with ChangeInfo populated
        """
        logger.info(f"Starting {self.agent_name} for PR: {state.pr_url}")
        
        try:
            # Step 1: Fetch PR data from GitHub
            pr_metadata = self.github.get_pr_metadata(state.pr_url)
            pr_files = self.github.get_pr_files(state.pr_url)
            
            # Update state with PR metadata
            state.pr_number = pr_metadata["pr_number"]
            state.repo_owner = pr_metadata["repo_owner"]
            state.repo_name = pr_metadata["repo_name"]
            state.pr_title = pr_metadata["pr_title"]
            state.pr_description = pr_metadata["pr_description"]
            state.pr_author = pr_metadata["pr_author"]
            state.raw_pr_data = pr_metadata
            state.raw_files_data = pr_files
            
            # Step 2: Parse file changes
            file_changes = self._parse_file_changes(pr_files)
            
            # Step 3: Analyze changes with LLM
            changed_components = self._analyze_components(pr_files, pr_metadata)
            
            # Step 4: Classify change types
            change_types = self._classify_changes(changed_components, pr_metadata)
            
            # Step 5: Check for breaking changes
            has_breaking = any(comp.is_breaking for comp in changed_components)
            
            # Step 6: Generate summary
            summary = self._generate_summary(changed_components, change_types, pr_metadata)
            
            # Populate ChangeInfo
            state.change_info = ChangeInfo(
                changed_files=file_changes,
                changed_components=changed_components,
                change_types=change_types,
                has_breaking_changes=has_breaking,
                summary=summary
            )
            
            # Mark agent as complete
            state.mark_agent_complete(self.agent_name)
            
            logger.info(
                f"{self.agent_name} complete: "
                f"{len(changed_components)} components, "
                f"breaking={has_breaking}"
            )
            
            return state
            
        except Exception as e:
            error_msg = f"{self.agent_name} failed: {str(e)}"
            logger.error(error_msg)
            state.add_error(error_msg)
            return state
    
    def _parse_file_changes(self, pr_files: List[Dict[str, Any]]) -> List[FileChange]:
        """
        Parse file changes from GitHub PR files data.
        
        Args:
            pr_files: List of file change dictionaries from GitHub
        
        Returns:
            List of FileChange objects
        """
        file_changes = []
        
        for file in pr_files:
            # Determine language from file extension
            filename = file["filename"]
            language = self._detect_language(filename)
            
            file_change = FileChange(
                file_path=filename,
                additions=file["additions"],
                deletions=file["deletions"],
                diff=file.get("patch", ""),
                language=language
            )
            file_changes.append(file_change)
        
        logger.info(f"Parsed {len(file_changes)} file changes")
        return file_changes
    
    def _detect_language(self, filename: str) -> str:
        """Detect programming language from filename"""
        extension_map = {
            ".py": "python",
            ".js": "javascript",
            ".ts": "typescript",
            ".jsx": "javascript",
            ".tsx": "typescript",
            ".java": "java",
            ".go": "go",
            ".rs": "rust",
            ".rb": "ruby",
            ".php": "php",
            ".c": "c",
            ".cpp": "cpp",
            ".h": "c",
            ".hpp": "cpp",
            ".sql": "sql",
            ".md": "markdown",
            ".json": "json",
            ".yaml": "yaml",
            ".yml": "yaml",
            ".xml": "xml",
            ".html": "html",
            ".css": "css",
        }
        
        for ext, lang in extension_map.items():
            if filename.endswith(ext):
                return lang
        
        return "unknown"
    
    def _analyze_components(
        self,
        pr_files: List[Dict[str, Any]],
        pr_metadata: Dict[str, Any]
    ) -> List[ChangedComponent]:
        """
        Use LLM to analyze changed components in the PR.
        
        Args:
            pr_files: List of changed files
            pr_metadata: PR metadata
        
        Returns:
            List of ChangedComponent objects
        """
        logger.info("Analyzing components with LLM...")
        
        # Prepare context for LLM
        files_summary = []
        for file in pr_files[:10]:  # Limit to first 10 files to avoid token limits
            files_summary.append({
                "file": file["filename"],
                "status": file["status"],
                "changes": f"+{file['additions']} -{file['deletions']}",
                "diff": file.get("patch", "")[:500]  # First 500 chars of diff
            })
        
        prompt = self._build_component_analysis_prompt(
            pr_metadata["pr_title"],
            pr_metadata["pr_description"],
            files_summary
        )
        
        try:
            response = self.llm.simple_prompt(
                prompt,
                system_message=(
                    "You are an expert code reviewer analyzing pull requests. "
                    "Provide analysis in valid JSON format only, no additional text."
                )
            )
            
            # Parse LLM response
            components = self._parse_llm_response(response, pr_files)
            
            logger.info(f"LLM identified {len(components)} changed components")
            return components
            
        except Exception as e:
            logger.error(f"LLM analysis failed: {e}")
            # Fallback to basic parsing
            return self._fallback_component_detection(pr_files)
    
    def _build_component_analysis_prompt(
        self,
        pr_title: str,
        pr_description: str,
        files_summary: List[Dict[str, Any]]
    ) -> str:
        """Build prompt for LLM component analysis"""
        
        files_text = "\n\n".join([
            f"File: {f['file']} ({f['status']}, {f['changes']})\n"
            f"Diff preview:\n{f['diff']}"
            for f in files_summary
        ])
        
        prompt = f"""Analyze this pull request and identify the main components that changed.

PR Title: {pr_title}
PR Description: {pr_description or 'No description provided'}

Changed Files:
{files_text}

Return a JSON array of changed components with this structure:
[
  {{
    "type": "api_endpoint|function|class|database_schema|config|dependency|other",
    "name": "component name",
    "file_path": "path/to/file",
    "is_breaking": true/false,
    "description": "brief description of what changed"
  }}
]

Focus on:
1. API endpoints (REST, GraphQL)
2. Public functions/methods
3. Database schema changes
4. Configuration changes
5. Dependency updates

Mark as breaking if:
- API signature changed
- Required fields added
- Public interface modified
- Backward incompatible changes

Return ONLY valid JSON, no other text."""
        
        return prompt
    
    def _parse_llm_response(
        self,
        response: str,
        pr_files: List[Dict[str, Any]]
    ) -> List[ChangedComponent]:
        """
        Parse LLM response into ChangedComponent objects.
        
        Args:
            response: LLM response text
            pr_files: Original PR files for validation
        
        Returns:
            List of ChangedComponent objects
        """
        try:
            # Extract JSON from response (LLM might add extra text)
            json_start = response.find("[")
            json_end = response.rfind("]") + 1
            
            if json_start == -1 or json_end == 0:
                logger.warning("No JSON array found in LLM response")
                return []
            
            json_str = response[json_start:json_end]
            components_data = json.loads(json_str)
            
            components = []
            for comp_data in components_data:
                try:
                    component = ChangedComponent(
                        type=ComponentType(comp_data.get("type", "other")),
                        name=comp_data["name"],
                        file_path=comp_data.get("file_path", ""),
                        is_breaking=comp_data.get("is_breaking", False),
                        description=comp_data.get("description", ""),
                        details=comp_data.get("details")
                    )
                    components.append(component)
                except Exception as e:
                    logger.warning(f"Failed to parse component: {e}")
                    continue
            
            return components
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON from LLM: {e}")
            return []
    
    def _fallback_component_detection(
        self,
        pr_files: List[Dict[str, Any]]
    ) -> List[ChangedComponent]:
        """
        Fallback component detection without LLM.
        Uses simple heuristics based on file patterns.
        
        Args:
            pr_files: List of changed files
        
        Returns:
            List of ChangedComponent objects
        """
        logger.info("Using fallback component detection")
        
        components = []
        
        for file in pr_files:
            filename = file["filename"]
            
            # Detect component type from filename patterns
            if "api" in filename.lower() or "endpoint" in filename.lower():
                comp_type = ComponentType.API_ENDPOINT
            elif "schema" in filename.lower() or "migration" in filename.lower():
                comp_type = ComponentType.DATABASE_SCHEMA
            elif "config" in filename.lower() or filename.endswith(".json") or filename.endswith(".yaml"):
                comp_type = ComponentType.CONFIG
            elif "requirements.txt" in filename or "package.json" in filename:
                comp_type = ComponentType.DEPENDENCY
            else:
                comp_type = ComponentType.OTHER
            
            component = ChangedComponent(
                type=comp_type,
                name=filename.split("/")[-1],  # Just the filename
                file_path=filename,
                is_breaking=False,  # Conservative: assume non-breaking
                description=f"{file['status']} ({file['additions']} additions, {file['deletions']} deletions)"
            )
            components.append(component)
        
        return components
    
    def _classify_changes(
        self,
        components: List[ChangedComponent],
        pr_metadata: Dict[str, Any]
    ) -> List[ChangeType]:
        """
        Classify the types of changes in the PR.
        
        Args:
            components: List of changed components
            pr_metadata: PR metadata
        
        Returns:
            List of ChangeType enums
        """
        change_types = set()
        
        # Check PR title/description for keywords
        text = (pr_metadata["pr_title"] + " " + pr_metadata["pr_description"]).lower()
        
        if any(word in text for word in ["fix", "bug", "patch"]):
            change_types.add(ChangeType.BUGFIX)
        
        if any(word in text for word in ["feat", "feature", "add", "new"]):
            change_types.add(ChangeType.FEATURE)
        
        if any(word in text for word in ["refactor", "cleanup", "reorganize"]):
            change_types.add(ChangeType.REFACTOR)
        
        if any(word in text for word in ["docs", "documentation", "readme"]):
            change_types.add(ChangeType.DOCUMENTATION)
        
        if any(word in text for word in ["ci", "cd", "deploy", "infra"]):
            change_types.add(ChangeType.INFRASTRUCTURE)
        
        # Check for breaking changes
        if any(comp.is_breaking for comp in components):
            change_types.add(ChangeType.BREAKING)
        
        # Default to unknown if nothing detected
        if not change_types:
            change_types.add(ChangeType.UNKNOWN)
        
        return list(change_types)
    
    def _generate_summary(
        self,
        components: List[ChangedComponent],
        change_types: List[ChangeType],
        pr_metadata: Dict[str, Any]
    ) -> str:
        """
        Generate human-readable summary of changes.
        
        Args:
            components: Changed components
            change_types: Types of changes
            pr_metadata: PR metadata
        
        Returns:
            Summary string
        """
        parts = []
        
        # Change types
        type_str = ", ".join([ct.value for ct in change_types])
        parts.append(f"Change types: {type_str}")
        
        # Components summary
        parts.append(f"Modified {len(components)} components")
        
        # Breaking changes
        breaking_count = sum(1 for c in components if c.is_breaking)
        if breaking_count > 0:
            parts.append(f"⚠️  {breaking_count} breaking changes detected")
        
        # File stats
        additions = pr_metadata.get("additions", 0)
        deletions = pr_metadata.get("deletions", 0)
        parts.append(f"+{additions} -{deletions} lines")
        
        return " | ".join(parts)


def create_change_analyzer(
    github_token: str = None,
    openai_key: str = None
) -> ChangeAnalyzer:
    """
    Factory function to create a ChangeAnalyzer with initialized clients.
    
    Args:
        github_token: GitHub API token
        openai_key: OpenAI API key
    
    Returns:
        Initialized ChangeAnalyzer
    """
    github_client = GitHubClient(access_token=github_token)
    llm_client = LLMClient(api_key=openai_key)
    
    return ChangeAnalyzer(github_client, llm_client)

