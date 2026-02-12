import { useEffect, useMemo, useState } from 'react';
import { api } from './api';
import type { AppSettings, Project } from './types';

const defaultSettings: AppSettings = {
  llm_provider: 'mock_llm',
  image_provider: 'dummy_image',
  video_provider: 'dummy_video',
  api_keys: {}
};

export default function App() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProject, setSelectedProject] = useState<Project | null>(null);
  const [newProjectName, setNewProjectName] = useState('');
  const [prompt, setPrompt] = useState('Cinematic portrait of the hero in action');
  const [chatInput, setChatInput] = useState('');
  const [settings, setSettings] = useState<AppSettings>(defaultSettings);
  const [error, setError] = useState('');

  const filteredProjects = useMemo(() => projects, [projects]);

  async function refreshProjects() {
    const list = await api.listProjects();
    setProjects(list);
  }

  async function loadProject(id: string) {
    const project = await api.getProject(id);
    setSelectedProject(project);
  }

  useEffect(() => {
    (async () => {
      try {
        await refreshProjects();
        setSettings(await api.getSettings());
      } catch (err) {
        setError(String(err));
      }
    })();
  }, []);

  async function createProject() {
    if (!newProjectName.trim()) return;
    const project = await api.createProject(newProjectName.trim());
    setNewProjectName('');
    await refreshProjects();
    setSelectedProject(project);
  }

  async function generateHero() {
    if (!selectedProject) return;
    const result = await api.generateHero(selectedProject.id, selectedProject.hero_profile ?? {});
    const updated = { ...selectedProject, hero_profile: result.hero_profile };
    setSelectedProject(updated);
    await api.saveProject(updated);
    await refreshProjects();
  }

  async function sendChat() {
    if (!selectedProject || !chatInput.trim()) return;
    const response = await api.sendChat(selectedProject.id, chatInput.trim());
    setChatInput('');
    setSelectedProject(response.updated_project);
    await refreshProjects();
  }

  async function generateImage() {
    if (!selectedProject) return;
    const updated = await api.generateImage(selectedProject.id, prompt);
    setSelectedProject(updated);
    await refreshProjects();
  }

  async function generateVideo() {
    if (!selectedProject) return;
    const updated = await api.generateVideo(selectedProject.id, prompt);
    setSelectedProject(updated);
    await refreshProjects();
  }

  async function saveSettings() {
    const saved = await api.saveSettings(settings);
    setSettings(saved);
  }

  return (
    <div className="layout">
      <aside>
        <h2>Projects</h2>
        <div className="row">
          <input value={newProjectName} onChange={(e) => setNewProjectName(e.target.value)} placeholder="New project name" />
          <button onClick={createProject}>Create</button>
        </div>
        <ul>
          {filteredProjects.map((p) => (
            <li key={p.id}>
              <button className="link" onClick={() => loadProject(p.id)}>
                {p.name}
              </button>
            </li>
          ))}
        </ul>
      </aside>

      <main>
        <h1>Victor-Verse Hero Builder</h1>
        {error && <p className="error">{error}</p>}
        {!selectedProject ? (
          <p>Select a project to begin.</p>
        ) : (
          <>
            <h2>{selectedProject.name}</h2>
            <section>
              <h3>Hero Builder</h3>
              <button onClick={generateHero}>Generate Hero Sheet</button>
              <pre>{JSON.stringify(selectedProject.hero_profile, null, 2)}</pre>
            </section>

            <section>
              <h3>Chat</h3>
              <div className="chatbox">
                {selectedProject.chat_history.map((m, idx) => (
                  <p key={idx}>
                    <strong>{m.role}:</strong> {m.content}
                  </p>
                ))}
              </div>
              <div className="row">
                <input value={chatInput} onChange={(e) => setChatInput(e.target.value)} placeholder="Refine hero..." />
                <button onClick={sendChat}>Send</button>
              </div>
            </section>

            <section>
              <h3>Media Generation</h3>
              <div className="row">
                <input value={prompt} onChange={(e) => setPrompt(e.target.value)} />
                <button onClick={generateImage}>Generate Image</button>
                <button onClick={generateVideo}>Generate Video</button>
              </div>
              <ul>
                {selectedProject.assets.map((asset, idx) => (
                  <li key={idx}>
                    [{asset.kind}] {asset.filename} · {asset.provider} · {asset.status}
                    {asset.kind === 'video' ? (
                      <button onClick={() => window.desktopAPI.openPath(asset.file_path)}>Open</button>
                    ) : (
                      <a href={`file://${asset.file_path}`} target="_blank" rel="noreferrer">
                        View
                      </a>
                    )}
                  </li>
                ))}
              </ul>
            </section>

            <section>
              <h3>Settings</h3>
              <div className="grid">
                <label>
                  LLM Provider
                  <input
                    value={settings.llm_provider}
                    onChange={(e) => setSettings({ ...settings, llm_provider: e.target.value })}
                  />
                </label>
                <label>
                  Image Provider
                  <input
                    value={settings.image_provider}
                    onChange={(e) => setSettings({ ...settings, image_provider: e.target.value })}
                  />
                </label>
                <label>
                  Video Provider
                  <input
                    value={settings.video_provider}
                    onChange={(e) => setSettings({ ...settings, video_provider: e.target.value })}
                  />
                </label>
                <label>
                  OpenAI API Key
                  <input
                    type="password"
                    value={settings.api_keys.openai ?? ''}
                    onChange={(e) =>
                      setSettings({ ...settings, api_keys: { ...settings.api_keys, openai: e.target.value } })
                    }
                  />
                </label>
              </div>
              <p>API keys are stored locally in %APPDATA%\VictorVerseHeroBuilder\config.json.</p>
              <button onClick={saveSettings}>Save Settings</button>
            </section>
          </>
        )}
      </main>
    </div>
  );
}
