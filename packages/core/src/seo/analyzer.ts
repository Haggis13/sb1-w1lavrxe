import type {
  WxrPage,
  AnalyzeResult,
  EnhanceResult,
  SeoScore,
  SeoGateResult,
  SeoDimension,
  AppSettings,
} from '../types';
import { SEO_DIMENSIONS, AnalyzeResultSchema, EnhanceResultSchema } from '../types';
import { OllamaClient } from '../llm/ollama-client';
import {
  ANALYZE_SYSTEM_PROMPT,
  ENHANCE_SYSTEM_PROMPT,
  createAnalyzePrompt,
  createEnhancePrompt,
  createRegeneratePrompt,
} from '../llm/prompts';

export class SeoAnalyzer {
  private client: OllamaClient;
  private threshold: number;

  constructor(settings: AppSettings) {
    this.client = new OllamaClient(settings);
    this.threshold = settings.seoThreshold;
  }

  async analyzePage(page: WxrPage): Promise<AnalyzeResult> {
    const prompt = createAnalyzePrompt(page);
    const response = await this.client.generate(prompt, ANALYZE_SYSTEM_PROMPT);

    try {
      const parsed = JSON.parse(response);
      const validated = AnalyzeResultSchema.parse(parsed);
      return validated;
    } catch (error) {
      throw new Error(`Failed to parse analyze response: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  }

  async enhancePage(page: WxrPage, analysis: AnalyzeResult, failedDimensions: SeoDimension[]): Promise<EnhanceResult> {
    const prompt = createEnhancePrompt(page, analysis, failedDimensions);
    const response = await this.client.generate(prompt, ENHANCE_SYSTEM_PROMPT);

    try {
      const parsed = JSON.parse(response);
      const validated = EnhanceResultSchema.parse(parsed);
      return validated;
    } catch (error) {
      throw new Error(`Failed to parse enhance response: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  }

  async regeneratePage(
    page: WxrPage,
    previousContent: EnhanceResult,
    failedDimensions: SeoDimension[],
    previousScores: SeoScore[]
  ): Promise<EnhanceResult> {
    const scoreDetails = previousScores
      .filter((s) => failedDimensions.includes(s.dimension))
      .map((s) => ({ dimension: s.dimension, score: s.score, feedback: s.feedback }));

    const prompt = createRegeneratePrompt(page, previousContent, failedDimensions, scoreDetails);
    const response = await this.client.generate(prompt, ENHANCE_SYSTEM_PROMPT);

    try {
      const parsed = JSON.parse(response);
      const validated = EnhanceResultSchema.parse(parsed);
      return validated;
    } catch (error) {
      throw new Error(`Failed to parse regenerate response: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  }

  evaluateContent(content: EnhanceResult): SeoGateResult {
    const scores: SeoScore[] = [];

    // 1. Title SEO
    scores.push(this.evaluateTitleSeo(content));

    // 2. Meta Description
    scores.push(this.evaluateMetaDescription(content));

    // 3. H1 Quality
    scores.push(this.evaluateH1Quality(content));

    // 4. Heading Hierarchy
    scores.push(this.evaluateHeadingHierarchy(content));

    // 5. Content Depth
    scores.push(this.evaluateContentDepth(content));

    // 6. Keyword Integration
    scores.push(this.evaluateKeywordIntegration(content));

    // 7. Search Intent Match
    scores.push(this.evaluateSearchIntentMatch(content));

    // 8. Internal Linking
    scores.push(this.evaluateInternalLinking(content));

    // 9. Readability
    scores.push(this.evaluateReadability(content));

    // 10. E-E-A-T Signals
    scores.push(this.evaluateEeatSignals(content));

    const totalScore = Math.round(scores.reduce((sum, s) => sum + s.score, 0) * 10) / 10;
    const passed = totalScore >= this.threshold;
    const failedDimensions = scores.filter((s) => !s.passed).map((s) => s.dimension);

    return {
      totalScore,
      passed,
      scores,
      failedDimensions,
      suggestions: this.generateSuggestions(scores),
    };
  }

  private evaluateTitleSeo(content: EnhanceResult): SeoScore {
    const title = content.title;
    let score = 10;
    const issues: string[] = [];

    // Length check (50-60 characters optimal)
    if (title.length < 30) {
      score -= 3;
      issues.push('Title is too short (< 30 chars)');
    } else if (title.length > 70) {
      score -= 2;
      issues.push('Title is too long (> 70 chars)');
    }

    // Keyword presence
    if (!title.toLowerCase().includes(content.focusKeyword.toLowerCase())) {
      score -= 3;
      issues.push('Focus keyword not in title');
    }

    // Front-loading keyword
    const keywordPosition = title.toLowerCase().indexOf(content.focusKeyword.toLowerCase());
    if (keywordPosition > 20) {
      score -= 1;
      issues.push('Keyword should be closer to the beginning');
    }

    return {
      dimension: 'titleSeo',
      score: Math.max(0, score),
      feedback: issues.length > 0 ? issues.join('; ') : 'Title is well-optimized',
      passed: score >= 7,
    };
  }

  private evaluateMetaDescription(content: EnhanceResult): SeoScore {
    const meta = content.metaDescription;
    let score = 10;
    const issues: string[] = [];

    // Length check (150-160 optimal)
    if (meta.length < 120) {
      score -= 3;
      issues.push('Meta description too short (< 120 chars)');
    } else if (meta.length > 170) {
      score -= 2;
      issues.push('Meta description too long (> 170 chars)');
    }

    // CTA presence
    const ctaPatterns = /\b(kontakt|bestill|kjøp|få|start|les|se|opdag|finn|prøv|book|ring|send|klikk)\b/i;
    if (!ctaPatterns.test(meta)) {
      score -= 2;
      issues.push('Missing call-to-action');
    }

    // Keyword presence
    if (!meta.toLowerCase().includes(content.focusKeyword.toLowerCase())) {
      score -= 2;
      issues.push('Focus keyword not in meta description');
    }

    return {
      dimension: 'metaDescription',
      score: Math.max(0, score),
      feedback: issues.length > 0 ? issues.join('; ') : 'Meta description is well-optimized',
      passed: score >= 7,
    };
  }

  private evaluateH1Quality(content: EnhanceResult): SeoScore {
    const h1 = content.h1;
    let score = 10;
    const issues: string[] = [];

    // Length check
    if (h1.length < 20) {
      score -= 2;
      issues.push('H1 is too short');
    } else if (h1.length > 70) {
      score -= 1;
      issues.push('H1 is quite long');
    }

    // Keyword presence
    if (!h1.toLowerCase().includes(content.focusKeyword.toLowerCase())) {
      score -= 3;
      issues.push('Focus keyword not in H1');
    }

    // Different from title
    if (h1.toLowerCase() === content.title.toLowerCase()) {
      score -= 1;
      issues.push('H1 should be different from page title');
    }

    return {
      dimension: 'h1Quality',
      score: Math.max(0, score),
      feedback: issues.length > 0 ? issues.join('; ') : 'H1 is compelling and keyword-rich',
      passed: score >= 7,
    };
  }

  private evaluateHeadingHierarchy(content: EnhanceResult): SeoScore {
    const html = content.content;
    let score = 10;
    const issues: string[] = [];

    // Check for H1 in content
    const h1Count = (html.match(/<h1[^>]*>/gi) || []).length;
    if (h1Count > 1) {
      score -= 2;
      issues.push('Multiple H1 tags found');
    }

    // Check for H2s
    const h2Count = (html.match(/<h2[^>]*>/gi) || []).length;
    if (h2Count < 2) {
      score -= 2;
      issues.push('Not enough H2 sections');
    }

    // Check for proper nesting
    const h3Count = (html.match(/<h3[^>]*>/gi) || []).length;
    if (h3Count > 0 && h2Count === 0) {
      score -= 2;
      issues.push('H3 used without H2 (broken hierarchy)');
    }

    return {
      dimension: 'headingHierarchy',
      score: Math.max(0, score),
      feedback: issues.length > 0 ? issues.join('; ') : 'Proper heading hierarchy',
      passed: score >= 7,
    };
  }

  private evaluateContentDepth(content: EnhanceResult): SeoScore {
    // Strip HTML and count visible characters
    const visibleText = content.content
      .replace(/<[^>]*>/g, ' ')
      .replace(/\s+/g, ' ')
      .trim();

    const charCount = visibleText.length;
    let score = 10;
    const issues: string[] = [];

    if (charCount < 2500) {
      // Critical: below minimum
      const deficit = 2500 - charCount;
      score = Math.max(0, 5 - Math.floor(deficit / 500));
      issues.push(`Content too short: ${charCount} chars (need 2500+)`);
    } else if (charCount < 3000) {
      score = 8;
      issues.push('Content meets minimum but could be more comprehensive');
    }

    return {
      dimension: 'contentDepth',
      score: Math.max(0, score),
      feedback: issues.length > 0 ? issues.join('; ') : `Content depth is excellent (${charCount} chars)`,
      passed: charCount >= 2500 && score >= 7,
    };
  }

  private evaluateKeywordIntegration(content: EnhanceResult): SeoScore {
    const keyword = content.focusKeyword.toLowerCase();
    const text = content.content.toLowerCase();
    let score = 10;
    const issues: string[] = [];

    // Count keyword occurrences
    const keywordRegex = new RegExp(keyword.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'gi');
    const occurrences = (text.match(keywordRegex) || []).length;

    // Calculate density
    const wordCount = text.split(/\s+/).length;
    const keywordWords = keyword.split(/\s+/).length;
    const density = (occurrences * keywordWords / wordCount) * 100;

    if (occurrences < 3) {
      score -= 3;
      issues.push('Keyword used too few times');
    } else if (density > 3) {
      score -= 2;
      issues.push('Keyword density too high (over-optimization)');
    }

    // Check in important positions
    if (!content.h1.toLowerCase().includes(keyword)) {
      score -= 1;
      issues.push('Keyword missing from H1');
    }

    return {
      dimension: 'keywordIntegration',
      score: Math.max(0, score),
      feedback: issues.length > 0 ? issues.join('; ') : 'Keywords naturally integrated',
      passed: score >= 7,
    };
  }

  private evaluateSearchIntentMatch(content: EnhanceResult): SeoScore {
    let score = 10;
    const issues: string[] = [];

    // Check for clear value proposition
    const hasValue = /\b(fordel|gevinst|nytte|hjelp|løsning|resultat)\b/i.test(content.content);
    if (!hasValue) {
      score -= 1;
      issues.push('Could emphasize benefits more');
    }

    // Check for problem/solution structure
    const hasProblem = /\b(problem|utfordring|vanskelig|sliter)\b/i.test(content.content);
    const hasSolution = /\b(løsning|svar|hjelp|fikse|løse)\b/i.test(content.content);
    if (!hasProblem || !hasSolution) {
      score -= 1;
      issues.push('Could use clearer problem/solution framing');
    }

    // Check sections for intent coverage
    const hasHero = content.sections.some((s) => s.type === 'hero');
    const hasCta = content.sections.some((s) => s.type === 'cta');
    if (!hasHero || !hasCta) {
      score -= 2;
      issues.push('Missing key landing page sections');
    }

    return {
      dimension: 'searchIntentMatch',
      score: Math.max(0, score),
      feedback: issues.length > 0 ? issues.join('; ') : 'Content matches search intent well',
      passed: score >= 7,
    };
  }

  private evaluateInternalLinking(content: EnhanceResult): SeoScore {
    const linkCount = content.internalLinks.length;
    let score = 10;
    const issues: string[] = [];

    if (linkCount === 0) {
      score = 4;
      issues.push('No internal links provided');
    } else if (linkCount < 2) {
      score = 7;
      issues.push('Could add more internal links');
    } else if (linkCount > 10) {
      score = 8;
      issues.push('Many internal links (ensure relevance)');
    }

    // Check for descriptive anchor text
    const shortAnchors = content.internalLinks.filter((l) => l.text.length < 3);
    if (shortAnchors.length > 0) {
      score -= 1;
      issues.push('Some anchor texts are too short');
    }

    return {
      dimension: 'internalLinking',
      score: Math.max(0, score),
      feedback: issues.length > 0 ? issues.join('; ') : `Good internal linking (${linkCount} links)`,
      passed: score >= 7,
    };
  }

  private evaluateReadability(content: EnhanceResult): SeoScore {
    const html = content.content;
    let score = 10;
    const issues: string[] = [];

    // Check for bullet points / lists
    const hasList = /<(ul|ol)[^>]*>/i.test(html);
    if (!hasList) {
      score -= 1;
      issues.push('Add bullet points for scannability');
    }

    // Check paragraph lengths
    const paragraphs = html.split(/<\/p>/i);
    const longParagraphs = paragraphs.filter((p) => {
      const text = p.replace(/<[^>]*>/g, '').trim();
      return text.length > 300;
    });
    if (longParagraphs.length > 2) {
      score -= 2;
      issues.push('Some paragraphs are too long for mobile');
    }

    // Check for bold/emphasis
    const hasEmphasis = /<(strong|b|em)[^>]*>/i.test(html);
    if (!hasEmphasis) {
      score -= 1;
      issues.push('Add emphasis to key points');
    }

    return {
      dimension: 'readability',
      score: Math.max(0, score),
      feedback: issues.length > 0 ? issues.join('; ') : 'Good mobile readability',
      passed: score >= 7,
    };
  }

  private evaluateEeatSignals(content: EnhanceResult): SeoScore {
    const html = content.content.toLowerCase();
    let score = 10;
    const issues: string[] = [];

    // Experience signals
    const hasExperience = /\b(erfaring|år|kunder|prosjekter|over \d+)\b/i.test(html);
    if (!hasExperience) {
      score -= 1;
      issues.push('Add experience signals (years, projects)');
    }

    // Expertise signals
    const hasExpertise = /\b(ekspert|spesialist|sertifisert|utdannet|kompetanse)\b/i.test(html);
    if (!hasExpertise) {
      score -= 1;
      issues.push('Add expertise signals');
    }

    // Authority signals
    const hasAuthority = /\b(anerkjent|ledende|prisbelønt|partner|samarbeid)\b/i.test(html);
    if (!hasAuthority) {
      score -= 1;
      issues.push('Add authority signals');
    }

    // Trust signals
    const hasTrust = /\b(garanti|sikker|personvern|trygg|tillit)\b/i.test(html);
    if (!hasTrust) {
      score -= 1;
      issues.push('Add trust signals');
    }

    // Proof section
    const hasProof = content.sections.some((s) => s.type === 'proof');
    if (!hasProof) {
      score -= 2;
      issues.push('Missing proof/testimonial section');
    }

    return {
      dimension: 'eeatSignals',
      score: Math.max(0, score),
      feedback: issues.length > 0 ? issues.join('; ') : 'Strong E-E-A-T signals',
      passed: score >= 7,
    };
  }

  private generateSuggestions(scores: SeoScore[]): string[] {
    return scores
      .filter((s) => !s.passed)
      .map((s) => `${s.dimension}: ${s.feedback}`);
  }
}

export function createSeoAnalyzer(settings: AppSettings): SeoAnalyzer {
  return new SeoAnalyzer(settings);
}
