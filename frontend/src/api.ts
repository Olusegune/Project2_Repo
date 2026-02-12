import type { AppSettings, HeroProfile, Project } from './types';

declare global {
  interface Window {
    desktopAPI: {
      backendBaseUrl: string;
      openPath: (targetPath: string) => Promise<string>;
    };
  }
}

const baseUrl = window.desktopAPI?.backendBaseUrl ?? 'http://127.0.0.1:8765';

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${baseUrl}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(`HTTP ${response.status}: ${text}`);
  }

  return response.json();
}

export const api = {
  health: () => request<{ status: string }>('/health'),
  listProjects: () => request<Project[]>('/projects'),
  createProject: (name: string) => request<Project>('/projects', { method: 'POST', body: JSON.stringify({ name }) }),
  getProject: (id: string) => request<Project>(`/projects/${id}`),
  saveProject: (project: Project) => request<Project>(`/projects/${project.id}/save`, { method: 'POST', body: JSON.stringify(project) }),
  generateHero: (project_id: string, inputs: Partial<HeroProfile>) =>
    request<{ hero_profile: HeroProfile }>('/hero/generate', { method: 'POST', body: JSON.stringify({ project_id, ...inputs }) }),
  sendChat: (project_id: string, user_text: string) =>
    request<{ assistant_message: string; updated_project: Project }>('/chat/send', {
      method: 'POST',
      body: JSON.stringify({ project_id, user_text })
    }),
  generateImage: (project_id: string, prompt: string) =>
    request<Project>('/media/image/generate', { method: 'POST', body: JSON.stringify({ project_id, prompt }) }),
  generateVideo: (project_id: string, prompt: string) =>
    request<Project>('/media/video/generate', { method: 'POST', body: JSON.stringify({ project_id, prompt }) }),
  getSettings: () => request<AppSettings>('/settings'),
  saveSettings: (settings: AppSettings) => request<AppSettings>('/settings', { method: 'POST', body: JSON.stringify(settings) })
};
