# Sistema de Estímulo Visual com Gravação de EEG

## Visão Geral

Sistema integrado para apresentar estímulos visuais (esferas coloridas) enquanto grava sinais de EEG com marcadores sincronizados. Desenvolvido para tarefas experimentais de pesquisa neurociência.

### Características Principais

- ✅ Apresentação de estímulos visuais (5 cores) em quadrantes aleatórios
- ✅ Sincronização automática de marcadores EEG (T1-T5 por cor, Tz para fim)
- ✅ Duração configurável (padrão: 60 segundos)
- ✅ Intervalos aleatórios entre estímulos (5-15 segundos)
- ✅ Duração de cada estímulo: 1 segundo
- ✅ Tamanhos aleatórios (2cm ou 8cm)
- ✅ Gravação em formato OpenBCI CSV
- ✅ Interface gráfica intuitiva

---

## Arquitetura do Sistema

```
handy/
├── visual_stimulus.py          # Motor de apresentação visual
├── eeg_visual_task.py          # Gerenciador integrado
├── task_control_ui.py          # Interface de controle
├── data_logger.py              # Logger de EEG (existente, aprimorado)
├── udp_receiver.py             # Receptor UDP de dados (existente)
├── streaming.py                # Streaming de dados (existente)
└── README.md                   # Este arquivo
```

### Fluxo de Dados

```
┌─────────────────────────────────────────────────────┐
│     task_control_ui.py (Interface de Controle)      │
│   - Gerencia pacientes                              │
│   - Inicia/para tarefas                             │
│   - Mostra status em tempo real                     │
└────────────────┬────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────┐
│   eeg_visual_task.py (Gerenciador Integrado)        │
│   - Coordena gravação e estímulos                   │
│   - Sincroniza marcadores                          │
│   - Conecta UDPReceiver + Logger + Visual           │
└────────┬─────────────────────────────────┬──────────┘
         │                                 │
         ▼                                 ▼
┌──────────────────────┐      ┌──────────────────────┐
│ data_logger.py       │      │visual_stimulus.py    │
│ (OpenBCICSVLogger)   │      │(VisualStimulusWindow)│
│                      │      │                      │
│ - Escreve CSV        │      │ - Desenha esferas    │
│ - Marca amostras     │      │ - Controla timers    │
│ - Sincroniza com EEG │      │ - Capta input        │
└──────────┬───────────┘      └──────────────────────┘
           │                          ▲
           │                          │
           ▼                          │
    ┌──────────────┐         ┌────────┴─────┐
    │  EEG Data    │         │ Marcadores:  │
    │  (CSV)       │         │ T1-T5, Tz    │
    └──────────────┘         └──────────────┘
           │
           ▼
    [data/recordings/
     PAC001_João Silva/
     PAC001_visual_stimulus_20251113_140530.csv]
```

---

## Módulos Principais

### 1. `visual_stimulus.py`

Responsável pela apresentação visual dos estímulos.

#### Classes Principais:

**`StimulusColor(Enum)`**
- Define cores e seus marcadores EEG
- Verde → T1
- Azul → T2
- Vermelho → T3
- Amarelo → T4
- Violeta → T5

**`StimulusQuadrant(Enum)`**
- Quadrantes da tela (4 posições)
- TOP_LEFT, TOP_RIGHT, BOTTOM_LEFT, BOTTOM_RIGHT

**`VisualStimulusWindow(QWidget)`**
- Janela em tela cheia com fundo preto
- Cruz divisória branca no centro
- Desenha esferas coloridas em posições aleatórias
- Gerencia timers de apresentação e intervalo

**`VisualStimulusController`**
- Controlador de alto nível
- Conecta sinais de estímulo ao logger de EEG

#### Sinais Emitidos:
```python
stimulus_appeared(marker: str, color_name: str)  # T1-T5
stimulus_disappeared()
task_finished()
```

#### Exemplo de Uso:
```python
from visual_stimulus import VisualStimulusController

controller = VisualStimulusController(duration_seconds=60)
controller.start()
controller.show()
```

---

### 2. `eeg_visual_task.py`

Gerenciador integrado que coordena tudo.

#### Classe Principal:

**`EEGVisualTaskManager(QObject)`**

