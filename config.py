from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent


class Config:
    SECRET_KEY = "cybercafe-demo-secret-key"
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{BASE_DIR / 'cybercafe_demo.db'}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
