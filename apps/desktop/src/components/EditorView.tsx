import { useState, useMemo, useEffect } from 'react';
import { ChevronLeft, Save, RotateCcw, Code, FileText, Info } from 'lucide-react';
import { useStore } from '../store';
import type { ManualEdits } from '@nordstolz/core';

type EditorTab = 'meta' | 'content' | 'advanced';

export default function EditorView() {
  const {
    jobs,
    selectedJobId,
    selectJob,
    setCurrentView,
    setManualEdits,
  } = useStore();

  const selectedJob = useMemo(() => {
    if (!selectedJobId) return null;
    return jobs.find((j) => j.id === selectedJobId) || null;
  }, [jobs, selectedJobId]);

  const [activeTab, setActiveTab] = useState<EditorTab>('meta');
  const [edits, setEdits] = useState<ManualEdits>({
    title: '',
    metaDescription: '',
    focusKeyword: '',
    content: '',
    customHtml: '',
    customShortcodes: [],
  });
  const [shortcodeInput, setShortcodeInput] = useState('');
  const [hasChanges, setHasChanges] = useState(false);

  useEffect(() => {
    if (selectedJob?.enhancedContent) {
      const ec = selectedJob.enhancedContent;
      const existingEdits = selectedJob.manualEdits || {};
      setEdits({
        title: existingEdits.title || ec.title,
        metaDescription: existingEdits.metaDescription || ec.metaDescription,
        focusKeyword: existingEdits.focusKeyword || ec.focusKeyword,
        content: existingEdits.content || ec.content,
        customHtml: existingEdits.customHtml || '',
        customShortcodes: existingEdits.customShortcodes || [],
      });
    }
  }, [selectedJob]);

  const handleChange = (field: keyof ManualEdits, value: string | string[]) => {
    setEdits((prev) => ({ ...prev, [field]: value }));
    setHasChanges(true);
  };

  const handleSave = () => {
    if (selectedJobId) {
      setManualEdits(selectedJobId, edits);
      setHasChanges(false);
    }
  };

  const handleReset = () => {
    if (selectedJob?.enhancedContent) {
      const ec = selectedJob.enhancedContent;
      setEdits({
        title: ec.title,
        metaDescription: ec.metaDescription,
        focusKeyword: ec.focusKeyword,
        content: ec.content,
        customHtml: '',
        customShortcodes: [],
      });
      setHasChanges(true);
    }
  };

  const addShortcode = () => {
    if (shortcodeInput.trim()) {
      handleChange('customShortcodes', [...(edits.customShortcodes || []), shortcodeInput.trim()]);
      setShortcodeInput('');
    }
  };

  const removeShortcode = (index: number) => {
    const newShortcodes = [...(edits.customShortcodes || [])];
    newShortcodes.splice(index, 1);
    handleChange('customShortcodes', newShortcodes);
  };

  if (!selectedJob) {
    return (
      <div className="h-full flex items-center justify-center text-center">
        <div>
          <FileText className="w-16 h-16 mx-auto mb-4 text-gray-300" />
          <h2 className="text-xl font-semibold text-gray-700 mb-2">No Page Selected</h2>
          <p className="text-gray-500 mb-4">
            Select a page from the Dashboard to edit its content.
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

  if (!selectedJob.enhancedContent) {
    return (
      <div className="h-full flex items-center justify-center text-center">
        <div>
          <Info className="w-16 h-16 mx-auto mb-4 text-gray-300" />
          <h2 className="text-xl font-semibold text-gray-700 mb-2">Content Not Ready</h2>
          <p className="text-gray-500 mb-4">
            Wait for the page to be processed before editing.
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
              onClick={() => {
                selectJob(null);
                setCurrentView('preview');
              }}
              className="btn btn-ghost p-2"
            >
              <ChevronLeft className="w-5 h-5" />
            </button>
            <div>
              <h1 className="text-lg font-semibold text-gray-900">
                Edit: {selectedJob.title}
              </h1>
              <p className="text-sm text-gray-500">/{selectedJob.slug}/</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <button
              onClick={handleReset}
              className="btn btn-ghost"
              disabled={!hasChanges}
            >
              <RotateCcw className="w-4 h-4 mr-2" />
              Reset
            </button>
            <button
              onClick={handleSave}
              className="btn btn-primary"
              disabled={!hasChanges}
            >
              <Save className="w-4 h-4 mr-2" />
              Save Changes
            </button>
          </div>
        </div>

        {/* Tabs */}
        <div className="flex gap-1 mt-4 -mb-4">
          <button
            onClick={() => setActiveTab('meta')}
            className={`tab-button flex items-center gap-2 ${activeTab === 'meta' ? 'active' : ''}`}
          >
            <Info className="w-4 h-4" />
            Meta
          </button>
          <button
            onClick={() => setActiveTab('content')}
            className={`tab-button flex items-center gap-2 ${activeTab === 'content' ? 'active' : ''}`}
          >
            <FileText className="w-4 h-4" />
            Content
          </button>
          <button
            onClick={() => setActiveTab('advanced')}
            className={`tab-button flex items-center gap-2 ${activeTab === 'advanced' ? 'active' : ''}`}
          >
            <Code className="w-4 h-4" />
            Advanced
          </button>
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-auto p-6 bg-gray-50">
        <div className="max-w-4xl mx-auto">
          {activeTab === 'meta' && (
            <div className="card">
              <div className="card-header">
                <h3 className="font-semibold">SEO Meta Information</h3>
              </div>
              <div className="card-body space-y-4">
                <div>
                  <label className="label">Title</label>
                  <input
                    type="text"
                    className="input"
                    value={edits.title || ''}
                    onChange={(e) => handleChange('title', e.target.value)}
                    placeholder="Page title"
                  />
                  <p className="text-xs text-gray-500 mt-1">
                    {(edits.title || '').length} characters (recommended: 50-60)
                  </p>
                </div>

                <div>
                  <label className="label">Meta Description</label>
                  <textarea
                    className="input min-h-[80px]"
                    value={edits.metaDescription || ''}
                    onChange={(e) => handleChange('metaDescription', e.target.value)}
                    placeholder="Meta description with CTA"
                  />
                  <p className="text-xs text-gray-500 mt-1">
                    {(edits.metaDescription || '').length} characters (recommended: 150-160)
                  </p>
                </div>

                <div>
                  <label className="label">Focus Keyword</label>
                  <input
                    type="text"
                    className="input"
                    value={edits.focusKeyword || ''}
                    onChange={(e) => handleChange('focusKeyword', e.target.value)}
                    placeholder="Primary keyword"
                  />
                </div>
              </div>
            </div>
          )}

          {activeTab === 'content' && (
            <div className="card">
              <div className="card-header">
                <h3 className="font-semibold">Page Content (HTML)</h3>
              </div>
              <div className="card-body">
                <textarea
                  className="input font-mono text-sm min-h-[400px]"
                  value={edits.content || ''}
                  onChange={(e) => handleChange('content', e.target.value)}
                  placeholder="<div>Page HTML content...</div>"
                />
                <p className="text-xs text-gray-500 mt-2">
                  Character count: {(edits.content || '').replace(/<[^>]*>/g, '').length}
                  {(edits.content || '').replace(/<[^>]*>/g, '').length < 2500 && (
                    <span className="text-red-500 ml-2">
                      (Minimum 2500 required)
                    </span>
                  )}
                </p>
              </div>
            </div>
          )}

          {activeTab === 'advanced' && (
            <div className="space-y-6">
              <div className="card">
                <div className="card-header">
                  <h3 className="font-semibold">Custom HTML Injection</h3>
                </div>
                <div className="card-body">
                  <p className="text-sm text-gray-600 mb-3">
                    Add custom HTML that will be injected into the page before export.
                  </p>
                  <textarea
                    className="input font-mono text-sm min-h-[150px]"
                    value={edits.customHtml || ''}
                    onChange={(e) => handleChange('customHtml', e.target.value)}
                    placeholder="<!-- Custom HTML here -->"
                  />
                </div>
              </div>

              <div className="card">
                <div className="card-header">
                  <h3 className="font-semibold">Shortcodes</h3>
                </div>
                <div className="card-body">
                  <p className="text-sm text-gray-600 mb-3">
                    Add WordPress shortcodes to include in the page content.
                  </p>
                  <div className="flex gap-2 mb-3">
                    <input
                      type="text"
                      className="input flex-1"
                      value={shortcodeInput}
                      onChange={(e) => setShortcodeInput(e.target.value)}
                      placeholder="[shortcode attr='value']"
                      onKeyPress={(e) => e.key === 'Enter' && addShortcode()}
                    />
                    <button onClick={addShortcode} className="btn btn-secondary">
                      Add
                    </button>
                  </div>
                  {edits.customShortcodes && edits.customShortcodes.length > 0 && (
                    <div className="space-y-2">
                      {edits.customShortcodes.map((sc, index) => (
                        <div
                          key={index}
                          className="flex items-center justify-between bg-gray-100 px-3 py-2 rounded"
                        >
                          <code className="text-sm">{sc}</code>
                          <button
                            onClick={() => removeShortcode(index)}
                            className="text-red-500 hover:text-red-700 text-sm"
                          >
                            Remove
                          </button>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
