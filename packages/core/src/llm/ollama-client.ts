import type { AppSettings } from '../types';

export interface OllamaModel {
  name: string;
  modified_at: string;
  size: number;
  digest: string;
}

export interface OllamaListResponse {
  models: OllamaModel[];
}

export interface OllamaGenerateRequest {
  model: string;
  prompt: string;
  system?: string;
  temperature?: number;
  num_predict?: number;
  stream?: boolean;
  format?: 'json';
}

export interface OllamaGenerateResponse {
  model: string;
  created_at: string;
  response: string;
  done: boolean;
  context?: number[];
  total_duration?: number;
  load_duration?: number;
  prompt_eval_count?: number;
  prompt_eval_duration?: number;
  eval_count?: number;
  eval_duration?: number;
}

export class OllamaClient {
  private baseUrl: string;
  private model: string;
  private temperature: number;
  private maxTokens: number;

  constructor(settings: Pick<AppSettings, 'ollamaUrl' | 'selectedModel' | 'temperature' | 'maxTokens'>) {
    this.baseUrl = settings.ollamaUrl.replace(/\/$/, '');
    this.model = settings.selectedModel;
    this.temperature = settings.temperature;
    this.maxTokens = settings.maxTokens;
  }

  async listModels(): Promise<OllamaModel[]> {
    const response = await fetch(`${this.baseUrl}/api/tags`);

    if (!response.ok) {
      throw new Error(`Failed to list Ollama models: ${response.statusText}`);
    }

    const data = (await response.json()) as OllamaListResponse;
    return data.models || [];
  }

  async isAvailable(): Promise<boolean> {
    try {
      const response = await fetch(`${this.baseUrl}/api/tags`, {
        method: 'GET',
        signal: AbortSignal.timeout(5000),
      });
      return response.ok;
    } catch {
      return false;
    }
  }

  async generate(prompt: string, systemPrompt?: string): Promise<string> {
    const request: OllamaGenerateRequest = {
      model: this.model,
      prompt,
      system: systemPrompt,
      temperature: this.temperature,
      num_predict: this.maxTokens,
      stream: false,
      format: 'json',
    };

    const response = await fetch(`${this.baseUrl}/api/generate`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(`Ollama generation failed: ${response.statusText} - ${errorText}`);
    }

    const data = (await response.json()) as OllamaGenerateResponse;
    return data.response;
  }

  async generateRaw(prompt: string, systemPrompt?: string): Promise<string> {
    const request: OllamaGenerateRequest = {
      model: this.model,
      prompt,
      system: systemPrompt,
      temperature: this.temperature,
      num_predict: this.maxTokens,
      stream: false,
    };

    const response = await fetch(`${this.baseUrl}/api/generate`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(`Ollama generation failed: ${response.statusText} - ${errorText}`);
    }

    const data = (await response.json()) as OllamaGenerateResponse;
    return data.response;
  }

  setModel(model: string): void {
    this.model = model;
  }

  setTemperature(temperature: number): void {
    this.temperature = Math.max(0, Math.min(2, temperature));
  }

  setMaxTokens(maxTokens: number): void {
    this.maxTokens = Math.max(256, Math.min(32768, maxTokens));
  }
}

export function createOllamaClient(settings: Pick<AppSettings, 'ollamaUrl' | 'selectedModel' | 'temperature' | 'maxTokens'>): OllamaClient {
  return new OllamaClient(settings);
}
