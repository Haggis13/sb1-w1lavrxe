import type {
  WxrPage,
  WxrParseResult,
  PageJob,
  AppSettings,
  EnhanceResult,
  ElementorElement,
  SeoDimension,
  GenerationReport,
} from '../types';
import { DEFAULT_SETTINGS, SEO_DIMENSIONS } from '../types';
import { parseWxr, buildPageWxr } from '../wxr';
import { createOllamaClient, OllamaClient } from '../llm';
import { createSeoAnalyzer, SeoAnalyzer } from '../seo';
import { generateElementorTemplate } from '../elementor';
import { createJobQueue, JobQueue } from '../queue';
import {
  generateContentMarkdown,
  generateGateMarkdown,
  generateReportMarkdown,
  formatReportAsMarkdown,
  generateElementorJson,
} from '../output';

export interface EngineEvents {
  onJobUpdate?: (job: PageJob) => void;
  onStatsUpdate?: (stats: ReturnType<JobQueue['getStats']>) => void;
  onError?: (error: Error, job?: PageJob) => void;
}

export interface ProcessedPage {
  slug: string;
  wxrXml: string;
  elementorJson: string;
  contentMd: string;
  gateMd: string;
}

export class NordstolzEngine {
  private settings: AppSettings;
  private ollamaClient: OllamaClient;
  private seoAnalyzer: SeoAnalyzer;
  private jobQueue: JobQueue;
  private parsedWxr: WxrParseResult | null = null;
  private events: EngineEvents;

  constructor(settings: Partial<AppSettings> = {}, events: EngineEvents = {}) {
    this.settings = { ...DEFAULT_SETTINGS, ...settings };
    this.ollamaClient = createOllamaClient(this.settings);
    this.seoAnalyzer = createSeoAnalyzer(this.settings);
    this.jobQueue = createJobQueue(this.settings.concurrency);
    this.events = events;

    this.setupJobProcessor();
    this.setupEventHandlers();
  }

  private setupJobProcessor(): void {
    this.jobQueue.setProcessor(async (job) => {
      await this.processJob(job);
    });
  }

  private setupEventHandlers(): void {
    this.jobQueue.onJobEvent((job, event) => {
      if (this.events.onJobUpdate) {
        this.events.onJobUpdate(job);
      }
      if (this.events.onStatsUpdate) {
        this.events.onStatsUpdate(this.jobQueue.getStats());
      }
    });
  }

  updateSettings(settings: Partial<AppSettings>): void {
    this.settings = { ...this.settings, ...settings };
    this.ollamaClient = createOllamaClient(this.settings);
    this.seoAnalyzer = createSeoAnalyzer(this.settings);
    this.jobQueue.setConcurrency(this.settings.concurrency);
  }

  async checkOllamaConnection(): Promise<boolean> {
    return this.ollamaClient.isAvailable();
  }

  async listOllamaModels(): Promise<string[]> {
    const models = await this.ollamaClient.listModels();
    return models.map((m) => m.name);
  }

  parseWxrFile(xmlContent: string): WxrParseResult {
    this.parsedWxr = parseWxr(xmlContent);
    return this.parsedWxr;
  }

  getParsedPages(): WxrPage[] {
    return this.parsedWxr?.pages || [];
  }

  queuePages(pages: WxrPage[]): PageJob[] {
    return this.jobQueue.addPages(pages);
  }

  queueAllPages(): PageJob[] {
    if (!this.parsedWxr) {
      throw new Error('No WXR file parsed. Call parseWxrFile first.');
    }
    return this.queuePages(this.parsedWxr.pages);
  }

  getJobs(): PageJob[] {
    return this.jobQueue.getJobs();
  }

  getJob(id: string): PageJob | undefined {
    return this.jobQueue.getJob(id);
  }

  getStats(): ReturnType<JobQueue['getStats']> {
    return this.jobQueue.getStats();
  }

  pauseQueue(): void {
    this.jobQueue.pause();
  }

  resumeQueue(): void {
    this.jobQueue.resume();
  }

  retryJob(id: string): boolean {
    return this.jobQueue.retryJob(id);
  }

  approveJob(id: string): boolean {
    return this.jobQueue.approveJob(id);
  }

  setManualEdits(id: string, edits: PageJob['manualEdits']): void {
    if (edits) {
      this.jobQueue.setManualEdits(id, edits);
    }
  }

