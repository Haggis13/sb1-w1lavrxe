"""
Pipeline Orchestrator
=====================

Main orchestrator for the Nordstolz pages pipeline.
Coordinates all modules to generate complete page output.

Pipeline steps:
1. Load and validate CSV
2. For each page:
   a. Build HTML content
   b. Evaluate SEO (gate check)
   c. If SEO fails: regenerate with LLM (max 3 attempts)
   d. Build Elementor JSON
   e. Build WXR XML
   f. Save all outputs
3. Generate report
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Optional

from .pages_csv_loader import PagesCSVLoader, PageData, CSVValidationError
from .validators import validate_content_length, count_visible_characters, MIN_CONTENT_LENGTH
from .seo_gate import SEOGate, SEOGateResult, PASS_THRESHOLD
from .content_builder import ContentBuilder
from .elementor_builder import ElementorBuilder
from .wxr_builder import WXRBuilder
from .llm_client import OllamaClient, SEOAnalyzer, ContentEnhancer, check_ollama_available


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)


@dataclass
class PageResult:
    """Result of processing a single page."""
    slug: str
    success: bool
    seo_score: int
    seo_passed: bool
    content_length: int
    regeneration_count: int
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    output_files: dict = field(default_factory=dict)
    seo_details: dict = field(default_factory=dict)


@dataclass
class PipelineResult:
    """Result of full pipeline run."""
    success: bool
    total_pages: int
    successful_pages: int
    failed_pages: int
    csv_errors: list[dict] = field(default_factory=list)
    page_results: list[PageResult] = field(default_factory=list)
    started_at: str = ""
    completed_at: str = ""
    duration_seconds: float = 0.0


class PagesPipeline:
    """
    Main pipeline orchestrator for generating WordPress/Elementor pages.

    Usage:
        pipeline = PagesPipeline(csv_path="pages.csv", output_dir="output")
        result = pipeline.run()
    """

    def __init__(
        self,
        csv_path: str | Path,
        output_dir: str | Path = "output",
        ruleset_path: Optional[str | Path] = None,
        model: str = "llama3.2",
        max_regenerations: int = 3,
        site_url: str = "https://nordstolz.no",
        use_llm: bool = True
    ):
        self.csv_path = Path(csv_path)
        self.output_dir = Path(output_dir)
        self.ruleset_path = ruleset_path
        self.model = model
        self.max_regenerations = max_regenerations
        self.site_url = site_url
        self.use_llm = use_llm

        # Initialize builders
        self.content_builder = ContentBuilder(ruleset_path)
        self.elementor_builder = ElementorBuilder(ruleset_path)
        self.wxr_builder = WXRBuilder(site_url)

        # LLM client (optional)
        self.llm_client: Optional[OllamaClient] = None
        self.seo_analyzer: Optional[SEOAnalyzer] = None
        self.content_enhancer: Optional[ContentEnhancer] = None

        if use_llm:
            self._init_llm()

    def _init_llm(self) -> None:
        """Initialize LLM client if available."""
        self.llm_client = OllamaClient(model=self.model)
        if self.llm_client.is_available():
            self.seo_analyzer = SEOAnalyzer(self.llm_client)
            self.content_enhancer = ContentEnhancer(self.llm_client)
            logger.info(f"LLM initialized with model: {self.model}")
        else:
            logger.warning("Ollama not available. Running in manual mode.")
            self.llm_client = None

    def run(self) -> PipelineResult:
        """
        Run the complete pipeline.

        Returns:
            PipelineResult with all outcomes
        """
        start_time = datetime.now()
        logger.info(f"Starting pages pipeline: {self.csv_path}")

        # Initialize result
        result = PipelineResult(
            success=False,
            total_pages=0,
            successful_pages=0,
            failed_pages=0,
            started_at=start_time.isoformat()
        )

        # Step 1: Load and validate CSV
        logger.info("Loading CSV...")
        loader = PagesCSVLoader(self.csv_path)
        pages, errors = loader.load()

        if errors:
            result.csv_errors = [
                {"row": e.row_number, "column": e.column, "message": e.message}
                for e in errors
            ]
            logger.error(f"CSV validation failed with {len(errors)} errors")

            # Generate error report
            error_report_path = self.output_dir / "error_report.json"
            loader.generate_error_report(error_report_path)
            logger.info(f"Error report saved: {error_report_path}")

            if not pages:
                result.completed_at = datetime.now().isoformat()
                result.duration_seconds = (datetime.now() - start_time).total_seconds()
                return result

        result.total_pages = len(pages)
        logger.info(f"Loaded {len(pages)} valid pages")

        # Step 2: Process each page
        for i, page in enumerate(pages, 1):
            logger.info(f"Processing page {i}/{len(pages)}: {page.slug}")
            page_result = self._process_page(page)
            result.page_results.append(page_result)

            if page_result.success:
                result.successful_pages += 1
            else:
                result.failed_pages += 1

        # Step 3: Generate report
        result.success = result.failed_pages == 0
        result.completed_at = datetime.now().isoformat()
        result.duration_seconds = (datetime.now() - start_time).total_seconds()

        self._save_report(result)

        logger.info(f"Pipeline complete: {result.successful_pages}/{result.total_pages} successful")
        return result

    def _process_page(self, page: PageData) -> PageResult:
        """Process a single page through the pipeline."""
        result = PageResult(
            slug=page.slug,
            success=False,
            seo_score=0,
            seo_passed=False,
            content_length=0,
            regeneration_count=0
        )

        page_dir = self.output_dir / page.slug
        page_dir.mkdir(parents=True, exist_ok=True)

        try:
            # Step A: Build initial content
            html_content, sections = self.content_builder.build_page_html(
                slug=page.slug,
                title=page.title,
                focus_keyword=page.focus_keyword,
                hero_headline=page.hero_headline,
                hero_subheadline=page.hero_subheadline,
                content_intro=page.content_intro,
                content_body=page.content_body,
                trust_points=page.trust_points,
                cta_text=page.cta_text,
                cta_url=page.cta_url,
                internal_links=page.internal_links,
                secondary_keywords=page.secondary_keywords
            )

            # Ensure minimum content
            html_content = self.content_builder.ensure_minimum_content(
                html_content, page.focus_keyword
            )

            result.content_length = count_visible_characters(html_content)

            # Step B: SEO evaluation
            seo_result = self._evaluate_seo(page, html_content)
            result.seo_score = seo_result.total_score
            result.seo_passed = seo_result.passed
            result.seo_details = seo_result.to_dict()

            # Step C: Regenerate if needed
            regen_count = 0
            while not seo_result.passed and regen_count < self.max_regenerations:
                regen_count += 1
                result.regeneration_count = regen_count
                logger.info(f"  SEO score {seo_result.total_score}/100 - Regenerating ({regen_count}/{self.max_regenerations})")

                html_content = self._enhance_content(
                    html_content,
                    page.focus_keyword,
                    seo_result.critical_issues
                )

                result.content_length = count_visible_characters(html_content)
                seo_result = self._evaluate_seo(page, html_content)
                result.seo_score = seo_result.total_score
                result.seo_passed = seo_result.passed
                result.seo_details = seo_result.to_dict()

            if not seo_result.passed:
                result.errors.append(
                    f"SEO gate failed after {self.max_regenerations} attempts: {seo_result.total_score}/100"
                )
                result.warnings.extend(seo_result.critical_issues)

            # Step D: Build Elementor JSON
            elementor_data = self.elementor_builder.build_page_json(
                title=page.title,
                hero_headline=page.hero_headline,
                hero_subheadline=page.hero_subheadline,
                content_intro=page.content_intro,
                content_body=page.content_body,
                trust_points=page.trust_points,
                cta_text=page.cta_text,
                cta_url=page.cta_url,
                focus_keyword=page.focus_keyword,
                secondary_keywords=page.secondary_keywords,
                internal_links=page.internal_links
            )

            # Step E: Build WXR
            wxr_xml = self.wxr_builder.build_wxr(
                slug=page.slug,
                title=page.title,
                html_content=html_content,
                elementor_data=elementor_data,
                meta_description=page.meta_description,
                focus_keyword=page.focus_keyword
            )

            # Step F: Save outputs
            result.output_files = self._save_outputs(
                page_dir=page_dir,
                slug=page.slug,
                html_content=html_content,
                elementor_data=elementor_data,
                wxr_xml=wxr_xml,
                seo_result=seo_result,
                page_data=page
            )

            # Mark success if SEO passed or we accept warnings
            result.success = seo_result.passed

        except Exception as e:
            logger.exception(f"Error processing page {page.slug}")
            result.errors.append(str(e))

        return result

    def _evaluate_seo(self, page: PageData, html_content: str) -> SEOGateResult:
        """Evaluate SEO for a page."""
        gate = SEOGate(
            title=page.title,
            meta_description=page.meta_description,
            focus_keyword=page.focus_keyword,
            secondary_keywords=page.secondary_keywords,
            html_content=html_content,
            internal_links=page.internal_links
        )
        return gate.evaluate()

    def _enhance_content(
        self,
        html_content: str,
        focus_keyword: str,
        issues: list[str]
    ) -> str:
        """Enhance content using LLM or fallback."""
        current_chars = count_visible_characters(html_content)

        if self.content_enhancer:
            enhancement = self.content_enhancer.enhance(
                html_content=html_content,
                focus_keyword=focus_keyword,
                current_chars=current_chars,
                min_chars=MIN_CONTENT_LENGTH,
                issues=issues
            )
            if enhancement.new_char_count > current_chars:
                return enhancement.enhanced_content

        # Fallback: use content builder to add more
        return self.content_builder.ensure_minimum_content(
            html_content, focus_keyword
        )

    def _save_outputs(
        self,
        page_dir: Path,
        slug: str,
        html_content: str,
        elementor_data: list[dict],
        wxr_xml: str,
        seo_result: SEOGateResult,
        page_data: PageData
    ) -> dict:
        """Save all output files for a page."""
        outputs = {}

        # WXR XML
        wxr_path = page_dir / f"{slug}.wxr.xml"
        with open(wxr_path, "w", encoding="utf-8") as f:
            f.write(wxr_xml)
        outputs["wxr"] = str(wxr_path)

        # Elementor JSON
        elementor_path = page_dir / f"{slug}.elementor.json"
        with open(elementor_path, "w", encoding="utf-8") as f:
            json.dump(elementor_data, f, indent=2, ensure_ascii=False)
        outputs["elementor"] = str(elementor_path)

        # Content JSON
        content_path = page_dir / "content.json"
        content_data = {
            "slug": slug,
            "title": page_data.title,
            "html_content": html_content,
            "char_count": count_visible_characters(html_content),
            "meta_description": page_data.meta_description,
            "focus_keyword": page_data.focus_keyword
        }
        with open(content_path, "w", encoding="utf-8") as f:
            json.dump(content_data, f, indent=2, ensure_ascii=False)
        outputs["content"] = str(content_path)

        # Gate JSON (SEO results)
        gate_path = page_dir / "gate.json"
        with open(gate_path, "w", encoding="utf-8") as f:
            json.dump(seo_result.to_dict(), f, indent=2, ensure_ascii=False)
        outputs["gate"] = str(gate_path)

        return outputs

    def _save_report(self, result: PipelineResult) -> None:
        """Save final pipeline report."""
        report_path = self.output_dir / "report.json"
        self.output_dir.mkdir(parents=True, exist_ok=True)

        report_data = {
            "success": result.success,
            "total_pages": result.total_pages,
            "successful_pages": result.successful_pages,
            "failed_pages": result.failed_pages,
            "started_at": result.started_at,
            "completed_at": result.completed_at,
            "duration_seconds": result.duration_seconds,
            "csv_errors": result.csv_errors,
            "pages": [
                {
                    "slug": pr.slug,
                    "success": pr.success,
                    "seo_score": pr.seo_score,
                    "seo_passed": pr.seo_passed,
                    "content_length": pr.content_length,
                    "regeneration_count": pr.regeneration_count,
                    "errors": pr.errors,
                    "warnings": pr.warnings,
                    "output_files": pr.output_files
                }
                for pr in result.page_results
            ]
        }

        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)

        logger.info(f"Report saved: {report_path}")


def run_pipeline(
    csv_path: str | Path,
    output_dir: str | Path = "output",
    model: str = "llama3.2",
    max_regenerations: int = 3
) -> PipelineResult:
    """
    Convenience function to run the pages pipeline.

    Args:
        csv_path: Path to CSV file
        output_dir: Output directory
        model: Ollama model name
        max_regenerations: Max LLM regeneration attempts

    Returns:
        PipelineResult
    """
    pipeline = PagesPipeline(
        csv_path=csv_path,
        output_dir=output_dir,
        model=model,
        max_regenerations=max_regenerations
    )
    return pipeline.run()
