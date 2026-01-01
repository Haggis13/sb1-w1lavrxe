"""
WXR Builder Module
==================

Generates WordPress eXtended RSS (WXR) XML files for import.

Features:
- Standard WXR 1.2 format
- Page post type
- Elementor data in postmeta
- Rank Math SEO meta fields
- Import-compatible structure
"""

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Optional
from xml.etree.ElementTree import Element, SubElement, ElementTree, tostring
from xml.dom import minidom


# WXR namespaces
WXR_NAMESPACES = {
    "excerpt": "http://wordpress.org/export/1.2/excerpt/",
    "content": "http://purl.org/rss/1.0/modules/content/",
    "wfw": "http://wellformedweb.org/CommentAPI/",
    "dc": "http://purl.org/dc/elements/1.1/",
    "wp": "http://wordpress.org/export/1.2/"
}


class WXRBuilder:
    """
    Builds WordPress WXR XML for page import.

    Includes:
    - Post type: page
    - Status: publish
    - Elementor data (_elementor_data, _elementor_edit_mode)
    - Rank Math SEO fields
    """

    def __init__(
        self,
        site_url: str = "https://nordstolz.no",
        site_title: str = "Nordstolz",
        author_login: str = "admin",
        author_display_name: str = "Admin"
    ):
        self.site_url = site_url.rstrip("/")
        self.site_title = site_title
        self.author_login = author_login
        self.author_display_name = author_display_name

    def build_wxr(
        self,
        slug: str,
        title: str,
        html_content: str,
        elementor_data: list[dict],
        meta_description: str,
        focus_keyword: str,
        post_id: int = 0,
        post_parent: int = 0
    ) -> str:
        """
        Build complete WXR XML string.

        Args:
            slug: URL slug for the page
            title: Page title
            html_content: Full HTML content
            elementor_data: Elementor JSON data
            meta_description: SEO meta description
            focus_keyword: Primary SEO keyword
            post_id: WordPress post ID (0 for auto)
            post_parent: Parent page ID (0 for none)

        Returns:
            WXR XML string
        """
        now = datetime.utcnow()
        pub_date = now.strftime("%a, %d %b %Y %H:%M:%S +0000")
        post_date = now.strftime("%Y-%m-%d %H:%M:%S")
        post_date_gmt = post_date

        # Build XML manually for proper namespace handling
        xml_lines = [
            '<?xml version="1.0" encoding="UTF-8" ?>',
            '<rss version="2.0"',
            '  xmlns:excerpt="http://wordpress.org/export/1.2/excerpt/"',
            '  xmlns:content="http://purl.org/rss/1.0/modules/content/"',
            '  xmlns:wfw="http://wellformedweb.org/CommentAPI/"',
            '  xmlns:dc="http://purl.org/dc/elements/1.1/"',
            '  xmlns:wp="http://wordpress.org/export/1.2/"',
            '>',
            '<channel>',
            f'  <title>{self._escape_xml(self.site_title)}</title>',
            f'  <link>{self._escape_xml(self.site_url)}</link>',
            '  <description></description>',
            f'  <pubDate>{pub_date}</pubDate>',
            '  <language>nb-NO</language>',
            f'  <wp:wxr_version>1.2</wp:wxr_version>',
            f'  <wp:base_site_url>{self._escape_xml(self.site_url)}</wp:base_site_url>',
            f'  <wp:base_blog_url>{self._escape_xml(self.site_url)}</wp:base_blog_url>',
            '',
            '  <!-- Author -->',
            '  <wp:author>',
            f'    <wp:author_id>1</wp:author_id>',
            f'    <wp:author_login><![CDATA[{self.author_login}]]></wp:author_login>',
            f'    <wp:author_email><![CDATA[admin@nordstolz.no]]></wp:author_email>',
            f'    <wp:author_display_name><![CDATA[{self.author_display_name}]]></wp:author_display_name>',
            '  </wp:author>',
            '',
            '  <!-- Page Item -->',
            '  <item>',
            f'    <title>{self._escape_xml(title)}</title>',
            f'    <link>{self.site_url}/{slug}/</link>',
            f'    <pubDate>{pub_date}</pubDate>',
            f'    <dc:creator><![CDATA[{self.author_login}]]></dc:creator>',
            '    <guid isPermaLink="false">{}</guid>'.format(f"{self.site_url}/?page_id={post_id or 'AUTO'}"),
            '    <description></description>',
            f'    <content:encoded><![CDATA[{html_content}]]></content:encoded>',
            '    <excerpt:encoded><![CDATA[]]></excerpt:encoded>',
            f'    <wp:post_id>{post_id}</wp:post_id>',
            f'    <wp:post_date><![CDATA[{post_date}]]></wp:post_date>',
            f'    <wp:post_date_gmt><![CDATA[{post_date_gmt}]]></wp:post_date_gmt>',
            '    <wp:comment_status><![CDATA[closed]]></wp:comment_status>',
            '    <wp:ping_status><![CDATA[closed]]></wp:ping_status>',
            f'    <wp:post_name><![CDATA[{slug}]]></wp:post_name>',
            '    <wp:status><![CDATA[publish]]></wp:status>',
            f'    <wp:post_parent>{post_parent}</wp:post_parent>',
            '    <wp:menu_order>0</wp:menu_order>',
            '    <wp:post_type><![CDATA[page]]></wp:post_type>',
            '    <wp:post_password><![CDATA[]]></wp:post_password>',
            '    <wp:is_sticky>0</wp:is_sticky>',
            '',
        ]

        # Add postmeta entries
        meta_entries = self._build_postmeta(
            elementor_data=elementor_data,
            title=title,
            meta_description=meta_description,
            focus_keyword=focus_keyword
        )

        for meta_key, meta_value in meta_entries:
            xml_lines.append(f'    <wp:postmeta>')
            xml_lines.append(f'      <wp:meta_key><![CDATA[{meta_key}]]></wp:meta_key>')
            xml_lines.append(f'      <wp:meta_value><![CDATA[{meta_value}]]></wp:meta_value>')
            xml_lines.append(f'    </wp:postmeta>')

        xml_lines.extend([
            '',
            '  </item>',
            '</channel>',
            '</rss>'
        ])

        return "\n".join(xml_lines)

    def _build_postmeta(
        self,
        elementor_data: list[dict],
        title: str,
        meta_description: str,
        focus_keyword: str
    ) -> list[tuple[str, str]]:
        """Build list of postmeta entries."""
        meta = []

        # Elementor meta
        meta.append(("_elementor_edit_mode", "builder"))
        meta.append(("_elementor_template_type", "wp-page"))
        meta.append(("_elementor_version", "3.18.0"))

        # Elementor data (JSON string)
        elementor_json = json.dumps(elementor_data, ensure_ascii=False)
        meta.append(("_elementor_data", elementor_json))

        # Elementor page settings
        # Note: Full page settings would be PHP serialized.
        # This is a simplified JSON version that works for most imports.
        page_settings = {
            "hide_title": "yes",
            "template": "elementor_header_footer"
        }
        meta.append(("_elementor_page_settings", json.dumps(page_settings)))

        # Rank Math SEO meta
        meta.append(("rank_math_title", title))
        meta.append(("rank_math_description", meta_description))
        meta.append(("rank_math_focus_keyword", focus_keyword))
        meta.append(("rank_math_robots", "index,follow"))
        meta.append(("rank_math_advanced_robots", ""))
        meta.append(("rank_math_canonical_url", ""))

        # Additional SEO meta for Yoast compatibility (in case Rank Math isn't installed)
        meta.append(("_yoast_wpseo_title", title))
        meta.append(("_yoast_wpseo_metadesc", meta_description))
        meta.append(("_yoast_wpseo_focuskw", focus_keyword))

        # WordPress meta
        meta.append(("_wp_page_template", "elementor_header_footer"))

        return meta

    def export_wxr(
        self,
        slug: str,
        title: str,
        html_content: str,
        elementor_data: list[dict],
        meta_description: str,
        focus_keyword: str,
        output_path: str | Path,
        post_id: int = 0
    ) -> None:
        """
        Export WXR XML to file.

        Args:
            slug: URL slug
            title: Page title
            html_content: HTML content
            elementor_data: Elementor JSON
            meta_description: Meta description
            focus_keyword: Focus keyword
            output_path: Output file path
            post_id: WordPress post ID
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        wxr_xml = self.build_wxr(
            slug=slug,
            title=title,
            html_content=html_content,
            elementor_data=elementor_data,
            meta_description=meta_description,
            focus_keyword=focus_keyword,
            post_id=post_id
        )

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(wxr_xml)

    @staticmethod
    def _escape_xml(text: str) -> str:
        """Escape XML special characters."""
        if not text:
            return ""
        return (text
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace('"', "&quot;")
                .replace("'", "&apos;"))


class WXRBatchBuilder:
    """
    Build multiple pages into a single WXR file or separate files.
    """

    def __init__(
        self,
        site_url: str = "https://nordstolz.no",
        site_title: str = "Nordstolz"
    ):
        self.builder = WXRBuilder(site_url, site_title)
        self.pages: list[dict] = []

    def add_page(
        self,
        slug: str,
        title: str,
        html_content: str,
        elementor_data: list[dict],
        meta_description: str,
        focus_keyword: str,
        post_id: int = 0
    ) -> None:
        """Add a page to the batch."""
        self.pages.append({
            "slug": slug,
            "title": title,
            "html_content": html_content,
            "elementor_data": elementor_data,
            "meta_description": meta_description,
            "focus_keyword": focus_keyword,
            "post_id": post_id
        })

    def export_individual(self, output_dir: str | Path) -> list[Path]:
        """Export each page as a separate WXR file."""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        exported = []
        for page in self.pages:
            output_path = output_dir / page["slug"] / f"{page['slug']}.wxr.xml"
            self.builder.export_wxr(
                slug=page["slug"],
                title=page["title"],
                html_content=page["html_content"],
                elementor_data=page["elementor_data"],
                meta_description=page["meta_description"],
                focus_keyword=page["focus_keyword"],
                output_path=output_path,
                post_id=page["post_id"]
            )
            exported.append(output_path)

        return exported


def build_wxr(
    slug: str,
    title: str,
    html_content: str,
    elementor_data: list[dict],
    meta_description: str,
    focus_keyword: str,
    site_url: str = "https://nordstolz.no"
) -> str:
    """
    Convenience function to build WXR XML string.

    Returns:
        WXR XML string
    """
    builder = WXRBuilder(site_url)
    return builder.build_wxr(
        slug=slug,
        title=title,
        html_content=html_content,
        elementor_data=elementor_data,
        meta_description=meta_description,
        focus_keyword=focus_keyword
    )
