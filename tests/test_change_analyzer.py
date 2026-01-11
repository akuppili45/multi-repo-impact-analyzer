"""
Unit tests for Change Analyzer Agent
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from src.agents.change_analyzer import ChangeAnalyzer, create_change_analyzer
from src.models.state import AnalysisState, ChangeType, ComponentType


class TestChangeAnalyzer:
    """Tests for ChangeAnalyzer agent"""
    
    @pytest.fixture
    def mock_github_client(self):
        """Create mock GitHub client"""
        client = Mock()
        
        # Mock PR metadata
        client.get_pr_metadata.return_value = {
            "pr_url": "https://github.com/owner/repo/pull/123",
            "pr_number": 123,
            "repo_owner": "owner",
            "repo_name": "repo",
            "pr_title": "Add user authentication API",
            "pr_description": "Implements new auth endpoints",
            "pr_author": "testuser",
            "pr_state": "open",
            "additions": 150,
            "deletions": 20,
            "changed_files_count": 5,
        }
        
        # Mock PR files
        client.get_pr_files.return_value = [
            {
                "filename": "api/auth.py",
                "status": "added",
                "additions": 100,
                "deletions": 0,
                "changes": 100,
                "patch": "@@ -0,0 +1,100 @@\n+def login():\n+    pass"
            },
            {
                "filename": "config/settings.json",
                "status": "modified",
                "additions": 5,
                "deletions": 2,
                "changes": 7,
                "patch": "@@ -10,5 +10,8 @@\n config change"
            }
        ]
        
        return client
    
    @pytest.fixture
    def mock_llm_client(self):
        """Create mock LLM client"""
        client = Mock()
        
        # Mock LLM response
        client.simple_prompt.return_value = """[
            {
                "type": "api_endpoint",
                "name": "POST /auth/login",
                "file_path": "api/auth.py",
                "is_breaking": false,
                "description": "New login endpoint"
            },
            {
                "type": "config",
                "name": "auth_settings",
                "file_path": "config/settings.json",
                "is_breaking": false,
                "description": "Updated auth configuration"
            }
        ]"""
        
        return client
    
    @pytest.fixture
    def analyzer(self, mock_github_client, mock_llm_client):
        """Create ChangeAnalyzer with mocked clients"""
        return ChangeAnalyzer(mock_github_client, mock_llm_client)
    
    def test_initialization(self, analyzer):
        """Test ChangeAnalyzer initialization"""
        assert analyzer.agent_name == "change_analyzer"
        assert analyzer.github is not None
        assert analyzer.llm is not None
    
    def test_analyze_success(self, analyzer):
        """Test successful change analysis"""
        state = AnalysisState(pr_url="https://github.com/owner/repo/pull/123")
        
        result_state = analyzer.analyze(state)
        
        # Check state was updated
        assert result_state.pr_number == 123
        assert result_state.repo_owner == "owner"
        assert result_state.repo_name == "repo"
        assert result_state.pr_title == "Add user authentication API"
        
        # Check ChangeInfo was populated
        assert result_state.change_info is not None
        assert len(result_state.change_info.changed_files) == 2
        assert len(result_state.change_info.changed_components) == 2
        
        # Check agent marked as complete
        assert "change_analyzer" in result_state.agents_completed
    
    def test_parse_file_changes(self, analyzer):
        """Test file change parsing"""
        pr_files = [
            {
                "filename": "test.py",
                "additions": 10,
                "deletions": 5,
                "patch": "some diff"
            }
        ]
        
        file_changes = analyzer._parse_file_changes(pr_files)
        
        assert len(file_changes) == 1
        assert file_changes[0].file_path == "test.py"
        assert file_changes[0].additions == 10
        assert file_changes[0].deletions == 5
        assert file_changes[0].language == "python"
    
    def test_detect_language(self, analyzer):
        """Test language detection from filename"""
        assert analyzer._detect_language("test.py") == "python"
        assert analyzer._detect_language("test.js") == "javascript"
        assert analyzer._detect_language("test.ts") == "typescript"
        assert analyzer._detect_language("test.java") == "java"
        assert analyzer._detect_language("test.go") == "go"
        assert analyzer._detect_language("test.rb") == "ruby"
        assert analyzer._detect_language("unknown.xyz") == "unknown"
    
    def test_classify_changes_feature(self, analyzer):
        """Test change classification for feature"""
        pr_metadata = {
            "pr_title": "Add new feature",
            "pr_description": "This adds a cool new feature"
        }
        
        change_types = analyzer._classify_changes([], pr_metadata)
        
        assert ChangeType.FEATURE in change_types
    
    def test_classify_changes_bugfix(self, analyzer):
        """Test change classification for bugfix"""
        pr_metadata = {
            "pr_title": "Fix authentication bug",
            "pr_description": "Fixes issue with login"
        }
        
        change_types = analyzer._classify_changes([], pr_metadata)
        
        assert ChangeType.BUGFIX in change_types
    
    def test_classify_changes_breaking(self, analyzer):
        """Test classification with breaking changes"""
        from src.models.state import ChangedComponent
        
        components = [
            ChangedComponent(
                type=ComponentType.API_ENDPOINT,
                name="/users",
                file_path="api.py",
                is_breaking=True,
                description="Breaking change"
            )
        ]
        
        pr_metadata = {
            "pr_title": "Update API",
            "pr_description": ""
        }
        
        change_types = analyzer._classify_changes(components, pr_metadata)
        
        assert ChangeType.BREAKING in change_types
    
    def test_fallback_component_detection(self, analyzer):
        """Test fallback component detection"""
        pr_files = [
            {
                "filename": "api/users.py",
                "status": "modified",
                "additions": 10,
                "deletions": 5
            },
            {
                "filename": "schema/migration.sql",
                "status": "added",
                "additions": 20,
                "deletions": 0
            },
            {
                "filename": "config/app.yaml",
                "status": "modified",
                "additions": 3,
                "deletions": 1
            }
        ]
        
        components = analyzer._fallback_component_detection(pr_files)
        
        assert len(components) == 3
        assert components[0].type == ComponentType.API_ENDPOINT
        assert components[1].type == ComponentType.DATABASE_SCHEMA
        assert components[2].type == ComponentType.CONFIG
    
    def test_generate_summary(self, analyzer):
        """Test summary generation"""
        from src.models.state import ChangedComponent
        
        components = [
            ChangedComponent(
                type=ComponentType.API_ENDPOINT,
                name="/users",
                file_path="api.py",
                is_breaking=True,
                description="Changed API"
            ),
            ChangedComponent(
                type=ComponentType.FUNCTION,
                name="process_data",
                file_path="utils.py",
                is_breaking=False,
                description="Updated function"
            )
        ]
        
        change_types = [ChangeType.FEATURE, ChangeType.BREAKING]
        
        pr_metadata = {
            "additions": 100,
            "deletions": 20
        }
        
        summary = analyzer._generate_summary(components, change_types, pr_metadata)
        
        assert "feature" in summary.lower()
        assert "breaking" in summary.lower()
        assert "2 components" in summary.lower()
        assert "+100 -20" in summary
    
    def test_analyze_with_error(self, analyzer, mock_github_client):
        """Test error handling in analyze"""
        # Make GitHub client raise an exception
        mock_github_client.get_pr_metadata.side_effect = Exception("API Error")
        
        state = AnalysisState(pr_url="https://github.com/owner/repo/pull/123")
        
        result_state = analyzer.analyze(state)
        
        # Check error was recorded
        assert len(result_state.errors) > 0
        assert "change_analyzer failed" in result_state.errors[0]
        
        # ChangeInfo should not be populated
        assert result_state.change_info is None
    
    def test_parse_llm_response(self, analyzer):
        """Test parsing LLM JSON response"""
        response = """[
            {
                "type": "api_endpoint",
                "name": "GET /users",
                "file_path": "api.py",
                "is_breaking": false,
                "description": "New endpoint"
            }
        ]"""
        
        components = analyzer._parse_llm_response(response, [])
        
        assert len(components) == 1
        assert components[0].name == "GET /users"
        assert components[0].type == ComponentType.API_ENDPOINT
        assert not components[0].is_breaking
    
    def test_parse_llm_response_with_extra_text(self, analyzer):
        """Test parsing LLM response with extra text"""
        response = """Here's my analysis:
        [
            {
                "type": "function",
                "name": "calculate",
                "file_path": "math.py",
                "is_breaking": true,
                "description": "Updated signature"
            }
        ]
        That's the analysis."""
        
        components = analyzer._parse_llm_response(response, [])
        
        assert len(components) == 1
        assert components[0].name == "calculate"
        assert components[0].is_breaking
    
    def test_parse_llm_response_invalid_json(self, analyzer):
        """Test handling of invalid JSON from LLM"""
        response = "This is not JSON"
        
        components = analyzer._parse_llm_response(response, [])
        
        # Should return empty list on parse error
        assert len(components) == 0


class TestCreateChangeAnalyzer:
    """Test factory function"""
    
    @patch('src.agents.change_analyzer.GitHubClient')
    @patch('src.agents.change_analyzer.LLMClient')
    def test_create_change_analyzer(self, mock_llm_class, mock_github_class):
        """Test creating analyzer with factory function"""
        analyzer = create_change_analyzer(
            github_token="test_github_token",
            openai_key="test_openai_key"
        )
        
        assert analyzer is not None
        assert isinstance(analyzer, ChangeAnalyzer)
        
        # Check clients were initialized
        mock_github_class.assert_called_once_with(access_token="test_github_token")
        mock_llm_class.assert_called_once_with(api_key="test_openai_key")

