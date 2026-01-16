import { describe, it, expect } from 'vitest';
import { SeoAnalyzer, DEFAULT_SETTINGS, EnhanceResult } from '@nordstolz/core';

describe('SEO Analyzer', () => {
  const analyzer = new SeoAnalyzer(DEFAULT_SETTINGS);

  describe('evaluateContent', () => {
    const createMockContent = (overrides: Partial<EnhanceResult> = {}): EnhanceResult => ({
      title: 'Test Title med fokusord - Bedrift',
      metaDescription: 'Dette er en meta beskrivelse som er lang nok og inneholder en call-to-action. Kontakt oss i dag for å lære mer om fokusord.',
      focusKeyword: 'fokusord',
      h1: 'Velkommen til vår side om fokusord',
      content: `
        <h1>Velkommen til vår side om fokusord</h1>
        <p>Vi har mange års erfaring med fokusord og har hjulpet over 500 kunder.</p>
        <h2>Hvorfor velge oss?</h2>
        <p>Vi er eksperter på fokusord med sertifisert kompetanse. Vårt team har jobbet med fokusord i over 10 år.</p>
        <ul>
          <li>Kvalitetsgaranti på alle tjenester</li>
          <li>Rask og effektiv levering</li>
          <li>Trygg betaling</li>
        </ul>
        <h2>Våre tjenester</h2>
        <p>Som ledende partner innen fokusord tilbyr vi et bredt spekter av løsninger. Vi er anerkjent for vår ekspertise.</p>
        <h3>Spesialtjenester</h3>
        <p>Vi tilbyr <strong>fokusord</strong> tjenester som er skreddersydd for dine behov.</p>
        ${'<p>Lorem ipsum dolor sit amet, consectetur adipiscing elit.</p>'.repeat(50)}
      `,
      sections: [
        { type: 'hero', heading: 'Hero', content: 'Hero content' },
        { type: 'trust', heading: 'Trust', content: 'Trust content', items: ['Item 1', 'Item 2'] },
        { type: 'content', heading: 'Content', content: 'Main content' },
        { type: 'proof', heading: 'Testimonials', content: 'Proof content' },
        { type: 'cta', heading: 'CTA', content: 'CTA content' },
      ],
      internalLinks: [
        { text: 'Om oss', slug: 'om-oss' },
        { text: 'Kontakt', slug: 'kontakt' },
      ],
      characterCount: 3000,
      ...overrides,
    });

    it('should pass content that meets all criteria', () => {
      const content = createMockContent();
      const result = analyzer.evaluateContent(content);

      expect(result.totalScore).toBeGreaterThanOrEqual(70);
      expect(result.scores).toHaveLength(10);
    });

    it('should check title SEO criteria', () => {
      const content = createMockContent({
        title: 'OK',
      });
      const result = analyzer.evaluateContent(content);

      const titleScore = result.scores.find(s => s.dimension === 'titleSeo');
      expect(titleScore).toBeDefined();
      expect(titleScore!.score).toBeLessThan(10);
    });

    it('should check meta description length', () => {
      const content = createMockContent({
        metaDescription: 'Too short',
      });
      const result = analyzer.evaluateContent(content);

      const metaScore = result.scores.find(s => s.dimension === 'metaDescription');
      expect(metaScore).toBeDefined();
      expect(metaScore!.score).toBeLessThan(10);
    });

    it('should check content depth (minimum 2500 chars)', () => {
      const content = createMockContent({
        content: '<p>Short content</p>',
      });
      const result = analyzer.evaluateContent(content);

      const depthScore = result.scores.find(s => s.dimension === 'contentDepth');
      expect(depthScore).toBeDefined();
      expect(depthScore!.passed).toBe(false);
    });

    it('should check keyword integration', () => {
      const content = createMockContent({
        focusKeyword: 'unicorn',
        content: '<p>No keyword mentions here at all.</p>'.repeat(100),
      });
      const result = analyzer.evaluateContent(content);

      const keywordScore = result.scores.find(s => s.dimension === 'keywordIntegration');
      expect(keywordScore).toBeDefined();
      expect(keywordScore!.score).toBeLessThan(10);
    });

    it('should check internal linking', () => {
      const content = createMockContent({
        internalLinks: [],
      });
      const result = analyzer.evaluateContent(content);

      const linkScore = result.scores.find(s => s.dimension === 'internalLinking');
      expect(linkScore).toBeDefined();
      expect(linkScore!.score).toBeLessThan(10);
    });

    it('should provide suggestions for failed dimensions', () => {
      const content = createMockContent({
        content: '<p>Short</p>',
        internalLinks: [],
      });
      const result = analyzer.evaluateContent(content);

      expect(result.suggestions.length).toBeGreaterThan(0);
    });

    it('should calculate total score correctly', () => {
      const content = createMockContent();
      const result = analyzer.evaluateContent(content);

      const expectedTotal = result.scores.reduce((sum, s) => sum + s.score, 0);
      expect(result.totalScore).toBe(Math.round(expectedTotal * 10) / 10);
    });
  });
});
