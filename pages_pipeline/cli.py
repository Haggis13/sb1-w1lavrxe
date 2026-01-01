"""
CLI Module
==========

Command-line interface for the Nordstolz pages pipeline.

Usage:
    python -m pages_pipeline.cli generate --csv pages.csv --out output/
    python -m pages_pipeline.cli generate --csv pages.csv --model llama3.2 --max-regens 3
"""

import argparse
import sys
from pathlib import Path

from .pipeline import PagesPipeline, PipelineResult
from .llm_client import check_ollama_available


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser."""
    parser = argparse.ArgumentParser(
        prog="pages-pipeline",
        description="Nordstolz Pages Pipeline - Generate WordPress/Elementor pages from CSV"
    )

    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # Generate command
    gen_parser = subparsers.add_parser(
        "generate",
        help="Generate pages from CSV"
    )
    gen_parser.add_argument(
        "--csv", "-c",
        required=True,
        help="Path to pages CSV file"
    )
    gen_parser.add_argument(
        "--out", "-o",
        default="output",
        help="Output directory (default: output)"
    )
    gen_parser.add_argument(
        "--model", "-m",
        default="llama3.2",
        help="Ollama model to use (default: llama3.2)"
    )
    gen_parser.add_argument(
        "--max-regens", "-r",
        type=int,
        default=3,
        help="Max SEO regeneration attempts (default: 3)"
    )
    gen_parser.add_argument(
        "--no-llm",
        action="store_true",
        help="Disable LLM enhancement (manual mode)"
    )
    gen_parser.add_argument(
        "--site-url",
        default="https://nordstolz.no",
        help="Site URL for WXR (default: https://nordstolz.no)"
    )
    gen_parser.add_argument(
        "--ruleset",
        help="Path to design ruleset JSON"
    )

    # Check command
    check_parser = subparsers.add_parser(
        "check",
        help="Check Ollama availability"
    )

    # Version command
    parser.add_argument(
        "--version", "-v",
        action="version",
        version="%(prog)s 1.0.0"
    )

    return parser


def cmd_generate(args: argparse.Namespace) -> int:
    """Run generate command."""
    csv_path = Path(args.csv)

    if not csv_path.exists():
        print(f"Error: CSV file not found: {csv_path}", file=sys.stderr)
        return 1

    # Check LLM availability
    if not args.no_llm:
        if check_ollama_available():
            print(f"Ollama available. Using model: {args.model}")
        else:
            print("Warning: Ollama not available. Running in manual mode.")
            print("  Start Ollama with: ollama serve")

    # Find ruleset
    ruleset_path = args.ruleset
    if not ruleset_path:
        # Look for default ruleset
        default_ruleset = Path(__file__).parent / "config" / "nordstolz-porto-ruleset.json"
        if default_ruleset.exists():
            ruleset_path = str(default_ruleset)

    # Run pipeline
    print(f"\nStarting pipeline...")
    print(f"  CSV: {csv_path}")
    print(f"  Output: {args.out}")
    print(f"  Model: {args.model}")
    print(f"  Max regenerations: {args.max_regens}")
    print()

    pipeline = PagesPipeline(
        csv_path=csv_path,
        output_dir=args.out,
        ruleset_path=ruleset_path,
        model=args.model,
        max_regenerations=args.max_regens,
        site_url=args.site_url,
        use_llm=not args.no_llm
    )

    result = pipeline.run()

    # Print summary
    print("\n" + "=" * 60)
    print("PIPELINE COMPLETE")
    print("=" * 60)
    print(f"Total pages:      {result.total_pages}")
    print(f"Successful:       {result.successful_pages}")
    print(f"Failed:           {result.failed_pages}")
    print(f"Duration:         {result.duration_seconds:.1f}s")
    print(f"Report:           {args.out}/report.json")

    if result.csv_errors:
        print(f"\nCSV Errors: {len(result.csv_errors)}")
        for err in result.csv_errors[:5]:
            print(f"  Row {err['row']}, {err['column']}: {err['message']}")

    if result.failed_pages > 0:
        print("\nFailed pages:")
        for pr in result.page_results:
            if not pr.success:
                print(f"  - {pr.slug}: SEO score {pr.seo_score}/100")
                for err in pr.errors[:2]:
                    print(f"      {err}")

    print()
    return 0 if result.success else 1


def cmd_check(args: argparse.Namespace) -> int:
    """Run check command."""
    print("Checking Ollama availability...")

    if check_ollama_available():
        print("Ollama is available at http://127.0.0.1:11434")
        return 0
    else:
        print("Ollama is NOT available.")
        print("\nTo start Ollama:")
        print("  1. Install: https://ollama.ai")
        print("  2. Run: ollama serve")
        print("  3. Pull model: ollama pull llama3.2")
        return 1


def main(argv: list[str] = None) -> int:
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args(argv)

    if args.command == "generate":
        return cmd_generate(args)
    elif args.command == "check":
        return cmd_check(args)
    else:
        parser.print_help()
        return 0


if __name__ == "__main__":
    sys.exit(main())
