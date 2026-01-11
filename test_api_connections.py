#!/usr/bin/env python3
"""
Test API connections for demo setup
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("🔍 Testing API Connections...")
print("=" * 60)

# Test 1: Check if .env file exists
print("\n1️⃣ Checking .env file...")
if os.path.exists('.env'):
    print("   ✅ .env file found")
else:
    print("   ❌ .env file not found!")
    sys.exit(1)

# Test 2: Check GitHub token
print("\n2️⃣ Testing GitHub connection...")
github_token = os.getenv('GITHUB_TOKEN')
if not github_token:
    print("   ❌ GITHUB_TOKEN not found in .env!")
    sys.exit(1)

print(f"   Token found: {github_token[:10]}...")

try:
    from src.utils.github_client import GitHubClient
    client = GitHubClient()
    user = client.client.get_user()
    print(f"   ✅ GitHub connection successful!")
    print(f"   📝 Authenticated as: {user.login}")
    print(f"   👤 Name: {user.name}")
except Exception as e:
    print(f"   ❌ GitHub connection failed: {e}")
    sys.exit(1)

# Test 3: Check LLM (Groq or OpenAI)
print("\n3️⃣ Testing LLM connection...")
groq_key = os.getenv('GROQ_API_KEY')
openai_key = os.getenv('OPENAI_API_KEY')

if not groq_key and not openai_key:
    print("   ❌ No LLM API key found! Set GROQ_API_KEY or OPENAI_API_KEY")
    sys.exit(1)

if groq_key:
    print(f"   Using Groq (Free)")
    print(f"   Key found: {groq_key[:10]}...")
elif openai_key:
    print(f"   Using OpenAI")
    print(f"   Key found: {openai_key[:10]}...")

try:
    from src.utils.llm_client import LLMClient
    client = LLMClient()
    print(f"   Provider: {client.provider.upper()}")
    print(f"   Model: {client.model}")
    response = client.simple_prompt('Say: Hello, demo is ready!')
    print(f"   ✅ {client.provider.upper()} connection successful!")
    print(f"   🤖 Response: {response[:100]}...")
except Exception as e:
    print(f"   ❌ LLM connection failed: {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("✅ All API connections working! You're ready for the demo!")
print("=" * 60)

