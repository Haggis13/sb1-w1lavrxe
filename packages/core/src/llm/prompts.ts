import type { WxrPage, SeoDimension, AnalyzeResult, EnhanceResult } from '../types';
import { SEO_DIMENSIONS, SeoDimensionLabels } from '../types';

export const ANALYZE_SYSTEM_PROMPT = `You are an expert SEO analyst specializing in Norwegian e-commerce and service pages. Your task is to analyze content and provide detailed SEO scores.

You MUST respond with ONLY valid JSON matching the exact schema provided. No explanations, no markdown, just JSON.

Scoring Guidelines (0-10 per dimension):
- 0-3: Major issues, needs complete rework
- 4-5: Below average, significant improvements needed
- 6-7: Average, some improvements recommended
- 8-9: Good, minor tweaks possible
- 10: Excellent, meets all criteria

Be strict but fair. Norwegian pages targeting local customers should use Norwegian language naturally.`;

export function createAnalyzePrompt(page: WxrPage): string {
  const dimensionsList = SEO_DIMENSIONS.map(d => `- ${d}: ${SeoDimensionLabels[d]}`).join('\n');

  return `Analyze the following WordPress page for SEO quality.

PAGE DATA:
Title: ${page.title}
Slug: ${page.slug}
Current Content:
---
${page.content.slice(0, 4000)}
---

DIMENSIONS TO EVALUATE:
${dimensionsList}

REQUIREMENTS:
- Content must have at least 2500 visible characters
- Meta description should be 150-160 characters with a CTA
- H1 must be unique, compelling, and include the main keyword
- Proper heading hierarchy (H1 → H2 → H3)
- Natural keyword integration
- Match search intent for users looking for this page topic
- Include internal linking opportunities
- Mobile-friendly readability (short paragraphs, bullet points)
- E-E-A-T signals (expertise, experience, authoritativeness, trustworthiness)

Respond with ONLY this JSON structure:
{
  "currentScore": <number 0-100>,
  "dimensions": [
    {
      "dimension": "<dimension key>",
      "score": <number 0-10>,
      "feedback": "<what's wrong or right>",
      "improvement": "<specific action to improve>"
    }
  ],
  "weakPoints": ["<issue 1>", "<issue 2>"],
  "strengths": ["<strength 1>", "<strength 2>"],
  "targetKeywords": ["<keyword 1>", "<keyword 2>"],
  "searchIntent": "<what users are looking for>",
  "contentGaps": ["<missing topic 1>", "<missing topic 2>"]
}`;
}

export const ENHANCE_SYSTEM_PROMPT = `You are an expert Norwegian copywriter and SEO specialist creating high-converting landing pages for premium brands.

You MUST respond with ONLY valid JSON matching the exact schema provided. No explanations, no markdown, just JSON.

Writing Guidelines:
- Write in fluent, natural Norwegian (bokmål)
- Use a professional but warm tone
- Focus on benefits over features
- Include social proof elements
- Create urgency without being pushy
- Optimize for mobile reading (short paragraphs, bullet points)
- Minimum 2500 visible characters in content
- Meta description: 150-160 chars with clear CTA`;

export function createEnhancePrompt(page: WxrPage, analysis: AnalyzeResult, failedDimensions: SeoDimension[]): string {
  const failedList = failedDimensions.map(d => `- ${d}: ${SeoDimensionLabels[d]}`).join('\n');
  const improvementsList = analysis.dimensions
    .filter(d => failedDimensions.includes(d.dimension as SeoDimension))
    .map(d => `- ${d.dimension}: ${d.improvement}`)
    .join('\n');

  return `Create enhanced content for this WordPress page that will pass all SEO requirements.

ORIGINAL PAGE:
Title: ${page.title}
Slug: ${page.slug}
Current Content:
---
${page.content.slice(0, 3000)}
---

ANALYSIS RESULTS:
Current Score: ${analysis.currentScore}/100
Target Keywords: ${analysis.targetKeywords.join(', ')}
Search Intent: ${analysis.searchIntent}

FAILED DIMENSIONS (must improve these):
${failedList}

SPECIFIC IMPROVEMENTS NEEDED:
${improvementsList}

CONTENT GAPS TO ADDRESS:
${analysis.contentGaps.map(g => `- ${g}`).join('\n')}

REQUIREMENTS:
1. Write in Norwegian (bokmål)
2. Minimum 2500 visible characters
3. Meta description: 150-160 characters with CTA
4. Include all target keywords naturally
5. Mobile-friendly formatting
6. Include sections for: Hero, Trust signals, Main content, Proof/testimonials, CTA

Respond with ONLY this JSON structure:
{
  "title": "<SEO optimized title>",
  "metaDescription": "<150-160 chars with CTA>",
  "focusKeyword": "<primary keyword>",
  "h1": "<compelling H1>",
  "content": "<full HTML content with proper headings>",
  "sections": [
    {
      "type": "hero|trust|content|proof|cta|faq|features",
      "heading": "<section heading if any>",
      "subheading": "<optional subheading>",
      "content": "<section HTML content>",
      "items": ["<list items if applicable>"]
    }
  ],
  "internalLinks": [
    {"text": "<anchor text>", "slug": "<target page slug>"}
  ],
  "characterCount": <number of visible characters>
}`;
}

export function createRegeneratePrompt(
  page: WxrPage,
  previousContent: EnhanceResult,
  failedDimensions: SeoDimension[],
  previousScores: { dimension: SeoDimension; score: number; feedback: string }[]
): string {
  const failedDetails = failedDimensions.map(d => {
    const score = previousScores.find(s => s.dimension === d);
    return `- ${d} (${SeoDimensionLabels[d]}): Score ${score?.score || 0}/10 - ${score?.feedback || 'Needs improvement'}`;
  }).join('\n');

  return `REGENERATE content for this page. Previous attempt FAILED the SEO gate.

PAGE INFO:
Slug: ${page.slug}
Focus Keyword: ${previousContent.focusKeyword}

PREVIOUS CONTENT (failed):
Title: ${previousContent.title}
Meta: ${previousContent.metaDescription}
H1: ${previousContent.h1}
Character Count: ${previousContent.characterCount}

FAILED DIMENSIONS - MUST FIX THESE:
${failedDetails}

REQUIREMENTS:
1. Keep the same slug and focus keyword
2. Address ALL failed dimensions specifically
3. Maintain minimum 2500 visible characters
4. Write in Norwegian (bokmål)
5. Improve readability and mobile formatting

Respond with the same JSON structure as before:
{
  "title": "<improved SEO title>",
  "metaDescription": "<improved 150-160 chars>",
  "focusKeyword": "<primary keyword>",
  "h1": "<improved H1>",
  "content": "<improved full HTML content>",
  "sections": [...],
  "internalLinks": [...],
  "characterCount": <number>
}`;
}
