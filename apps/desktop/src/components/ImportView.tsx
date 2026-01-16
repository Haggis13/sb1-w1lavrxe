import { useState, useRef, useCallback } from 'react';
import { Upload, FileText, AlertCircle, CheckCircle } from 'lucide-react';
import { useStore } from '../store';

export default function ImportView() {
  const { parseWxrFile, parsedPages, importLoading, importError, siteTitle, siteUrl } = useStore();
  const [isDragActive, setIsDragActive] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFile = useCallback(async (file: File) => {
    if (!file.name.endsWith('.xml')) {
      alert('Please select a valid WXR (.xml) file');
      return;
    }

    const content = await file.text();
    await parseWxrFile(content);
  }, [parseWxrFile]);

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragActive(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragActive(false);
  }, []);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragActive(false);

    const file = e.dataTransfer.files[0];
    if (file) {
      handleFile(file);
    }
  }, [handleFile]);

  const handleFileSelect = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      handleFile(file);
    }
  }, [handleFile]);

  const openFileDialog = () => {
    fileInputRef.current?.click();
  };

  return (
    <div className="h-full overflow-auto p-8">
      <div className="max-w-3xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            Import WordPress Export
          </h1>
          <p className="text-gray-600">
            Drag and drop your WXR export file or click to browse
          </p>
        </div>

        {/* Drop Zone */}
        <div
          className={`dropzone cursor-pointer ${isDragActive ? 'active' : ''}`}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          onClick={openFileDialog}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept=".xml"
            onChange={handleFileSelect}
            className="hidden"
          />

          {importLoading ? (
            <div className="flex flex-col items-center">
              <div className="spinner w-12 h-12 mb-4" />
              <p className="text-gray-600">Parsing WXR file...</p>
            </div>
          ) : (
            <>
              <Upload className="w-16 h-16 text-gray-400 mx-auto mb-4" />
              <p className="text-lg font-medium text-gray-700 mb-2">
                Drop your WXR file here
              </p>
              <p className="text-sm text-gray-500">
                or click to select a file
              </p>
            </>
          )}
        </div>

        {/* Error Message */}
        {importError && (
          <div className="mt-6 p-4 bg-red-50 border border-red-200 rounded-lg flex items-start gap-3">
            <AlertCircle className="w-5 h-5 text-red-500 flex-shrink-0 mt-0.5" />
            <div>
              <h3 className="font-medium text-red-800">Import Error</h3>
              <p className="text-sm text-red-600 mt-1">{importError}</p>
            </div>
          </div>
        )}

        {/* Success / Parsed Pages */}
        {parsedPages.length > 0 && !importLoading && (
          <div className="mt-8">
            <div className="card">
              <div className="card-header flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <CheckCircle className="w-5 h-5 text-green-500" />
                  <div>
                    <h3 className="font-semibold text-gray-900">{siteTitle}</h3>
                    <p className="text-sm text-gray-500">{siteUrl}</p>
                  </div>
                </div>
                <span className="text-sm text-gray-600">
                  {parsedPages.length} pages found
                </span>
              </div>
              <div className="card-body">
                <div className="max-h-64 overflow-auto">
                  <table className="w-full">
                    <thead>
                      <tr className="text-left text-xs text-gray-500 uppercase tracking-wider">
                        <th className="pb-2">Title</th>
                        <th className="pb-2">Slug</th>
                        <th className="pb-2">Status</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-100">
                      {parsedPages.map((page) => (
                        <tr key={page.id} className="text-sm">
                          <td className="py-2">
                            <div className="flex items-center gap-2">
                              <FileText className="w-4 h-4 text-gray-400" />
                              <span className="font-medium text-gray-900">
                                {page.title}
                              </span>
                            </div>
                          </td>
                          <td className="py-2 text-gray-600">/{page.slug}/</td>
                          <td className="py-2">
                            <span className="status-badge status-queued">
                              Ready
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>

            <div className="mt-6 text-center">
              <p className="text-sm text-gray-600 mb-4">
                Ready to process {parsedPages.length} pages. Go to Dashboard to start.
              </p>
            </div>
          </div>
        )}

        {/* Instructions */}
        <div className="mt-8 grid grid-cols-3 gap-4">
          <div className="p-4 bg-white rounded-lg border border-gray-200">
            <div className="w-8 h-8 bg-primary-100 text-primary-600 rounded-lg flex items-center justify-center mb-3">
              1
            </div>
            <h3 className="font-medium text-gray-900 mb-1">Export from WordPress</h3>
            <p className="text-sm text-gray-500">
              Go to Tools → Export and select Pages only
            </p>
          </div>
          <div className="p-4 bg-white rounded-lg border border-gray-200">
            <div className="w-8 h-8 bg-primary-100 text-primary-600 rounded-lg flex items-center justify-center mb-3">
              2
            </div>
            <h3 className="font-medium text-gray-900 mb-1">Upload WXR File</h3>
            <p className="text-sm text-gray-500">
              Drag and drop or select your .xml export file
            </p>
          </div>
          <div className="p-4 bg-white rounded-lg border border-gray-200">
            <div className="w-8 h-8 bg-primary-100 text-primary-600 rounded-lg flex items-center justify-center mb-3">
              3
            </div>
            <h3 className="font-medium text-gray-900 mb-1">Process Pages</h3>
            <p className="text-sm text-gray-500">
              Review, edit, and generate optimized content
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
