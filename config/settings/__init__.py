# config/settings/__init__.py

import os
from pathlib import Path
from decouple import Config, RepositoryEnv

BASE_DIR = Path(__file__).resolve().parent.parent.parent

env_name = os.getenv('ENV_NAME', 'dev')
env_file = BASE_DIR / f".env.{env_name}"

if not env_file.exists():
    raise FileNotFoundError(f"Fichier introuvable : {env_file}")

config = Config(RepositoryEnv(env_file))
