import { useMemo } from 'react';
import {
  Play,
  Pause,
  RotateCcw,
  CheckCircle,
  XCircle,
  Clock,
  AlertTriangle,
  TrendingUp,
  FileText,
  Download,
} from 'lucide-react';
import { useStore } from '../store';
import type { JobStatus } from '@nordstolz/core';

const statusConfig: Record<JobStatus, { icon: React.ReactNode; label: string; className: string }> = {
  queued: { icon: <Clock className="w-4 h-4" />, label: 'Queued', className: 'status-queued' },
  running: { icon: <div className="spinner w-4 h-4" />, label: 'Running', className: 'status-running' },
  analyzing: { icon: <div className="spinner w-4 h-4" />, label: 'Analyzing', className: 'status-analyzing' },
  enhancing: { icon: <div className="spinner w-4 h-4" />, label: 'Enhancing', className: 'status-enhancing' },
  generating: { icon: <div className="spinner w-4 h-4" />, label: 'Generating', className: 'status-generating' },
  needs_review: { icon: <AlertTriangle className="w-4 h-4" />, label: 'Review', className: 'status-needs_review' },
  passed: { icon: <CheckCircle className="w-4 h-4" />, label: 'Passed', className: 'status-passed' },
  failed: { icon: <XCircle className="w-4 h-4" />, label: 'Failed', className: 'status-failed' },
};

