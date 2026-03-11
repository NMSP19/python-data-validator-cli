"""Setup configuration for data validator CLI."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="data-validator-cli",
    version="1.0.0",
    author="Sai Praneetha Nissankararao",
    author_email="nmsaipraneetha@gmail.com",
    description="Powerful CLI tool for data validation, cleaning, and profiling",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/NMSP19/python-data-validator-cli",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.9",
    install_requires=[
        "click>=8.0.0",
        "pandas>=1.3.0",
        "numpy>=1.21.0",
        "pydantic>=1.10.0",
        "pyyaml>=6.0",
    ],
    entry_points={
        "console_scripts": [
            "data-validator=cli:cli",
        ],
    },
)
