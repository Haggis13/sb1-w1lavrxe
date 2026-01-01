"""
SEO Gate Module
===============

SEO scoring system for Nordstolz pages pipeline.
Score range: 0-100, pass threshold: >= 90

Scoring dimensions (10 points each):
1. Title optimization
2. Meta description
3. Focus keyword usage
4. Content length
5. Heading structure
6. Internal linking
7. Keyword density
8. Readability
9. CTA presence
10. Mobile-friendliness (structural)
"""

import re
from dataclasses import dataclass, field, asdict
from typing import Optional

from .validators import extract_visible_text, count_visible_characters


# SEO Gate threshold
PASS_THRESHOLD = 90
MAX_SCORE = 100

# Scoring weights (each dimension is 10 points)
DIMENSION_MAX = 10


@dataclass
class SEODimension:
    """Individual SEO dimension score."""
    name: str
    score: int
    max_score: int
    passed: bool
    issues: list[str] = field(default_factory=list)
    suggestions: list[str] = field(default_factory=list)


@dataclass
class SEOGateResult:
    """Complete SEO gate evaluation result."""
    total_score: int
    max_score: int
    passed: bool
    pass_threshold: int
    dimensions: list[SEODimension]
    critical_issues: list[str] = field(default_factory=list)
    improvement_suggestions: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "total_score": self.total_score,
            "max_score": self.max_score,
            "passed": self.passed,
            "pass_threshold": self.pass_threshold,
            "dimensions": [
                {
                    "name": d.name,
                    "score": d.score,
                    "max_score": d.max_score,
                    "passed": d.passed,
                    "issues": d.issues,
                    "suggestions": d.suggestions
                }
                for d in self.dimensions
            ],
            "critical_issues": self.critical_issues,
            "improvement_suggestions": self.improvement_suggestions
        }


