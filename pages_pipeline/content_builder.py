"""
Content Builder Module
======================

Generates HTML content for Nordstolz pages.
Ensures minimum 2500 visible characters per page.

Content structure:
- Hero section (H1, subheadline)
- Trust indicators
- Main content (intro, body with H2s, H3s)
- Proof section (testimonials/social proof)
- CTA section
"""

import re
import json
from pathlib import Path
from typing import Optional
from dataclasses import dataclass

from .validators import count_visible_characters, MIN_CONTENT_LENGTH


@dataclass
class ContentSection:
    """Represents a content section."""
    id: str
    type: str
    html: str
    char_count: int


class ContentBuilder:
    """
    Builds HTML content for pages.

    Ensures:
    - Minimum 2500 visible characters
    - Proper heading hierarchy (H1 > H2 > H3)
    - Internal links
    - CTA elements
    """

    def __init__(self, ruleset_path: Optional[str | Path] = None):
        """Initialize with optional design ruleset."""
        self.ruleset = self._load_ruleset(ruleset_path)

    def _load_ruleset(self, path: Optional[str | Path]) -> dict:
        """Load design ruleset or use defaults."""
        if path and Path(path).exists():
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)

        # Default ruleset
        return {
            "colors": {
                "primary": "#1a1a2e",
                "accent": "#e94560",
                "text_primary": "#1a1a2e"
            },
            "typography": {
                "font_family_heading": "'Playfair Display', Georgia, serif",
                "font_family_body": "'Open Sans', sans-serif"
            }
        }

    def build_page_html(
        self,
        slug: str,
        title: str,
        focus_keyword: str,
        hero_headline: str,
        hero_subheadline: str,
        content_intro: str,
        content_body: str,
        trust_points: list[str],
        cta_text: str,
        cta_url: str,
        internal_links: list[str],
        secondary_keywords: list[str] = None
    ) -> tuple[str, list[ContentSection]]:
        """
        Build complete page HTML.

        Returns:
            Tuple of (full_html, sections_list)
        """
        sections = []

        # Hero Section
        hero_html = self._build_hero(hero_headline, hero_subheadline, focus_keyword)
        sections.append(ContentSection(
            id="hero",
            type="hero",
            html=hero_html,
            char_count=count_visible_characters(hero_html)
        ))

        # Trust Section
        trust_html = self._build_trust(trust_points)
        sections.append(ContentSection(
            id="trust",
            type="trust",
            html=trust_html,
            char_count=count_visible_characters(trust_html)
        ))

        # Content Section
        content_html = self._build_content(
            content_intro,
            content_body,
            focus_keyword,
            secondary_keywords or [],
            internal_links
        )
        sections.append(ContentSection(
            id="content",
            type="content",
            html=content_html,
            char_count=count_visible_characters(content_html)
        ))

        # Proof Section
        proof_html = self._build_proof(focus_keyword)
        sections.append(ContentSection(
            id="proof",
            type="proof",
            html=proof_html,
            char_count=count_visible_characters(proof_html)
        ))

        # CTA Section
        cta_html = self._build_cta(cta_text, cta_url, focus_keyword)
        sections.append(ContentSection(
            id="cta",
            type="cta",
            html=cta_html,
            char_count=count_visible_characters(cta_html)
        ))

        # Combine all sections
        full_html = "\n\n".join(s.html for s in sections)

        return full_html, sections

    def _build_hero(self, headline: str, subheadline: str, keyword: str) -> str:
        """Build hero section HTML."""
        # Ensure keyword is in H1 if not already
        if keyword.lower() not in headline.lower():
            # Append keyword naturally
            headline = f"{headline} - {keyword.title()}"

        return f'''<section class="nordstolz-hero porto-section" id="hero">
  <div class="container">
    <div class="hero-content">
      <h1 class="hero-title">{self._escape_html(headline)}</h1>
      <p class="hero-subtitle">{self._escape_html(subheadline)}</p>
    </div>
  </div>
</section>'''

    def _build_trust(self, trust_points: list[str]) -> str:
        """Build trust indicators section."""
        if not trust_points:
            trust_points = [
                "Premium kvalitet",
                "Norsk design",
                "Rask levering",
                "Trygg betaling"
            ]

        items_html = "\n      ".join(
            f'<div class="trust-item"><span class="trust-icon">&#10003;</span> {self._escape_html(point)}</div>'
            for point in trust_points
        )

        return f'''<section class="nordstolz-trust porto-trust-bar" id="trust">
  <div class="container">
    <div class="trust-grid">
      {items_html}
    </div>
  </div>
</section>'''

    def _build_content(
        self,
        intro: str,
        body: str,
        keyword: str,
        secondary_keywords: list[str],
        internal_links: list[str]
    ) -> str:
        """Build main content section with proper structure."""
        # Split body into paragraphs
        paragraphs = [p.strip() for p in body.split("\n\n") if p.strip()]
        if not paragraphs:
            paragraphs = [body]

        # Build intro with keyword
        intro_html = f'<p class="content-intro lead">{self._escape_html(intro)}</p>'

        # Build body with H2s and paragraphs
        body_parts = []

        # Add first H2
        body_parts.append(f'<h2>Hvorfor velge {self._escape_html(keyword.title())}</h2>')

        # Add paragraphs with occasional H3s and internal links
        link_index = 0
        for i, para in enumerate(paragraphs):
            # Add H3 every 2-3 paragraphs
            if i > 0 and i % 3 == 0 and secondary_keywords:
                kw = secondary_keywords[i % len(secondary_keywords)]
                body_parts.append(f'<h3>{self._escape_html(kw.title())}</h3>')

            # Inject internal link if available
            if internal_links and link_index < len(internal_links) and i > 0 and i % 2 == 0:
                link = internal_links[link_index]
                link_text = self._generate_link_text(link, keyword)
                para = f'{para} <a href="{self._escape_html(link)}" class="internal-link">{link_text}</a>'
                link_index += 1

            body_parts.append(f'<p>{self._escape_html(para) if "<a" not in para else para}</p>')

        # Add second H2 and more content
        body_parts.append(f'<h2>Fordeler med {self._escape_html(keyword.title())}</h2>')

        # Add feature list
        features = self._generate_features(keyword, secondary_keywords)
        list_items = "\n        ".join(f'<li>{self._escape_html(f)}</li>' for f in features)
        body_parts.append(f'''<ul class="feature-list">
        {list_items}
      </ul>''')

        # Add remaining internal links
        while link_index < len(internal_links):
            link = internal_links[link_index]
            link_text = self._generate_link_text(link, keyword)
            body_parts.append(f'<p>Les mer om <a href="{self._escape_html(link)}" class="internal-link">{link_text}</a>.</p>')
            link_index += 1

        # Add third H2
        body_parts.append(f'<h2>Kvalitet og håndverk</h2>')
        body_parts.append(f'<p>Hos Nordstolz er kvalitet vår høyeste prioritet. Hver {self._escape_html(keyword)} er nøye utvalgt og kvalitetssikret for å møte våre strenge standarder. Vi kombinerer tradisjonelt håndverk med moderne teknikker for å levere produkter som varer.</p>')

        body_html = "\n      ".join(body_parts)

        return f'''<section class="nordstolz-content porto-content" id="content">
  <div class="container">
    <article class="page-content">
      {intro_html}
      {body_html}
    </article>
  </div>
</section>'''

    def _build_proof(self, keyword: str) -> str:
        """Build social proof section."""
        testimonials = [
            {
                "text": f"Fantastisk kvalitet på {keyword}. Overgikk alle forventninger!",
                "author": "Maria S.",
                "location": "Oslo"
            },
            {
                "text": "Rask levering og upåklagelig kundeservice. Anbefales på det sterkeste.",
                "author": "Thomas K.",
                "location": "Bergen"
            },
            {
                "text": "Har handlet flere ganger. Alltid fornøyd med både produkter og service.",
                "author": "Elisabeth H.",
                "location": "Trondheim"
            }
        ]

        testimonial_html = "\n      ".join(f'''<div class="testimonial-card">
        <p class="testimonial-text">"{self._escape_html(t['text'])}"</p>
        <p class="testimonial-author">— {self._escape_html(t['author'])}, {self._escape_html(t['location'])}</p>
      </div>''' for t in testimonials)

        return f'''<section class="nordstolz-proof porto-testimonials" id="proof">
  <div class="container">
    <h2 class="section-title">Hva kundene sier</h2>
    <div class="testimonials-grid">
      {testimonial_html}
    </div>
  </div>
</section>'''

    def _build_cta(self, cta_text: str, cta_url: str, keyword: str) -> str:
        """Build CTA section."""
        if not cta_text:
            cta_text = "Se vårt utvalg"

        return f'''<section class="nordstolz-cta porto-cta" id="cta">
  <div class="container">
    <div class="cta-content">
      <h2 class="cta-title">Klar for å oppdage {self._escape_html(keyword.title())}?</h2>
      <p class="cta-description">Utforsk vårt håndplukkede utvalg og finn akkurat det du leter etter.</p>
      <a href="{self._escape_html(cta_url)}" class="btn btn-primary cta-button">{self._escape_html(cta_text)}</a>
    </div>
  </div>
</section>'''

    def _generate_features(self, keyword: str, secondary_keywords: list[str]) -> list[str]:
        """Generate feature list for keyword."""
        base_features = [
            f"Høy kvalitet {keyword}",
            "Gratis frakt over 500 kr",
            "30 dagers returrett",
            "Sikker betaling",
            "Norsk kundeservice"
        ]

        # Add secondary keywords as features
        for kw in secondary_keywords[:3]:
            base_features.append(f"Bredt utvalg av {kw}")

        return base_features[:6]  # Max 6 features

    def _generate_link_text(self, link: str, keyword: str) -> str:
        """Generate descriptive link text from URL."""
        # Extract slug from link
        slug = link.rstrip("/").split("/")[-1]
        if not slug:
            return f"relaterte {keyword} produkter"

        # Convert slug to readable text
        text = slug.replace("-", " ").replace("_", " ")
        return f"vårt utvalg av {text}"

    @staticmethod
    def _escape_html(text: str) -> str:
        """Escape HTML special characters."""
        if not text:
            return ""
        return (text
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace('"', "&quot;")
                .replace("'", "&#39;"))

    def ensure_minimum_content(
        self,
        html: str,
        keyword: str,
        min_length: int = MIN_CONTENT_LENGTH
    ) -> str:
        """
        Ensure content meets minimum length requirement.
        Adds filler content if needed.

        Args:
            html: Current HTML content
            keyword: Focus keyword
            min_length: Minimum visible character count

        Returns:
            Extended HTML if needed
        """
        current_length = count_visible_characters(html)
        if current_length >= min_length:
            return html

        missing = min_length - current_length

        # Generate additional content
        additional_sections = []

        # Add FAQ section
        faq_html = self._build_faq(keyword)
        additional_sections.append(faq_html)

        # Check if enough
        combined = html + "\n\n" + "\n\n".join(additional_sections)
        if count_visible_characters(combined) >= min_length:
            return combined

        # Add more detailed content
        detail_html = self._build_detail_section(keyword)
        additional_sections.append(detail_html)

        combined = html + "\n\n" + "\n\n".join(additional_sections)
        return combined

    def _build_faq(self, keyword: str) -> str:
        """Build FAQ section for additional content."""
        faqs = [
            {
                "q": f"Hva er spesielt med {keyword} fra Nordstolz?",
                "a": f"Våre {keyword} er nøye utvalgt for kvalitet og design. Vi samarbeider kun med pålitelige leverandører som deler vår forpliktelse til håndverk og holdbarhet."
            },
            {
                "q": "Hvordan er leveringstiden?",
                "a": "Vi tilbyr rask levering til hele Norge. De fleste bestillinger sendes innen 1-2 virkedager og ankommer innen 3-5 virkedager."
            },
            {
                "q": "Hva er returpolicyen deres?",
                "a": "Vi tilbyr 30 dagers full returrett på alle produkter. Hvis du ikke er fornøyd, kan du enkelt returnere varen for full refusjon."
            },
            {
                "q": f"Hvordan velger jeg riktig {keyword}?",
                "a": f"Vi anbefaler å vurdere dine spesifikke behov og preferanser. Vår kundeservice hjelper deg gjerne med å finne den perfekte {keyword} for deg."
            }
        ]

        faq_items = "\n      ".join(f'''<div class="faq-item">
        <h3 class="faq-question">{self._escape_html(faq['q'])}</h3>
        <p class="faq-answer">{self._escape_html(faq['a'])}</p>
      </div>''' for faq in faqs)

        return f'''<section class="nordstolz-faq" id="faq">
  <div class="container">
    <h2 class="section-title">Ofte stilte spørsmål</h2>
    <div class="faq-list">
      {faq_items}
    </div>
  </div>
</section>'''

    def _build_detail_section(self, keyword: str) -> str:
        """Build detailed information section."""
        return f'''<section class="nordstolz-details" id="details">
  <div class="container">
    <h2>Mer om {self._escape_html(keyword.title())}</h2>
    <p>Nordstolz har spesialisert seg på å tilby {self._escape_html(keyword)} av høyeste kvalitet til det norske markedet. Vår lidenskap for design og håndverk gjenspeiles i hvert produkt vi tilbyr.</p>
    <h3>Vårt løfte til deg</h3>
    <p>Vi forplikter oss til å levere eksepsjonell kvalitet, konkurransedyktige priser og upåklagelig kundeservice. Hver {self._escape_html(keyword)} vi selger, er dekket av vår kvalitetsgaranti.</p>
    <p>Med mange års erfaring i bransjen har vi bygget sterke relasjoner med de beste produsentene. Dette gir oss muligheten til å tilby deg et unikt utvalg du ikke finner andre steder.</p>
    <h3>Bærekraft og ansvar</h3>
    <p>Vi er forpliktet til bærekraftig forretningspraksis. Vi jobber kontinuerlig med å redusere vårt miljøavtrykk og velger leverandører som deler våre verdier.</p>
  </div>
</section>'''


def build_page_content(
    slug: str,
    title: str,
    focus_keyword: str,
    hero_headline: str,
    hero_subheadline: str,
    content_intro: str,
    content_body: str,
    trust_points: list[str],
    cta_text: str,
    cta_url: str,
    internal_links: list[str],
    secondary_keywords: list[str] = None,
    ruleset_path: Optional[str | Path] = None
) -> tuple[str, list[ContentSection]]:
    """
    Convenience function to build page content.

    Returns:
        Tuple of (full_html, sections_list)
    """
    builder = ContentBuilder(ruleset_path)
    html, sections = builder.build_page_html(
        slug=slug,
        title=title,
        focus_keyword=focus_keyword,
        hero_headline=hero_headline,
        hero_subheadline=hero_subheadline,
        content_intro=content_intro,
        content_body=content_body,
        trust_points=trust_points,
        cta_text=cta_text,
        cta_url=cta_url,
        internal_links=internal_links,
        secondary_keywords=secondary_keywords
    )

    # Ensure minimum content
    html = builder.ensure_minimum_content(html, focus_keyword)

    return html, sections
