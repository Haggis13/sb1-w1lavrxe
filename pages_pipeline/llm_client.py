"""
LLM Client Module
=================

Ollama API client for content generation and SEO analysis.

Features:
- Local Ollama API (http://127.0.0.1:11434)
- Analyze prompt for SEO scoring
- Enhance prompt for content improvement
- Retry logic with max 3 attempts
- Fallback to manual mode if unavailable
"""

import json
import re
import time
from dataclasses import dataclass
from typing import Optional
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError


OLLAMA_API_URL = "http://127.0.0.1:11434/api/generate"
DEFAULT_MODEL = "llama3.2"
MAX_RETRIES = 3
RETRY_DELAY = 2.0


@dataclass
class LLMResponse:
    """Response from LLM."""
    success: bool
    content: str
    model: str
    error: str = ""
    tokens_used: int = 0


@dataclass
class SEOAnalysis:
    """SEO analysis result from LLM."""
    overall_score: int
    dimensions: dict
    issues: list[str]
    suggestions: list[str]
    raw_response: str


@dataclass
class ContentEnhancement:
    """Enhanced content from LLM."""
    enhanced_content: str
    changes_made: list[str]
    new_char_count: int
    raw_response: str


class OllamaClient:
    """
    Client for Ollama local LLM API.

    Usage:
        client = OllamaClient()
        if client.is_available():
            response = client.generate("Your prompt here")
    """

    def __init__(
        self,
        api_url: str = OLLAMA_API_URL,
        model: str = DEFAULT_MODEL,
        timeout: int = 120
    ):
        self.api_url = api_url
        self.model = model
        self.timeout = timeout
        self._available: Optional[bool] = None

    def is_available(self) -> bool:
        """Check if Ollama API is available."""
        if self._available is not None:
            return self._available

        try:
            # Try to reach the Ollama API
            test_url = self.api_url.replace("/api/generate", "/api/tags")
            req = Request(test_url, method="GET")
            with urlopen(req, timeout=5) as response:
                self._available = response.status == 200
        except (URLError, HTTPError, TimeoutError):
            self._available = False

        return self._available

    def generate(
        self,
        prompt: str,
        system: str = "",
        temperature: float = 0.7,
        max_tokens: int = 4096
    ) -> LLMResponse:
        """
        Generate text using Ollama.

        Args:
            prompt: User prompt
            system: System prompt (optional)
            temperature: Creativity (0-1)
            max_tokens: Maximum tokens in response

        Returns:
            LLMResponse with generated content
        """
        if not self.is_available():
            return LLMResponse(
                success=False,
                content="",
                model=self.model,
                error="Ollama API not available. Run 'ollama serve' first."
            )

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            }
        }

        if system:
            payload["system"] = system

        for attempt in range(MAX_RETRIES):
            try:
                req = Request(
                    self.api_url,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST"
                )

                with urlopen(req, timeout=self.timeout) as response:
                    result = json.loads(response.read().decode("utf-8"))

                return LLMResponse(
                    success=True,
                    content=result.get("response", ""),
                    model=self.model,
                    tokens_used=result.get("eval_count", 0)
                )

            except (URLError, HTTPError, TimeoutError) as e:
                if attempt < MAX_RETRIES - 1:
                    time.sleep(RETRY_DELAY * (attempt + 1))
                    continue
                return LLMResponse(
                    success=False,
                    content="",
                    model=self.model,
                    error=f"API error after {MAX_RETRIES} attempts: {str(e)}"
                )
            except json.JSONDecodeError as e:
                return LLMResponse(
                    success=False,
                    content="",
                    model=self.model,
                    error=f"Invalid JSON response: {str(e)}"
                )

        return LLMResponse(
            success=False,
            content="",
            model=self.model,
            error="Max retries exceeded"
        )


