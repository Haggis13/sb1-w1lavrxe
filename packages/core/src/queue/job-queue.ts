import { v4 as uuidv4 } from 'uuid';
import type { WxrPage, PageJob, JobStatus, QueueStats, ManualEdits } from '../types';

type JobEventType = 'added' | 'started' | 'updated' | 'completed' | 'failed' | 'retry';
type JobEventHandler = (job: PageJob, event: JobEventType) => void;

export class JobQueue {
  private jobs: Map<string, PageJob> = new Map();
  private eventHandlers: JobEventHandler[] = [];
  private concurrency: number;
  private activeJobs = 0;
  private queue: string[] = [];
  private paused = false;
  private processingPromise: Promise<void> | null = null;
  private jobProcessor: ((job: PageJob) => Promise<void>) | null = null;

  constructor(concurrency = 3) {
    this.concurrency = concurrency;
  }

  setConcurrency(concurrency: number): void {
    this.concurrency = Math.max(1, Math.min(10, concurrency));
    this.processQueue();
  }

  setProcessor(processor: (job: PageJob) => Promise<void>): void {
    this.jobProcessor = processor;
  }

  onJobEvent(handler: JobEventHandler): () => void {
    this.eventHandlers.push(handler);
    return () => {
      const index = this.eventHandlers.indexOf(handler);
      if (index >= 0) {
        this.eventHandlers.splice(index, 1);
      }
    };
  }

  private emit(job: PageJob, event: JobEventType): void {
    for (const handler of this.eventHandlers) {
      try {
        handler(job, event);
      } catch (error) {
        console.error('Job event handler error:', error);
      }
    }
  }

  addPage(page: WxrPage): PageJob {
    const job: PageJob = {
      id: uuidv4(),
      pageId: page.id,
      slug: page.slug,
      title: page.title,
      originalContent: page.content,
      status: 'queued',
      attempts: 0,
      maxAttempts: 3,
      seoGate: null,
      enhancedContent: null,
      elementorData: null,
      error: null,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      manualEdits: null,
    };

    this.jobs.set(job.id, job);
    this.queue.push(job.id);
    this.emit(job, 'added');
    this.processQueue();

    return job;
  }

  addPages(pages: WxrPage[]): PageJob[] {
    return pages.map((page) => this.addPage(page));
  }

  getJob(id: string): PageJob | undefined {
    return this.jobs.get(id);
  }

  getJobs(): PageJob[] {
    return Array.from(this.jobs.values());
  }

  getJobsByStatus(status: JobStatus): PageJob[] {
    return this.getJobs().filter((job) => job.status === status);
  }

  updateJob(id: string, updates: Partial<PageJob>): PageJob | undefined {
    const job = this.jobs.get(id);
    if (!job) return undefined;

    const updatedJob: PageJob = {
      ...job,
      ...updates,
      updatedAt: new Date().toISOString(),
    };

    this.jobs.set(id, updatedJob);
    this.emit(updatedJob, 'updated');
    return updatedJob;
  }

  setManualEdits(id: string, edits: ManualEdits): PageJob | undefined {
    return this.updateJob(id, { manualEdits: edits });
  }

  retryJob(id: string): boolean {
    const job = this.jobs.get(id);
    if (!job || job.status !== 'failed') return false;

    const updatedJob = this.updateJob(id, {
      status: 'queued',
      attempts: 0,
      error: null,
    });

    if (updatedJob) {
      this.queue.push(id);
      this.emit(updatedJob, 'retry');
      this.processQueue();
      return true;
    }

    return false;
  }

  approveJob(id: string): boolean {
    const job = this.jobs.get(id);
    if (!job || job.status !== 'needs_review') return false;

    this.updateJob(id, { status: 'passed' });
    return true;
  }

  pause(): void {
    this.paused = true;
  }

  resume(): void {
    this.paused = false;
    this.processQueue();
  }

  isPaused(): boolean {
    return this.paused;
  }

  clear(): void {
    this.jobs.clear();
    this.queue = [];
    this.activeJobs = 0;
  }

  getStats(): QueueStats {
    const jobs = this.getJobs();
    const scores = jobs
      .filter((j) => j.seoGate?.totalScore !== undefined)
      .map((j) => j.seoGate!.totalScore);

    return {
      total: jobs.length,
      queued: jobs.filter((j) => j.status === 'queued').length,
      running: jobs.filter((j) =>
        ['running', 'analyzing', 'enhancing', 'generating'].includes(j.status)
      ).length,
      needsReview: jobs.filter((j) => j.status === 'needs_review').length,
      passed: jobs.filter((j) => j.status === 'passed').length,
      failed: jobs.filter((j) => j.status === 'failed').length,
      averageScore: scores.length > 0 ? scores.reduce((a, b) => a + b, 0) / scores.length : 0,
      highestScore: scores.length > 0 ? Math.max(...scores) : 0,
      lowestScore: scores.length > 0 ? Math.min(...scores) : 0,
    };
  }

  private async processQueue(): Promise<void> {
    if (this.paused || !this.jobProcessor) return;
    if (this.processingPromise) return;

    this.processingPromise = this.processQueueInternal();
    await this.processingPromise;
    this.processingPromise = null;
  }

  private async processQueueInternal(): Promise<void> {
    while (this.queue.length > 0 && this.activeJobs < this.concurrency && !this.paused) {
      const jobId = this.queue.shift();
      if (!jobId) continue;

      const job = this.jobs.get(jobId);
      if (!job || job.status !== 'queued') continue;

      this.activeJobs++;

      // Process job asynchronously
      this.processJob(job).finally(() => {
        this.activeJobs--;
        if (!this.paused) {
          this.processQueue();
        }
      });
    }
  }

  private async processJob(job: PageJob): Promise<void> {
    if (!this.jobProcessor) return;

    try {
      this.updateJob(job.id, { status: 'running' });
      this.emit(job, 'started');

      await this.jobProcessor(job);

      const updatedJob = this.jobs.get(job.id);
      if (updatedJob) {
        this.emit(updatedJob, 'completed');
      }
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Unknown error';
      this.updateJob(job.id, {
        status: 'failed',
        error: errorMessage,
      });

      const updatedJob = this.jobs.get(job.id);
      if (updatedJob) {
        this.emit(updatedJob, 'failed');
      }
    }
  }
}

export function createJobQueue(concurrency = 3): JobQueue {
  return new JobQueue(concurrency);
}
