"""
Unit tests for GitHub client.
Note: These tests use mocking to avoid real API calls.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from src.utils.github_client import GitHubClient, GitHubClientError


class TestGitHubClient:
    """Tests for GitHubClient"""
    
    def test_parse_pr_url_valid(self):
        """Test parsing valid PR URLs"""
        url = "https://github.com/owner/repo/pull/123"
        owner, repo, pr_number = GitHubClient.parse_pr_url(url)
        
        assert owner == "owner"
        assert repo == "repo"
        assert pr_number == 123
    
    def test_parse_pr_url_http(self):
        """Test parsing HTTP URL (not HTTPS)"""
        url = "http://github.com/owner/repo/pull/456"
        owner, repo, pr_number = GitHubClient.parse_pr_url(url)
        
        assert owner == "owner"
        assert repo == "repo"
        assert pr_number == 456
    
    def test_parse_pr_url_invalid(self):
        """Test parsing invalid PR URLs"""
        invalid_urls = [
            "https://github.com/owner/repo",  # No PR number
            "https://github.com/owner",  # Incomplete
            "https://gitlab.com/owner/repo/pull/123",  # Wrong domain
            "not a url",
            "",
        ]
        
        for url in invalid_urls:
            with pytest.raises(GitHubClientError):
                GitHubClient.parse_pr_url(url)
    
    @patch('src.utils.github_client.Github')
    def test_initialization_with_token(self, mock_github):
        """Test client initialization with token"""
        client = GitHubClient(access_token="test_token")
        
        assert client is not None
        mock_github.assert_called_once()
    
    @patch('src.utils.github_client.Github')
    def test_initialization_without_token(self, mock_github):
        """Test client initialization without token"""
        with patch.dict('os.environ', {}, clear=True):
            client = GitHubClient()
            
            assert client is not None
            mock_github.assert_called_once()
    
    @patch('src.utils.github_client.Github')
    def test_get_pr_metadata(self, mock_github):
        """Test fetching PR metadata"""
        # Mock the GitHub API response
        mock_pr = Mock()
        mock_pr.title = "Test PR"
        mock_pr.body = "Test description"
        mock_pr.number = 123
        mock_pr.user.login = "testuser"
        mock_pr.state = "open"
        mock_pr.created_at = None
        mock_pr.updated_at = None
        mock_pr.base.ref = "main"
        mock_pr.head.ref = "feature"
        mock_pr.additions = 10
        mock_pr.deletions = 5
        mock_pr.changed_files = 3
        mock_pr.commits = 2
        mock_pr.draft = False
        mock_pr.merged = False
        mock_pr.mergeable = True
        
        mock_repo = Mock()
        mock_repo.get_pull.return_value = mock_pr
        
        mock_github_instance = Mock()
        mock_github_instance.get_repo.return_value = mock_repo
        mock_github.return_value = mock_github_instance
        
        # Test
        client = GitHubClient(access_token="test_token")
        metadata = client.get_pr_metadata("https://github.com/owner/repo/pull/123")
        
        assert metadata["pr_title"] == "Test PR"
        assert metadata["pr_number"] == 123
        assert metadata["pr_author"] == "testuser"
        assert metadata["base_branch"] == "main"
        assert metadata["additions"] == 10
    
    @patch('src.utils.github_client.Github')
    def test_get_pr_files(self, mock_github):
        """Test fetching PR files"""
        # Mock file object
        mock_file = Mock()
        mock_file.filename = "test.py"
        mock_file.status = "modified"
        mock_file.additions = 5
        mock_file.deletions = 2
        mock_file.changes = 7
        mock_file.patch = "@@ -1,3 +1,4 @@\n test"
        mock_file.blob_url = "https://github.com/blob/test.py"
        mock_file.raw_url = "https://raw.githubusercontent.com/test.py"
        
        mock_pr = Mock()
        mock_pr.get_files.return_value = [mock_file]
        
        mock_repo = Mock()
        mock_repo.get_pull.return_value = mock_pr
        
        mock_github_instance = Mock()
        mock_github_instance.get_repo.return_value = mock_repo
        mock_github.return_value = mock_github_instance
        
        # Test
        client = GitHubClient(access_token="test_token")
        files = client.get_pr_files("https://github.com/owner/repo/pull/123")
        
        assert len(files) == 1
        assert files[0]["filename"] == "test.py"
        assert files[0]["status"] == "modified"
        assert files[0]["additions"] == 5


class TestLLMClient:
    """Tests for LLM client would go here"""
    # TODO: Add tests for LLM client
    pass


