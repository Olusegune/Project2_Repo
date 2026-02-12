export type GenerationStatus = 'queued' | 'running' | 'done' | 'failed';

export interface HeroProfile {
  hero_name: string;
  tagline: string;
  origin_backstory: string;
  powers_limitations: string;
  faction_alignment: string;
  visual_style_keywords: string;
  archetype: string;
  mission: string;
}

export interface ChatMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: string;
}

export interface Asset {
  id?: number;
  project_id: string;
  kind: 'image' | 'video';
  filename: string;
  file_path: string;
  provider: string;
  prompt: string;
  status: GenerationStatus;
  created_at: string;
}

export interface Project {
  id: string;
  name: string;
  created_at: string;
  updated_at: string;
  hero_profile: HeroProfile | null;
  chat_history: ChatMessage[];
  shot_list: string[];
  assets: Asset[];
}

export interface AppSettings {
  llm_provider: string;
  image_provider: string;
  video_provider: string;
  api_keys: Record<string, string>;
}
