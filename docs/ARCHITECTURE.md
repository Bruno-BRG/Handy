# ARQUITETURA DO PROJETO

## Estrutura de Pastas (Profissional)

```
handy/
│
├── 📁 src/                              # CÓDIGO FONTE
│   ├── __init__.py
│   │
│   ├── 📁 ui/                          # CAMADA DE APRESENTAÇÃO
│   │   ├── __init__.py
│   │   ├── main_window.py             # Janela principal
│   │   ├── dialogs.py                 # Diálogos
│   │   ├── stimulus_display.py        # Exibição de estímulos
│   │   └── streaming_widget.py        # Widget de streaming
│   │
│   ├── 📁 core/                        # LÓGICA DE NEGÓCIO
│   │   ├── __init__.py
│   │   ├── task_manager.py            # Gerenciador de tarefa
│   │   ├── preprocessing.py           # Pré-processamento
│   │   └── features.py                # Extração de features
│   │
│   ├── 📁 acquisition/                 # CAMADA DE AQUISIÇÃO
│   │   ├── __init__.py
│   │   ├── data_logger.py             # Logger de dados
│   │   ├── udp_receiver.py            # Receptor UDP
│   │   ├── streaming_thread.py        # Thread de streaming
│   │   └── udp_converter.py           # Conversor de dados
│   │
│   └── 📁 models/                      # ESTRUTURAS DE DADOS
│       ├── __init__.py
│       ├── eeg_data.py                # Classes EEG
│       └── filters.py                 # Filtros
│
├── 📁 config/                           # CONFIGURAÇÃO
│   └── settings.py                    # Configurações centralizadas
│
├── 📁 docs/                             # DOCUMENTAÇÃO
│   ├── README.md                      # Guia principal
│   ├── TECHNICAL_DOCS.md              # Docs técnicas
│   ├── QUICK_START.md                 # Início rápido
│   ├── PROJECT_STRUCTURE.md           # Estrutura
│   └── ...
│
├── 📁 tests/                            # TESTES UNITÁRIOS
│   ├── __init__.py
│   ├── test_task_manager.py
│   ├── test_stimulus.py
│   └── test_data_logger.py
│
├── 📁 scripts/                          # SCRIPTS UTILITÁRIOS
│   ├── examples.py                    # Exemplos de uso
│   ├── setup.py                       # Setup do projeto
│   └── ...
│
├── 📁 data/                             # DADOS (Gerado em runtime)
│   ├── recordings/                    # Sessões gravadas
│   └── logs/                          # Logs da aplicação
│
├── 🔧 Arquivos de Configuração
│   ├── app.py                         # Ponto de entrada
│   ├── requirements.txt               # Dependências
│   ├── .gitignore
│   ├── setup.py
│   └── README.md (raiz)
│
└── [Arquivos antigos movidos para docs/]
```

---

## ARQUITETURA DE SOFTWARE

### 1. CAMADA DE APRESENTAÇÃO (Presentation Layer)
**Localização:** `src/ui/`

```
┌─────────────────────────────────┐
│   main_window.py                │
│   (TaskControlWindow)           │
│   - Gerencia interface          │
│   - Cria diálogos               │
│   - Exibe status                │
└──────────────┬──────────────────┘
               │
    ┌──────────┴──────────┬──────────────┐
    │                     │              │
    ▼                     ▼              ▼
dialogs.py      stimulus_display.py  streaming_widget.py
TaskControl     VisualStimulus      StreamingWidget
Dialog          Window
```

**Responsabilidades:**
- Criar interface gráfica
- Capturar eventos do usuário
- Exibir informações
- Gerenciar diálogos

---

### 2. CAMADA DE LÓGICA (Business Logic Layer)
**Localização:** `src/core/`

```
┌──────────────────────────────┐
│   task_manager.py            │
│   EEGVisualTaskManager       │
│   - Orquestra todo o sistema │
│   - Coordena componentes     │
│   - Gerencia ciclo de vida   │
└──────────────┬───────────────┘
               │
    ┌──────────┴──────────┐
    │                     │
    ▼                     ▼
preprocessing.py    features.py
Signal Process      Feature Extract
```

**Responsabilidades:**
- Coordenar apresentação + gravação
- Sincronizar marcadores
- Processar sinais
- Extrair features

---

### 3. CAMADA DE AQUISIÇÃO (Acquisition Layer)
**Localização:** `src/acquisition/`

```
┌─────────────────────────────────┐
│   UDP Receiver                  │
│   (udp_receiver.py)             │
│   - Escuta dados EEG            │
│   - Converte formato            │
└──────────────┬──────────────────┘
               │
               ▼
    ┌──────────────────────┐
    │  Data Logger         │
    │  (data_logger.py)    │
    │  - Escreve CSV       │
    │  - Insere marcadores │
    └──────────────────────┘
```

