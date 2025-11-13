# Documentação Técnica - Sistema de Estímulo Visual com EEG

## Índice

1. [Visão Geral Técnica](#visão-geral-técnica)
2. [Arquitetura de Software](#arquitetura-de-software)
3. [Especificação de Módulos](#especificação-de-módulos)
4. [Fluxo de Dados](#fluxo-de-dados)
5. [Protocolo de Sincronização](#protocolo-de-sincronização)
6. [Formato de Saída](#formato-de-saída)
7. [API de Integração](#api-de-integração)
8. [Configurações Avançadas](#configurações-avançadas)

---

## Visão Geral Técnica

### Objetivo

Fornecer um sistema sincronizado para apresentar estímulos visuais enquanto grava sinais EEG com marcadores que indicam o tipo e momento de cada estímulo.

### Stack Tecnológico

- **GUI:** PyQt5 (interface gráfica e rendering visual)
- **EEG:** OpenBCI CSV Logger (padrão de gravação)
- **Comunicação:** UDP (recebimento de dados EEG)
- **Threading:** QThread (processamento paralelo)
- **Processamento:** NumPy (manipulação de dados)

### Fluxo Principal

```
┌─────────┐
│ Usuário │ (Interface / Teclado)
└────┬────┘
     │
     ├─→ task_control_ui.py (UI de Controle)
     │
     ├─→ eeg_visual_task.py (Orquestrador)
     │
     ├─→ visual_stimulus.py (Apresentação Visual)
     │   ├─→ Desenha cruz + esferas
     │   ├─→ Gerencia timers
     │   └─→ Emite sinais de estímulo
     │
     ├─→ data_logger.py (Gravação EEG)
     │   ├─→ Recebe dados de EEG
     │   ├─→ Escreve CSV
     │   └─→ Insere marcadores
     │
     └─→ data/recordings/ (Saída)
```

---

## Arquitetura de Software

### Layers

#### 1. **Presentation Layer** (task_control_ui.py)
- Responsabilidade: Interface com usuário
- Componentes:
  - TaskControlWindow (janela principal)
  - TaskControlDialog (entrada de dados)
- Padrão: MVC (Model = EEGVisualTaskManager)

#### 2. **Control Layer** (eeg_visual_task.py)
- Responsabilidade: Orquestração e sincronização
- Componentes:
  - EEGVisualTaskManager (gerenciador central)
- Padrão: Observer (conecta sinais)

#### 3. **Stimulus Layer** (visual_stimulus.py)
- Responsabilidade: Apresentação visual
- Componentes:
  - VisualStimulusWindow (rendering)
  - VisualStimulusController (controle)
  - StimulusColor (enum)
  - StimulusQuadrant (enum)
- Padrão: Timer-based (agendamento)

#### 4. **Data Layer** (data_logger.py)
- Responsabilidade: Gravação persistente
- Componentes:
  - OpenBCICSVLogger
- Padrão: Writer (append-only)

---

## Especificação de Módulos

### Module: visual_stimulus.py

#### Enumerações

**StimulusColor**
```python
class StimulusColor(Enum):
    GREEN = ("Verde", "T1", QColor(0, 255, 0))
    BLUE = ("Azul", "T2", QColor(0, 0, 255))
    RED = ("Vermelho", "T3", QColor(255, 0, 0))
    YELLOW = ("Amarelo", "T4", QColor(255, 255, 0))
    VIOLET = ("Violeta", "T5", QColor(128, 0, 128))
```

**StimulusQuadrant**
```python
class StimulusQuadrant(Enum):
    TOP_LEFT = "TL"
    TOP_RIGHT = "TR"
    BOTTOM_LEFT = "BL"
    BOTTOM_RIGHT = "BR"
```

#### Classe: VisualStimulusWindow

**Atributos:**
- `duration_seconds: int` - Duração total da sessão
- `stimulus_duration: float` - Duração de cada estímulo (1.0s)
- `current_stimulus: dict` - Estímulo atual
- `current_color: StimulusColor` - Cor do estímulo
- `current_quadrant: StimulusQuadrant` - Quadrante do estímulo
- `stimuli_presented: List[dict]` - Histórico de estímulos

**Métodos Públicos:**
```python
def start(self)
    """Inicia apresentação de estímulos"""
    
def stop(self)
    """Para apresentação"""
    
def get_session_summary(self) -> dict
    """Retorna resumo da sessão"""
```

**Métodos Internos:**
```python
def _schedule_next_stimulus(self)
    """Agenda próximo estímulo (intervalo 5-15s)"""
    
def _present_stimulus(self)
    """Apresenta um estímulo (1s)"""
    
def _hide_stimulus(self)
    """Remove estímulo da tela"""
    
def _draw_crosshair(painter)
    """Desenha cruz branca no centro"""
    
def _draw_stimulus(painter)
    """Desenha esfera colorida no quadrante"""
```

**Sinais (PyQt):**
```python
stimulus_appeared = pyqtSignal(str, str)  # marker, color_name
stimulus_disappeared = pyqtSignal()
task_finished = pyqtSignal()
```

**Renderização:**
- Fundo: RGB(0, 0, 0) - Preto
- Cruz: RGB(255, 255, 255) - Branco, espessura 2px
- Esferas: Cores RGB (conforme enum)
- Posição: 30% de offset do centro para cada quadrante

---

### Module: eeg_visual_task.py

#### Classe: EEGVisualTaskManager

**Attributes:**
```python
patient_id: str
patient_name: str
eeg_logger: OpenBCICSVLogger
stimulus_controller: VisualStimulusController
is_recording: bool
```

**Métodos Principais:**

```python
def initialize(patient_id, patient_name, task_name, base_path):
    """
    Inicializa o sistema
    - Cria logger de EEG
    - Cria controlador de estímulo
    """
    
def start_task() -> bool:
    """
    Inicia tarefa
    - Conecta sinais
    - Inicia estímulos
    """
    
def process_eeg_sample(eeg_data, marker=None):
    """
    Processa amostra de EEG (chamado a cada ~8ms em 125Hz)
    - Registra no CSV
    - Aplica marcadores
    """
    
def stop_task():
    """
    Para tarefa
    - Para estímulos
    - Fecha arquivo
    """
    
def get_session_info() -> dict:
    """Retorna resumo da sessão"""
```

**Sinais:**
```python
task_started = pyqtSignal()
task_finished = pyqtSignal()
stimulus_presented = pyqtSignal(str, str)
error_occurred = pyqtSignal(str)
```

**Fluxo de Estados:**
```
IDLE
  ↓ [initialize]
READY
  ↓ [start_task]
RECORDING (gravando + apresentando estímulos)
  ↓ [stop_task ou Tz pressionado]
FINISHED
```

---

### Module: task_control_ui.py

#### Classe: TaskControlDialog

**Campos de Entrada:**
- patient_id_input (QLineEdit)
- patient_name_input (QLineEdit)
- task_name_input (QLineEdit)

**Métodos:**
```python
def get_data() -> dict
    """Retorna dados preenchidos"""
```

#### Classe: TaskControlWindow

**Layout:**
```
┌─────────────────────────────────┐
│ [Controle da Tarefa]            │
│ Paciente: PAC001 - João Silva   │
│ Status: Inativo                 │
│ Tempo: 00:00                    │
├─────────────────────────────────┤
│ [Nova Tarefa] [Iniciar] [Parar] │
├─────────────────────────────────┤
│ [Informações da Sessão]         │
│ ...                             │
└─────────────────────────────────┘
```

**Atributos:**
```python
task_manager: EEGVisualTaskManager
is_task_running: bool
session_timer: QTimer
session_start_time: datetime
```

**Métodos:**
```python
def _on_new_task()
def _on_start_task()
def _on_stop_task()
def _on_task_started()
def _on_task_finished()
def _on_stimulus_presented(marker, color)
def _update_session_time()
```

---

## Fluxo de Dados

### Sequência Temporal

```
T=0s: Usuário clica "Iniciar Estímulos"
      ├─ task_started emitido
      ├─ Logger criado
      └─ Timer iniciado

T=0-2s: Aguardando intervalo aleatório
        └─ Logger registra baseline (T0)

T=5-7s: Primeiro estímulo aparece
        ├─ Cor aleatória (T1-T5)
        ├─ Quadrante aleatório
        ├─ stimulus_appeared emitido
        └─ Logger registra marcador

T=6-8s: Estímulo desaparece
        ├─ stimulus_disappeared emitido
        └─ Logger registra T0

T=10-15s: Intervalo até próximo estímulo

T=60s: Fim da sessão
       ├─ stimulus_timer parado
       ├─ task_finished emitido
       └─ Arquivo fechado

USER PRESSES SPACE: Marcador Tz
                    ├─ set_marker("Tz")
                    └─ stop_task()
```

### Estrutura de Dados - Estímulo

```python
{
    'color': StimulusColor,
    'quadrant': StimulusQuadrant,
    'size_cm': int,              # 2 ou 8
    'size_px': int,              # 76 ou 304
    'start_time': float          # timestamp
}
```

### Histórico de Sessão

```python
[
    {
        'color': 'Verde',
        'marker': 'T1',
        'quadrant': 'TL',
        'size_cm': 2,
        'time': '2025-11-13T14:05:30.123456'
    },
    # ... mais estímulos ...
]
```

---

## Protocolo de Sincronização

### Sincronização de Marcadores

#### Mecanismo

1. **Evento Visual:** Estímulo aparece na tela
2. **Signal Emitido:** `stimulus_appeared(marker, color)`
3. **Callback:** `_on_stimulus_appeared()` no gerenciador
4. **Marcador Setado:** `eeg_logger.set_marker(marker)`
5. **Próxima Amostra EEG:** Marcador inserido na coluna Annotations

#### Latência

- Visual → Signal: ~1-2ms (Qt internals)
- Signal → Callback: ~0-5ms (event loop)
- Callback → Logger: <1ms
- Logger → Arquivo: ~8ms (próxima amostra a 125Hz)

**Latência total: ~15-20ms máximo**

### Formato de Marcador

```
Coluna "Annotations" no CSV:
[vazio] = sem marcador
T1 = estímulo verde
T2 = estímulo azul
T3 = estímulo vermelho
T4 = estímulo amarelo
T5 = estímulo violeta
Tz = fim de tarefa
T0 = baseline (automático)
```

### Exemplo de Linha com Marcador

```csv
Sample Index,EXG Channel 0,...,EXG Channel 15,Accel 0,...,Analog 0,...,Timestamp,Annotations
1234,100,-50,75,...,200,0,0,0,...,0,0,0,1700000000,T1
1235,101,-51,76,...,201,0,0,0,...,0,0,0,1700000001,
1236,102,-52,77,...,202,0,0,0,...,0,0,0,1700000002,
```

---

## Formato de Saída

### Estrutura de Diretórios

```
data/
└── recordings/
    └── {PATIENT_ID}_{PATIENT_NAME_SANITIZED}/
        └── {PATIENT_ID}_{TASK_NAME}_{TIMESTAMP}.csv
```

**Exemplo:**
```
data/recordings/PAC001_Joao Silva/PAC001_visual_stimulus_20251113_140530.csv
```

### Formato CSV

**Headers:**
```
%OpenBCI Raw EXG Data
%Number of channels = 16
%Sample Rate = 125 Hz
%Board = OpenBCI_GUI$BoardCytonSerialDaisy

Sample Index,EXG Channel 0,...,EXG Channel 15,Accel 0-2,Other 0-6,Analog 0-2,Timestamp,Other.7,Timestamp (Formatted),Annotations
```

**Campos por Linha:**
- Coluna 0: Sample Index (incrementa a cada linha)
- Colunas 1-16: EEG Channels (valores reais do ADC)
- Colunas 17-19: Accel Channels (zeros, não usado)
- Colunas 20-26: Other (zeros)
- Colunas 27-29: Analog Channels (zeros)
- Coluna 30: Timestamp (Unix timestamp)
- Coluna 31: Other.7 (zero)
- Coluna 32: Timestamp Formatted (data/hora)
- Coluna 33: Annotations (marcador ou vazio)

**Total: 34 colunas**

---

## API de Integração

### Usar o Sistema Programaticamente

```python
from PyQt5.QtWidgets import QApplication
from eeg_visual_task import EEGVisualTaskManager
import sys

# Inicializar aplicação Qt
app = QApplication(sys.argv)

# Criar gerenciador
manager = EEGVisualTaskManager()

# Configurar
manager.initialize(
    patient_id="PAC001",
    patient_name="João Silva",
    task_name="visual_stimulus_v1",
    base_path="data/recordings"
)

# Conectar callbacks (opcional)
def on_stimulus(marker, color):
    print(f"[{datetime.now()}] Estímulo: {color} ({marker})")

manager.stimulus_presented.connect(on_stimulus)
manager.task_finished.connect(lambda: print("Tarefa terminada"))

# Iniciar
manager.start_task()

# Integração com receptor UDP:
# for sample in eeg_receiver.get_samples():
#     manager.process_eeg_sample(sample.channels)

# Executar
sys.exit(app.exec_())
```

### Integração com UDP Receiver

```python
from udp_receiver import UDPReceiver_BCI
from eeg_visual_task import EEGVisualTaskManager

# Setup UDP
receiver = UDPReceiver_BCI(host='localhost', port=12345)

# Setup tarefa
manager = EEGVisualTaskManager()
manager.initialize(patient_id="PAC001", patient_name="João")

# Callback para dados UDP
def on_eeg_data(data):
    # data formato: {"channels": [ch0, ch1, ..., ch15], ...}
    manager.process_eeg_sample(data["channels"])

receiver.set_callback(on_eeg_data)

# Executar
receiver.start()
manager.start_task()
```

---

## Configurações Avançadas

### Modificar Parâmetros de Estímulo

**Arquivo:** `visual_stimulus.py`

```python
# Duração da sessão
duration_seconds = 120  # em vez de 60

# Duração de cada estímulo
self.stimulus_duration = 1.5  # em vez de 1.0

# Intervalo entre estímulos
self.inter_stimulus_interval = random.uniform(3.0, 10.0)  # em vez de 5-15

# Tamanho das esferas (em cm)
self.stimulus_size = random.choice([1, 4])  # em vez de 2, 8

# Offset de posição
offset_percent = 0.50  # em vez de 0.30 (mais afastado)
```

### Modificar Cores

```python
class StimulusColor(Enum):
    # RGB customizado
    CUSTOM = ("Customizado", "T1", QColor(128, 64, 192))
```

### Modificar Quadrantes

```python
class StimulusQuadrant(Enum):
    UP = "UP"
    DOWN = "DOWN"
    # E redefinir cálculo em _draw_stimulus()
```

### Debug e Logging

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Habilitar desenho de informações
# Em visual_stimulus.py, descomentar:
# self._draw_debug_info(painter)
```

---

## Performance

### Requisitos de Sistema

**Mínimo:**
- CPU: 2 cores @ 2GHz
- RAM: 512MB
- Vídeo: Suporte OpenGL

**Recomendado:**
- CPU: 4+ cores @ 2.5GHz+
- RAM: 2GB+
- Vídeo: Dedicada com 1GB+ VRAM

### Latência

| Operação | Latência |
|----------|----------|
| Visual render | 5-10ms |
| Signal emit | 1-2ms |
| Callback | <5ms |
| File write | <10ms |
| Total | <30ms |

### Taxa de Frame

- Renderização: ~60 FPS (otimizado)
- Atualização timer: 100ms
- Amostragem EEG: 125 Hz (~8ms)

---

## Troubleshooting Técnico

### Sincronização Incorreta

**Sintomas:** Marcadores não aparecem ou aparecem atrasados

**Verificação:**
```python
# Verificar se logger está recebendo marcadores
print(eeg_logger.last_marker)

# Verificar se signal está sendo emitido
manager.stimulus_presented.connect(lambda m, c: print(f"Signal: {m}"))
```

**Solução:**
- Verificar threading (não bloquear event loop)
- Aumentar frequência de verificação do timer

### Problema: Esferas não aparecem

**Verificação:**
```python
# Verificar evento de paint
def paintEvent(self, event):
    print(f"Paint event at {time.time()}")
    # ... resto do código
```

**Solução:**
- Chamar `update()` para forçar redesenho
- Verificar se `is_running` está True

### Performance Lenta

**Profiling:**
```python
import cProfile
import pstats

profiler = cProfile.Profile()
profiler.enable()
# ... código ...
profiler.disable()
stats = pstats.Stats(profiler)
stats.print_stats()
```

---

## Futuras Extensões

### Eye-Tracking Integration

```python
class VisualStimulusWindow:
    def __init__(self, eye_tracker=None):
        self.eye_tracker = eye_tracker
        
    def _validate_fixation(self):
        """Valida se usuário está olhando para o ponto focal"""
        if self.eye_tracker:
            gaze = self.eye_tracker.get_gaze()
            # ... verificar posição ...
```

### Machine Learning

```python
class RealtimeEEGAnalyzer:
    def __init__(self, model_path):
        self.model = load_model(model_path)
        
    def predict_attention(self, eeg_window):
        """Prediz nível de atenção do sinal EEG"""
        return self.model.predict(eeg_window)
```

### Multi-Session Analysis

```python
class SessionAnalyzer:
    def compare_sessions(self, session_list):
        """Compara múltiplas sessões do mesmo paciente"""
        pass
```

---

*Fim da Documentação Técnica*
