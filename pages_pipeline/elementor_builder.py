"""
Elementor Builder Module
========================

Generates Elementor Pro JSON for WordPress pages.
Uses flexbox containers (not legacy sections) for modern layout.

Structure:
- Containers only (no sections/columns)
- Mobile-first responsive design
- Porto-compatible CSS classes
- Core widgets with fallback support

Widget mapping:
- Heading widget for H1-H6
- Text Editor for paragraphs
- Button for CTAs
- Icon List for features
- Divider for separation
"""

import json
import uuid
from typing import Optional, Any
from pathlib import Path
from dataclasses import dataclass, field


def generate_id() -> str:
    """Generate unique Elementor element ID."""
    return uuid.uuid4().hex[:7]


@dataclass
class ElementorWidget:
    """Represents an Elementor widget."""
    id: str
    widget_type: str
    settings: dict = field(default_factory=dict)
    elements: list = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "elType": "widget",
            "widgetType": self.widget_type,
            "settings": self.settings,
            "elements": []
        }


@dataclass
class ElementorContainer:
    """Represents an Elementor container (flexbox)."""
    id: str
    settings: dict = field(default_factory=dict)
    elements: list = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "elType": "container",
            "settings": self.settings,
            "elements": [e.to_dict() if hasattr(e, 'to_dict') else e for e in self.elements]
        }