**Responsabilidades:**
- Receber dados de EEG
- Converter formatos
- Gravar em arquivo
- Sincronizar marcadores

---

### 4. CAMADA DE DADOS (Data Layer)
**Localização:** `src/models/`

```
┌──────────────────────┐
│   eeg_data.py        │
│   - EEGSample        │
│   - EEGBuffer        │
│   - EEGSession       │
└──────────────────────┘

┌──────────────────────┐
│   filters.py         │
│   - Butter Filter    │
│   - Processamento    │
└──────────────────────┘
```

**Responsabilidades:**
- Definir estruturas de dados
- Implementar buffers
- Filtros de sinal

---

## FLUXO DE DADOS

```
USUÁRIO
  │
  ▼
┌─────────────────────────────────────┐
│ UI (main_window.py)                 │
│ - Clica "Nova Tarefa"               │
│ - Clica "Iniciar Estímulos"         │
└────────────┬────────────────────────┘
             │
             ▼
┌──────────────────────────────────────┐
│ task_manager.py                      │
│ (EEGVisualTaskManager)               │
│ - initialize()                       │
│ - start_task()                       │
└────────┬─────────────────────────────┘
         │
    ┌────┴────────────────┐
    │                     │
    ▼                     ▼
visual_stimulus.py    udp_receiver.py
(Display)             (EEG Data)
    │                     │
    │ "estímulo"          │ "dados"
    │ apareceu            │
    └────┬────────────────┘
         │
         ▼
    data_logger.py
    (Grava CSV com
     marcadores sincronizados)
```

---

## PADRÕES DE DESIGN

### 1. Model-View-Controller (MVC)
```
Model (src/models/) ←→ Controller (src/core/) ←→ View (src/ui/)
```

### 2. Observer Pattern
```
task_manager emite sinais
       ↓
UI conecta callbacks
       ↓
Reage a eventos
```

### 3. Singleton Pattern
```
EEGVisualTaskManager
└─ Única instância gerencia todo sistema
```

### 4. Factory Pattern
```
TaskControlDialog.get_data()
       ↓
EEGVisualTaskManager criado com dados
```

---

## DEPENDÊNCIAS ENTRE MÓDULOS

```
app.py
  ├─→ src/ui/main_window.py
  │   ├─→ src/core/task_manager.py
  │   │   ├─→ src/ui/stimulus_display.py
  │   │   └─→ src/acquisition/data_logger.py
  │   └─→ src/ui/dialogs.py
  │
  └─→ config/settings.py
```

---

## IMPORTAÇÃO CORRETA

### Antigo (Bagunçado)
```python
from visual_stimulus import VisualStimulusWindow
from eeg_visual_task import EEGVisualTaskManager
```

### Novo (Profissional)
```python
from src.ui import MainWindow
from src.core import EEGVisualTaskManager
from config.settings import StimulusConfig
```

---

## INICIALIZAÇÃO

### Ponto de Entrada Único
```bash
python app.py
```

### Estrutura de Inicialização
```
app.py
  ├─ Cria QApplication
  ├─ Carrega configurações (config/settings.py)
  ├─ Cria TaskControlWindow
  ├─ Mostra UI
  └─ Executa event loop
```

---

## CONFIGURAÇÃO CENTRALIZADA

**Arquivo:** `config/settings.py`

```python
# Todos as configurações em um lugar
StimulusConfig.SESSION_DURATION = 60
StimulusConfig.STIMULUS_DURATION = 1.0
EEGConfig.SAMPLE_RATE = 125
MarkerConfig.MARKERS = {...}
```

---

## ESTRUTURA DE DADOS

### Fluxo de uma Sessão
```
1. TaskControlDialog coleta dados
2. EEGVisualTaskManager inicializa
3. VisualStimulusWindow inicia
4. Loop por 60s:
   - Estímulo apresentado
   - Signal emitido
   - Marcador setado
   - Dados EEG chegam
   - CSV gravado
5. Arquivo salvo em data/recordings/
```

---

## VANTAGENS DA NOVA ARQUITETURA

✅ **Profissional** - Estrutura padrão da indústria
✅ **Modular** - Fácil de estender
✅ **Testável** - Cada módulo isolado
✅ **Manutenível** - Código bem organizado
✅ **Escalável** - Adicionar features facilmente
✅ **Documentado** - Estrutura clara
✅ **Configurável** - Um lugar para configs

---

## PRÓXIMAS MELHORIAS

```
src/
├── 📁 utils/              # Utilitários
├── 📁 exceptions/         # Exceções customizadas
├── 📁 validators/         # Validação de dados
└── 📁 constants/          # Constantes globais
```

---

*Arquitetura v1.0 - Profissional*
