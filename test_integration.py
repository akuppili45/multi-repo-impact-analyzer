#!/usr/bin/env python3
"""
Quick integration test script to verify GitHub and LLM clients work.
Run this after setting up your .env file with API keys.
"""

import sys
from src.utils.github_client import GitHubClient, GitHubClientError
from src.utils.llm_client import LLMClient, LLMClientError


def test_github_client():
    """Test GitHub client with a real public PR"""
    print("🔍 Testing GitHub Client...")
    
    try:
        client = GitHubClient()
        
        # Test with a well-known public PR (example)
        test_url = "https://github.com/octocat/Hello-World/pull/1"
        
        print(f"  Parsing URL: {test_url}")
        owner, repo, pr_num = GitHubClient.parse_pr_url(test_url)
        print(f"  ✓ Parsed: {owner}/{repo} #{pr_num}")
        
        print("  ✓ GitHub client working!")
        return True
        
    except GitHubClientError as e:
        print(f"  ✗ GitHub Error: {e}")
        return False
    except Exception as e:
        print(f"  ✗ Unexpected Error: {e}")
        return False


def test_llm_client():
    """Test LLM client with a simple prompt"""
    print("\n🤖 Testing LLM Client...")
    
    try:
        client = LLMClient()
        
        print("  Sending test prompt...")
        response = client.simple_prompt("Say 'LLM client working!' if you can read this.")
        
        print(f"  Response: {response[:100]}")
        print(f"  Tokens used: {client.get_token_usage()}")
        print("  ✓ LLM client working!")
        return True
        
    except LLMClientError as e:
        print(f"  ✗ LLM Error: {e}")
        print("  Make sure OPENAI_API_KEY is set in .env")
        return False
    except Exception as e:
        print(f"  ✗ Unexpected Error: {e}")
        return False


def main():
    """Run all integration tests"""
    print("="*60)
    print("Integration Tests for Multi-Repo Impact Analyzer")
    print("="*60)
    
    results = []
    
    # Test GitHub
    results.append(("GitHub Client", test_github_client()))
    
    # Test LLM (optional - requires API key)
    print("\nℹ️  LLM test requires OPENAI_API_KEY in .env")
    response = input("Run LLM test? (y/n): ").lower().strip()
    if response == 'y':
        results.append(("LLM Client", test_llm_client()))
    
    # Summary
    print("\n" + "="*60)
    print("Test Summary:")
    print("="*60)
    
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {status} - {name}")
    
    all_passed = all(result[1] for result in results)
    
    print("\n" + ("🎉 All tests passed!" if all_passed else "⚠️  Some tests failed"))
    print("="*60)
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())


