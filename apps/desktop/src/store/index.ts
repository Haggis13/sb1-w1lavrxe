import { create } from 'zustand';
import { persist, createJSONStorage } from 'zustand/middleware';
import type {
  PageJob,
  WxrPage,
  AppSettings,
  QueueStats,
  ManualEdits,
} from '@nordstolz/core';
import { DEFAULT_SETTINGS, createEngine, NordstolzEngine } from '@nordstolz/core';

export type ViewMode = 'import' | 'dashboard' | 'preview' | 'editor' | 'settings';
export type PreviewTab = 'content' | 'gate' | 'html' | 'elementor';

interface AppState {
  // View state
  currentView: ViewMode;
  setCurrentView: (view: ViewMode) => void;

  // Import state
  parsedPages: WxrPage[];
  siteTitle: string;
  siteUrl: string;
  importLoading: boolean;
  importError: string | null;

  // Jobs state
  jobs: PageJob[];
  selectedJobId: string | null;
  stats: QueueStats;

  // Preview state
  previewTab: PreviewTab;
  setPreviewTab: (tab: PreviewTab) => void;

  // Settings state
  settings: AppSettings;
  ollamaConnected: boolean;
  availableModels: string[];

  // Engine instance
  engine: NordstolzEngine | null;

  // Actions
  initEngine: () => void;
  parseWxrFile: (content: string) => Promise<void>;
  startProcessing: () => void;
  pauseProcessing: () => void;
  resumeProcessing: () => void;
  retryJob: (id: string) => void;
  approveJob: (id: string) => void;
  selectJob: (id: string | null) => void;
  setManualEdits: (id: string, edits: ManualEdits) => void;
  updateSettings: (settings: Partial<AppSettings>) => Promise<void>;
  checkOllamaConnection: () => Promise<void>;
  loadAvailableModels: () => Promise<void>;
  generateOutput: (jobId: string) => Promise<{ success: boolean; files?: Record<string, string> }>;
  generateAllOutputs: () => Promise<{ slug: string; success: boolean }[]>;
}

export const useStore = create<AppState>()(
  persist(
    (set, get) => ({
      // Initial state
      currentView: 'import',
      parsedPages: [],
      siteTitle: '',
      siteUrl: '',
      importLoading: false,
      importError: null,
      jobs: [],
      selectedJobId: null,
      stats: {
        total: 0,
        queued: 0,
        running: 0,
        needsReview: 0,
        passed: 0,
        failed: 0,
        averageScore: 0,
        highestScore: 0,
        lowestScore: 0,
      },
      previewTab: 'content',
      settings: DEFAULT_SETTINGS,
      ollamaConnected: false,
      availableModels: [],
      engine: null,

      // View actions
      setCurrentView: (view) => set({ currentView: view }),
      setPreviewTab: (tab) => set({ previewTab: tab }),

      // Engine initialization
      initEngine: () => {
        const { settings } = get();
        const engine = createEngine(settings, {
          onJobUpdate: (job) => {
            set((state) => ({
              jobs: state.jobs.map((j) => (j.id === job.id ? job : j)),
            }));
          },
          onStatsUpdate: (stats) => {
            set({ stats });
          },
          onError: (error, job) => {
            console.error('Engine error:', error, job);
          },
        });
        set({ engine });
      },

      // WXR parsing
      parseWxrFile: async (content) => {
        set({ importLoading: true, importError: null });
        try {
          let { engine } = get();
          if (!engine) {
            get().initEngine();
            engine = get().engine;
          }

          if (!engine) throw new Error('Failed to initialize engine');

          const result = engine.parseWxrFile(content);
          set({
            parsedPages: result.pages,
            siteTitle: result.siteTitle,
            siteUrl: result.siteUrl,
            importLoading: false,
            currentView: 'dashboard',
          });
        } catch (error) {
          set({
            importLoading: false,
            importError: error instanceof Error ? error.message : 'Failed to parse WXR file',
          });
        }
      },

      // Processing actions
      startProcessing: () => {
        const { engine, parsedPages } = get();
        if (!engine) return;

        const jobs = engine.queuePages(parsedPages);
        set({ jobs });
      },

      pauseProcessing: () => {
        const { engine } = get();
        engine?.pauseQueue();
      },

      resumeProcessing: () => {
        const { engine } = get();
        engine?.resumeQueue();
      },

      retryJob: (id) => {
        const { engine } = get();
        engine?.retryJob(id);
      },

      approveJob: (id) => {
        const { engine } = get();
        if (engine?.approveJob(id)) {
          set((state) => ({
            jobs: state.jobs.map((j) =>
              j.id === id ? { ...j, status: 'passed' } : j
            ),
          }));
        }
      },

      selectJob: (id) => {
        set({ selectedJobId: id });
        if (id) {
          set({ currentView: 'preview' });
        }
      },

      setManualEdits: (id, edits) => {
        const { engine } = get();
        engine?.setManualEdits(id, edits);
      },

      // Settings actions
      updateSettings: async (newSettings) => {
        const { engine, settings } = get();
        const updatedSettings = { ...settings, ...newSettings };
        set({ settings: updatedSettings });

        if (engine) {
          engine.updateSettings(updatedSettings);
        }

        // Re-check connection if URL changed
        if (newSettings.ollamaUrl || newSettings.selectedModel) {
          await get().checkOllamaConnection();
        }
      },

      checkOllamaConnection: async () => {
        const { engine } = get();
        if (!engine) {
          get().initEngine();
        }

        try {
          const connected = await get().engine?.checkOllamaConnection() ?? false;
          set({ ollamaConnected: connected });
        } catch {
          set({ ollamaConnected: false });
        }
      },

      loadAvailableModels: async () => {
        const { engine } = get();
        if (!engine) {
          get().initEngine();
        }

        try {
          const models = await get().engine?.listOllamaModels() ?? [];
          set({ availableModels: models });
        } catch {
          set({ availableModels: [] });
        }
      },

      // Output generation
      generateOutput: async (jobId) => {
        const { engine } = get();
        if (!engine) return { success: false };

        const job = engine.getJob(jobId);
        if (!job || job.status !== 'passed') {
          return { success: false };
        }

        const output = engine.generatePageOutput(job);
        if (!output) {
          return { success: false };
        }

        return {
          success: true,
          files: {
            [`${output.slug}/${output.slug}.wxr.xml`]: output.wxrXml,
            [`${output.slug}/${output.slug}.elementor.json`]: output.elementorJson,
            [`${output.slug}/content.md`]: output.contentMd,
            [`${output.slug}/gate.md`]: output.gateMd,
          },
        };
      },

      generateAllOutputs: async () => {
        const { engine, jobs } = get();
        if (!engine) return [];

        const results: { slug: string; success: boolean }[] = [];

        for (const job of jobs) {
          if (job.status === 'passed') {
            const result = await get().generateOutput(job.id);
            results.push({ slug: job.slug, success: result.success });
          } else {
            results.push({ slug: job.slug, success: false });
          }
        }

        return results;
      },
    }),
    {
      name: 'nordstolz-storage',
      storage: createJSONStorage(() => localStorage),
      partialize: (state) => ({
        settings: state.settings,
      }),
    }
  )
);
