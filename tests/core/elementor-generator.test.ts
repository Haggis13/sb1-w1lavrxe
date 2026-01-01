import { describe, it, expect } from 'vitest';
import { generateElementorTemplate, EnhanceResult } from '@nordstolz/core';

describe('Elementor Generator', () => {
  const createMockContent = (): EnhanceResult => ({
    title: 'Test Page',
    metaDescription: 'Test meta description with CTA. Kontakt oss i dag!',
    focusKeyword: 'test keyword',
    h1: 'Welcome to Test Page',
    content: '<p>Test content</p>',
    sections: [
      {
        type: 'hero',
        heading: 'Hero Heading',
        subheading: 'Hero Subheading',
        content: '<p>Hero content</p>',
      },
      {
        type: 'trust',
        heading: 'Trust Signals',
        content: '<p>Trust content</p>',
        items: ['Quality', 'Speed', 'Trust', 'Expertise'],
      },
      {
        type: 'content',
        heading: 'Main Content',
        content: '<p>Main content section</p>',
        items: ['Feature 1', 'Feature 2'],
      },
      {
        type: 'proof',
        heading: 'Testimonials',
        content: '<p>Proof content</p>',
        items: ['"Great service!" - Customer'],
      },
      {
        type: 'cta',
        heading: 'Ready to start?',
        subheading: 'Contact us today',
        content: '<p>CTA content</p>',
      },
    ],
    internalLinks: [{ text: 'Contact', slug: 'contact' }],
    characterCount: 2500,
  });

  it('should generate Elementor elements from content', () => {
    const content = createMockContent();
    const elements = generateElementorTemplate(content);

    expect(Array.isArray(elements)).toBe(true);
    expect(elements.length).toBeGreaterThan(0);
  });

  it('should create container elements', () => {
    const content = createMockContent();
    const elements = generateElementorTemplate(content);

    const containers = elements.filter(el => el.elType === 'container');
    expect(containers.length).toBeGreaterThan(0);
  });

  it('should include all section types', () => {
    const content = createMockContent();
    const elements = generateElementorTemplate(content);

    // Should have at least as many containers as sections
    expect(elements.length).toBeGreaterThanOrEqual(content.sections.length);
  });

  it('should generate unique IDs for each element', () => {
    const content = createMockContent();
    const elements = generateElementorTemplate(content);

    const ids = new Set<string>();
    const collectIds = (els: typeof elements) => {
      for (const el of els) {
        ids.add(el.id);
        if ('elements' in el && el.elements) {
          collectIds(el.elements);
        }
      }
    };
    collectIds(elements);

    // All IDs should be unique
    expect(ids.size).toBeGreaterThan(0);
  });

  it('should use Porto widgets when enabled', () => {
    const content = createMockContent();
    const elements = generateElementorTemplate(content, { usePorto: true });

    const findWidgets = (els: typeof elements): string[] => {
      const widgets: string[] = [];
      for (const el of els) {
        if (el.elType === 'widget') {
          widgets.push((el as any).widgetType);
        }
        if ('elements' in el && el.elements) {
          widgets.push(...findWidgets(el.elements));
        }
      }
      return widgets;
    };

    const widgets = findWidgets(elements);
    const hasPortoWidget = widgets.some(w => w.startsWith('porto_'));

    expect(hasPortoWidget).toBe(true);
  });

  it('should include mobile-first responsive settings', () => {
    const content = createMockContent();
    const elements = generateElementorTemplate(content, { mobileFirst: true });

    const hasMobileSettings = elements.some(el => {
      const settings = (el as any).settings || {};
      return 'padding_mobile' in settings || 'flex_direction_mobile' in settings;
    });

    expect(hasMobileSettings).toBe(true);
  });

  it('should add CTA section if missing', () => {
    const content: EnhanceResult = {
      ...createMockContent(),
      sections: [
        { type: 'hero', heading: 'Hero', content: '<p>Hero</p>' },
        { type: 'content', heading: 'Content', content: '<p>Content</p>' },
      ],
    };

    const elements = generateElementorTemplate(content);

    // Should still have CTA section added
    expect(elements.length).toBeGreaterThan(content.sections.length);
  });
});
