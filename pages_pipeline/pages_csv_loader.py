"""
Pages CSV Loader
================

Handles CSV parsing with strict validation for the Nordstolz pages pipeline.
All cells must be non-empty (hard stop on empty cells).

CSV Schema:
-----------
| Column | Required | Description |
|--------|----------|-------------|
| slug | Yes | URL slug (lowercase, hyphens only) |
| title | Yes | Page title (SEO optimized) |
| meta_description | Yes | Meta description (120-160 chars) |
| focus_keyword | Yes | Primary SEO keyword |
| secondary_keywords | Yes | Comma-separated secondary keywords |
| hero_headline | Yes | Main H1 headline |
| hero_subheadline | Yes | Subheadline for hero section |
| content_intro | Yes | Introduction paragraph |
| content_body | Yes | Main content (can be multi-paragraph) |
| trust_points | Yes | Comma-separated trust indicators |
| cta_text | Yes | Call-to-action button text |
| cta_url | Yes | CTA destination URL |
| internal_links | Yes | Comma-separated internal link URLs |

"""

import csv
import json
import re
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Optional

REQUIRED_COLUMNS = [
    "slug",
    "title",
    "meta_description",
    "focus_keyword",
    "secondary_keywords",
    "hero_headline",
    "hero_subheadline",
    "content_intro",
    "content_body",
    "trust_points",
    "cta_text",
    "cta_url",
    "internal_links",
]


@dataclass
class PageData:
    """Represents a single page from CSV."""
    slug: str
    title: str
    meta_description: str
    focus_keyword: str
    secondary_keywords: list[str] = field(default_factory=list)
    hero_headline: str = ""
    hero_subheadline: str = ""
    content_intro: str = ""
    content_body: str = ""
    trust_points: list[str] = field(default_factory=list)
    cta_text: str = ""
    cta_url: str = ""
    internal_links: list[str] = field(default_factory=list)

    # Generated fields
    full_content_html: str = ""
    seo_score: int = 0
    seo_details: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    @classmethod
    def from_row(cls, row: dict) -> "PageData":
        """Create PageData from CSV row dict."""
        return cls(
            slug=cls._clean_slug(row.get("slug", "")),
            title=row.get("title", "").strip(),
            meta_description=row.get("meta_description", "").strip(),
            focus_keyword=row.get("focus_keyword", "").strip().lower(),
            secondary_keywords=cls._parse_list(row.get("secondary_keywords", "")),
            hero_headline=row.get("hero_headline", "").strip(),
            hero_subheadline=row.get("hero_subheadline", "").strip(),
            content_intro=row.get("content_intro", "").strip(),
            content_body=row.get("content_body", "").strip(),
            trust_points=cls._parse_list(row.get("trust_points", "")),
            cta_text=row.get("cta_text", "").strip(),
            cta_url=row.get("cta_url", "").strip(),
            internal_links=cls._parse_list(row.get("internal_links", "")),
        )

    @staticmethod
    def _clean_slug(slug: str) -> str:
        """Normalize slug to lowercase with hyphens."""
        slug = slug.strip().lower()
        slug = re.sub(r"[^a-z0-9-]", "-", slug)
        slug = re.sub(r"-+", "-", slug)
        return slug.strip("-")

    @staticmethod
    def _parse_list(value: str) -> list[str]:
        """Parse comma-separated string into list."""
        if not value or not value.strip():
            return []
        return [item.strip() for item in value.split(",") if item.strip()]


@dataclass
class CSVValidationError:
    """Represents a validation error in CSV."""
    row_number: int
    column: str
    message: str
    value: str = ""