  private async processJob(job: PageJob): Promise<void> {
    const page = this.findOriginalPage(job.slug);
    if (!page) {
      throw new Error(`Original page not found for slug: ${job.slug}`);
    }

    let currentJob = job;
    let enhancedContent: EnhanceResult | null = null;
    let elementorData: ElementorElement[] | null = null;

    for (let attempt = 1; attempt <= job.maxAttempts; attempt++) {
      currentJob = this.jobQueue.updateJob(job.id, {
        attempts: attempt,
        status: 'analyzing',
      })!;

      try {
        // Step 1: Analyze current content
        const analysis = await this.seoAnalyzer.analyzePage(page);

        currentJob = this.jobQueue.updateJob(job.id, { status: 'enhancing' })!;

        // Step 2: Enhance or regenerate content
        if (attempt === 1 || !enhancedContent) {
          const failedDimensions = SEO_DIMENSIONS.filter((d) => {
            const dim = analysis.dimensions.find((ad) => ad.dimension === d);
            return !dim || dim.score < 7;
          });

          enhancedContent = await this.seoAnalyzer.enhancePage(page, analysis, failedDimensions);
        } else {
          const gateResult = this.seoAnalyzer.evaluateContent(enhancedContent);
          enhancedContent = await this.seoAnalyzer.regeneratePage(
            page,
            enhancedContent,
            gateResult.failedDimensions,
            gateResult.scores
          );
        }

        // Apply manual edits if present
        if (currentJob.manualEdits) {
          enhancedContent = this.applyManualEdits(enhancedContent, currentJob.manualEdits);
        }

        // Step 3: Evaluate enhanced content
        const gateResult = this.seoAnalyzer.evaluateContent(enhancedContent);

        currentJob = this.jobQueue.updateJob(job.id, {
          enhancedContent,
          seoGate: gateResult,
        })!;

        if (gateResult.passed) {
          // Step 4: Generate Elementor data
          currentJob = this.jobQueue.updateJob(job.id, { status: 'generating' })!;
          elementorData = generateElementorTemplate(enhancedContent);

          currentJob = this.jobQueue.updateJob(job.id, {
            elementorData,
            status: 'needs_review',
          })!;

          return;
        }

        // If not passed and not last attempt, continue loop
        if (attempt === job.maxAttempts) {
          this.jobQueue.updateJob(job.id, { status: 'failed' });
        }
      } catch (error) {
        const errorMessage = error instanceof Error ? error.message : 'Unknown error';
        if (attempt === job.maxAttempts) {
          throw new Error(`Failed after ${attempt} attempts: ${errorMessage}`);
        }
        // Continue to next attempt
      }
    }
  }

  private findOriginalPage(slug: string): WxrPage | undefined {
    return this.parsedWxr?.pages.find((p) => p.slug === slug);
  }

  private applyManualEdits(content: EnhanceResult, edits: PageJob['manualEdits']): EnhanceResult {
    if (!edits) return content;

    return {
      ...content,
      title: edits.title || content.title,
      metaDescription: edits.metaDescription || content.metaDescription,
      focusKeyword: edits.focusKeyword || content.focusKeyword,
      content: edits.content || content.content,
    };
  }

  generatePageOutput(job: PageJob): ProcessedPage | null {
    if (!job.enhancedContent || !job.elementorData || job.status !== 'passed') {
      return null;
    }

    const page = this.findOriginalPage(job.slug);
    if (!page) return null;

    const wxrXml = buildPageWxr(
      {
        siteUrl: this.parsedWxr?.siteUrl || 'https://example.com',
        siteTitle: this.parsedWxr?.siteTitle || 'Site',
      },
      {
        originalPage: page,
        enhancedContent: job.enhancedContent,
        elementorData: job.elementorData,
      }
    );

    return {
      slug: job.slug,
      wxrXml,
      elementorJson: generateElementorJson(job.elementorData),
      contentMd: generateContentMarkdown(job),
      gateMd: generateGateMarkdown(job),
    };
  }

  generateReport(): { report: GenerationReport; markdown: string } {
    const jobs = this.jobQueue.getJobs();
    const report = generateReportMarkdown(jobs);
    const markdown = formatReportAsMarkdown(report);
    return { report, markdown };
  }

  getPreviewData(jobId: string): {
    content: string;
    gate: string;
    html: string;
    elementor: ElementorElement[];
  } | null {
    const job = this.jobQueue.getJob(jobId);
    if (!job) return null;

    return {
      content: generateContentMarkdown(job),
      gate: generateGateMarkdown(job),
      html: job.enhancedContent?.content || '<p>No content generated yet.</p>',
      elementor: job.elementorData || [],
    };
  }
}

export function createEngine(
  settings?: Partial<AppSettings>,
  events?: EngineEvents
): NordstolzEngine {
  return new NordstolzEngine(settings, events);
}