Fluxo de inicialização:
```python
manager = EEGVisualTaskManager()
manager.initialize(
    patient_id="PAC001",
    patient_name="João Silva",
    task_name="visual_stimulus_v1"
)
manager.start_task()
```

Métodos:
- `initialize()` - Configura logger e controlador
- `start_task()` - Inicia gravação + estímulos
- `process_eeg_sample()` - Processa amostra EEG
- `stop_task()` - Para tudo e salva dados
- `get_session_info()` - Retorna resumo

Sinais:
- `task_started`
- `task_finished`
- `stimulus_presented(marker, color_name)`
- `error_occurred(msg)`

---

### 3. `task_control_ui.py`

Interface gráfica para controle da tarefa.

#### Classes:

**`TaskControlDialog`**
- Diálogo para inserir dados do paciente
- Campos: ID, Nome, Nome da Tarefa

**`TaskControlWindow`**
- Janela principal
- Botões: Nova Tarefa, Iniciar Estímulos, Parar
- Mostra status em tempo real
- Exibe informações da sessão

#### Funcionalidades:
- Criar nova tarefa
- Iniciar/parar apresentação de estímulos
- Visualizar tempo decorrido
- Ver resumo da sessão

#### Iniciar:
```bash
python task_control_ui.py
```

---

### 4. Aprimoramentos em `data_logger.py`

Adicionado método `set_marker()` para suportar marcadores de estímulo visual:

```python
logger = OpenBCICSVLogger(...)
logger.set_marker("T1")  # Define marcador para próxima amostra
```

---

## Como Usar

### Pré-requisitos

```bash
pip install PyQt5 numpy
```

### Iniciar Sistema

**Opção 1: Interface Gráfica (Recomendado)**

```bash
python task_control_ui.py
```

Passos:
1. Clique em "Nova Tarefa"
2. Preencha ID e Nome do paciente
3. Clique em "Iniciar Estímulos"
4. Janela em tela cheia abrirá com estímulos
5. Pressione ESPAÇO para finalizar com marcador Tz
6. Pressione ESC para cancelar

**Opção 2: Código Python**

```python
from PyQt5.QtWidgets import QApplication
from eeg_visual_task import EEGVisualTaskManager
import sys

app = QApplication(sys.argv)

# Criar gerenciador
manager = EEGVisualTaskManager()

# Inicializar
manager.initialize(
    patient_id="PAC001",
    patient_name="João Silva"
)

# Conectar sinais (opcional)
manager.task_started.connect(lambda: print("Iniciado!"))
manager.task_finished.connect(lambda: print("Finalizado!"))
manager.stimulus_presented.connect(
    lambda m, c: print(f"Estímulo: {c} ({m})")
)

# Iniciar
manager.start_task()

sys.exit(app.exec_())
```

---

## Formato de Dados - Marcadores EEG

### Códigos de Marcador

| Marcador | Significado | Quando Ocorre |
|----------|------------|---|
| **T1** | Estímulo Verde | Esfera verde aparece |
| **T2** | Estímulo Azul | Esfera azul aparece |
| **T3** | Estímulo Vermelho | Esfera vermelha aparece |
| **T4** | Estímulo Amarelo | Esfera amarela aparece |
| **T5** | Estímulo Violeta | Esfera violeta aparece |
| **Tz** | Fim de Tarefa | Usuário pressiona ESPAÇO |
| **T0** | Baseline | Automático após 3.2s sem estímulo (opcional) |

### Arquivo CSV de Saída

Localização: `data/recordings/PAC001_João Silva/PAC001_visual_stimulus_YYYYMMDD_HHMMSS.csv`

Formato OpenBCI com colunas:
- Sample Index
- EXG Channels 0-15 (dados EEG)
- Accel Channels 0-2
- Other Channels (zeros)
- Analog Channels 0-2
- Timestamp, Formatted Timestamp
- **Annotations** (marcadores: T1-T5, Tz)

Exemplo de linha com marcador:
```
12345,100,-50,200,...,1700000000,2025-11-13 14:05:30,T1
```

---

## Especificações Técnicas

### Parâmetros da Tarefa

