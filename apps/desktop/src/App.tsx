import { useEffect } from 'react';
import { useStore } from './store';
import Sidebar from './components/Sidebar';
import ImportView from './components/ImportView';
import DashboardView from './components/DashboardView';
import PreviewView from './components/PreviewView';
import EditorView from './components/EditorView';
import SettingsView from './components/SettingsView';

function App() {
  const { currentView, initEngine, checkOllamaConnection } = useStore();

  useEffect(() => {
    initEngine();
    checkOllamaConnection();
  }, [initEngine, checkOllamaConnection]);

  const renderView = () => {
    switch (currentView) {
      case 'import':
        return <ImportView />;
      case 'dashboard':
        return <DashboardView />;
      case 'preview':
        return <PreviewView />;
      case 'editor':
        return <EditorView />;
      case 'settings':
        return <SettingsView />;
      default:
        return <ImportView />;
    }
  };

  return (
    <div className="flex h-screen bg-gray-50">
      <Sidebar />
      <main className="flex-1 overflow-hidden">
        {renderView()}
      </main>
    </div>
  );
}

export default App;
