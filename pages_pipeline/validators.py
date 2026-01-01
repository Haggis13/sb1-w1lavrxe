"""
Validators Module
=================

Content and structure validation for the Nordstolz pages pipeline.

Key validations:
- Content minimum length (2500 visible characters)
- HTML structure validation
- Required elements check
"""

import re
from html.parser import HTMLParser
from dataclasses import dataclass
from typing import Optional

# Minimum visible content length (hard requirement)
MIN_CONTENT_LENGTH = 2500


class HTMLTextExtractor(HTMLParser):
    """Extract visible text from HTML."""

    def __init__(self):
        super().__init__()
        self.text_parts: list[str] = []
        self._skip = False
        self._skip_tags = {"script", "style", "head", "meta", "link"}

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag.lower() in self._skip_tags:
            self._skip = True

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in self._skip_tags:
            self._skip = False

    def handle_data(self, data: str) -> None:
        if not self._skip:
            text = data.strip()
            if text:
                self.text_parts.append(text)

    def get_text(self) -> str:
        return " ".join(self.text_parts)


def extract_visible_text(html: str) -> str:
    """Extract visible text from HTML content."""
    if not html:
        return ""

    parser = HTMLTextExtractor()
    try:
        parser.feed(html)
        return parser.get_text()
    except Exception:
        # Fallback: strip tags with regex
        text = re.sub(r"<[^>]+>", " ", html)
        text = re.sub(r"\s+", " ", text)
        return text.strip()


def count_visible_characters(html: str) -> int:
    """Count visible characters in HTML content."""
    text = extract_visible_text(html)
    return len(text)


@dataclass
class ContentValidationResult:
    """Result of content validation."""
    is_valid: bool
    visible_char_count: int
    min_required: int
    missing_chars: int
    headings_count: int
    paragraphs_count: int
    internal_links_count: int
    has_cta: bool
    issues: list[str]


def validate_content_length(html: str, min_length: int = MIN_CONTENT_LENGTH) -> ContentValidationResult:
    """
    Validate that HTML content meets minimum length requirements.

    Args:
        html: HTML content to validate
        min_length: Minimum required visible characters

    Returns:
        ContentValidationResult with validation details
    """
    issues = []

    # Count visible characters
    visible_count = count_visible_characters(html)
    missing = max(0, min_length - visible_count)

    if visible_count < min_length:
        issues.append(
            f"Content too short: {visible_count} chars (need {min_length}, missing {missing})"
        )

    # Count structural elements
    headings = len(re.findall(r"<h[1-6][^>]*>", html, re.IGNORECASE))
    paragraphs = len(re.findall(r"<p[^>]*>", html, re.IGNORECASE))
    internal_links = len(re.findall(r'<a[^>]+href=["\'][^"\']*["\']', html, re.IGNORECASE))

    # Check for CTA
    has_cta = bool(re.search(
        r'class=["\'][^"\']*(?:cta|button|btn)[^"\']*["\']',
        html,
        re.IGNORECASE
    ))

    # Structural requirements
    if headings < 3:
        issues.append(f"Too few headings: {headings} (need at least 3)")

    if paragraphs < 3:
        issues.append(f"Too few paragraphs: {paragraphs} (need at least 3)")

    if internal_links < 2:
        issues.append(f"Too few internal links: {internal_links} (need at least 2)")

    if not has_cta:
        issues.append("No CTA button found in content")

    return ContentValidationResult(
        is_valid=len(issues) == 0,
        visible_char_count=visible_count,
        min_required=min_length,
        missing_chars=missing,
        headings_count=headings,
        paragraphs_count=paragraphs,
        internal_links_count=internal_links,
        has_cta=has_cta,
        issues=issues
    )


@dataclass
class SlugValidationResult:
    """Result of slug validation."""
    is_valid: bool
    original: str
    normalized: str
    issues: list[str]


def validate_slug(slug: str) -> SlugValidationResult:
    """
    Validate and normalize a URL slug.

    Args:
        slug: The slug to validate

    Returns:
        SlugValidationResult with normalized slug and any issues
    """
    issues = []
    original = slug

    if not slug:
        issues.append("Slug cannot be empty")
        return SlugValidationResult(False, original, "", issues)

    # Normalize
    normalized = slug.strip().lower()
    normalized = re.sub(r"[^a-z0-9-]", "-", normalized)
    normalized = re.sub(r"-+", "-", normalized)
    normalized = normalized.strip("-")

    if not normalized:
        issues.append("Slug results in empty string after normalization")
    elif len(normalized) < 3:
        issues.append(f"Slug too short: {len(normalized)} chars (min 3)")
    elif len(normalized) > 100:
        issues.append(f"Slug too long: {len(normalized)} chars (max 100)")

    if normalized != original:
        issues.append(f"Slug was normalized from '{original}' to '{normalized}'")

    return SlugValidationResult(
        is_valid=len([i for i in issues if not i.startswith("Slug was normalized")]) == 0,
        original=original,
        normalized=normalized,
        issues=issues
    )


@dataclass
class MetaValidationResult:
    """Result of meta validation."""
    is_valid: bool
    title_length: int
    description_length: int
    keyword_in_title: bool
    keyword_in_description: bool
    issues: list[str]


def validate_meta(
    title: str,
    description: str,
    focus_keyword: str,
    title_max: int = 60,
    title_min: int = 30,
    desc_max: int = 160,
    desc_min: int = 120
) -> MetaValidationResult:
    """
    Validate meta title and description for SEO.

    Args:
        title: Page title
        description: Meta description
        focus_keyword: Primary SEO keyword

    Returns:
        MetaValidationResult with validation details
    """
    issues = []

    title_len = len(title)
    desc_len = len(description)
    keyword_lower = focus_keyword.lower()

    # Title validation
    if title_len < title_min:
        issues.append(f"Title too short: {title_len} chars (min {title_min})")
    elif title_len > title_max:
        issues.append(f"Title too long: {title_len} chars (max {title_max})")

    # Description validation
    if desc_len < desc_min:
        issues.append(f"Description too short: {desc_len} chars (min {desc_min})")
    elif desc_len > desc_max:
        issues.append(f"Description too long: {desc_len} chars (max {desc_max})")

    # Keyword presence
    keyword_in_title = keyword_lower in title.lower()
    keyword_in_desc = keyword_lower in description.lower()

    if not keyword_in_title:
        issues.append(f"Focus keyword '{focus_keyword}' not found in title")

    if not keyword_in_desc:
        issues.append(f"Focus keyword '{focus_keyword}' not found in description")

    return MetaValidationResult(
        is_valid=len(issues) == 0,
        title_length=title_len,
        description_length=desc_len,
        keyword_in_title=keyword_in_title,
        keyword_in_description=keyword_in_desc,
        issues=issues
    )


def validate_all(
    html: str,
    title: str,
    description: str,
    focus_keyword: str,
    slug: str
) -> dict:
    """
    Run all validations and return combined result.

    Returns dict with:
    - is_valid: bool
    - content: ContentValidationResult
    - meta: MetaValidationResult
    - slug: SlugValidationResult
    - all_issues: list[str]
    """
    content_result = validate_content_length(html)
    meta_result = validate_meta(title, description, focus_keyword)
    slug_result = validate_slug(slug)

    all_issues = (
        content_result.issues +
        meta_result.issues +
        [i for i in slug_result.issues if not i.startswith("Slug was normalized")]
    )

    return {
        "is_valid": content_result.is_valid and meta_result.is_valid and slug_result.is_valid,
        "content": content_result,
        "meta": meta_result,
        "slug": slug_result,
        "all_issues": all_issues
    }
