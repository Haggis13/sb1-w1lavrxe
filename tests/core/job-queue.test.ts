import { describe, it, expect, vi } from 'vitest';
import { createJobQueue, WxrPage } from '@nordstolz/core';

describe('Job Queue', () => {
  const createMockPage = (id: number, slug: string): WxrPage => ({
    id,
    title: `Page ${id}`,
    slug,
    content: '<p>Test content</p>',
    excerpt: '',
    status: 'publish',
    author: 'admin',
    pubDate: new Date().toISOString(),
    postMeta: {},
    guid: `https://example.com/?p=${id}`,
  });

  it('should create a job queue with default concurrency', () => {
    const queue = createJobQueue();
    expect(queue).toBeDefined();
  });

  it('should add pages as jobs', () => {
    const queue = createJobQueue();
    const page = createMockPage(1, 'test-page');

    const job = queue.addPage(page);

    expect(job.id).toBeDefined();
    expect(job.slug).toBe('test-page');
    expect(job.status).toBe('queued');
  });

  it('should add multiple pages', () => {
    const queue = createJobQueue();
    const pages = [
      createMockPage(1, 'page-1'),
      createMockPage(2, 'page-2'),
      createMockPage(3, 'page-3'),
    ];

    const jobs = queue.addPages(pages);

    expect(jobs).toHaveLength(3);
    expect(queue.getJobs()).toHaveLength(3);
  });

  it('should track job statistics', () => {
    const queue = createJobQueue();
    const pages = [
      createMockPage(1, 'page-1'),
      createMockPage(2, 'page-2'),
    ];

    queue.addPages(pages);
    const stats = queue.getStats();

    expect(stats.total).toBe(2);
    expect(stats.queued).toBe(2);
    expect(stats.running).toBe(0);
  });

  it('should update job status', () => {
    const queue = createJobQueue();
    const page = createMockPage(1, 'test-page');
    const job = queue.addPage(page);

    queue.updateJob(job.id, { status: 'running' });

    const updatedJob = queue.getJob(job.id);
    expect(updatedJob?.status).toBe('running');
  });

  it('should emit events on job changes', () => {
    const queue = createJobQueue();
    const eventHandler = vi.fn();

    queue.onJobEvent(eventHandler);
    const page = createMockPage(1, 'test-page');
    queue.addPage(page);

    expect(eventHandler).toHaveBeenCalledWith(
      expect.objectContaining({ slug: 'test-page' }),
      'added'
    );
  });

  it('should allow unsubscribing from events', () => {
    const queue = createJobQueue();
    const eventHandler = vi.fn();

    const unsubscribe = queue.onJobEvent(eventHandler);
    unsubscribe();

    const page = createMockPage(1, 'test-page');
    queue.addPage(page);

    expect(eventHandler).not.toHaveBeenCalled();
  });

  it('should pause and resume queue', () => {
    const queue = createJobQueue();

    expect(queue.isPaused()).toBe(false);

    queue.pause();
    expect(queue.isPaused()).toBe(true);

    queue.resume();
    expect(queue.isPaused()).toBe(false);
  });

  it('should retry failed jobs', () => {
    const queue = createJobQueue();
    const page = createMockPage(1, 'test-page');
    const job = queue.addPage(page);

    queue.updateJob(job.id, { status: 'failed' });
    const retried = queue.retryJob(job.id);

    expect(retried).toBe(true);
    expect(queue.getJob(job.id)?.status).toBe('queued');
  });

  it('should approve jobs needing review', () => {
    const queue = createJobQueue();
    const page = createMockPage(1, 'test-page');
    const job = queue.addPage(page);

    queue.updateJob(job.id, { status: 'needs_review' });
    const approved = queue.approveJob(job.id);

    expect(approved).toBe(true);
    expect(queue.getJob(job.id)?.status).toBe('passed');
  });

  it('should clear all jobs', () => {
    const queue = createJobQueue();
    const pages = [
      createMockPage(1, 'page-1'),
      createMockPage(2, 'page-2'),
    ];

    queue.addPages(pages);
    expect(queue.getJobs()).toHaveLength(2);

    queue.clear();
    expect(queue.getJobs()).toHaveLength(0);
  });

  it('should filter jobs by status', () => {
    const queue = createJobQueue();
    const pages = [
      createMockPage(1, 'page-1'),
      createMockPage(2, 'page-2'),
      createMockPage(3, 'page-3'),
    ];

    const jobs = queue.addPages(pages);
    queue.updateJob(jobs[0].id, { status: 'passed' });
    queue.updateJob(jobs[1].id, { status: 'failed' });

    const passedJobs = queue.getJobsByStatus('passed');
    const failedJobs = queue.getJobsByStatus('failed');
    const queuedJobs = queue.getJobsByStatus('queued');

    expect(passedJobs).toHaveLength(1);
    expect(failedJobs).toHaveLength(1);
    expect(queuedJobs).toHaveLength(1);
  });

  it('should set manual edits on jobs', () => {
    const queue = createJobQueue();
    const page = createMockPage(1, 'test-page');
    const job = queue.addPage(page);

    const edits = {
      title: 'Custom Title',
      metaDescription: 'Custom description',
    };

    queue.setManualEdits(job.id, edits);

    const updatedJob = queue.getJob(job.id);
    expect(updatedJob?.manualEdits).toEqual(edits);
  });
});
