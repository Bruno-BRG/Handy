# ESTRUTURA PROFISSIONAL DO PROJETO

## 📊 Visualização Completa

```
┌─────────────────────────────────────────────────────────────────┐
│                        HANDY PROJECT                            │
│                    Sistema de Estímulo Visual                   │
└─────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│ 1️⃣  PONTO DE ENTRADA                                             │
├──────────────────────────────────────────────────────────────────┤
│ app.py                                                           │
│ └─ Inicializa QApplication                                      │
│ └─ Carrega settings                                             │
│ └─ Cria UI                                                      │
└───────────────────────────┬──────────────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────────────┐
│ 2️⃣  CONFIGURAÇÃO CENTRALIZADA                                     │
├──────────────────────────────────────────────────────────────────┤
│ config/settings.py                                              │
│ ├─ StimulusConfig (duração, cores, quadrantes)                  │
│ ├─ EEGConfig (taxa, canais, porta)                              │
│ ├─ UIConfig (dimensões, tema)                                   │
│ ├─ MarkerConfig (marcadores e cores)                            │
│ └─ Logging setup                                                │
└───────────────────────────┬──────────────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────────────┐
│ 3️⃣  CÓDIGO FONTE (src/)                                           │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│ ┌─────────────────────────────────────────────────────────┐    │
│ │ UI LAYER (src/ui/)                                      │    │
│ ├─────────────────────────────────────────────────────────┤    │
│ │ main_window.py                                          │    │
│ │ ├─ TaskControlWindow (janela principal)                │    │
│ │ ├─ Botões: Nova, Iniciar, Parar                        │    │
│ │ └─ Status em tempo real                                │    │
│ │                                                         │    │
│ │ dialogs.py                                              │    │
│ │ └─ TaskControlDialog (entrada de dados)                │    │
│ │                                                         │    │
│ │ stimulus_display.py                                     │    │
│ │ ├─ VisualStimulusWindow (tela fullscreen)              │    │
│ │ ├─ Renderização (cruz + esferas)                       │    │
│ │ └─ Timers e eventos                                    │    │
│ │                                                         │    │
│ │ streaming_widget.py                                     │    │
│ │ └─ StreamingWidget (visualização de EEG)               │    │
│ └─────────────────────────────────────────────────────────┘    │
│                           △                                     │
│                           │ (controla)                          │
│                           │                                     │
│ ┌─────────────────────────▼──────────────────────────────┐    │
│ │ CORE LAYER (src/core/)                                 │    │
│ ├─────────────────────────────────────────────────────────┤    │
│ │ task_manager.py                                         │    │
│ │ ├─ EEGVisualTaskManager (orquestrador)                 │    │
│ │ ├─ initialize() - Cria logger + controller             │    │
│ │ ├─ start_task() - Inicia gravação + estímulos         │    │
│ │ ├─ process_eeg_sample() - Processa amostra            │    │
│ │ └─ stop_task() - Para tudo                            │    │
│ │                                                         │    │
│ │ preprocessing.py                                        │    │
│ │ └─ Pré-processamento de sinais                         │    │
│ │                                                         │    │
│ │ features.py                                             │    │
│ │ └─ Extração de features do EEG                         │    │
│ └─────────────────────────────────────────────────────────┘    │
│                           △                                     │
│                           │ (coordena)                          │
│                           │                                     │
│ ┌─────────────────────────▼──────────────────────────────┐    │
│ │ ACQUISITION LAYER (src/acquisition/)                  │    │
│ ├─────────────────────────────────────────────────────────┤    │
│ │ udp_receiver.py                                         │    │
│ │ └─ UDPReceiver_BCI (recebe dados via UDP)              │    │
│ │                                                         │    │
│ │ data_logger.py                                          │    │
│ │ ├─ OpenBCICSVLogger                                    │    │
│ │ ├─ log_sample() - Grava amostra                        │    │
│ │ ├─ set_marker() - Define marcador                      │    │
│ │ └─ close() - Fecha arquivo                             │    │
│ │                                                         │    │
│ │ streaming_thread.py                                     │    │
│ │ └─ StreamingThread (thread de aquisição)               │    │
│ │                                                         │    │
│ │ udp_converter.py                                        │    │
│ │ └─ Converte dados UDP                                  │    │
│ └─────────────────────────────────────────────────────────┘    │
│                           △                                     │
│                           │ (usa)                               │
│                           │                                     │
│ ┌─────────────────────────▼──────────────────────────────┐    │
│ │ MODELS LAYER (src/models/)                            │    │
│ ├─────────────────────────────────────────────────────────┤    │
│ │ eeg_data.py                                             │    │
│ │ ├─ EEGSample (uma amostra)                             │    │
│ │ ├─ EEGBuffer (buffer circular)                         │    │
│ │ └─ EEGSession (sessão completa)                        │    │
│ │                                                         │    │
│ │ filters.py                                              │    │
│ │ ├─ ButterFilter (filtro butterworth)                  │    │
│ │ └─ Processamento de sinal                              │    │
│ └─────────────────────────────────────────────────────────┘    │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│ 4️⃣  DOCUMENTAÇÃO                                                  │
├──────────────────────────────────────────────────────────────────┤
│ docs/                                                            │
│ ├─ README.md (documentação principal)                           │
│ ├─ QUICK_START.md (início rápido)                              │
│ ├─ TECHNICAL_DOCS.md (arquitetura técnica)                     │
│ ├─ PROJECT_STRUCTURE.md (estrutura de código)                  │
│ ├─ QUICK_REFERENCE.md (referência rápida)                      │
│ ├─ IMPLEMENTATION_SUMMARY.md (sumário de implementação)        │
│ ├─ INDEX.md (índice completo)                                  │
│ └─ MANIFEST.md (inventário de arquivos)                        │
│                                                                  │
│ ARCHITECTURE.md (este projeto)                                  │
│ README_MAIN.md (guia principal)                                │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│ 5️⃣  SCRIPTS E TESTES                                              │
├──────────────────────────────────────────────────────────────────┤
│ scripts/                                                         │
│ └─ examples.py (8 exemplos práticos)                            │
│                                                                  │
│ tests/                                                           │
│ ├─ __init__.py                                                   │
│ ├─ test_task_manager.py                                         │
│ ├─ test_stimulus.py                                             │
│ └─ test_data_logger.py                                          │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│ 6️⃣  DADOS (Gerado em Runtime)                                     │
├──────────────────────────────────────────────────────────────────┤
│ data/                                                            │
│ ├─ recordings/                                                   │
│ │  └─ PAC001_Joao Silva/                                        │
│ │     ├─ PAC001_visual_stimulus_20251113_140530.csv            │
│ │     └─ PAC001_visual_stimulus_20251113_150000.csv            │
│ │                                                                │
│ └─ logs/                                                         │
│    └─ app.log                                                    │
└──────────────────────────────────────────────────────────────────┘
```

