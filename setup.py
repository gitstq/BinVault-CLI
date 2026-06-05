#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BinVault-CLI - Setup Script
"""

from setuptools import setup, find_packages
import os

here = os.path.abspath(os.path.dirname(__file__))

with open(os.path.join(here, "README.md"), "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="binvault-cli",
    version="1.0.0",
    author="BinVault Team",
    author_email="hello@binvault.dev",
    description="🗄️ Lightweight Terminal CLI Binary Intelligent Management Engine",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/gitstq/BinVault-CLI",
    py_modules=["binvault"],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Build Tools",
        "Topic :: System :: Installation/Setup",
        "Topic :: Utilities",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
        "Environment :: Console",
    ],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "binvault=binvault:main",
        ],
    },
    keywords="cli binary manager github releases dotfiles terminal tool",
    project_urls={
        "Bug Reports": "https://github.com/gitstq/BinVault-CLI/issues",
        "Source": "https://github.com/gitstq/BinVault-CLI",
    },
)
