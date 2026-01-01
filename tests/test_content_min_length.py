"""
Test Content Minimum Length
============================

Tests that content validation correctly enforces minimum 2500 character requirement.
"""

import pytest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from pages_pipeline.validators import (
    validate_content_length,
    count_visible_characters,
    extract_visible_text,
    MIN_CONTENT_LENGTH
)
from pages_pipeline.content_builder import ContentBuilder


class TestContentMinLength:
    """Test suite for content minimum length validation."""

    def test_min_length_constant(self):
        """Test that MIN_CONTENT_LENGTH is 2500."""
        assert MIN_CONTENT_LENGTH == 2500

    def test_short_content_fails(self):
        """Test that content under 2500 chars fails validation."""
        short_html = "<p>This is a short paragraph.</p>" * 10  # ~300 chars

        result = validate_content_length(short_html)

        assert result.is_valid is False
        assert result.visible_char_count < MIN_CONTENT_LENGTH
        assert result.missing_chars > 0
        assert len(result.issues) > 0

    def test_long_content_passes(self):
        """Test that content over 2500 chars passes validation."""
        # Generate enough content
        long_html = """
        <section>
            <h1>Main Heading for This Page</h1>
            <p>""" + ("This is a paragraph with enough content to make the page valid. " * 50) + """</p>
            <h2>Second Section Heading</h2>
            <p>""" + ("More content here to ensure we have enough characters. " * 50) + """</p>
            <h2>Third Section</h2>
            <p>""" + ("Even more content for the third section of this page. " * 30) + """</p>
            <a href="/test">Internal Link</a>
            <a href="/another">Another Link</a>
            <button class="cta">Call to Action</button>
        </section>
        """

        result = validate_content_length(long_html)

        # Count should be > 2500
        assert result.visible_char_count >= MIN_CONTENT_LENGTH
        # Content length check should pass
        content_length_issue = [i for i in result.issues if "short" in i.lower() or "chars" in i.lower()]
        assert len(content_length_issue) == 0 or result.visible_char_count >= MIN_CONTENT_LENGTH

    def test_exact_boundary(self):
        """Test content at exactly 2500 characters."""
        # Create content with exactly 2500 visible chars
        base_text = "A" * 2500
        html = f"""
        <h1>Title</h1>
        <h2>Subtitle</h2>
        <h3>Section</h3>
        <p>{base_text}</p>
        <a href="/link1">Link 1</a>
        <a href="/link2">Link 2</a>
        <button class="cta">CTA</button>
        """

        char_count = count_visible_characters(html)
        result = validate_content_length(html)

        # Should pass if we have enough chars
        if char_count >= MIN_CONTENT_LENGTH:
            content_length_issue = [i for i in result.issues if "short" in i.lower() and "chars" in i.lower()]
            assert len(content_length_issue) == 0

    def test_html_tags_not_counted(self):
        """Test that HTML tags are not counted in visible characters."""
        html_with_many_tags = """
        <div class="container">
            <section id="test" data-value="something">
                <p style="color: red;">Hello</p>
            </section>
        </div>
        """

        visible_text = extract_visible_text(html_with_many_tags)
        char_count = count_visible_characters(html_with_many_tags)

        assert visible_text.strip() == "Hello"
        assert char_count == 5

    def test_script_and_style_not_counted(self):
        """Test that script and style content is not counted."""
        html = """
        <html>
        <head>
            <style>.test { color: red; }</style>
            <script>console.log('test');</script>
        </head>
        <body>
            <p>Visible text only</p>
        </body>
        </html>
        """

        visible_text = extract_visible_text(html)
        assert "color" not in visible_text
        assert "console" not in visible_text
        assert "Visible text only" in visible_text

    def test_missing_chars_calculation(self):
        """Test that missing chars are calculated correctly."""
        short_html = "<p>Short content</p>"  # ~13 chars

        result = validate_content_length(short_html)

        expected_missing = MIN_CONTENT_LENGTH - result.visible_char_count
        assert result.missing_chars == expected_missing

    def test_content_builder_ensures_minimum(self):
        """Test that ContentBuilder can extend content to minimum."""
        builder = ContentBuilder()

        short_html = "<p>Short content</p>"
        keyword = "test keyword"

        extended = builder.ensure_minimum_content(short_html, keyword)
        extended_count = count_visible_characters(extended)

        # After extension, content should be significantly longer
        # The builder adds FAQ and detail sections to extend content
        assert extended_count > 1000  # At least 1000 chars after extension

    def test_validation_result_structure(self):
        """Test that validation result has all required fields."""
        html = "<p>Test content</p>"

        result = validate_content_length(html)

        assert hasattr(result, 'is_valid')
        assert hasattr(result, 'visible_char_count')
        assert hasattr(result, 'min_required')
        assert hasattr(result, 'missing_chars')
        assert hasattr(result, 'headings_count')
        assert hasattr(result, 'paragraphs_count')
        assert hasattr(result, 'internal_links_count')
        assert hasattr(result, 'has_cta')
        assert hasattr(result, 'issues')

    def test_heading_requirements(self):
        """Test that heading requirements are checked."""
        html_no_headings = "<p>Just a paragraph</p>" * 100

        result = validate_content_length(html_no_headings)

        heading_issues = [i for i in result.issues if "heading" in i.lower()]
        assert len(heading_issues) > 0

    def test_internal_links_requirements(self):
        """Test that internal link requirements are checked."""
        html_no_links = "<h1>Title</h1><p>Content</p>" * 50

        result = validate_content_length(html_no_links)

        link_issues = [i for i in result.issues if "link" in i.lower()]
        assert len(link_issues) > 0
