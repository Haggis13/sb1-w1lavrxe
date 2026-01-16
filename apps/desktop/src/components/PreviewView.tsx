import { useMemo } from 'react';
import { marked } from 'marked';
import {
  FileText,
  Shield,
  Code,
  Layers,
  ChevronLeft,
  CheckCircle,
  XCircle,
  Edit3,
  Download,
} from 'lucide-react';
import { useStore, PreviewTab } from '../store';
import type { ElementorElement, ElementorContainer, ElementorWidget } from '@nordstolz/core';

const tabs: { id: PreviewTab; label: string; icon: React.ReactNode }[] = [
  { id: 'content', label: 'Content', icon: <FileText className="w-4 h-4" /> },
  { id: 'gate', label: 'SEO Gate', icon: <Shield className="w-4 h-4" /> },
  { id: 'html', label: 'HTML Preview', icon: <Code className="w-4 h-4" /> },
  { id: 'elementor', label: 'Elementor', icon: <Layers className="w-4 h-4" /> },
];

function ElementorTree({ elements, depth = 0 }: { elements: ElementorElement[]; depth?: number }) {
  return (
    <div className={`${depth > 0 ? 'ml-4 border-l border-gray-200 pl-3' : ''}`}>
      {elements.map((el) => (
        <div key={el.id} className="py-1">
          <div className="flex items-center gap-2 text-sm">
            <span className={`
              px-2 py-0.5 rounded text-xs font-medium
              ${el.elType === 'container' ? 'bg-purple-100 text-purple-700' : ''}
              ${el.elType === 'section' ? 'bg-blue-100 text-blue-700' : ''}
              ${el.elType === 'column' ? 'bg-green-100 text-green-700' : ''}
              ${el.elType === 'widget' ? 'bg-orange-100 text-orange-700' : ''}
            `}>
              {el.elType}
            </span>
            {el.elType === 'widget' && (
              <span className="text-gray-600">
                {(el as ElementorWidget).widgetType}
              </span>
            )}
          </div>
          {('elements' in el) && (el as ElementorContainer).elements && (
            <ElementorTree elements={(el as ElementorContainer).elements} depth={depth + 1} />
          )}
        </div>
      ))}
    </div>
  );
}

