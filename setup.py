from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="snippet-manager",
    version="0.1.0",
    author="Your Name",
    description="A CLI tool for managing code snippets",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "click>=8.1.7",
        "rich>=13.7.0",
        "pygments>=2.17.2",
        "pyperclip>=1.8.2",
    ],
    entry_points={
        "console_scripts": [
            "snip=snippets.cli:cli",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
)
