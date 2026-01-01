"""
Test CSV No Empty Cells
=======================

Tests that CSV validation correctly rejects files with empty cells.
"""

import pytest
import tempfile
import os
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from pages_pipeline.pages_csv_loader import PagesCSVLoader, REQUIRED_COLUMNS


class TestCSVNoEmptyCells:
    """Test suite for CSV empty cell validation."""

    def test_valid_csv_passes(self):
        """Test that a valid CSV with all cells filled passes validation."""
        csv_content = """slug,title,meta_description,focus_keyword,secondary_keywords,hero_headline,hero_subheadline,content_intro,content_body,trust_points,cta_text,cta_url,internal_links
test-page,Test Page Title for SEO Optimization,This is a test meta description that is long enough to pass validation requirements easily.,test keyword,"secondary one,secondary two",Hero Headline Text,Hero Subheadline,Introduction paragraph here,Body content goes here with enough text.,"Trust point 1,Trust point 2",Click Here,/contact,"/about,/products" """

        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write(csv_content)
            temp_path = f.name

        try:
            loader = PagesCSVLoader(temp_path)
            pages, errors = loader.load()

            assert len(errors) == 0, f"Expected no errors but got: {errors}"
            assert len(pages) == 1
            assert pages[0].slug == "test-page"
        finally:
            os.unlink(temp_path)

    def test_empty_slug_fails(self):
        """Test that empty slug cell causes validation error."""
        csv_content = """slug,title,meta_description,focus_keyword,secondary_keywords,hero_headline,hero_subheadline,content_intro,content_body,trust_points,cta_text,cta_url,internal_links
,Test Page Title for SEO Optimization,This is a test meta description that is long enough to pass validation.,test keyword,secondary,Hero Headline,Sub,Intro,Body,Trust,Click,/contact,/about"""

        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write(csv_content)
            temp_path = f.name

        try:
            loader = PagesCSVLoader(temp_path)
            pages, errors = loader.load()

            assert len(errors) > 0
            slug_errors = [e for e in errors if e.column == "slug"]
            assert len(slug_errors) > 0
            assert "Empty cell" in slug_errors[0].message or "empty" in slug_errors[0].message.lower()
        finally:
            os.unlink(temp_path)

    def test_empty_title_fails(self):
        """Test that empty title cell causes validation error."""
        csv_content = """slug,title,meta_description,focus_keyword,secondary_keywords,hero_headline,hero_subheadline,content_intro,content_body,trust_points,cta_text,cta_url,internal_links
test-page,,This is a test meta description that is long enough to pass validation.,test keyword,secondary,Hero Headline,Sub,Intro,Body,Trust,Click,/contact,/about"""

        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write(csv_content)
            temp_path = f.name

        try:
            loader = PagesCSVLoader(temp_path)
            pages, errors = loader.load()

            assert len(errors) > 0
            title_errors = [e for e in errors if e.column == "title"]
            assert len(title_errors) > 0
        finally:
            os.unlink(temp_path)

    def test_multiple_empty_cells_all_reported(self):
        """Test that multiple empty cells are all reported."""
        csv_content = """slug,title,meta_description,focus_keyword,secondary_keywords,hero_headline,hero_subheadline,content_intro,content_body,trust_points,cta_text,cta_url,internal_links
,,This is a meta description,,secondary,,Sub,Intro,,Trust,Click,,/about"""

        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write(csv_content)
            temp_path = f.name

        try:
            loader = PagesCSVLoader(temp_path)
            pages, errors = loader.load()

            # Should have errors for: slug, title, focus_keyword, hero_headline, content_body, cta_url
            assert len(errors) >= 5
            error_columns = {e.column for e in errors}
            assert "slug" in error_columns
            assert "title" in error_columns
        finally:
            os.unlink(temp_path)

    def test_whitespace_only_treated_as_empty(self):
        """Test that whitespace-only cells are treated as empty."""
        csv_content = """slug,title,meta_description,focus_keyword,secondary_keywords,hero_headline,hero_subheadline,content_intro,content_body,trust_points,cta_text,cta_url,internal_links
   ,Test Page,This is a test meta description that is long enough to pass.,test,secondary,Hero,Sub,Intro,Body,Trust,Click,/contact,/about"""

        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write(csv_content)
            temp_path = f.name

        try:
            loader = PagesCSVLoader(temp_path)
            pages, errors = loader.load()

            assert len(errors) > 0
            slug_errors = [e for e in errors if e.column == "slug"]
            assert len(slug_errors) > 0
        finally:
            os.unlink(temp_path)

    def test_missing_required_columns(self):
        """Test that missing required columns are detected."""
        csv_content = """slug,title,meta_description
test-page,Test Page,Meta description"""

        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write(csv_content)
            temp_path = f.name

        try:
            loader = PagesCSVLoader(temp_path)
            pages, errors = loader.load()

            assert len(errors) > 0
            header_errors = [e for e in errors if e.column == "header"]
            assert len(header_errors) > 0
            assert "Missing required columns" in header_errors[0].message
        finally:
            os.unlink(temp_path)

    def test_error_report_generation(self):
        """Test that error report JSON is generated correctly."""
        csv_content = """slug,title,meta_description,focus_keyword,secondary_keywords,hero_headline,hero_subheadline,content_intro,content_body,trust_points,cta_text,cta_url,internal_links
,Test,Short meta,test,sec,Hero,Sub,Intro,Body,Trust,Click,/c,/a"""

        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write(csv_content)
            temp_path = f.name

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            report_path = f.name

        try:
            loader = PagesCSVLoader(temp_path)
            loader.load()
            loader.generate_error_report(report_path)

            import json
            with open(report_path, 'r') as f:
                report = json.load(f)

            assert "is_valid" in report
            assert "errors" in report
            assert report["is_valid"] is False
        finally:
            os.unlink(temp_path)
            os.unlink(report_path)