class ElementorBuilder:
    """
    Builds Elementor JSON for pages.

    Features:
    - Flexbox containers (modern Elementor)
    - Mobile-first responsive settings
    - Porto-compatible classes
    - Core widgets only
    """

    def __init__(self, ruleset_path: Optional[str | Path] = None):
        """Initialize with optional design ruleset."""
        self.ruleset = self._load_ruleset(ruleset_path)

    def _load_ruleset(self, path: Optional[str | Path]) -> dict:
        """Load design ruleset or use defaults."""
        if path and Path(path).exists():
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)

        return {
            "colors": {
                "primary": "#1a1a2e",
                "secondary": "#16213e",
                "accent": "#e94560",
                "background": "#ffffff",
                "background_alt": "#f8f9fa",
                "text_primary": "#1a1a2e",
                "text_light": "#ffffff"
            },
            "typography": {
                "font_family_heading": "Playfair Display",
                "font_family_body": "Open Sans"
            },
            "spacing": {
                "section_padding_mobile": {"top": "40", "right": "20", "bottom": "40", "left": "20"},
                "section_padding_desktop": {"top": "80", "right": "40", "bottom": "80", "left": "40"}
            },
            "elementor": {
                "container_classes": {
                    "hero": "nordstolz-hero porto-section",
                    "trust": "nordstolz-trust porto-trust-bar",
                    "content": "nordstolz-content porto-content",
                    "proof": "nordstolz-proof porto-testimonials",
                    "cta": "nordstolz-cta porto-cta"
                }
            }
        }

    def build_page_json(
        self,
        title: str,
        hero_headline: str,
        hero_subheadline: str,
        content_intro: str,
        content_body: str,
        trust_points: list[str],
        cta_text: str,
        cta_url: str,
        focus_keyword: str,
        secondary_keywords: list[str] = None,
        internal_links: list[str] = None
    ) -> list[dict]:
        """
        Build complete Elementor page JSON.

        Returns:
            List of container dicts for _elementor_data
        """
        containers = []

        # Hero Section
        containers.append(self._build_hero_container(
            headline=hero_headline,
            subheadline=hero_subheadline,
            keyword=focus_keyword
        ))

        # Trust Section
        containers.append(self._build_trust_container(trust_points))

        # Content Section
        containers.append(self._build_content_container(
            intro=content_intro,
            body=content_body,
            keyword=focus_keyword,
            secondary_keywords=secondary_keywords or [],
            internal_links=internal_links or []
        ))

        # Proof Section
        containers.append(self._build_proof_container(focus_keyword))

        # CTA Section
        containers.append(self._build_cta_container(cta_text, cta_url, focus_keyword))

        return containers

    def _build_hero_container(self, headline: str, subheadline: str, keyword: str) -> dict:
        """Build hero section container."""
        # Ensure keyword in headline
        if keyword.lower() not in headline.lower():
            headline = f"{headline} - {keyword.title()}"

        container_id = generate_id()

        # Mobile-first responsive padding
        padding = {
            "unit": "px",
            "top": "60",
            "right": "20",
            "bottom": "60",
            "left": "20",
            "isLinked": False
        }
        padding_tablet = {
            "unit": "px",
            "top": "80",
            "right": "40",
            "bottom": "80",
            "left": "40",
            "isLinked": False
        }
        padding_desktop = {
            "unit": "px",
            "top": "120",
            "right": "60",
            "bottom": "120",
            "left": "60",
            "isLinked": False
        }

        return {
            "id": container_id,
            "elType": "container",
            "settings": {
                "container_type": "flex",
                "flex_direction": "column",
                "flex_align_items": "center",
                "flex_justify_content": "center",
                "content_width": "boxed",
                "boxed_width": {"unit": "px", "size": 1200},
                "min_height": {"unit": "vh", "size": 60},
                "min_height_tablet": {"unit": "vh", "size": 50},
                "min_height_mobile": {"unit": "vh", "size": 40},
                "padding": padding,
                "padding_tablet": padding_tablet,
                "padding_desktop": padding_desktop,
                "background_background": "classic",
                "background_color": self.ruleset["colors"]["primary"],
                "css_classes": self.ruleset.get("elementor", {}).get("container_classes", {}).get("hero", "nordstolz-hero")
            },
            "elements": [
                # H1 Heading
                {
                    "id": generate_id(),
                    "elType": "widget",
                    "widgetType": "heading",
                    "settings": {
                        "title": headline,
                        "header_size": "h1",
                        "align": "center",
                        "align_tablet": "center",
                        "align_mobile": "center",
                        "title_color": self.ruleset["colors"].get("text_light", "#ffffff"),
                        "typography_typography": "custom",
                        "typography_font_family": self.ruleset["typography"]["font_family_heading"],
                        "typography_font_size": {"unit": "px", "size": 48},
                        "typography_font_size_tablet": {"unit": "px", "size": 36},
                        "typography_font_size_mobile": {"unit": "px", "size": 28},
                        "typography_font_weight": "700",
                        "typography_line_height": {"unit": "em", "size": 1.2}
                    },
                    "elements": []
                },
                # Subheadline
                {
                    "id": generate_id(),
                    "elType": "widget",
                    "widgetType": "text-editor",
                    "settings": {
                        "editor": f"<p style=\"text-align: center;\">{subheadline}</p>",
                        "align": "center",
                        "text_color": self.ruleset["colors"].get("text_light", "#ffffff"),
                        "typography_typography": "custom",
                        "typography_font_family": self.ruleset["typography"]["font_family_body"],
                        "typography_font_size": {"unit": "px", "size": 20},
                        "typography_font_size_tablet": {"unit": "px", "size": 18},
                        "typography_font_size_mobile": {"unit": "px", "size": 16},
                        "_margin": {"unit": "px", "top": "20", "right": "0", "bottom": "0", "left": "0", "isLinked": False}
                    },
                    "elements": []
                }
            ]
        }

    def _build_trust_container(self, trust_points: list[str]) -> dict:
        """Build trust indicators container."""
        if not trust_points:
            trust_points = ["Premium kvalitet", "Norsk design", "Rask levering", "Trygg betaling"]

        container_id = generate_id()

        # Build icon list items
        icon_list_items = [
            {"text": point, "selected_icon": {"value": "fas fa-check", "library": "fa-solid"}}
            for point in trust_points
        ]

        return {
            "id": container_id,
            "elType": "container",
            "settings": {
                "container_type": "flex",
                "flex_direction": "row",
                "flex_direction_mobile": "column",
                "flex_align_items": "center",
                "flex_justify_content": "center",
                "flex_gap": {"unit": "px", "size": 40},
                "flex_gap_mobile": {"unit": "px", "size": 20},
                "content_width": "boxed",
                "boxed_width": {"unit": "px", "size": 1200},
                "padding": {
                    "unit": "px",
                    "top": "30",
                    "right": "20",
                    "bottom": "30",
                    "left": "20",
                    "isLinked": False
                },
                "background_background": "classic",
                "background_color": self.ruleset["colors"].get("background_alt", "#f8f9fa"),
                "css_classes": self.ruleset.get("elementor", {}).get("container_classes", {}).get("trust", "nordstolz-trust")
            },
            "elements": [
                {
                    "id": generate_id(),
                    "elType": "widget",
                    "widgetType": "icon-list",
                    "settings": {
                        "icon_list": icon_list_items,
                        "view": "inline",
                        "icon_color": self.ruleset["colors"].get("accent", "#e94560"),
                        "text_color": self.ruleset["colors"].get("text_primary", "#1a1a2e"),
                        "typography_typography": "custom",
                        "typography_font_family": self.ruleset["typography"]["font_family_body"],
                        "typography_font_size": {"unit": "px", "size": 16},
                        "typography_font_weight": "600"
                    },
                    "elements": []
                }
            ]
        }

    def _build_content_container(
        self,
        intro: str,
        body: str,
        keyword: str,
        secondary_keywords: list[str],
        internal_links: list[str]
    ) -> dict:
        """Build main content container."""
        container_id = generate_id()
        elements = []

        # Intro paragraph
        elements.append({
            "id": generate_id(),
            "elType": "widget",
            "widgetType": "text-editor",
            "settings": {
                "editor": f"<p class=\"lead\">{intro}</p>",
                "text_color": self.ruleset["colors"].get("text_primary", "#1a1a2e"),
                "typography_typography": "custom",
                "typography_font_family": self.ruleset["typography"]["font_family_body"],
                "typography_font_size": {"unit": "px", "size": 18},
                "typography_font_size_mobile": {"unit": "px", "size": 16},
                "typography_line_height": {"unit": "em", "size": 1.6}
            },
            "elements": []
        })

        # First H2
        elements.append({
            "id": generate_id(),
            "elType": "widget",
            "widgetType": "heading",
            "settings": {
                "title": f"Hvorfor velge {keyword.title()}",
                "header_size": "h2",
                "title_color": self.ruleset["colors"].get("text_primary", "#1a1a2e"),
                "typography_typography": "custom",
                "typography_font_family": self.ruleset["typography"]["font_family_heading"],
                "typography_font_size": {"unit": "px", "size": 32},
                "typography_font_size_mobile": {"unit": "px", "size": 24},
                "typography_font_weight": "700",
                "_margin": {"unit": "px", "top": "40", "right": "0", "bottom": "20", "left": "0", "isLinked": False}
            },
            "elements": []
        })

        # Body paragraphs
        paragraphs = [p.strip() for p in body.split("\n\n") if p.strip()]
        if not paragraphs:
            paragraphs = [body]

        for i, para in enumerate(paragraphs[:3]):
            # Add H3 for secondary keywords
            if i > 0 and secondary_keywords and i <= len(secondary_keywords):
                elements.append({
                    "id": generate_id(),
                    "elType": "widget",
                    "widgetType": "heading",
                    "settings": {
                        "title": secondary_keywords[i-1].title(),
                        "header_size": "h3",
                        "title_color": self.ruleset["colors"].get("text_primary", "#1a1a2e"),
                        "typography_typography": "custom",
                        "typography_font_family": self.ruleset["typography"]["font_family_heading"],
                        "typography_font_size": {"unit": "px", "size": 24},
                        "typography_font_size_mobile": {"unit": "px", "size": 20},
                        "_margin": {"unit": "px", "top": "30", "right": "0", "bottom": "15", "left": "0", "isLinked": False}
                    },
                    "elements": []
                })

            elements.append({
                "id": generate_id(),
                "elType": "widget",
                "widgetType": "text-editor",
                "settings": {
                    "editor": f"<p>{para}</p>",
                    "text_color": self.ruleset["colors"].get("text_secondary", "#6c757d"),
                    "typography_typography": "custom",
                    "typography_font_family": self.ruleset["typography"]["font_family_body"],
                    "typography_font_size": {"unit": "px", "size": 16},
                    "typography_line_height": {"unit": "em", "size": 1.6}
                },
                "elements": []
            })

        # Second H2
        elements.append({
            "id": generate_id(),
            "elType": "widget",
            "widgetType": "heading",
            "settings": {
                "title": f"Fordeler med {keyword.title()}",
                "header_size": "h2",
                "title_color": self.ruleset["colors"].get("text_primary", "#1a1a2e"),
                "typography_typography": "custom",
                "typography_font_family": self.ruleset["typography"]["font_family_heading"],
                "typography_font_size": {"unit": "px", "size": 32},
                "typography_font_size_mobile": {"unit": "px", "size": 24},
                "_margin": {"unit": "px", "top": "40", "right": "0", "bottom": "20", "left": "0", "isLinked": False}
            },
            "elements": []
        })

        # Feature list
        features = [
            f"Høy kvalitet {keyword}",
            "Gratis frakt over 500 kr",
            "30 dagers returrett",
            "Sikker betaling",
            "Norsk kundeservice"
        ]
        feature_items = [
            {"text": f, "selected_icon": {"value": "fas fa-check-circle", "library": "fa-solid"}}
            for f in features
        ]

        elements.append({
            "id": generate_id(),
            "elType": "widget",
            "widgetType": "icon-list",
            "settings": {
                "icon_list": feature_items,
                "view": "stacked",
                "icon_color": self.ruleset["colors"].get("accent", "#e94560"),
                "text_color": self.ruleset["colors"].get("text_primary", "#1a1a2e"),
                "typography_typography": "custom",
                "typography_font_family": self.ruleset["typography"]["font_family_body"],
                "typography_font_size": {"unit": "px", "size": 16},
                "space_between": {"unit": "px", "size": 15}
            },
            "elements": []
        })

        # Internal links
        if internal_links:
            links_html = "<p>Relaterte sider: " + ", ".join(
                f'<a href="{link}">{link.split("/")[-1].replace("-", " ").title()}</a>'
                for link in internal_links[:3]
            ) + "</p>"
            elements.append({
                "id": generate_id(),
                "elType": "widget",
                "widgetType": "text-editor",
                "settings": {
                    "editor": links_html,
                    "_margin": {"unit": "px", "top": "30", "right": "0", "bottom": "0", "left": "0", "isLinked": False}
                },
                "elements": []
            })

        return {
            "id": container_id,
            "elType": "container",
            "settings": {
                "container_type": "flex",
                "flex_direction": "column",
                "content_width": "boxed",
                "boxed_width": {"unit": "px", "size": 800},
                "padding": {
                    "unit": "px",
                    "top": "60",
                    "right": "20",
                    "bottom": "60",
                    "left": "20",
                    "isLinked": False
                },
                "padding_tablet": {
                    "unit": "px",
                    "top": "80",
                    "right": "40",
                    "bottom": "80",
                    "left": "40",
                    "isLinked": False
                },
                "background_background": "classic",
                "background_color": self.ruleset["colors"].get("background", "#ffffff"),
                "css_classes": self.ruleset.get("elementor", {}).get("container_classes", {}).get("content", "nordstolz-content")
            },
            "elements": elements
        }

    def _build_proof_container(self, keyword: str) -> dict:
        """Build social proof/testimonials container."""
        container_id = generate_id()

        testimonials = [
            {"text": f"Fantastisk kvalitet på {keyword}. Overgikk alle forventninger!", "author": "Maria S., Oslo"},
            {"text": "Rask levering og upåklagelig kundeservice. Anbefales!", "author": "Thomas K., Bergen"},
            {"text": "Har handlet flere ganger. Alltid fornøyd!", "author": "Elisabeth H., Trondheim"}
        ]

        # Build testimonial widgets
        testimonial_elements = []
        for t in testimonials:
            testimonial_elements.append({
                "id": generate_id(),
                "elType": "container",
                "settings": {
                    "container_type": "flex",
                    "flex_direction": "column",
                    "padding": {"unit": "px", "top": "30", "right": "25", "bottom": "30", "left": "25", "isLinked": False},
                    "background_background": "classic",
                    "background_color": "#ffffff",
                    "border_radius": {"unit": "px", "top": "8", "right": "8", "bottom": "8", "left": "8", "isLinked": True},
                    "box_shadow_box_shadow_type": "yes",
                    "box_shadow_box_shadow": {"horizontal": 0, "vertical": 4, "blur": 15, "spread": 0, "color": "rgba(0,0,0,0.1)"}
                },
                "elements": [
                    {
                        "id": generate_id(),
                        "elType": "widget",
                        "widgetType": "text-editor",
                        "settings": {
                            "editor": f"<p style=\"font-style: italic;\">\"{t['text']}\"</p>",
                            "typography_typography": "custom",
                            "typography_font_size": {"unit": "px", "size": 16},
                            "typography_line_height": {"unit": "em", "size": 1.5}
                        },
                        "elements": []
                    },
                    {
                        "id": generate_id(),
                        "elType": "widget",
                        "widgetType": "text-editor",
                        "settings": {
                            "editor": f"<p style=\"font-weight: 600;\">— {t['author']}</p>",
                            "typography_typography": "custom",
                            "typography_font_size": {"unit": "px", "size": 14},
                            "_margin": {"unit": "px", "top": "15", "right": "0", "bottom": "0", "left": "0", "isLinked": False}
                        },
                        "elements": []
                    }
                ]
            })

        return {
            "id": container_id,
            "elType": "container",
            "settings": {
                "container_type": "flex",
                "flex_direction": "column",
                "content_width": "boxed",
                "boxed_width": {"unit": "px", "size": 1200},
                "padding": {
                    "unit": "px",
                    "top": "60",
                    "right": "20",
                    "bottom": "60",
                    "left": "20",
                    "isLinked": False
                },
                "background_background": "classic",
                "background_color": self.ruleset["colors"].get("background_alt", "#f8f9fa"),
                "css_classes": self.ruleset.get("elementor", {}).get("container_classes", {}).get("proof", "nordstolz-proof")
            },
            "elements": [
                # Section title
                {
                    "id": generate_id(),
                    "elType": "widget",
                    "widgetType": "heading",
                    "settings": {
                        "title": "Hva kundene sier",
                        "header_size": "h2",
                        "align": "center",
                        "title_color": self.ruleset["colors"].get("text_primary", "#1a1a2e"),
                        "typography_typography": "custom",
                        "typography_font_family": self.ruleset["typography"]["font_family_heading"],
                        "typography_font_size": {"unit": "px", "size": 32},
                        "typography_font_size_mobile": {"unit": "px", "size": 24},
                        "_margin": {"unit": "px", "top": "0", "right": "0", "bottom": "40", "left": "0", "isLinked": False}
                    },
                    "elements": []
                },
                # Testimonials grid container
                {
                    "id": generate_id(),
                    "elType": "container",
                    "settings": {
                        "container_type": "flex",
                        "flex_direction": "row",
                        "flex_direction_mobile": "column",
                        "flex_gap": {"unit": "px", "size": 30},
                        "flex_gap_mobile": {"unit": "px", "size": 20}
                    },
                    "elements": testimonial_elements
                }
            ]
        }

    def _build_cta_container(self, cta_text: str, cta_url: str, keyword: str) -> dict:
        """Build CTA section container."""
        container_id = generate_id()

        return {
            "id": container_id,
            "elType": "container",
            "settings": {
                "container_type": "flex",
                "flex_direction": "column",
                "flex_align_items": "center",
                "flex_justify_content": "center",
                "content_width": "boxed",
                "boxed_width": {"unit": "px", "size": 800},
                "min_height": {"unit": "px", "size": 300},
                "padding": {
                    "unit": "px",
                    "top": "80",
                    "right": "30",
                    "bottom": "80",
                    "left": "30",
                    "isLinked": False
                },
                "background_background": "classic",
                "background_color": self.ruleset["colors"].get("accent", "#e94560"),
                "css_classes": self.ruleset.get("elementor", {}).get("container_classes", {}).get("cta", "nordstolz-cta")
            },
            "elements": [
                {
                    "id": generate_id(),
                    "elType": "widget",
                    "widgetType": "heading",
                    "settings": {
                        "title": f"Klar for å oppdage {keyword.title()}?",
                        "header_size": "h2",
                        "align": "center",
                        "title_color": "#ffffff",
                        "typography_typography": "custom",
                        "typography_font_family": self.ruleset["typography"]["font_family_heading"],
                        "typography_font_size": {"unit": "px", "size": 36},
                        "typography_font_size_mobile": {"unit": "px", "size": 26}
                    },
                    "elements": []
                },
                {
                    "id": generate_id(),
                    "elType": "widget",
                    "widgetType": "text-editor",
                    "settings": {
                        "editor": "<p style=\"text-align: center;\">Utforsk vårt håndplukkede utvalg og finn akkurat det du leter etter.</p>",
                        "text_color": "#ffffff",
                        "typography_typography": "custom",
                        "typography_font_size": {"unit": "px", "size": 18},
                        "_margin": {"unit": "px", "top": "15", "right": "0", "bottom": "30", "left": "0", "isLinked": False}
                    },
                    "elements": []
                },
                {
                    "id": generate_id(),
                    "elType": "widget",
                    "widgetType": "button",
                    "settings": {
                        "text": cta_text or "Se vårt utvalg",
                        "link": {"url": cta_url, "is_external": False, "nofollow": False},
                        "align": "center",
                        "button_type": "default",
                        "background_color": "#ffffff",
                        "button_text_color": self.ruleset["colors"].get("accent", "#e94560"),
                        "border_radius": {"unit": "px", "top": "4", "right": "4", "bottom": "4", "left": "4", "isLinked": True},
                        "typography_typography": "custom",
                        "typography_font_weight": "600",
                        "typography_text_transform": "uppercase",
                        "button_hover_background_color": self.ruleset["colors"].get("primary", "#1a1a2e"),
                        "button_hover_color": "#ffffff"
                    },
                    "elements": []
                }
            ]
        }

    def export_json(self, data: list[dict], output_path: str | Path) -> None:
        """Export Elementor JSON to file."""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)


def build_elementor_json(
    title: str,
    hero_headline: str,
    hero_subheadline: str,
    content_intro: str,
    content_body: str,
    trust_points: list[str],
    cta_text: str,
    cta_url: str,
    focus_keyword: str,
    secondary_keywords: list[str] = None,
    internal_links: list[str] = None,
    ruleset_path: Optional[str | Path] = None
) -> list[dict]:
    """
    Convenience function to build Elementor JSON.

    Returns:
        List of container dicts for _elementor_data
    """
    builder = ElementorBuilder(ruleset_path)
    return builder.build_page_json(
        title=title,
        hero_headline=hero_headline,
        hero_subheadline=hero_subheadline,
        content_intro=content_intro,
        content_body=content_body,
        trust_points=trust_points,
        cta_text=cta_text,
        cta_url=cta_url,
        focus_keyword=focus_keyword,
        secondary_keywords=secondary_keywords,
        internal_links=internal_links
    )
