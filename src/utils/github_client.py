"""
GitHub API client for fetching PR data and repository information.
"""

import re
import os
from typing import Optional, Dict, Any, List, Tuple
from github import Github, GithubException, Auth
from github.PullRequest import PullRequest
from github.Repository import Repository
import logging

logger = logging.getLogger(__name__)


class GitHubClientError(Exception):
    """Custom exception for GitHub client errors"""
    pass


class GitHubClient:
    """
    Wrapper for GitHub API operations.
    Handles authentication, rate limiting, and data fetching.
    """
    
    def __init__(self, access_token: Optional[str] = None):
        """
        Initialize GitHub client.
        
        Args:
            access_token: GitHub personal access token. If None, reads from GITHUB_TOKEN env var.
        """
        token = access_token or os.getenv("GITHUB_TOKEN")
        
        if token:
            auth = Auth.Token(token)
            self.client = Github(auth=auth)
            logger.info("GitHub client initialized with authentication")
        else:
            self.client = Github()
            logger.warning("GitHub client initialized without authentication (rate limits apply)")
        
        self._check_rate_limit()
    
    def _check_rate_limit(self):
        """Check and log current rate limit status"""
        try:
            rate_limit = self.client.get_rate_limit()
            core = rate_limit.core
            logger.info(f"GitHub API rate limit: {core.remaining}/{core.limit} remaining")
            
            if core.remaining < 100:
                logger.warning(f"Low rate limit! Only {core.remaining} requests remaining")
        except Exception as e:
            logger.error(f"Failed to check rate limit: {e}")
    
    @staticmethod
    def parse_pr_url(pr_url: str) -> Tuple[str, str, int]:
        """
        Parse GitHub PR URL to extract owner, repo, and PR number.
        
        Args:
            pr_url: GitHub PR URL (e.g., https://github.com/owner/repo/pull/123)
        
        Returns:
            Tuple of (owner, repo, pr_number)
        
        Raises:
            GitHubClientError: If URL format is invalid
        """
        # Pattern: https://github.com/owner/repo/pull/123
        pattern = r"https?://github\.com/([^/]+)/([^/]+)/pull/(\d+)"
        match = re.match(pattern, pr_url)
        
        if not match:
            raise GitHubClientError(f"Invalid GitHub PR URL: {pr_url}")
        
        owner, repo, pr_number = match.groups()
        return owner, repo, int(pr_number)
    
    def get_repository(self, owner: str, repo: str) -> Repository:
        """
        Get repository object.
        
        Args:
            owner: Repository owner
            repo: Repository name
        
        Returns:
            Repository object
        """
        try:
            return self.client.get_repo(f"{owner}/{repo}")
        except GithubException as e:
            if e.status == 404:
                raise GitHubClientError(f"Repository not found: {owner}/{repo}")
            elif e.status == 403:
                raise GitHubClientError("Access denied. Check your GitHub token permissions.")
            else:
                raise GitHubClientError(f"GitHub API error: {e.data.get('message', str(e))}")
    
    def get_pull_request(self, owner: str, repo: str, pr_number: int) -> PullRequest:
        """
        Get pull request object.
        
        Args:
            owner: Repository owner
            repo: Repository name
            pr_number: PR number
        
        Returns:
            PullRequest object
        """
        try:
            repository = self.get_repository(owner, repo)
            return repository.get_pull(pr_number)
        except GithubException as e:
            if e.status == 404:
                raise GitHubClientError(f"Pull request not found: {owner}/{repo}#{pr_number}")
            else:
                raise GitHubClientError(f"Failed to fetch PR: {e.data.get('message', str(e))}")
    
    def get_pr_metadata(self, pr_url: str) -> Dict[str, Any]:
        """
        Get PR metadata including title, description, author, etc.
        
        Args:
            pr_url: GitHub PR URL
        
        Returns:
            Dictionary with PR metadata
        """
        owner, repo, pr_number = self.parse_pr_url(pr_url)
        pr = self.get_pull_request(owner, repo, pr_number)
        
        metadata = {
            "pr_url": pr_url,
            "pr_number": pr_number,
            "repo_owner": owner,
            "repo_name": repo,
            "pr_title": pr.title,
            "pr_description": pr.body or "",
            "pr_author": pr.user.login if pr.user else "unknown",
            "pr_state": pr.state,
            "pr_created_at": pr.created_at.isoformat() if pr.created_at else None,
            "pr_updated_at": pr.updated_at.isoformat() if pr.updated_at else None,
            "base_branch": pr.base.ref,
            "head_branch": pr.head.ref,
            "additions": pr.additions,
            "deletions": pr.deletions,
            "changed_files_count": pr.changed_files,
            "commits_count": pr.commits,
            "is_draft": pr.draft,
            "is_merged": pr.merged,
            "mergeable": pr.mergeable,
        }
        
        logger.info(f"Fetched metadata for PR #{pr_number}: {pr.title}")
        return metadata
    
    def get_pr_files(self, pr_url: str) -> List[Dict[str, Any]]:
        """
        Get list of changed files in the PR with their diffs.
        
        Args:
            pr_url: GitHub PR URL
        
        Returns:
            List of file change dictionaries
        """
        owner, repo, pr_number = self.parse_pr_url(pr_url)
        pr = self.get_pull_request(owner, repo, pr_number)
        
        files = []
        for file in pr.get_files():
            file_data = {
                "filename": file.filename,
                "status": file.status,  # added, removed, modified, renamed
                "additions": file.additions,
                "deletions": file.deletions,
                "changes": file.changes,
                "patch": file.patch if hasattr(file, 'patch') else None,
                "blob_url": file.blob_url,
                "raw_url": file.raw_url,
                "previous_filename": file.previous_filename if file.status == "renamed" else None,
            }
            files.append(file_data)
        
        logger.info(f"Fetched {len(files)} changed files for PR #{pr_number}")
        return files
    
    def get_pr_diff(self, pr_url: str) -> str:
        """
        Get the complete diff for the PR.
        
        Args:
            pr_url: GitHub PR URL
        
        Returns:
            Complete diff as string
        """
        owner, repo, pr_number = self.parse_pr_url(pr_url)
        pr = self.get_pull_request(owner, repo, pr_number)
        
        # Combine all file patches into one diff
        files = pr.get_files()
        diff_parts = []
        
        for file in files:
            if hasattr(file, 'patch') and file.patch:
                diff_parts.append(f"--- a/{file.filename}")
                diff_parts.append(f"+++ b/{file.filename}")
                diff_parts.append(file.patch)
                diff_parts.append("")  # Empty line between files
        
        full_diff = "\n".join(diff_parts)
        logger.info(f"Generated diff for PR #{pr_number} ({len(full_diff)} characters)")
        
        return full_diff
    
    def get_file_content(self, owner: str, repo: str, file_path: str, ref: str = "main") -> str:
        """
        Get content of a specific file from a repository.
        
        Args:
            owner: Repository owner
            repo: Repository name
            file_path: Path to file in repo
            ref: Git ref (branch, tag, commit SHA)
        
        Returns:
            File content as string
        """
        try:
            repository = self.get_repository(owner, repo)
            file_content = repository.get_contents(file_path, ref=ref)
            
            if isinstance(file_content, list):
                raise GitHubClientError(f"{file_path} is a directory, not a file")
            
            return file_content.decoded_content.decode('utf-8')
        except GithubException as e:
            if e.status == 404:
                raise GitHubClientError(f"File not found: {file_path} (ref: {ref})")
            else:
                raise GitHubClientError(f"Failed to fetch file: {e.data.get('message', str(e))}")
    
    def search_code(self, query: str, owner: Optional[str] = None, repo: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Search for code across repositories.
        Useful for finding dependencies and references.
        
        Args:
            query: Search query
            owner: Optional repository owner to limit search
            repo: Optional repository name to limit search
        
        Returns:
            List of code search results
        """
        if owner and repo:
            query = f"{query} repo:{owner}/{repo}"
        elif owner:
            query = f"{query} user:{owner}"
        
        try:
            results = self.client.search_code(query)
            
            search_results = []
            for item in results[:20]:  # Limit to first 20 results
                search_results.append({
                    "file_path": item.path,
                    "repository": item.repository.full_name,
                    "url": item.html_url,
                    "score": item.score,
                })
            
            logger.info(f"Found {len(search_results)} code search results")
            return search_results
        except GithubException as e:
            logger.error(f"Code search failed: {e}")
            return []
    
    def get_repository_info(self, owner: str, repo: str) -> Dict[str, Any]:
        """
        Get general repository information.
        
        Args:
            owner: Repository owner
            repo: Repository name
        
        Returns:
            Dictionary with repository info
        """
        repository = self.get_repository(owner, repo)
        
        return {
            "name": repository.name,
            "full_name": repository.full_name,
            "description": repository.description,
            "language": repository.language,
            "topics": repository.get_topics(),
            "stars": repository.stargazers_count,
            "forks": repository.forks_count,
            "open_issues": repository.open_issues_count,
            "default_branch": repository.default_branch,
            "created_at": repository.created_at.isoformat() if repository.created_at else None,
            "updated_at": repository.updated_at.isoformat() if repository.updated_at else None,
        }
    
    def close(self):
        """Close the GitHub client connection"""
        if hasattr(self.client, 'close'):
            self.client.close()
            logger.info("GitHub client closed")


# Convenience function for quick PR analysis
def fetch_pr_data(pr_url: str, github_token: Optional[str] = None) -> Dict[str, Any]:
    """
    Convenience function to fetch all PR data at once.
    
    Args:
        pr_url: GitHub PR URL
        github_token: Optional GitHub token
    
    Returns:
        Dictionary with all PR data (metadata, files, diff)
    """
    client = GitHubClient(github_token)
    
    try:
        metadata = client.get_pr_metadata(pr_url)
        files = client.get_pr_files(pr_url)
        diff = client.get_pr_diff(pr_url)
        
        return {
            "metadata": metadata,
            "files": files,
            "diff": diff,
        }
    finally:
        client.close()


