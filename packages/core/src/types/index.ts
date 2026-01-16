import { z } from 'zod';

// ============================================================
// WXR / WordPress Types
// ============================================================

export interface WxrPage {
  id: number;
  title: string;
  slug: string;
  content: string;
  excerpt: string;
  status: string;
  author: string;
  pubDate: string;
  postMeta: Record<string, string>;
  guid: string;
}

export interface WxrParseResult {
  siteTitle: string;
  siteUrl: string;
  pages: WxrPage[];
  totalItems: number;
}

// ============================================================
// SEO Gate Types
// ============================================================

export const SEO_DIMENSIONS = [
  'titleSeo',
  'metaDescription',
  'h1Quality',
  'headingHierarchy',
  'contentDepth',
  'keywordIntegration',
  'searchIntentMatch',
  'internalLinking',
  'readability',
  'eeatSignals',
] as const;

export type SeoDimension = typeof SEO_DIMENSIONS[number];

export const SeoDimensionLabels: Record<SeoDimension, string> = {
  titleSeo: 'Title SEO',
  metaDescription: 'Meta Description (150-160, CTA)',
  h1Quality: 'H1 Quality',
  headingHierarchy: 'Heading Hierarchy',
  contentDepth: 'Content Depth (>=2500 chars)',
  keywordIntegration: 'Keyword Integration',
  searchIntentMatch: 'Search Intent Match',
  internalLinking: 'Internal Linking',
  readability: 'Readability (Mobile)',
  eeatSignals: 'E-E-A-T Signals',
};

export interface SeoScore {
  dimension: SeoDimension;
  score: number; // 0-10
  feedback: string;
  passed: boolean;
}

export interface SeoGateResult {
  totalScore: number; // 0-100
  passed: boolean;
  scores: SeoScore[];
  failedDimensions: SeoDimension[];
  suggestions: string[];
}

// ============================================================
// Content Generation Types
// ============================================================

export const AnalyzeResultSchema = z.object({
  currentScore: z.number(),
  dimensions: z.array(z.object({
    dimension: z.string(),
    score: z.number(),
    feedback: z.string(),
    improvement: z.string(),
  })),
  weakPoints: z.array(z.string()),
  strengths: z.array(z.string()),
  targetKeywords: z.array(z.string()),
  searchIntent: z.string(),
  contentGaps: z.array(z.string()),
});

export type AnalyzeResult = z.infer<typeof AnalyzeResultSchema>;

export const EnhanceResultSchema = z.object({
  title: z.string(),
  metaDescription: z.string(),
  focusKeyword: z.string(),
  h1: z.string(),
  content: z.string(), // Full HTML content
  sections: z.array(z.object({
    type: z.enum(['hero', 'trust', 'content', 'proof', 'cta', 'faq', 'features']),
    heading: z.string().optional(),
    subheading: z.string().optional(),
    content: z.string(),
    items: z.array(z.string()).optional(),
  })),
  internalLinks: z.array(z.object({
    text: z.string(),
    slug: z.string(),
  })),
  characterCount: z.number(),
});

export type EnhanceResult = z.infer<typeof EnhanceResultSchema>;

// ============================================================
// Elementor Types
// ============================================================

export type ElementorWidgetType =
  | 'heading'
  | 'text-editor'
  | 'button'
  | 'image'
  | 'icon-box'
  | 'icon-list'
  | 'testimonial'
  | 'counter'
  | 'progress'
  | 'divider'
  | 'spacer'
  | 'html'
  | 'shortcode'
  // Porto widgets
  | 'porto_heading'
  | 'porto_button'
  | 'porto_icon_box'
  | 'porto_testimonial'
  | 'porto_countdown'
  | 'porto_info_box'
  | 'porto_ultimate_heading'
  | 'porto_stat_counter'
  | 'porto_blockquote'
  | 'porto_section_title'
  | 'porto_content_box'
  | 'porto_cta'
  // Happy Addons
  | 'ha-icon-box'
  | 'ha-card'
  | 'ha-review'
  | 'ha-testimonial';

export interface ElementorWidget {
  id: string;
  elType: 'widget';
  widgetType: ElementorWidgetType;
  settings: Record<string, unknown>;
}

export interface ElementorColumn {
  id: string;
  elType: 'column';
  settings: Record<string, unknown>;
  elements: ElementorWidget[];
}

export interface ElementorContainer {
  id: string;
  elType: 'container';
  settings: Record<string, unknown>;
  elements: (ElementorContainer | ElementorWidget)[];
}

export interface ElementorSection {
  id: string;
  elType: 'section';
  settings: Record<string, unknown>;
  elements: ElementorColumn[];
}

export type ElementorElement = ElementorContainer | ElementorSection | ElementorColumn | ElementorWidget;

export interface ElementorTemplate {
  version: string;
  title: string;
  type: 'page';
  content: ElementorElement[];
}

// ============================================================
// Job / Queue Types
// ============================================================

export type JobStatus =
  | 'queued'
  | 'running'
  | 'analyzing'
  | 'enhancing'
  | 'generating'
  | 'needs_review'
  | 'passed'
  | 'failed';

export interface PageJob {
  id: string;
  pageId: number;
  slug: string;
  title: string;
  originalContent: string;
  status: JobStatus;
  attempts: number;
  maxAttempts: number;
  seoGate: SeoGateResult | null;
  enhancedContent: EnhanceResult | null;
  elementorData: ElementorElement[] | null;
  error: string | null;
  createdAt: string;
  updatedAt: string;
  manualEdits: ManualEdits | null;
}

export interface ManualEdits {
  title?: string;
  metaDescription?: string;
  focusKeyword?: string;
  content?: string;
  customHtml?: string;
  customShortcodes?: string[];
}

export interface QueueStats {
  total: number;
  queued: number;
  running: number;
  needsReview: number;
  passed: number;
  failed: number;
  averageScore: number;
  highestScore: number;
  lowestScore: number;
}

// ============================================================
// Settings Types
// ============================================================

export interface AppSettings {
  ollamaUrl: string;
  selectedModel: string;
  temperature: number;
  maxTokens: number;
  seoThreshold: number;
  concurrency: number;
  outputPath: string;
}

export const DEFAULT_SETTINGS: AppSettings = {
  ollamaUrl: 'http://127.0.0.1:11434',
  selectedModel: 'llama3.1',
  temperature: 0.7,
  maxTokens: 4096,
  seoThreshold: 90,
  concurrency: 3,
  outputPath: './output',
};

// ============================================================
// Output Types
// ============================================================

export interface GeneratedOutput {
  slug: string;
  wxrPath: string;
  elementorPath: string;
  contentPath: string;
  gatePath: string;
  success: boolean;
}

export interface GenerationReport {
  generatedAt: string;
  totalPages: number;
  passed: number;
  failed: number;
  averageScore: number;
  pages: {
    slug: string;
    status: 'passed' | 'failed';
    score: number;
    attempts: number;
  }[];
}