export default function DashboardView() {
  const {
    jobs,
    stats,
    parsedPages,
    startProcessing,
    pauseProcessing,
    resumeProcessing,
    retryJob,
    approveJob,
    selectJob,
    generateAllOutputs,
  } = useStore();

  const isProcessing = useMemo(() => {
    return jobs.some((j) =>
      ['running', 'analyzing', 'enhancing', 'generating'].includes(j.status)
    );
  }, [jobs]);

  const hasJobs = jobs.length > 0;
  const canStart = parsedPages.length > 0 && !hasJobs;

  const handleExportAll = async () => {
    const results = await generateAllOutputs();
    const successCount = results.filter((r) => r.success).length;
    alert(`Exported ${successCount} of ${results.length} pages successfully.`);
  };

  return (
    <div className="h-full overflow-auto p-8">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
            <p className="text-gray-600">Monitor and control page processing</p>
          </div>
          <div className="flex gap-3">
            {canStart && (
              <button onClick={startProcessing} className="btn btn-primary">
                <Play className="w-4 h-4 mr-2" />
                Start Processing
              </button>
            )}
            {hasJobs && !isProcessing && (
              <button onClick={resumeProcessing} className="btn btn-primary">
                <Play className="w-4 h-4 mr-2" />
                Resume
              </button>
            )}
            {isProcessing && (
              <button onClick={pauseProcessing} className="btn btn-secondary">
                <Pause className="w-4 h-4 mr-2" />
                Pause
              </button>
            )}
            {stats.passed > 0 && (
              <button onClick={handleExportAll} className="btn btn-success">
                <Download className="w-4 h-4 mr-2" />
                Export All
              </button>
            )}
          </div>
        </div>

        {/* KPI Cards */}
        <div className="grid grid-cols-4 gap-4 mb-8">
          <div className="card p-5">
            <div className="flex items-center gap-4">
              <div className="w-12 h-12 bg-gray-100 rounded-lg flex items-center justify-center">
                <FileText className="w-6 h-6 text-gray-600" />
              </div>
              <div>
                <p className="text-sm text-gray-500">Total Pages</p>
                <p className="text-2xl font-bold text-gray-900">{stats.total || parsedPages.length}</p>
              </div>
            </div>
          </div>

          <div className="card p-5">
            <div className="flex items-center gap-4">
              <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center">
                <CheckCircle className="w-6 h-6 text-green-600" />
              </div>
              <div>
                <p className="text-sm text-gray-500">Passed</p>
                <p className="text-2xl font-bold text-green-600">{stats.passed}</p>
              </div>
            </div>
          </div>

          <div className="card p-5">
            <div className="flex items-center gap-4">
              <div className="w-12 h-12 bg-red-100 rounded-lg flex items-center justify-center">
                <XCircle className="w-6 h-6 text-red-600" />
              </div>
              <div>
                <p className="text-sm text-gray-500">Failed</p>
                <p className="text-2xl font-bold text-red-600">{stats.failed}</p>
              </div>
            </div>
          </div>

          <div className="card p-5">
            <div className="flex items-center gap-4">
              <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center">
                <TrendingUp className="w-6 h-6 text-primary-600" />
              </div>
              <div>
                <p className="text-sm text-gray-500">Avg Score</p>
                <p className="text-2xl font-bold text-primary-600">
                  {stats.averageScore > 0 ? Math.round(stats.averageScore) : '-'}
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Score Range */}
        {stats.total > 0 && stats.averageScore > 0 && (
          <div className="card mb-8">
            <div className="card-header">
              <h3 className="font-semibold text-gray-900">Score Distribution</h3>
            </div>
            <div className="card-body">
              <div className="flex items-center gap-6">
                <div className="flex-1">
                  <div className="flex justify-between text-sm text-gray-500 mb-2">
                    <span>Lowest: {Math.round(stats.lowestScore)}</span>
                    <span>Threshold: 90</span>
                    <span>Highest: {Math.round(stats.highestScore)}</span>
                  </div>
                  <div className="h-4 bg-gray-200 rounded-full overflow-hidden relative">
                    <div
                      className="absolute h-full bg-gradient-to-r from-red-500 via-yellow-500 to-green-500"
                      style={{ width: '100%' }}
                    />
                    <div
                      className="absolute h-full w-0.5 bg-gray-800"
                      style={{ left: '90%' }}
                    />
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Jobs Table */}
        <div className="card">
          <div className="card-header flex items-center justify-between">
            <h3 className="font-semibold text-gray-900">Pages</h3>
            <span className="text-sm text-gray-500">
              {jobs.length > 0 ? `${jobs.length} jobs` : `${parsedPages.length} pages ready`}
            </span>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="text-left text-xs text-gray-500 uppercase tracking-wider bg-gray-50">
                  <th className="px-6 py-3">Title</th>
                  <th className="px-6 py-3">Slug</th>
                  <th className="px-6 py-3">Status</th>
                  <th className="px-6 py-3">Score</th>
                  <th className="px-6 py-3">Attempts</th>
                  <th className="px-6 py-3">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200">
                {(hasJobs ? jobs : parsedPages.map((p) => ({
                  id: p.id.toString(),
                  pageId: p.id,
                  slug: p.slug,
                  title: p.title,
                  status: 'queued' as const,
                  attempts: 0,
                  maxAttempts: 3,
                  seoGate: null,
                  enhancedContent: null,
                  elementorData: null,
                  error: null,
                  originalContent: p.content,
                  createdAt: '',
                  updatedAt: '',
                  manualEdits: null,
                }))).map((item) => {
                  const status = statusConfig[item.status];
                  return (
                    <tr key={item.id} className="hover:bg-gray-50">
                      <td className="px-6 py-4">
                        <span className="font-medium text-gray-900">{item.title}</span>
                      </td>
                      <td className="px-6 py-4 text-gray-600">/{item.slug}/</td>
                      <td className="px-6 py-4">
                        <span className={`status-badge ${status.className}`}>
                          {status.icon}
                          <span className="ml-1.5">{status.label}</span>
                        </span>
                      </td>
                      <td className="px-6 py-4">
                        {item.seoGate ? (
                          <span className={`font-medium ${
                            item.seoGate.totalScore >= 90 ? 'text-green-600' : 'text-red-600'
                          }`}>
                            {Math.round(item.seoGate.totalScore)}/100
                          </span>
                        ) : (
                          <span className="text-gray-400">-</span>
                        )}
                      </td>
                      <td className="px-6 py-4 text-gray-600">
                        {item.attempts}/{item.maxAttempts}
                      </td>
                      <td className="px-6 py-4">
                        <div className="flex gap-2">
                          {(item.status === 'needs_review' || item.status === 'passed' || item.status === 'failed') && (
                            <button
                              onClick={() => selectJob(item.id)}
                              className="btn btn-ghost text-xs px-2 py-1"
                            >
                              View
                            </button>
                          )}
                          {item.status === 'needs_review' && (
                            <button
                              onClick={() => approveJob(item.id)}
                              className="btn btn-success text-xs px-2 py-1"
                            >
                              Approve
                            </button>
                          )}
                          {item.status === 'failed' && (
                            <button
                              onClick={() => retryJob(item.id)}
                              className="btn btn-secondary text-xs px-2 py-1"
                            >
                              <RotateCcw className="w-3 h-3 mr-1" />
                              Retry
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>

            {!hasJobs && parsedPages.length === 0 && (
              <div className="px-6 py-12 text-center text-gray-500">
                <FileText className="w-12 h-12 mx-auto mb-4 text-gray-300" />
                <p>No pages imported yet.</p>
                <p className="text-sm">Go to Import to upload a WXR file.</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