class SEOAnalyzer:
    """
    Analyzes content for SEO using LLM.
    """

    ANALYZE_PROMPT = """Du er en SEO-ekspert. Analyser følgende innhold og gi en score fra 0-100.

INNHOLD:
Tittel: {title}
Meta-beskrivelse: {meta_description}
Fokus-nøkkelord: {focus_keyword}
HTML-innhold (utdrag): {content_excerpt}

Vurder disse dimensjonene (10 poeng hver):
1. Tittel-optimalisering (nøkkelord, lengde 30-60 tegn)
2. Meta-beskrivelse (nøkkelord, lengde 120-160 tegn)
3. Fokus-nøkkelord bruk (i H1, intro, subheadings)
4. Innholdslengde (minst 2500 tegn)
5. Overskriftstruktur (H1 > H2 > H3 hierarki)
6. Interne lenker (minst 2)
7. Nøkkelord-tetthet (0.5-2.5%)
8. Lesbarhet (korte setninger, avsnitt)
9. CTA tilstedeværelse
10. Mobilvennlig struktur

Svar i JSON-format:
{{
  "overall_score": 85,
  "dimensions": {{
    "title": {{"score": 10, "issues": [], "suggestions": []}},
    "meta_description": {{"score": 8, "issues": ["For kort"], "suggestions": ["Utvid til 150 tegn"]}},
    ...
  }},
  "critical_issues": ["Liste over kritiske problemer"],
  "improvement_suggestions": ["Konkrete forbedringer"]
}}

Kun JSON, ingen annen tekst."""

    def __init__(self, client: OllamaClient):
        self.client = client

    def analyze(
        self,
        title: str,
        meta_description: str,
        focus_keyword: str,
        html_content: str
    ) -> SEOAnalysis:
        """
        Analyze content for SEO.

        Returns:
            SEOAnalysis with scores and suggestions
        """
        # Truncate content for prompt
        content_excerpt = html_content[:3000] if len(html_content) > 3000 else html_content

        prompt = self.ANALYZE_PROMPT.format(
            title=title,
            meta_description=meta_description,
            focus_keyword=focus_keyword,
            content_excerpt=content_excerpt
        )

        response = self.client.generate(prompt, temperature=0.3)

        if not response.success:
            return SEOAnalysis(
                overall_score=0,
                dimensions={},
                issues=[f"LLM error: {response.error}"],
                suggestions=[],
                raw_response=""
            )

        # Parse JSON response
        try:
            # Extract JSON from response
            json_match = re.search(r'\{[\s\S]*\}', response.content)
            if json_match:
                data = json.loads(json_match.group())
                return SEOAnalysis(
                    overall_score=data.get("overall_score", 0),
                    dimensions=data.get("dimensions", {}),
                    issues=data.get("critical_issues", []),
                    suggestions=data.get("improvement_suggestions", []),
                    raw_response=response.content
                )
        except json.JSONDecodeError:
            pass

        return SEOAnalysis(
            overall_score=0,
            dimensions={},
            issues=["Could not parse LLM response"],
            suggestions=[],
            raw_response=response.content
        )


class ContentEnhancer:
    """
    Enhances content using LLM.
    """

    ENHANCE_PROMPT = """Du er en innholdsforfatter for Nordstolz, en premium norsk nettbutikk.

OPPGAVE: Forbedre følgende innhold for å:
1. Øke innholdslengden til minst {min_chars} synlige tegn (nå: {current_chars})
2. Fikse SEO-problemer: {issues}

NÅVÆRENDE INNHOLD:
Fokus-nøkkelord: {focus_keyword}
{current_content}

REGLER:
- Skriv på norsk bokmål
- Behold HTML-struktur
- Ikke fjern eksisterende innhold, kun utvid
- Bruk fokus-nøkkelordet naturlig (1-2% tetthet)
- Legg til H2/H3 overskrifter der det passer
- Inkluder interne lenker som <a href="/kategori">ankertekst</a>
- Behold profesjonell, premium tone

Returner kun det forbedrede HTML-innholdet, ingen forklaring."""

    def __init__(self, client: OllamaClient):
        self.client = client

    def enhance(
        self,
        html_content: str,
        focus_keyword: str,
        current_chars: int,
        min_chars: int,
        issues: list[str]
    ) -> ContentEnhancement:
        """
        Enhance content to meet requirements.

        Returns:
            ContentEnhancement with improved content
        """
        issues_str = "; ".join(issues) if issues else "Ingen spesifikke problemer"

        prompt = self.ENHANCE_PROMPT.format(
            min_chars=min_chars,
            current_chars=current_chars,
            issues=issues_str,
            focus_keyword=focus_keyword,
            current_content=html_content
        )

        response = self.client.generate(prompt, temperature=0.7, max_tokens=8192)

        if not response.success:
            return ContentEnhancement(
                enhanced_content=html_content,
                changes_made=[f"LLM error: {response.error}"],
                new_char_count=current_chars,
                raw_response=""
            )

        # Extract HTML from response
        enhanced = response.content.strip()

        # Try to extract just the HTML if wrapped in explanation
        html_match = re.search(r'<section[\s\S]*</section>', enhanced, re.IGNORECASE)
        if html_match:
            enhanced = html_match.group()

        # Count new characters
        from .validators import count_visible_characters
        new_count = count_visible_characters(enhanced)

        return ContentEnhancement(
            enhanced_content=enhanced,
            changes_made=["Content enhanced by LLM"],
            new_char_count=new_count,
            raw_response=response.content
        )


def get_ollama_client(model: str = DEFAULT_MODEL) -> OllamaClient:
    """
    Get an Ollama client instance.

    Args:
        model: Model name (default: llama3.2)

    Returns:
        OllamaClient instance
    """
    return OllamaClient(model=model)


def check_ollama_available() -> bool:
    """Check if Ollama is available."""
    client = OllamaClient()
    return client.is_available()
