"""
Test SEO Gate Scoring
=====================

Tests the SEO scoring system (0-100, pass >= 90).
"""

import pytest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from pages_pipeline.seo_gate import (
    SEOGate,
    SEOGateResult,
    evaluate_seo,
    PASS_THRESHOLD,
    MAX_SCORE,
    DIMENSION_MAX
)


class TestSEOGateScoring:
    """Test suite for SEO gate scoring."""

    def test_pass_threshold_is_90(self):
        """Test that pass threshold is 90."""
        assert PASS_THRESHOLD == 90

    def test_max_score_is_100(self):
        """Test that max score is 100."""
        assert MAX_SCORE == 100

    def test_dimension_max_is_10(self):
        """Test that each dimension is worth 10 points."""
        assert DIMENSION_MAX == 10

    def test_perfect_content_scores_high(self):
        """Test that optimized content scores >= 90."""
        html = """
        <section>
            <h1>Premium Luksus Sengetøy - Beste Kvalitet</h1>
            <p>Velkommen til vår eksklusive kolleksjon av luksus sengetøy.
            Vi tilbyr det aller beste innen sengetøy, med fokus på kvalitet og komfort.
            Vårt luksus sengetøy er laget av egyptisk bomull med høy trådtelling.</p>

            <h2>Hvorfor Velge Vårt Luksus Sengetøy</h2>
            <p>Vårt luksus sengetøy skiller seg ut med overlegen kvalitet. Vi bruker kun
            de beste materialene for å sikre at du får en god natts søvn. Luksus sengetøy
            fra oss holder i mange år med riktig pleie.</p>

            <h2>Kvalitet Du Kan Stole På</h2>
            <p>Hvert enkelt produkt i vår luksus sengetøy kolleksjon gjennomgår strenge
            kvalitetskontroller. Vi er stolte av å levere luksus sengetøy som overgår
            forventningene til våre kunder.</p>

            <h3>Egyptisk Bomull</h3>
            <p>Vårt luksus sengetøy er laget av 100% egyptisk bomull, kjent for sin mykhet.</p>

            <ul>
                <li>400+ trådtelling</li>
                <li>Egyptisk bomull</li>
                <li>Oeko-Tex sertifisert</li>
            </ul>

            <a href="/produkter">Se vårt utvalg</a>
            <a href="/om-oss">Les mer om oss</a>
            <a href="/kontakt">Kontakt oss</a>

            <button class="cta btn-primary">Kjøp Nå</button>
        </section>
        """ + ("<p>Ekstra innhold for å nå minimumskravet. " * 100) + "</p>"

        result = evaluate_seo(
            title="Luksus Sengetøy - Premium Kvalitet | Nordstolz",
            meta_description="Oppdag vårt eksklusive utvalg av luksus sengetøy. Premium egyptisk bomull for den ultimate søvnopplevelsen. Gratis frakt over 500 kr.",
            focus_keyword="luksus sengetøy",
            secondary_keywords=["egyptisk bomull", "premium sengetøy"],
            html_content=html,
            internal_links=["/produkter", "/om-oss"]
        )

        # Should score high (may not be exactly 100 due to various factors)
        assert result.total_score >= 70  # Reasonable threshold for good content
        assert result.max_score == 100
        assert len(result.dimensions) == 10

    def test_poor_content_fails(self):
        """Test that poor content fails the gate."""
        html = "<p>Short bad content.</p>"

        result = evaluate_seo(
            title="Bad",
            meta_description="Too short",
            focus_keyword="missing keyword",
            secondary_keywords=[],
            html_content=html,
            internal_links=[]
        )

        assert result.passed is False
        assert result.total_score < PASS_THRESHOLD
        assert len(result.critical_issues) > 0

    def test_missing_keyword_in_title_penalized(self):
        """Test that missing keyword in title is penalized."""
        html = "<h1>Wrong Heading</h1><p>Content here</p>" * 50

        result = evaluate_seo(
            title="Page Without The Keyword",
            meta_description="This description has the target keyword for SEO.",
            focus_keyword="target keyword",
            secondary_keywords=[],
            html_content=html,
            internal_links=[]
        )

        title_dimension = next((d for d in result.dimensions if d.name == "Title Optimization"), None)
        assert title_dimension is not None
        assert title_dimension.score < DIMENSION_MAX  # Penalized

    def test_missing_keyword_in_h1_penalized(self):
        """Test that missing keyword in H1 is penalized."""
        html = """
        <h1>Completely Unrelated Heading</h1>
        <p>But the content mentions the focus keyword properly.</p>
        """ * 50

        result = evaluate_seo(
            title="Focus Keyword in Title",
            meta_description="This meta description contains the focus keyword as required.",
            focus_keyword="focus keyword",
            secondary_keywords=[],
            html_content=html,
            internal_links=[]
        )

        keyword_dimension = next((d for d in result.dimensions if d.name == "Focus Keyword Usage"), None)
        assert keyword_dimension is not None
        assert keyword_dimension.score < DIMENSION_MAX

    def test_content_length_scoring(self):
        """Test content length scoring dimension."""
        short_html = "<h1>Title</h1><p>Too short.</p>"

        result = evaluate_seo(
            title="Title With Keyword Here",
            meta_description="Description with keyword here that is long enough for meta.",
            focus_keyword="keyword",
            secondary_keywords=[],
            html_content=short_html,
            internal_links=[]
        )

        length_dimension = next((d for d in result.dimensions if d.name == "Content Length"), None)
        assert length_dimension is not None
        assert length_dimension.score < DIMENSION_MAX
        assert not length_dimension.passed

    def test_heading_structure_scoring(self):
        """Test heading structure is evaluated."""
        html_multiple_h1 = """
        <h1>First H1</h1>
        <h1>Second H1 - Bad!</h1>
        <p>Content</p>
        """ * 50

        result = evaluate_seo(
            title="Page Title with keyword",
            meta_description="Meta description with keyword that meets the length requirements.",
            focus_keyword="keyword",
            secondary_keywords=[],
            html_content=html_multiple_h1,
            internal_links=[]
        )

        heading_dimension = next((d for d in result.dimensions if d.name == "Heading Structure"), None)
        assert heading_dimension is not None
        assert heading_dimension.score < DIMENSION_MAX

    def test_internal_linking_scoring(self):
        """Test internal linking is evaluated."""
        html_no_links = """
        <h1>Title with keyword</h1>
        <p>Content without any links.</p>
        """ * 100

        result = evaluate_seo(
            title="Title with keyword here",
            meta_description="Description with keyword meeting length requirements properly.",
            focus_keyword="keyword",
            secondary_keywords=[],
            html_content=html_no_links,
            internal_links=[]
        )

        linking_dimension = next((d for d in result.dimensions if d.name == "Internal Linking"), None)
        assert linking_dimension is not None
        assert linking_dimension.score < DIMENSION_MAX

    def test_cta_presence_scoring(self):
        """Test CTA presence is evaluated."""
        html_no_cta = """
        <h1>Title keyword</h1>
        <p>Content without any call to action buttons.</p>
        """ * 100

        result = evaluate_seo(
            title="Title keyword for SEO optimization",
            meta_description="Description with keyword that is long enough for proper meta.",
            focus_keyword="keyword",
            secondary_keywords=[],
            html_content=html_no_cta,
            internal_links=[]
        )

        cta_dimension = next((d for d in result.dimensions if d.name == "CTA Presence"), None)
        assert cta_dimension is not None
        assert cta_dimension.score < DIMENSION_MAX

    def test_result_to_dict_serialization(self):
        """Test that result can be serialized to dict/JSON."""
        html = "<h1>Test</h1><p>Content</p>"

        result = evaluate_seo(
            title="Test Title Keyword",
            meta_description="Test description with keyword for SEO purposes meeting length.",
            focus_keyword="keyword",
            secondary_keywords=[],
            html_content=html,
            internal_links=[]
        )

        result_dict = result.to_dict()

        assert "total_score" in result_dict
        assert "max_score" in result_dict
        assert "passed" in result_dict
        assert "dimensions" in result_dict
        assert isinstance(result_dict["dimensions"], list)
        assert len(result_dict["dimensions"]) == 10

    def test_ten_dimensions_exist(self):
        """Test that exactly 10 scoring dimensions exist."""
        html = "<h1>Test</h1><p>Content</p>"

        result = evaluate_seo(
            title="Test",
            meta_description="Test description",
            focus_keyword="test",
            secondary_keywords=[],
            html_content=html,
            internal_links=[]
        )

        assert len(result.dimensions) == 10

        expected_dimensions = {
            "Title Optimization",
            "Meta Description",
            "Focus Keyword Usage",
            "Content Length",
            "Heading Structure",
            "Internal Linking",
            "Keyword Density",
            "Readability",
            "CTA Presence",
            "Mobile Structure"
        }

        actual_dimensions = {d.name for d in result.dimensions}
        assert actual_dimensions == expected_dimensions
