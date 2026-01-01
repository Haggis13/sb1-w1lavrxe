"""
Nordstolz Pages Pipeline
========================

A production-ready pipeline for generating WordPress/Elementor pages from CSV.

Modules:
- pages_csv_loader: CSV parsing and validation
- validators: Content and structure validation
- seo_gate: SEO scoring (0-100, pass >= 90)
- content_builder: HTML content generation
- elementor_builder: Elementor JSON (flexbox containers)
- wxr_builder: WordPress WXR XML generation
- pipeline: Main orchestrator
- cli: Command-line interface
- llm_client: Ollama API integration
"""

__version__ = "1.0.0"
__author__ = "Nordstolz"

from .pipeline import PagesPipeline
from .cli import main as cli_main

__all__ = ["PagesPipeline", "cli_main", "__version__"]