export default function PreviewView() {
  const {
    jobs,
    selectedJobId,
    selectJob,
    setCurrentView,
    previewTab,
    setPreviewTab,
    engine,
    approveJob,
    generateOutput,
  } = useStore();

  const selectedJob = useMemo(() => {
    if (!selectedJobId) return null;
    return jobs.find((j) => j.id === selectedJobId) || null;
  }, [jobs, selectedJobId]);

  const previewData = useMemo(() => {
    if (!selectedJobId || !engine) return null;
    return engine.getPreviewData(selectedJobId);
  }, [selectedJobId, engine]);

  const contentHtml = useMemo(() => {
    if (!previewData?.content) return '';
    return marked(previewData.content);
  }, [previewData?.content]);

  const gateHtml = useMemo(() => {
    if (!previewData?.gate) return '';
    return marked(previewData.gate);
  }, [previewData?.gate]);

  const handleExport = async () => {
    if (!selectedJobId) return;
    const result = await generateOutput(selectedJobId);
    if (result.success && result.files) {
      // In a real Tauri app, this would use the file system API
      console.log('Generated files:', Object.keys(result.files));
      alert('Files generated successfully! Check the output folder.');
    }
  };

  if (!selectedJob) {
    return (
      <div className="h-full flex items-center justify-center text-center">
        <div>
          <Layers className="w-16 h-16 mx-auto mb-4 text-gray-300" />
          <h2 className="text-xl font-semibold text-gray-700 mb-2">No Page Selected</h2>
          <p className="text-gray-500 mb-4">
            Select a page from the Dashboard to preview its content.
          </p>
          <button
            onClick={() => setCurrentView('dashboard')}
            className="btn btn-primary"
          >
            Go to Dashboard
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <button
              onClick={() => selectJob(null)}
              className="btn btn-ghost p-2"
            >
              <ChevronLeft className="w-5 h-5" />
            </button>
            <div>
              <h1 className="text-lg font-semibold text-gray-900">{selectedJob.title}</h1>
              <p className="text-sm text-gray-500">/{selectedJob.slug}/</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            {selectedJob.seoGate && (
              <div className="flex items-center gap-2">
                {selectedJob.seoGate.passed ? (
                  <CheckCircle className="w-5 h-5 text-green-500" />
                ) : (
                  <XCircle className="w-5 h-5 text-red-500" />
                )}
                <span className={`font-semibold ${
                  selectedJob.seoGate.passed ? 'text-green-600' : 'text-red-600'
                }`}>
                  {Math.round(selectedJob.seoGate.totalScore)}/100
                </span>
              </div>
            )}
            <button
              onClick={() => setCurrentView('editor')}
              className="btn btn-secondary"
            >
              <Edit3 className="w-4 h-4 mr-2" />
              Edit
            </button>
            {selectedJob.status === 'needs_review' && (
              <button
                onClick={() => approveJob(selectedJob.id)}
                className="btn btn-success"
              >
                Approve
              </button>
            )}
            {selectedJob.status === 'passed' && (
              <button onClick={handleExport} className="btn btn-primary">
                <Download className="w-4 h-4 mr-2" />
                Export
              </button>
            )}
          </div>
        </div>

        {/* Tabs */}
        <div className="flex gap-1 mt-4 -mb-4">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setPreviewTab(tab.id)}
              className={`tab-button flex items-center gap-2 ${previewTab === tab.id ? 'active' : ''}`}
            >
              {tab.icon}
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-auto p-6 bg-gray-50">
        {!previewData ? (
          <div className="text-center text-gray-500 py-12">
            <p>No preview data available yet.</p>
            <p className="text-sm">Content will appear after processing is complete.</p>
          </div>
        ) : (
          <div className="max-w-4xl mx-auto">
            {previewTab === 'content' && (
              <div className="card">
                <div className="card-body">
                  <div
                    className="markdown-content"
                    dangerouslySetInnerHTML={{ __html: contentHtml }}
                  />
                </div>
              </div>
            )}

            {previewTab === 'gate' && (
              <div className="card">
                <div className="card-body">
                  <div
                    className="markdown-content"
                    dangerouslySetInnerHTML={{ __html: gateHtml }}
                  />
                </div>
              </div>
            )}

            {previewTab === 'html' && (
              <div className="space-y-4">
                <div className="card">
                  <div className="card-header">
                    <h3 className="font-semibold">HTML Preview</h3>
                  </div>
                  <div className="card-body">
                    <div
                      className="prose max-w-none"
                      dangerouslySetInnerHTML={{ __html: previewData.html }}
                    />
                  </div>
                </div>
                <div className="card">
                  <div className="card-header">
                    <h3 className="font-semibold">Raw HTML</h3>
                  </div>
                  <div className="card-body">
                    <pre className="bg-gray-100 p-4 rounded-lg overflow-x-auto text-sm">
                      <code>{previewData.html}</code>
                    </pre>
                  </div>
                </div>
              </div>
            )}

            {previewTab === 'elementor' && (
              <div className="space-y-4">
                <div className="card">
                  <div className="card-header">
                    <h3 className="font-semibold">Elementor Structure</h3>
                  </div>
                  <div className="card-body">
                    {previewData.elementor.length > 0 ? (
                      <ElementorTree elements={previewData.elementor} />
                    ) : (
                      <p className="text-gray-500">No Elementor data available.</p>
                    )}
                  </div>
                </div>
                <div className="card">
                  <div className="card-header">
                    <h3 className="font-semibold">Raw JSON</h3>
                  </div>
                  <div className="card-body">
                    <pre className="bg-gray-100 p-4 rounded-lg overflow-x-auto text-sm max-h-96">
                      <code>{JSON.stringify(previewData.elementor, null, 2)}</code>
                    </pre>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