class SEOGate:
    """
    SEO scoring gate for page content.

    Pass threshold: 90/100
    """

    def __init__(
        self,
        title: str,
        meta_description: str,
        focus_keyword: str,
        secondary_keywords: list[str],
        html_content: str,
        internal_links: list[str],
        title_min: int = 30,
        title_max: int = 60,
        desc_min: int = 120,
        desc_max: int = 160,
        content_min: int = 2500
    ):
        self.title = title
        self.meta_description = meta_description
        self.focus_keyword = focus_keyword.lower()
        self.secondary_keywords = [k.lower() for k in secondary_keywords]
        self.html_content = html_content
        self.internal_links = internal_links

        self.title_min = title_min
        self.title_max = title_max
        self.desc_min = desc_min
        self.desc_max = desc_max
        self.content_min = content_min

        # Extract text for analysis
        self.visible_text = extract_visible_text(html_content)
        self.char_count = len(self.visible_text)
        self.word_count = len(self.visible_text.split())

    def evaluate(self) -> SEOGateResult:
        """Run full SEO evaluation and return result."""
        dimensions = [
            self._score_title(),
            self._score_meta_description(),
            self._score_focus_keyword(),
            self._score_content_length(),
            self._score_heading_structure(),
            self._score_internal_linking(),
            self._score_keyword_density(),
            self._score_readability(),
            self._score_cta_presence(),
            self._score_mobile_structure(),
        ]

        total_score = sum(d.score for d in dimensions)
        passed = total_score >= PASS_THRESHOLD

        # Collect critical issues (from failed dimensions)
        critical_issues = []
        suggestions = []
        for dim in dimensions:
            if not dim.passed:
                critical_issues.extend(dim.issues)
            suggestions.extend(dim.suggestions)

        return SEOGateResult(
            total_score=total_score,
            max_score=MAX_SCORE,
            passed=passed,
            pass_threshold=PASS_THRESHOLD,
            dimensions=dimensions,
            critical_issues=critical_issues,
            improvement_suggestions=suggestions
        )

    def _score_title(self) -> SEODimension:
        """Score title optimization (10 points)."""
        score = DIMENSION_MAX
        issues = []
        suggestions = []

        title_len = len(self.title)

        # Length check (3 points)
        if title_len < self.title_min:
            score -= 3
            issues.append(f"Title too short: {title_len} chars (min {self.title_min})")
            suggestions.append(f"Extend title to at least {self.title_min} characters")
        elif title_len > self.title_max:
            score -= 2
            issues.append(f"Title too long: {title_len} chars (max {self.title_max})")
            suggestions.append(f"Shorten title to max {self.title_max} characters")

        # Keyword in title (4 points)
        if self.focus_keyword not in self.title.lower():
            score -= 4
            issues.append(f"Focus keyword '{self.focus_keyword}' not in title")
            suggestions.append(f"Include '{self.focus_keyword}' in the title")

        # Keyword position (3 points) - should be near the beginning
        title_lower = self.title.lower()
        if self.focus_keyword in title_lower:
            position = title_lower.find(self.focus_keyword)
            if position > len(self.title) // 2:
                score -= 2
                suggestions.append("Move focus keyword closer to the beginning of title")

        return SEODimension(
            name="Title Optimization",
            score=max(0, score),
            max_score=DIMENSION_MAX,
            passed=score >= 7,
            issues=issues,
            suggestions=suggestions
        )

    def _score_meta_description(self) -> SEODimension:
        """Score meta description (10 points)."""
        score = DIMENSION_MAX
        issues = []
        suggestions = []

        desc_len = len(self.meta_description)

        # Length check (4 points)
        if desc_len < self.desc_min:
            score -= 4
            issues.append(f"Meta description too short: {desc_len} chars (min {self.desc_min})")
            suggestions.append(f"Extend meta description to at least {self.desc_min} characters")
        elif desc_len > self.desc_max:
            score -= 2
            issues.append(f"Meta description too long: {desc_len} chars (max {self.desc_max})")
            suggestions.append(f"Shorten meta description to max {self.desc_max} characters")

        # Keyword presence (4 points)
        if self.focus_keyword not in self.meta_description.lower():
            score -= 4
            issues.append(f"Focus keyword not in meta description")
            suggestions.append(f"Include '{self.focus_keyword}' in meta description")

        # Call to action words (2 points)
        cta_words = ["discover", "learn", "find", "get", "explore", "buy", "shop", "view"]
        has_cta = any(word in self.meta_description.lower() for word in cta_words)
        if not has_cta:
            score -= 2
            suggestions.append("Add action words to meta description (discover, learn, explore, etc.)")

        return SEODimension(
            name="Meta Description",
            score=max(0, score),
            max_score=DIMENSION_MAX,
            passed=score >= 7,
            issues=issues,
            suggestions=suggestions
        )

    def _score_focus_keyword(self) -> SEODimension:
        """Score focus keyword usage (10 points)."""
        score = DIMENSION_MAX
        issues = []
        suggestions = []

        content_lower = self.visible_text.lower()
        html_lower = self.html_content.lower()

        # Keyword in first paragraph (3 points)
        first_para_match = re.search(r"<p[^>]*>(.*?)</p>", self.html_content, re.IGNORECASE | re.DOTALL)
        if first_para_match:
            first_para = first_para_match.group(1).lower()
            if self.focus_keyword not in first_para:
                score -= 3
                suggestions.append("Include focus keyword in the first paragraph")

        # Keyword in H1 (4 points)
        h1_match = re.search(r"<h1[^>]*>(.*?)</h1>", self.html_content, re.IGNORECASE | re.DOTALL)
        if h1_match:
            h1_text = h1_match.group(1).lower()
            if self.focus_keyword not in h1_text:
                score -= 4
                issues.append("Focus keyword not in H1")
                suggestions.append("Include focus keyword in the main H1 heading")
        else:
            score -= 4
            issues.append("No H1 heading found")
            suggestions.append("Add an H1 heading with the focus keyword")

        # Keyword in subheadings (3 points)
        subheading_matches = re.findall(r"<h[2-3][^>]*>(.*?)</h[2-3]>", self.html_content, re.IGNORECASE | re.DOTALL)
        keyword_in_subheadings = any(self.focus_keyword in h.lower() for h in subheading_matches)
        if not keyword_in_subheadings and subheading_matches:
            score -= 2
            suggestions.append("Include focus keyword in at least one H2 or H3 heading")

        return SEODimension(
            name="Focus Keyword Usage",
            score=max(0, score),
            max_score=DIMENSION_MAX,
            passed=score >= 7,
            issues=issues,
            suggestions=suggestions
        )

    def _score_content_length(self) -> SEODimension:
        """Score content length (10 points)."""
        score = DIMENSION_MAX
        issues = []
        suggestions = []

        if self.char_count < self.content_min:
            # Calculate how much is missing
            missing = self.content_min - self.char_count
            percentage = (self.char_count / self.content_min) * 100

            if percentage < 50:
                score = 0
                issues.append(f"Content severely too short: {self.char_count} chars (need {self.content_min})")
            elif percentage < 75:
                score = 3
                issues.append(f"Content too short: {self.char_count} chars (need {self.content_min})")
            else:
                score = 6
                issues.append(f"Content slightly short: {self.char_count} chars (need {self.content_min})")

            suggestions.append(f"Add {missing} more characters of content")
        else:
            # Bonus considerations for very long content
            if self.char_count > 5000:
                suggestions.append("Consider breaking very long content into sections with clear headings")

        return SEODimension(
            name="Content Length",
            score=score,
            max_score=DIMENSION_MAX,
            passed=score >= 7,
            issues=issues,
            suggestions=suggestions
        )

    def _score_heading_structure(self) -> SEODimension:
        """Score heading structure (10 points)."""
        score = DIMENSION_MAX
        issues = []
        suggestions = []

        # Count headings
        h1_count = len(re.findall(r"<h1[^>]*>", self.html_content, re.IGNORECASE))
        h2_count = len(re.findall(r"<h2[^>]*>", self.html_content, re.IGNORECASE))
        h3_count = len(re.findall(r"<h3[^>]*>", self.html_content, re.IGNORECASE))

        # Exactly one H1 (4 points)
        if h1_count == 0:
            score -= 4
            issues.append("No H1 heading found")
            suggestions.append("Add exactly one H1 heading")
        elif h1_count > 1:
            score -= 3
            issues.append(f"Multiple H1 headings found: {h1_count}")
            suggestions.append("Use only one H1 heading per page")

        # At least 2 H2s (3 points)
        if h2_count < 2:
            score -= 3
            issues.append(f"Too few H2 headings: {h2_count}")
            suggestions.append("Add at least 2 H2 headings to structure content")

        # Hierarchy check (3 points)
        # Check if H3 appears before H2
        h2_pos = self.html_content.lower().find("<h2")
        h3_pos = self.html_content.lower().find("<h3")
        if h3_pos != -1 and (h2_pos == -1 or h3_pos < h2_pos):
            score -= 2
            issues.append("H3 appears before H2 - improper heading hierarchy")
            suggestions.append("Ensure heading hierarchy: H1 > H2 > H3")

        return SEODimension(
            name="Heading Structure",
            score=max(0, score),
            max_score=DIMENSION_MAX,
            passed=score >= 7,
            issues=issues,
            suggestions=suggestions
        )

    def _score_internal_linking(self) -> SEODimension:
        """Score internal linking (10 points)."""
        score = DIMENSION_MAX
        issues = []
        suggestions = []

        # Count internal links in content
        link_matches = re.findall(r'<a[^>]+href=["\']([^"\']+)["\']', self.html_content, re.IGNORECASE)
        internal_count = sum(1 for link in link_matches if link.startswith("/") or "nordstolz" in link.lower())

        # Minimum 2 internal links (6 points)
        if internal_count < 2:
            score -= 6
            issues.append(f"Too few internal links: {internal_count} (need at least 2)")
            suggestions.append("Add at least 2 internal links to related pages")
        elif internal_count < 3:
            score -= 2
            suggestions.append("Consider adding more internal links for better navigation")

        # Check if links have descriptive anchor text (4 points)
        anchor_issues = 0
        for match in re.finditer(r'<a[^>]+href=["\'][^"\']+["\'][^>]*>(.*?)</a>', self.html_content, re.IGNORECASE | re.DOTALL):
            anchor = match.group(1).strip()
            anchor_text = re.sub(r'<[^>]+>', '', anchor).strip()
            if anchor_text.lower() in ["click here", "here", "read more", "link"]:
                anchor_issues += 1

        if anchor_issues > 0:
            score -= min(3, anchor_issues)
            suggestions.append("Use descriptive anchor text instead of 'click here' or 'read more'")

        return SEODimension(
            name="Internal Linking",
            score=max(0, score),
            max_score=DIMENSION_MAX,
            passed=score >= 7,
            issues=issues,
            suggestions=suggestions
        )

    def _score_keyword_density(self) -> SEODimension:
        """Score keyword density (10 points)."""
        score = DIMENSION_MAX
        issues = []
        suggestions = []

        if self.word_count == 0:
            return SEODimension(
                name="Keyword Density",
                score=0,
                max_score=DIMENSION_MAX,
                passed=False,
                issues=["No content to analyze"],
                suggestions=["Add content to the page"]
            )

        # Calculate keyword density
        keyword_count = self.visible_text.lower().count(self.focus_keyword)
        keyword_words = len(self.focus_keyword.split())
        density = (keyword_count * keyword_words / self.word_count) * 100

        # Ideal density: 0.5% - 2.5%
        if density < 0.5:
            score -= 5
            issues.append(f"Keyword density too low: {density:.1f}%")
            suggestions.append(f"Increase usage of '{self.focus_keyword}' (target 1-2%)")
        elif density > 2.5:
            score -= 4
            issues.append(f"Keyword density too high: {density:.1f}% (keyword stuffing risk)")
            suggestions.append(f"Reduce usage of '{self.focus_keyword}' to avoid over-optimization")

        # Check secondary keywords (3 points)
        secondary_found = sum(1 for kw in self.secondary_keywords if kw in self.visible_text.lower())
        if len(self.secondary_keywords) > 0:
            secondary_ratio = secondary_found / len(self.secondary_keywords)
            if secondary_ratio < 0.5:
                score -= 2
                suggestions.append("Include more secondary keywords naturally in content")

        return SEODimension(
            name="Keyword Density",
            score=max(0, score),
            max_score=DIMENSION_MAX,
            passed=score >= 7,
            issues=issues,
            suggestions=suggestions
        )

    def _score_readability(self) -> SEODimension:
        """Score readability (10 points)."""
        score = DIMENSION_MAX
        issues = []
        suggestions = []

        # Simple readability checks
        sentences = re.split(r'[.!?]+', self.visible_text)
        sentences = [s.strip() for s in sentences if s.strip()]

        if not sentences:
            return SEODimension(
                name="Readability",
                score=0,
                max_score=DIMENSION_MAX,
                passed=False,
                issues=["No sentences found"],
                suggestions=["Add readable content with proper sentences"]
            )

        # Average sentence length (4 points)
        avg_sentence_length = sum(len(s.split()) for s in sentences) / len(sentences)
        if avg_sentence_length > 25:
            score -= 4
            issues.append(f"Sentences too long: avg {avg_sentence_length:.0f} words")
            suggestions.append("Shorten sentences for better readability (target: 15-20 words)")
        elif avg_sentence_length > 20:
            score -= 2
            suggestions.append("Consider shortening some sentences")

        # Paragraph structure (3 points)
        paragraphs = re.findall(r'<p[^>]*>(.*?)</p>', self.html_content, re.IGNORECASE | re.DOTALL)
        if len(paragraphs) < 3:
            score -= 3
            issues.append(f"Too few paragraphs: {len(paragraphs)}")
            suggestions.append("Break content into more paragraphs for easier reading")

        # Check for bullet points or lists (3 points)
        has_lists = bool(re.search(r'<[uo]l[^>]*>', self.html_content, re.IGNORECASE))
        if not has_lists and self.char_count > 1500:
            score -= 2
            suggestions.append("Consider adding bullet points or lists to break up content")

        return SEODimension(
            name="Readability",
            score=max(0, score),
            max_score=DIMENSION_MAX,
            passed=score >= 7,
            issues=issues,
            suggestions=suggestions
        )

    def _score_cta_presence(self) -> SEODimension:
        """Score CTA presence (10 points)."""
        score = DIMENSION_MAX
        issues = []
        suggestions = []

        # Check for CTA elements
        has_button = bool(re.search(
            r'class=["\'][^"\']*(?:cta|button|btn)[^"\']*["\']',
            self.html_content,
            re.IGNORECASE
        ))

        has_cta_link = bool(re.search(
            r'<a[^>]+(?:class=["\'][^"\']*cta|href=["\'][^"\']*(?:contact|buy|shop|order))',
            self.html_content,
            re.IGNORECASE
        ))

        if not has_button and not has_cta_link:
            score -= 7
            issues.append("No clear CTA button or link found")
            suggestions.append("Add a prominent call-to-action button")
        elif not has_button:
            score -= 3
            suggestions.append("Consider adding a styled CTA button for better conversion")

        # Multiple CTAs for long content (3 points)
        if self.char_count > 3000:
            cta_count = len(re.findall(r'class=["\'][^"\']*(?:cta|button|btn)', self.html_content, re.IGNORECASE))
            if cta_count < 2:
                score -= 2
                suggestions.append("Add multiple CTAs for long-form content")

        return SEODimension(
            name="CTA Presence",
            score=max(0, score),
            max_score=DIMENSION_MAX,
            passed=score >= 7,
            issues=issues,
            suggestions=suggestions
        )

    def _score_mobile_structure(self) -> SEODimension:
        """Score mobile-friendliness of structure (10 points)."""
        score = DIMENSION_MAX
        issues = []
        suggestions = []

        # Check for responsive containers (4 points)
        has_container = bool(re.search(
            r'class=["\'][^"\']*(?:container|wrapper|row|col|flex|grid)[^"\']*["\']',
            self.html_content,
            re.IGNORECASE
        ))

        if not has_container:
            score -= 3
            suggestions.append("Use responsive container classes for mobile layout")

        # Check for large fixed widths (3 points)
        fixed_widths = re.findall(r'width:\s*(\d+)px', self.html_content)
        large_fixed = [int(w) for w in fixed_widths if int(w) > 400]
        if large_fixed:
            score -= 3
            issues.append(f"Large fixed widths found: {large_fixed}")
            suggestions.append("Avoid fixed widths > 400px; use percentages or max-width")

        # Check for touch-friendly elements (3 points)
        # Buttons and links should be reasonably sized
        small_text_elements = re.findall(r'font-size:\s*(\d+)(?:px|pt)', self.html_content)
        tiny_fonts = [int(s) for s in small_text_elements if int(s) < 14]
        if tiny_fonts:
            score -= 2
            suggestions.append("Ensure minimum font size of 14px for mobile readability")

        return SEODimension(
            name="Mobile Structure",
            score=max(0, score),
            max_score=DIMENSION_MAX,
            passed=score >= 7,
            issues=issues,
            suggestions=suggestions
        )


def evaluate_seo(
    title: str,
    meta_description: str,
    focus_keyword: str,
    secondary_keywords: list[str],
    html_content: str,
    internal_links: list[str] = None
) -> SEOGateResult:
    """
    Convenience function to evaluate SEO for a page.

    Args:
        title: Page title
        meta_description: Meta description
        focus_keyword: Primary SEO keyword
        secondary_keywords: List of secondary keywords
        html_content: Full HTML content
        internal_links: List of internal link URLs

    Returns:
        SEOGateResult with full evaluation
    """
    gate = SEOGate(
        title=title,
        meta_description=meta_description,
        focus_keyword=focus_keyword,
        secondary_keywords=secondary_keywords or [],
        html_content=html_content,
        internal_links=internal_links or []
    )
    return gate.evaluate()
