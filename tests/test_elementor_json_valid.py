"""
Test Elementor JSON Valid
=========================

Tests that generated Elementor JSON is valid and correctly structured.
"""

import pytest
import json
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from pages_pipeline.elementor_builder import ElementorBuilder, build_elementor_json


class TestElementorJSONValid:
    """Test suite for Elementor JSON validation."""

    def test_elementor_json_is_valid_json(self):
        """Test that output is valid JSON."""
        data = build_elementor_json(
            title="Test Page",
            hero_headline="Hero Headline",
            hero_subheadline="Hero Subheadline",
            content_intro="Introduction text",
            content_body="Body content here",
            trust_points=["Point 1", "Point 2"],
            cta_text="Click Here",
            cta_url="/contact",
            focus_keyword="test keyword"
        )

        # Should be serializable to JSON
        json_str = json.dumps(data)
        assert json_str is not None

        # Should be deserializable
        parsed = json.loads(json_str)
        assert isinstance(parsed, list)

    def test_elementor_structure_is_containers(self):
        """Test that output uses containers (not legacy sections)."""
        data = build_elementor_json(
            title="Test Page",
            hero_headline="Hero Headline",
            hero_subheadline="Subheadline",
            content_intro="Intro",
            content_body="Body",
            trust_points=["Trust"],
            cta_text="CTA",
            cta_url="/",
            focus_keyword="keyword"
        )

        # All top-level elements should be containers
        for element in data:
            assert element.get("elType") == "container"

    def test_elementor_has_required_sections(self):
        """Test that all required sections are present."""
        data = build_elementor_json(
            title="Test Page",
            hero_headline="Hero",
            hero_subheadline="Sub",
            content_intro="Intro",
            content_body="Body",
            trust_points=["Trust"],
            cta_text="CTA",
            cta_url="/",
            focus_keyword="keyword"
        )

        # Should have 5 main containers: hero, trust, content, proof, cta
        assert len(data) == 5

    def test_elementor_elements_have_ids(self):
        """Test that all elements have unique IDs."""
        data = build_elementor_json(
            title="Test Page",
            hero_headline="Hero",
            hero_subheadline="Sub",
            content_intro="Intro",
            content_body="Body",
            trust_points=["Trust"],
            cta_text="CTA",
            cta_url="/",
            focus_keyword="keyword"
        )

        ids = set()

        def collect_ids(elements):
            for el in elements:
                if "id" in el:
                    assert el["id"] not in ids, f"Duplicate ID: {el['id']}"
                    ids.add(el["id"])
                if "elements" in el:
                    collect_ids(el["elements"])

        collect_ids(data)
        assert len(ids) > 0

    def test_elementor_widgets_have_correct_structure(self):
        """Test that widgets have required properties."""
        data = build_elementor_json(
            title="Test Page",
            hero_headline="Hero",
            hero_subheadline="Sub",
            content_intro="Intro",
            content_body="Body",
            trust_points=["Trust"],
            cta_text="CTA",
            cta_url="/",
            focus_keyword="keyword"
        )

        def check_widgets(elements):
            for el in elements:
                if el.get("elType") == "widget":
                    assert "widgetType" in el
                    assert "settings" in el
                    assert "id" in el
                if "elements" in el:
                    check_widgets(el["elements"])

        check_widgets(data)

    def test_elementor_heading_widget_exists(self):
        """Test that heading widgets exist."""
        data = build_elementor_json(
            title="Test Page",
            hero_headline="Hero Headline",
            hero_subheadline="Sub",
            content_intro="Intro",
            content_body="Body",
            trust_points=["Trust"],
            cta_text="CTA",
            cta_url="/",
            focus_keyword="keyword"
        )

        def find_widget(elements, widget_type):
            for el in elements:
                if el.get("elType") == "widget" and el.get("widgetType") == widget_type:
                    return el
                if "elements" in el:
                    found = find_widget(el["elements"], widget_type)
                    if found:
                        return found
            return None

        heading = find_widget(data, "heading")
        assert heading is not None

    def test_elementor_button_widget_exists(self):
        """Test that button widget exists for CTA."""
        data = build_elementor_json(
            title="Test Page",
            hero_headline="Hero",
            hero_subheadline="Sub",
            content_intro="Intro",
            content_body="Body",
            trust_points=["Trust"],
            cta_text="Click Me",
            cta_url="/contact",
            focus_keyword="keyword"
        )

        def find_widget(elements, widget_type):
            for el in elements:
                if el.get("elType") == "widget" and el.get("widgetType") == widget_type:
                    return el
                if "elements" in el:
                    found = find_widget(el["elements"], widget_type)
                    if found:
                        return found
            return None

        button = find_widget(data, "button")
        assert button is not None
        assert button["settings"].get("text") == "Click Me"

    def test_elementor_mobile_responsive_settings(self):
        """Test that mobile-first responsive settings exist."""
        data = build_elementor_json(
            title="Test Page",
            hero_headline="Hero",
            hero_subheadline="Sub",
            content_intro="Intro",
            content_body="Body",
            trust_points=["Trust"],
            cta_text="CTA",
            cta_url="/",
            focus_keyword="keyword"
        )

        # Check hero container for mobile settings
        hero = data[0]
        settings = hero.get("settings", {})

        # Should have mobile/tablet variations
        has_mobile = any("mobile" in key.lower() for key in settings.keys())
        has_tablet = any("tablet" in key.lower() for key in settings.keys())

        assert has_mobile or has_tablet, "No responsive settings found"

    def test_elementor_css_classes_applied(self):
        """Test that CSS classes are applied to containers."""
        data = build_elementor_json(
            title="Test Page",
            hero_headline="Hero",
            hero_subheadline="Sub",
            content_intro="Intro",
            content_body="Body",
            trust_points=["Trust"],
            cta_text="CTA",
            cta_url="/",
            focus_keyword="keyword"
        )

        has_css_classes = False
        for container in data:
            settings = container.get("settings", {})
            if "css_classes" in settings:
                has_css_classes = True
                assert "nordstolz" in settings["css_classes"].lower()
                break

        assert has_css_classes, "No CSS classes found on containers"

    def test_elementor_flexbox_container_settings(self):
        """Test that containers use flexbox layout."""
        data = build_elementor_json(
            title="Test Page",
            hero_headline="Hero",
            hero_subheadline="Sub",
            content_intro="Intro",
            content_body="Body",
            trust_points=["Trust"],
            cta_text="CTA",
            cta_url="/",
            focus_keyword="keyword"
        )

        for container in data:
            settings = container.get("settings", {})
            assert settings.get("container_type") == "flex"

    def test_elementor_builder_class(self):
        """Test ElementorBuilder class initialization."""
        builder = ElementorBuilder()

        data = builder.build_page_json(
            title="Test",
            hero_headline="Hero",
            hero_subheadline="Sub",
            content_intro="Intro",
            content_body="Body",
            trust_points=["Trust"],
            cta_text="CTA",
            cta_url="/",
            focus_keyword="keyword"
        )

        assert isinstance(data, list)
        assert len(data) > 0

    def test_elementor_with_custom_ruleset(self):
        """Test ElementorBuilder with custom ruleset."""
        import tempfile

        ruleset = {
            "colors": {
                "primary": "#ff0000",
                "accent": "#00ff00"
            },
            "typography": {
                "font_family_heading": "Arial",
                "font_family_body": "Helvetica"
            }
        }

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(ruleset, f)
            temp_path = f.name

        try:
            builder = ElementorBuilder(ruleset_path=temp_path)
            data = builder.build_page_json(
                title="Test",
                hero_headline="Hero",
                hero_subheadline="Sub",
                content_intro="Intro",
                content_body="Body",
                trust_points=["Trust"],
                cta_text="CTA",
                cta_url="/",
                focus_keyword="keyword"
            )

            # Check that custom colors are used
            json_str = json.dumps(data)
            assert "#ff0000" in json_str
        finally:
            import os
            os.unlink(temp_path)

    def test_elementor_icon_list_widget(self):
        """Test that icon-list widget is used for trust points."""
        data = build_elementor_json(
            title="Test Page",
            hero_headline="Hero",
            hero_subheadline="Sub",
            content_intro="Intro",
            content_body="Body",
            trust_points=["Point 1", "Point 2", "Point 3"],
            cta_text="CTA",
            cta_url="/",
            focus_keyword="keyword"
        )

        def find_widget(elements, widget_type):
            for el in elements:
                if el.get("elType") == "widget" and el.get("widgetType") == widget_type:
                    return el
                if "elements" in el:
                    found = find_widget(el["elements"], widget_type)
                    if found:
                        return found
            return None

        icon_list = find_widget(data, "icon-list")
        assert icon_list is not None
        assert "icon_list" in icon_list.get("settings", {})
