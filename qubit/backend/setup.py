"""Setup script for QuBit backend"""

from setuptools import setup, find_packages

setup(
    name="qubit-backend",
    version="0.1.0",
    description="QuBit - Integrated Intelligence Agentic Framework Backend",
    packages=find_packages(),
    python_requires=">=3.11",
    install_requires=[
        "fastapi==0.104.1",
        "uvicorn[standard]==0.24.0",
        "pydantic==2.5.0",
        "langchain==0.1.0",
        "langgraph==0.0.20",
        "typer==0.9.0",
        "rich==13.7.0",
        "requests==2.31.0",
        "python-dotenv==1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "qubit=cli.main:app",
            "qubit-start=cli.main:start",
        ],
    },
)

