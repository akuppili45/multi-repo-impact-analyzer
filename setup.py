"""
Setup configuration for multi-repo-impact-analyzer
"""

from setuptools import setup, find_packages

setup(
    name="multi-repo-impact-analyzer",
    version="0.1.0",
    description="Multi-repository impact analysis using LangGraph agents",
    packages=find_packages(include=["src", "src.*"]),
    python_requires=">=3.12",
    install_requires=[
        "langgraph>=0.0.40",
        "langchain>=0.1.0",
        "langchain-openai>=0.0.5",
        "PyGithub>=2.1.1",
        "requests>=2.31.0",
        "click>=8.1.7",
        "rich>=13.7.0",
        "pydantic>=2.5.0",
        "pydantic-settings>=2.1.0",
        "python-dotenv>=1.0.0",
        "typing-extensions>=4.9.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.3",
            "pytest-asyncio>=0.21.1",
            "pytest-mock>=3.12.0",
            "black>=23.12.0",
            "flake8>=6.1.0",
            "mypy>=1.7.1",
        ]
    },
    entry_points={
        "console_scripts": [
            "analyze-impact=src.cli:main",
        ],
    },
)

