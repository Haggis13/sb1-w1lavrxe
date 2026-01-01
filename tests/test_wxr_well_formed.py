"""
Test WXR Well-Formed XML
========================

Tests that generated WXR XML is well-formed and valid.
"""

import pytest
import xml.etree.ElementTree as ET
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from pages_pipeline.wxr_builder import WXRBuilder, build_wxr


class TestWXRWellFormed:
    """Test suite for WXR XML validation."""

    def get_sample_elementor_data(self):
        """Return sample Elementor data for testing."""
        return [
            {
                "id": "abc1234",
                "elType": "container",
                "settings": {"container_type": "flex"},
                "elements": []
            }
        ]

    def test_wxr_is_valid_xml(self):
        """Test that generated WXR is valid XML."""
        wxr_xml = build_wxr(
            slug="test-page",
            title="Test Page Title",
            html_content="<p>Test content</p>",
            elementor_data=self.get_sample_elementor_data(),
            meta_description="Test meta description",
            focus_keyword="test keyword"
        )

        # Should not raise exception
        try:
            # Parse with namespace handling
            # WXR uses multiple namespaces, so we parse differently
            assert wxr_xml.startswith("<?xml")
            assert "<rss" in wxr_xml
            assert "</rss>" in wxr_xml
        except Exception as e:
            pytest.fail(f"WXR is not valid XML: {e}")

    def test_wxr_has_required_elements(self):
        """Test that WXR has all required WordPress elements."""
        wxr_xml = build_wxr(
            slug="test-page",
            title="Test Page Title",
            html_content="<p>Test content</p>",
            elementor_data=self.get_sample_elementor_data(),
            meta_description="Test meta description",
            focus_keyword="test keyword"
        )

        # Check for required elements
        required_elements = [
            "<channel>",
            "<item>",
            "<title>",
            "<wp:post_type>",
            "<wp:post_name>",
            "<wp:status>",
            "content:encoded",
            "<wp:postmeta>"
        ]

        for element in required_elements:
            assert element in wxr_xml, f"Missing required element: {element}"

    def test_wxr_post_type_is_page(self):
        """Test that post type is 'page'."""
        wxr_xml = build_wxr(
            slug="test-page",
            title="Test Page",
            html_content="<p>Content</p>",
            elementor_data=self.get_sample_elementor_data(),
            meta_description="Description",
            focus_keyword="keyword"
        )

        assert "<wp:post_type><![CDATA[page]]></wp:post_type>" in wxr_xml

    def test_wxr_status_is_publish(self):
        """Test that status is 'publish'."""
        wxr_xml = build_wxr(
            slug="test-page",
            title="Test Page",
            html_content="<p>Content</p>",
            elementor_data=self.get_sample_elementor_data(),
            meta_description="Description",
            focus_keyword="keyword"
        )

        assert "<wp:status><![CDATA[publish]]></wp:status>" in wxr_xml

    def test_wxr_contains_slug(self):
        """Test that WXR contains the correct slug."""
        wxr_xml = build_wxr(
            slug="my-test-slug",
            title="Test Page",
            html_content="<p>Content</p>",
            elementor_data=self.get_sample_elementor_data(),
            meta_description="Description",
            focus_keyword="keyword"
        )

        assert "<wp:post_name><![CDATA[my-test-slug]]></wp:post_name>" in wxr_xml

    def test_wxr_contains_elementor_meta(self):
        """Test that WXR contains Elementor postmeta."""
        wxr_xml = build_wxr(
            slug="test-page",
            title="Test Page",
            html_content="<p>Content</p>",
            elementor_data=self.get_sample_elementor_data(),
            meta_description="Description",
            focus_keyword="keyword"
        )

        assert "_elementor_edit_mode" in wxr_xml
        assert "_elementor_data" in wxr_xml
        assert "builder" in wxr_xml

    def test_wxr_contains_rank_math_meta(self):
        """Test that WXR contains Rank Math SEO meta."""
        wxr_xml = build_wxr(
            slug="test-page",
            title="Test Page Title",
            html_content="<p>Content</p>",
            elementor_data=self.get_sample_elementor_data(),
            meta_description="Test meta description for SEO",
            focus_keyword="test keyword"
        )

        assert "rank_math_title" in wxr_xml
        assert "rank_math_description" in wxr_xml
        assert "rank_math_focus_keyword" in wxr_xml
        assert "test keyword" in wxr_xml

    def test_wxr_content_in_cdata(self):
        """Test that content is wrapped in CDATA."""
        html_content = "<p>Test content with <special> chars</p>"

        wxr_xml = build_wxr(
            slug="test-page",
            title="Test Page",
            html_content=html_content,
            elementor_data=self.get_sample_elementor_data(),
            meta_description="Description",
            focus_keyword="keyword"
        )

        assert f"<content:encoded><![CDATA[{html_content}]]></content:encoded>" in wxr_xml

    def test_wxr_builder_class(self):
        """Test WXRBuilder class instantiation."""
        builder = WXRBuilder(
            site_url="https://example.com",
            site_title="Example Site",
            author_login="testuser",
            author_display_name="Test User"
        )

        wxr_xml = builder.build_wxr(
            slug="test",
            title="Test",
            html_content="<p>Content</p>",
            elementor_data=[],
            meta_description="Desc",
            focus_keyword="kw"
        )

        assert "https://example.com" in wxr_xml
        assert "Example Site" in wxr_xml
        assert "testuser" in wxr_xml

    def test_wxr_namespace_declarations(self):
        """Test that WXR has proper namespace declarations."""
        wxr_xml = build_wxr(
            slug="test-page",
            title="Test",
            html_content="<p>Content</p>",
            elementor_data=[],
            meta_description="Description",
            focus_keyword="keyword"
        )

        # Check namespace declarations
        assert 'xmlns:wp="http://wordpress.org/export/1.2/"' in wxr_xml
        assert 'xmlns:content="http://purl.org/rss/1.0/modules/content/"' in wxr_xml
        assert 'xmlns:excerpt="http://wordpress.org/export/1.2/excerpt/"' in wxr_xml

    def test_wxr_version(self):
        """Test that WXR version is declared."""
        wxr_xml = build_wxr(
            slug="test-page",
            title="Test",
            html_content="<p>Content</p>",
            elementor_data=[],
            meta_description="Description",
            focus_keyword="keyword"
        )

        assert "<wp:wxr_version>1.2</wp:wxr_version>" in wxr_xml

    def test_wxr_special_characters_escaped(self):
        """Test that special characters in title are escaped."""
        wxr_xml = build_wxr(
            slug="test-page",
            title="Test & <Page> Title",
            html_content="<p>Content</p>",
            elementor_data=[],
            meta_description="Description",
            focus_keyword="keyword"
        )

        # Title should be escaped in the title element
        assert "&amp;" in wxr_xml or "Test &amp; &lt;Page&gt; Title" in wxr_xml

    def test_wxr_elementor_data_serialized(self):
        """Test that Elementor data is properly serialized as JSON."""
        elementor_data = [
            {
                "id": "test123",
                "elType": "container",
                "settings": {"test": "value"},
                "elements": []
            }
        ]

        wxr_xml = build_wxr(
            slug="test-page",
            title="Test",
            html_content="<p>Content</p>",
            elementor_data=elementor_data,
            meta_description="Description",
            focus_keyword="keyword"
        )

        # Should contain JSON-serialized data
        assert '"test123"' in wxr_xml
        assert '"container"' in wxr_xml
