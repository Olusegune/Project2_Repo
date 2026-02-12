# Victor-Verse Hero Builder (Desktop)

Local-first Windows desktop application for building heroes, refining canon in chat, and generating image/video assets with pluggable providers.

## Stack
- Electron desktop shell
- React + TypeScript + Vite frontend
- Python FastAPI sidecar backend
- SQLite + per-project JSON/filesystem assets

## Repository Tree

```text
.
├── README.md
├── build_windows_release.ps1
├── package.json
├── tsconfig.json
├── vite.config.ts
├── electron
│   ├── build_installer.ps1
│   ├── main.js
│   └── preload.js
├── frontend
│   ├── index.html
│   └── src
│       ├── App.tsx
│       ├── api.ts
│       ├── main.tsx
│       ├── styles.css
│       └── types.ts
└── backend
    ├── __init__.py
    ├── app.py
    ├── build_backend_exe.ps1
    ├── requirements.txt
    ├── core
    │   ├── db.py
    │   ├── models.py
    │   └── storage.py
    ├── providers
    │   ├── image.py
    │   ├── interfaces.py
    │   ├── llm.py
    │   ├── registry.py
    │   └── video.py
    └── utils
        ├── logging.py
        └── paths.py
```

## Local paths used
- Projects: `%USERPROFILE%\Documents\VictorVerse\Projects\<project_id>\`
- Config: `%APPDATA%\VictorVerseHeroBuilder\config.json`
- Logs:
  - `%APPDATA%\VictorVerseHeroBuilder\logs\backend.log`
  - `%APPDATA%\VictorVerseHeroBuilder\logs\electron.log`
- SQLite DB: `%APPDATA%\VictorVerseHeroBuilder\projects.db`

## Backend Endpoints
- `GET /health`
- `GET /projects`
- `POST /projects`
- `GET /projects/{id}`
- `POST /projects/{id}/save`
- `POST /hero/generate`
- `POST /chat/send`
- `POST /media/image/generate`
- `POST /media/video/generate`
- `GET /assets/{project_id}/{filename}`
- `GET /settings`
- `POST /settings`

## Provider plugin system
Provider registries are in `backend/providers/registry.py`.

Interfaces:
- `LLMProvider.send_message(history, system_rules, user_text, settings)`
- `ImageProvider.generate(hero_profile, prompt_overrides, output_path, settings)`
- `VideoProvider.generate(hero_profile, prompt, output_path, settings)`

Included providers:
- `MockLLMProvider`
- `DummyImageProvider` (Pillow placeholder PNG)
- `DummyVideoProvider` (placeholder MP4)
- `OpenAIImageProvider` stub with TODO
- `ExternalVideoProviderStub` stub with TODO

## Dev Setup
1. Install Node.js 20+ and Python 3.11+.
2. Install backend deps:
   ```bash
   pip install -r backend/requirements.txt
   ```
3. Install frontend/electron deps:
   ```bash
   npm install
   ```
4. Start desktop app in dev mode:
   ```bash
   npm run dev
   ```

Electron starts FastAPI automatically and waits for `/health` before opening the window.

## Windows Build

### 1) Build backend exe
```powershell
cd backend
.\build_backend_exe.ps1
```

### 2) Build Electron installer/portable
```powershell
cd electron
.\build_installer.ps1
```

Artifacts are created with deterministic names:
- `dist-electron\VictorVerseHeroBuilder.exe` (portable)
- `dist-electron\VictorVerseHeroBuilder-Setup.exe` (installer)

### One-command Windows release build
```powershell
.\build_windows_release.ps1
```

This runs backend PyInstaller + Electron packaging end-to-end and outputs both `.exe` artifacts in `dist-electron/`.

## Notes
- API keys are stored in plain local config for MVP. UI warns users.
- Canon rules placeholder is in `backend/app.py` as `VICTOR_VERSE_CANON_RULES`.
- Backend can run standalone:
  ```bash
  python -m backend.app --port 8765
  ```