---

## 🔄 FLUXO DE EXECUÇÃO

```
┌─────────────────────────────────────────────────────────┐
│ 1. USER LAUNCHES APP                                    │
│    python app.py                                        │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│ 2. APP INITIALIZES                                      │
│    ├─ QApplication criada                              │
│    ├─ config/settings.py carregada                      │
│    ├─ UI criada                                         │
│    └─ Main window mostrada                              │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│ 3. USER CREATES TASK                                    │
│    ├─ Clica "Nova Tarefa"                              │
│    ├─ TaskControlDialog abre                           │
│    ├─ Preenche dados                                   │
│    └─ EEGVisualTaskManager inicializado               │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│ 4. USER STARTS STIMULI                                 │
│    ├─ Clica "Iniciar Estímulos"                        │
│    ├─ Logger EEG criado                                │
│    ├─ VisualStimulusWindow abre (fullscreen)          │
│    ├─ UDP Receiver ativado                             │
│    └─ Timers iniciados                                 │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│ 5. SESSION RUNNING (60 segundos)                       │
│    │                                                    │
│    ├─ Loop Visual (a cada 5-15s)                       │
│    │  ├─ Cor aleatória                                │
│    │  ├─ Quadrante aleatório                          │
│    │  ├─ Esfera desenhada (1s)                        │
│    │  ├─ Signal: stimulus_appeared()                   │
│    │  └─ Marcador setado (T1-T5)                      │
│    │                                                    │
│    └─ Loop EEG (a cada ~8ms)                          │
│       ├─ UDP dados chegam                             │
│       ├─ Logger.log_sample()                          │
│       ├─ Marcador inserido se pendente                │
│       └─ CSV atualizado                               │
│                                                         │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│ 6. USER ENDS TASK                                       │
│    ├─ Pressiona ESPAÇO                                │
│    ├─ Signal: task_finished()                          │
│    ├─ Marcador Tz setado                              │
│    ├─ Logger.close()                                  │
│    └─ Arquivo salvo                                    │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│ 7. RESULTS                                              │
│    ├─ File: data/recordings/.../PAC001_*.csv          │
│    ├─ Formato: OpenBCI (16 EEG + marcadores)         │
│    ├─ Duração: ~60s                                    │
│    └─ Tamanho: ~600KB                                  │
└─────────────────────────────────────────────────────────┘
```

