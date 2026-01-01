import { useEffect, useState } from 'react';
import {
  Settings,
  Server,
  Cpu,
  Gauge,
  FolderOpen,
  RefreshCw,
  CheckCircle,
  XCircle,
  AlertTriangle,
} from 'lucide-react';
import { useStore } from '../store';

export default function SettingsView() {
  const {
    settings,
    updateSettings,
    ollamaConnected,
    availableModels,
    checkOllamaConnection,
    loadAvailableModels,
  } = useStore();

  const [localSettings, setLocalSettings] = useState(settings);
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    setLocalSettings(settings);
  }, [settings]);

  const handleRefreshConnection = async () => {
    setIsLoading(true);
    await checkOllamaConnection();
    if (ollamaConnected) {
      await loadAvailableModels();
    }
    setIsLoading(false);
  };

  const handleSave = async () => {
    await updateSettings(localSettings);
  };

  const hasChanges =
    localSettings.ollamaUrl !== settings.ollamaUrl ||
    localSettings.selectedModel !== settings.selectedModel ||
    localSettings.temperature !== settings.temperature ||
    localSettings.maxTokens !== settings.maxTokens ||
    localSettings.concurrency !== settings.concurrency ||
    localSettings.outputPath !== settings.outputPath;

  return (
    <div className="h-full overflow-auto p-8">
      <div className="max-w-3xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-3">
            <Settings className="w-7 h-7" />
            Settings
          </h1>
          <p className="text-gray-600 mt-1">
            Configure Ollama connection and processing options
          </p>
        </div>

        {/* Ollama Connection */}
        <div className="card mb-6">
          <div className="card-header flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Server className="w-5 h-5 text-gray-600" />
              <h3 className="font-semibold">Ollama Connection</h3>
            </div>
            <div className="flex items-center gap-2">
              {ollamaConnected ? (
                <span className="flex items-center gap-1.5 text-sm text-green-600">
                  <CheckCircle className="w-4 h-4" />
                  Connected
                </span>
              ) : (
                <span className="flex items-center gap-1.5 text-sm text-red-600">
                  <XCircle className="w-4 h-4" />
                  Disconnected
                </span>
              )}
              <button
                onClick={handleRefreshConnection}
                className="btn btn-ghost p-2"
                disabled={isLoading}
              >
                <RefreshCw className={`w-4 h-4 ${isLoading ? 'animate-spin' : ''}`} />
              </button>
            </div>
          </div>
          <div className="card-body space-y-4">
            <div>
              <label className="label">Ollama URL</label>
              <input
                type="text"
                className="input"
                value={localSettings.ollamaUrl}
                onChange={(e) =>
                  setLocalSettings({ ...localSettings, ollamaUrl: e.target.value })
                }
                placeholder="http://127.0.0.1:11434"
              />
              <p className="text-xs text-gray-500 mt-1">
                Default: http://127.0.0.1:11434
              </p>
            </div>

            <div>
              <label className="label">Model</label>
              {availableModels.length > 0 ? (
                <select
                  className="input"
                  value={localSettings.selectedModel}
                  onChange={(e) =>
                    setLocalSettings({ ...localSettings, selectedModel: e.target.value })
                  }
                >
                  {availableModels.map((model) => (
                    <option key={model} value={model}>
                      {model}
                    </option>
                  ))}
                </select>
              ) : (
                <input
                  type="text"
                  className="input"
                  value={localSettings.selectedModel}
                  onChange={(e) =>
                    setLocalSettings({ ...localSettings, selectedModel: e.target.value })
                  }
                  placeholder="llama3.1"
                />
              )}
              <p className="text-xs text-gray-500 mt-1">
                {availableModels.length > 0
                  ? `${availableModels.length} models available`
                  : 'Connect to Ollama to see available models'}
              </p>
            </div>
          </div>
        </div>

        {/* Model Settings */}
        <div className="card mb-6">
          <div className="card-header flex items-center gap-3">
            <Cpu className="w-5 h-5 text-gray-600" />
            <h3 className="font-semibold">Model Parameters</h3>
          </div>
          <div className="card-body space-y-4">
            <div>
              <label className="label">Temperature: {localSettings.temperature}</label>
              <input
                type="range"
                min="0"
                max="2"
                step="0.1"
                className="w-full"
                value={localSettings.temperature}
                onChange={(e) =>
                  setLocalSettings({
                    ...localSettings,
                    temperature: parseFloat(e.target.value),
                  })
                }
              />
              <div className="flex justify-between text-xs text-gray-500">
                <span>Precise (0)</span>
                <span>Creative (2)</span>
              </div>
            </div>

            <div>
              <label className="label">Max Tokens</label>
              <input
                type="number"
                className="input"
                value={localSettings.maxTokens}
                onChange={(e) =>
                  setLocalSettings({
                    ...localSettings,
                    maxTokens: parseInt(e.target.value) || 4096,
                  })
                }
                min="256"
                max="32768"
              />
              <p className="text-xs text-gray-500 mt-1">
                Maximum tokens per response (256-32768)
              </p>
            </div>
          </div>
        </div>

        {/* Processing Settings */}
        <div className="card mb-6">
          <div className="card-header flex items-center gap-3">
            <Gauge className="w-5 h-5 text-gray-600" />
            <h3 className="font-semibold">Processing</h3>
          </div>
          <div className="card-body space-y-4">
            <div>
              <label className="label">Concurrency: {localSettings.concurrency}</label>
              <input
                type="range"
                min="1"
                max="10"
                step="1"
                className="w-full"
                value={localSettings.concurrency}
                onChange={(e) =>
                  setLocalSettings({
                    ...localSettings,
                    concurrency: parseInt(e.target.value),
                  })
                }
              />
              <div className="flex justify-between text-xs text-gray-500">
                <span>1 (safe)</span>
                <span>10 (fast)</span>
              </div>
            </div>

            <div>
              <label className="label">SEO Threshold</label>
              <div className="flex items-center gap-3">
                <input
                  type="number"
                  className="input w-24"
                  value={localSettings.seoThreshold}
                  disabled
                />
                <span className="text-sm text-gray-500">/ 100</span>
                <span className="flex items-center gap-1 text-xs text-yellow-600 bg-yellow-50 px-2 py-1 rounded">
                  <AlertTriangle className="w-3 h-3" />
                  Locked
                </span>
              </div>
              <p className="text-xs text-gray-500 mt-1">
                SEO threshold is locked at 90 as per requirements
              </p>
            </div>
          </div>
        </div>

        {/* Output Settings */}
        <div className="card mb-6">
          <div className="card-header flex items-center gap-3">
            <FolderOpen className="w-5 h-5 text-gray-600" />
            <h3 className="font-semibold">Output</h3>
          </div>
          <div className="card-body">
            <div>
              <label className="label">Output Directory</label>
              <input
                type="text"
                className="input"
                value={localSettings.outputPath}
                onChange={(e) =>
                  setLocalSettings({ ...localSettings, outputPath: e.target.value })
                }
                placeholder="./output"
              />
              <p className="text-xs text-gray-500 mt-1">
                Directory where generated files will be saved
              </p>
            </div>
          </div>
        </div>

        {/* Save Button */}
        <div className="flex justify-end">
          <button
            onClick={handleSave}
            className="btn btn-primary"
            disabled={!hasChanges}
          >
            Save Settings
          </button>
        </div>
      </div>
    </div>
  );
}
