from __future__ import annotations

import os
from pathlib import Path


def documents_dir() -> Path:
    return Path(os.environ.get('USERPROFILE', str(Path.home()))) / 'Documents'


def appdata_dir() -> Path:
    return Path(os.environ.get('APPDATA', str(Path.home() / '.config')))


def projects_root() -> Path:
    path = documents_dir() / 'VictorVerse' / 'Projects'
    path.mkdir(parents=True, exist_ok=True)
    return path


def app_root() -> Path:
    path = appdata_dir() / 'VictorVerseHeroBuilder'
    path.mkdir(parents=True, exist_ok=True)
    return path


def config_path() -> Path:
    return app_root() / 'config.json'


def log_dir() -> Path:
    path = app_root() / 'logs'
    path.mkdir(parents=True, exist_ok=True)
    return path


def db_path() -> Path:
    return app_root() / 'projects.db'