---

## 🏗️ RESPONSABILIDADES POR CAMADA

### UI Layer (src/ui/)
✓ Apresentar interface
✓ Capturar eventos do usuário
✓ Exibir status
✓ Gerenciar diálogos
✗ Processar dados
✗ Acessar arquivos

### Core Layer (src/core/)
✓ Orquestrar sistema
✓ Coordenar componentes
✓ Processar sinais
✓ Extrair features
✗ Desenhar UI
✗ Gravar arquivos

### Acquisition Layer (src/acquisition/)
✓ Receber dados
✓ Converter formatos
✓ Gravar em arquivo
✓ Sincronizar marcadores
✗ Processar sinais
✗ Gerenciar UI

### Models Layer (src/models/)
✓ Definir estruturas
✓ Armazenar dados
✓ Implementar buffers
✓ Filtrar sinais
✗ UI/UX
✗ I/O de dados

---

## 🔐 PRINCÍPIOS DE DESIGN

### Single Responsibility
Cada classe tem UMA responsabilidade

### Open/Closed
Aberto para extensão, fechado para modificação

### Separation of Concerns
Cada camada com sua preocupação

### Dependency Injection
Configurações injetadas (config/settings.py)

### DRY (Don't Repeat Yourself)
Código reutilizável e centralizado

---

## 📦 IMPORTS CORRETOS

### ❌ Antigo (Bagunçado)
```python
from visual_stimulus import VisualStimulusWindow
from eeg_visual_task import EEGVisualTaskManager
from task_control_ui import TaskControlWindow
```

### ✅ Novo (Profissional)
```python
from src.ui import TaskControlWindow
from src.core import EEGVisualTaskManager
from src.acquisition import OpenBCICSVLogger
from src.models import EEGSample
from config.settings import StimulusConfig
```

---

## 🎯 EXPANDINDO O PROJETO

### Adicionar Novo Recurso

1. Identificar camada apropriada
2. Criar novo arquivo em `src/layer/feature.py`
3. Adicionar classe/função
4. Importar em `src/layer/__init__.py`
5. Usar através de imports padronizados

### Exemplo: Eye-Tracking
```
src/acquisition/eye_tracker.py
    EyeTrackerReceiver

src/core/eye_tracking_integration.py
    EyeTrackingManager

config/settings.py
    EyeTrackingConfig
```

---

*Arquitetura Profissional v1.0*
*Padrões: MVC, Observer, Singleton, Factory*
