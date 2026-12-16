import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / '.env')

@dataclass
class Settings:
    data_dir: Path = field(default_factory=lambda: Path(os.getenv('DATA_DIR', str(ROOT / 'data/technova'))))
    database_url: str = field(default_factory=lambda: os.getenv('DATABASE_URL', 'sqlite:///' + str(ROOT / 'runtime/secondbrain.db')))
    mode: str = field(default_factory=lambda: os.getenv('APP_MODE', 'demo'))
    llm_mode: str = field(default_factory=lambda: os.getenv('LLM_MODE', 'extractive'))
    groq_key: str = field(default_factory=lambda: os.getenv('GROQ_API_KEY', ''))
    groq_model: str = field(default_factory=lambda: os.getenv('GROQ_MODEL', 'openai/gpt-oss-120b'))
    origins: list = field(default_factory=lambda: os.getenv('CORS_ORIGINS', 'http://localhost:3000').split(','))
    token_hashes: dict = field(default_factory=lambda: json.loads(os.getenv('API_TOKEN_HASHES', '{}')))

    def validate(self):
        if self.mode not in ('demo', 'production') or self.llm_mode not in ('extractive', 'groq'):
            raise ValueError('Invalid APP_MODE or LLM_MODE')
        if self.mode == 'production' and not self.token_hashes:
            raise ValueError('Production requires API_TOKEN_HASHES; demo impersonation is disabled.')
        if self.llm_mode == 'groq' and not self.groq_key:
            raise ValueError('LLM_MODE=groq requires GROQ_API_KEY')
        if any(len(k) != 64 for k in self.token_hashes):
            raise ValueError('API_TOKEN_HASHES keys must be SHA-256 digests, not raw tokens')
