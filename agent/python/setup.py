"""
Setup script for CodeDNA Agent
Makes it pip installable
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="codedna-agent",
    version="0.1.0",
    author="Aakash Raj",
    author_email="your.email@example.com",
    description="Lightweight agent for CodeDNA backend optimization platform",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/codedna",
    py_modules=["codedna_agent"],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.9",
    install_requires=[
        "requests>=2.31.0",
        "psutil>=5.9.0",
    ],
    entry_points={
        "console_scripts": [
            "codedna=codedna_agent:main",
        ],
    },
)

