import {
  Upload,
  LayoutDashboard,
  Eye,
  Edit3,
  Settings,
  CheckCircle,
  XCircle,
  Clock,
  Zap,
} from 'lucide-react';
import { useStore, ViewMode } from '../store';

const navItems: { id: ViewMode; label: string; icon: React.ReactNode }[] = [
  { id: 'import', label: 'Import', icon: <Upload className="w-5 h-5" /> },
  { id: 'dashboard', label: 'Dashboard', icon: <LayoutDashboard className="w-5 h-5" /> },
  { id: 'preview', label: 'Preview', icon: <Eye className="w-5 h-5" /> },
  { id: 'editor', label: 'Editor', icon: <Edit3 className="w-5 h-5" /> },
  { id: 'settings', label: 'Settings', icon: <Settings className="w-5 h-5" /> },
];

export default function Sidebar() {
  const { currentView, setCurrentView, stats, ollamaConnected } = useStore();

  return (
    <aside className="w-64 bg-white border-r border-gray-200 flex flex-col">
      {/* Logo */}
      <div className="px-6 py-5 border-b border-gray-200">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-primary-600 rounded-lg flex items-center justify-center">
            <Zap className="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 className="text-lg font-bold text-gray-900">Nordstolz</h1>
            <p className="text-xs text-gray-500">Pages Automation</p>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 space-y-1">
        {navItems.map((item) => (
          <button
            key={item.id}
            onClick={() => setCurrentView(item.id)}
            className={`
              w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors
              ${currentView === item.id
                ? 'bg-primary-50 text-primary-700'
                : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
              }
            `}
          >
            {item.icon}
            {item.label}
          </button>
        ))}
      </nav>

      {/* Stats Summary */}
      {stats.total > 0 && (
        <div className="px-4 py-4 border-t border-gray-200">
          <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3">
            Queue Status
          </h3>
          <div className="space-y-2">
            <div className="flex items-center justify-between text-sm">
              <span className="flex items-center gap-2 text-gray-600">
                <Clock className="w-4 h-4" />
                Queued
              </span>
              <span className="font-medium text-gray-900">{stats.queued}</span>
            </div>
            <div className="flex items-center justify-between text-sm">
              <span className="flex items-center gap-2 text-blue-600">
                <div className="w-4 h-4 spinner" />
                Running
              </span>
              <span className="font-medium text-gray-900">{stats.running}</span>
            </div>
            <div className="flex items-center justify-between text-sm">
              <span className="flex items-center gap-2 text-green-600">
                <CheckCircle className="w-4 h-4" />
                Passed
              </span>
              <span className="font-medium text-gray-900">{stats.passed}</span>
            </div>
            <div className="flex items-center justify-between text-sm">
              <span className="flex items-center gap-2 text-red-600">
                <XCircle className="w-4 h-4" />
                Failed
              </span>
              <span className="font-medium text-gray-900">{stats.failed}</span>
            </div>
          </div>
        </div>
      )}

      {/* Connection Status */}
      <div className="px-4 py-3 border-t border-gray-200">
        <div className="flex items-center gap-2">
          <div
            className={`w-2 h-2 rounded-full ${
              ollamaConnected ? 'bg-green-500' : 'bg-red-500'
            }`}
          />
          <span className="text-xs text-gray-500">
            Ollama: {ollamaConnected ? 'Connected' : 'Disconnected'}
          </span>
        </div>
      </div>
    </aside>
  );
}
