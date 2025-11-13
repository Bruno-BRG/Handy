"""
config/settings.py
Configurações centralizadas do projeto
"""
from enum import Enum
import os
from pathlib import Path

# Caminhos
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RECORDINGS_DIR = DATA_DIR / "recordings"
LOGS_DIR = DATA_DIR / "logs"

# Criar diretórios se não existirem
RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)


class StimulusConfig:
    """Configuração de estímulos visuais"""
    
    # Duração
    SESSION_DURATION = 60  # segundos
    STIMULUS_DURATION = 1.0  # segundos
    MIN_INTERVAL = 5.0  # segundos
    MAX_INTERVAL = 15.0  # segundos
    
    # Visual
    WINDOW_WIDTH = 1200
    WINDOW_HEIGHT = 900
    CROSSHAIR_WIDTH = 2
    CROSSHAIR_COLOR = (255, 255, 255)  # RGB Branco
    BACKGROUND_COLOR = (0, 0, 0)  # RGB Preto
    STIMULUS_OFFSET = 0.30  # 30% do raio


class EEGConfig:
    """Configuração de EEG"""
    
    SAMPLE_RATE = 125  # Hz
    NUM_CHANNELS = 16
    HOST = 'localhost'
    PORT = 12345


class UIConfig:
    """Configuração de interface"""
    
    WINDOW_WIDTH = 800
    WINDOW_HEIGHT = 600
    THEME = "fusion"


class MarkerConfig:
    """Configuração de marcadores"""
    
    MARKERS = {
        "T1": ("Verde", (0, 255, 0)),
        "T2": ("Azul", (0, 0, 255)),
        "T3": ("Vermelho", (255, 0, 0)),
        "T4": ("Amarelo", (255, 255, 0)),
        "T5": ("Violeta", (128, 0, 128)),
        "Tz": ("Fim", (255, 255, 255)),
        "T0": ("Baseline", (128, 128, 128)),
    }


# Logging
import logging

LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_LEVEL = logging.INFO

logging.basicConfig(
    level=LOG_LEVEL,
    format=LOG_FORMAT,
    handlers=[
        logging.FileHandler(LOGS_DIR / 'app.log'),
        logging.StreamHandler()
    ]
)