class PagesCSVLoader:
    """
    Loads and validates pages CSV files.

    Hard requirements:
    - All required columns must exist
    - No empty cells allowed (hard stop)
    - Slug must be valid URL format
    """

    def __init__(self, csv_path: str | Path):
        self.csv_path = Path(csv_path)
        self.pages: list[PageData] = []
        self.errors: list[CSVValidationError] = []
        self.is_valid = False

    def load(self) -> tuple[list[PageData], list[CSVValidationError]]:
        """
        Load and validate CSV file.

        Returns:
            Tuple of (pages list, errors list)
        """
        if not self.csv_path.exists():
            self.errors.append(CSVValidationError(
                row_number=0,
                column="file",
                message=f"CSV file not found: {self.csv_path}"
            ))
            return [], self.errors

        try:
            with open(self.csv_path, "r", encoding="utf-8-sig") as f:
                # Detect delimiter
                sample = f.read(4096)
                f.seek(0)

                try:
                    dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
                except csv.Error:
                    dialect = csv.excel

                reader = csv.DictReader(f, dialect=dialect)

                # Validate columns
                if reader.fieldnames is None:
                    self.errors.append(CSVValidationError(
                        row_number=0,
                        column="header",
                        message="CSV file has no header row"
                    ))
                    return [], self.errors

                missing_cols = set(REQUIRED_COLUMNS) - set(reader.fieldnames)
                if missing_cols:
                    self.errors.append(CSVValidationError(
                        row_number=0,
                        column="header",
                        message=f"Missing required columns: {', '.join(sorted(missing_cols))}"
                    ))
                    return [], self.errors

                # Process rows
                for row_num, row in enumerate(reader, start=2):
                    row_errors = self._validate_row(row_num, row)
                    if row_errors:
                        self.errors.extend(row_errors)
                    else:
                        self.pages.append(PageData.from_row(row))

        except UnicodeDecodeError as e:
            self.errors.append(CSVValidationError(
                row_number=0,
                column="file",
                message=f"File encoding error: {e}. Ensure UTF-8 encoding."
            ))
        except csv.Error as e:
            self.errors.append(CSVValidationError(
                row_number=0,
                column="file",
                message=f"CSV parsing error: {e}"
            ))

        self.is_valid = len(self.errors) == 0 and len(self.pages) > 0
        return self.pages, self.errors

    def _validate_row(self, row_num: int, row: dict) -> list[CSVValidationError]:
        """Validate a single CSV row. Returns list of errors."""
        errors = []

        for col in REQUIRED_COLUMNS:
            value = row.get(col, "")

            # Check for empty cells (HARD STOP)
            if value is None or str(value).strip() == "":
                errors.append(CSVValidationError(
                    row_number=row_num,
                    column=col,
                    message=f"Empty cell not allowed",
                    value=""
                ))
                continue

            value = str(value).strip()

            # Specific validations
            if col == "slug":
                if not re.match(r"^[a-z0-9-]+$", value.lower()):
                    errors.append(CSVValidationError(
                        row_number=row_num,
                        column=col,
                        message="Slug must contain only lowercase letters, numbers, and hyphens",
                        value=value
                    ))

            elif col == "meta_description":
                if len(value) < 50:
                    errors.append(CSVValidationError(
                        row_number=row_num,
                        column=col,
                        message=f"Meta description too short ({len(value)} chars, min 50)",
                        value=value[:50] + "..."
                    ))
                elif len(value) > 200:
                    errors.append(CSVValidationError(
                        row_number=row_num,
                        column=col,
                        message=f"Meta description too long ({len(value)} chars, max 200)",
                        value=value[:50] + "..."
                    ))

            elif col == "cta_url":
                if not (value.startswith("/") or value.startswith("http")):
                    errors.append(CSVValidationError(
                        row_number=row_num,
                        column=col,
                        message="CTA URL must start with / or http",
                        value=value
                    ))

        return errors

    def generate_error_report(self, output_path: str | Path) -> None:
        """Generate JSON error report."""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        report = {
            "csv_file": str(self.csv_path),
            "is_valid": self.is_valid,
            "total_rows": len(self.pages) + len(self.errors),
            "valid_pages": len(self.pages),
            "error_count": len(self.errors),
            "errors": [
                {
                    "row": e.row_number,
                    "column": e.column,
                    "message": e.message,
                    "value": e.value
                }
                for e in self.errors
            ]
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)


def load_pages_csv(csv_path: str | Path) -> tuple[list[PageData], list[CSVValidationError]]:
    """
    Convenience function to load and validate a pages CSV.

    Args:
        csv_path: Path to the CSV file

    Returns:
        Tuple of (pages list, errors list)
    """
    loader = PagesCSVLoader(csv_path)
    return loader.load()