| Parâmetro | Valor | Notas |
|-----------|-------|-------|
| Duração da Sessão | 60 segundos | Configurável |
| Duração do Estímulo | 1.0 segundo | Fixo |
| Intervalo entre Estímulos | 5-15 segundos | Aleatório |
| Cores | 5 opções | Verde, Azul, Vermelho, Amarelo, Violeta |
| Tamanhos | 2 opções | 2cm (≈76px) ou 8cm (≈304px) |
| Quadrantes | 4 opções | Superior-Esquerda, Superior-Direita, Inferior-Esquerda, Inferior-Direita |
| Taxa de Amostragem EEG | 125 Hz | Padrão OpenBCI |
| Canais EEG | 16 | Padrão OpenBCI |

### Resolução Esperada

- Tela: 1200x900 pixels (configurável)
- Distribuição visual: ~30% de offset do centro

---

## Controles During Task

| Tecla | Ação | Marcador |
|-------|------|----------|
| **ESPAÇO** | Finalizar tarefa | Tz |
| **ESC** | Cancelar tarefa | Nenhum |
| **Clique na Janela** | Nenhum efeito | — |

---

## Estrutura de Diretórios de Dados

```
data/
└── recordings/
    └── PAC001_João Silva/
        ├── PAC001_visual_stimulus_20251113_140530.csv
        ├── PAC001_visual_stimulus_20251113_155045.csv
        └── ...
    └── PAC002_Maria Santos/
        └── PAC002_visual_stimulus_20251113_150000.csv
```

---

## Troubleshooting

### Problema: Janela não abre em tela cheia

**Solução:** Verificar resolução de tela e driver de vídeo

### Problema: Marcadores não aparecem no CSV

**Solução:** 
- Verificar se `set_marker()` é chamado
- Confirmar que logger está ativo
- Checar permissões de arquivo

### Problema: Intervalo entre estímulos muito curto/longo

**Solução:** Modificar em `visual_stimulus.py`:
```python
self.inter_stimulus_interval = random.uniform(5.0, 15.0)  # Ajustar limites
```

### Problema: Taxa de apresentação travada

**Solução:** 
- Reduzir tamanho da esfera
- Verificar performance da máquina
- Fechar aplicações em background

---

## Customização

### Ajustar Cores

Em `visual_stimulus.py`:
```python
class StimulusColor(Enum):
    GREEN = ("Verde", "T1", QColor(0, 255, 0))  # Ajustar RGB
    # ...
```

### Ajustar Duração da Sessão

Em `task_control_ui.py`:
```python
self.task_manager = EEGVisualTaskManager()
self.task_manager.initialize(...)
# Modificar VisualStimulusController(duration_seconds=120)
```

### Ajustar Posição dos Estímulos

Em `visual_stimulus.py`, método `_draw_stimulus()`:
```python
offset_percent = 0.30  # Aumentar para mais afastado do centro
```

---

## Performance e Otimizações

- ✅ Timer com precisão de ~100ms
- ✅ Desenho otimizado com PyQt5
- ✅ Sincronização automática de marcadores
- ✅ Buffer circular de dados EEG
- ⚠️ Sem suporte para multi-monitor (usar tela principal)

---

## Próximos Passos / Melhorias Futuras

- [ ] Suporte para múltiplos monitores
- [ ] Validação visual com eye-tracking
- [ ] Análise online de sinais EEG
- [ ] Exportar para formatos adicionais (BrainVision, EDF)
- [ ] Adicionar feedback auditivo opcional
- [ ] Estatísticas em tempo real

---

## Informações de Contato & Suporte

Para dúvidas sobre o sistema, consulte a documentação acima ou revise os comentários no código.

### Estrutura do Código

```
visual_stimulus.py
├── StimulusColor         # Enum de cores
├── StimulusQuadrant      # Enum de quadrantes  
├── VisualStimulusWindow  # Widget principal
└── VisualStimulusController  # Controlador

eeg_visual_task.py
└── EEGVisualTaskManager  # Orquestrador central

task_control_ui.py
├── TaskControlDialog     # Diálogo de entrada
└── TaskControlWindow     # Janela principal

data_logger.py (existente)
└── OpenBCICSVLogger      # Logger CSV
```

---

## Versão & Data

- **Versão:** 1.0
- **Data:** Novembro 2025
- **Linguagem:** Python 3.7+
- **Dependencies:** PyQt5, NumPy

---

*Sistema desenvolvido para pesquisa em neuroscience com integração OpenBCI*
