# Organização do Projeto - Sistema de Estímulo Visual com EEG

## 📁 Estrutura de Diretórios

```
handy/
│
├── 📄 README.md                    # Documentação principal
├── 📄 QUICK_START.md               # Guia de início rápido
├── 📄 TECHNICAL_DOCS.md            # Documentação técnica detalhada
├── 📄 PROJECT_STRUCTURE.md         # Este arquivo
│
├── 🔴 SISTEMA DE ESTÍMULO VISUAL
│   ├── visual_stimulus.py          # Motor de apresentação visual
│   │   ├── StimulusColor (Enum)
│   │   ├── StimulusQuadrant (Enum)
│   │   ├── VisualStimulusWindow (QWidget)
│   │   └── VisualStimulusController
│   │
│   ├── eeg_visual_task.py          # Gerenciador integrado
│   │   └── EEGVisualTaskManager (QObject)
│   │       ├── initialize()
│   │       ├── start_task()
│   │       ├── process_eeg_sample()
│   │       ├── stop_task()
│   │       └── get_session_info()
│   │
│   └── task_control_ui.py          # Interface de controle
│       ├── TaskControlDialog
│       └── TaskControlWindow
│
├── 🟢 GRAVAÇÃO DE EEG (Existente, Aprimorado)
│   └── data_logger.py              # Logger OpenBCI
│       ├── OpenBCICSVLogger
│       │   ├── log_sample()
│       │   ├── set_marker()        # ← NOVO
│       │   └── close()
│       └── Formato: CSV OpenBCI
│
├── 🔵 COMUNICAÇÃO (Existente)
│   ├── udp_receiver.py             # Receptor UDP
│   │   └── UDPReceiver_BCI
│   │       ├── start()
│       │       ├── stop()
│       │       ├── set_callback()
│       │       └── _receive_loop()
│   │
│   ├── streaming_thread.py         # Thread de streaming
│   ├── streaming.py                # Widget de streaming
│   └── udp_converter.py             # Conversor de dados
│
├── 📊 DADOS EEG (Existente)
│   └── eeg_data.py                 # Estruturas de dados
│       ├── EEGSample
│       ├── EEGBuffer
│       └── EEGSession
│
├── 📁 data/                        # Diretório de dados
│   └── recordings/                 # Dados de sessões
│       └── {PATIENT_ID}_{NAME}/
│           └── {ID}_{TASK}_{TIMESTAMP}.csv
│
└── 📁 [outros arquivos do projeto]
    ├── preprocessing.py
    ├── features.py
    ├── butter_filter.py
    └── ...
```

---

## 🔗 Dependências Entre Módulos

### Diagrama de Importação

```
task_control_ui.py
    ↓ importa
eeg_visual_task.py
    ├─→ importa visual_stimulus.py
    ├─→ importa data_logger.py
    └─→ conecta com udp_receiver.py

visual_stimulus.py
    └─→ depende de PyQt5

data_logger.py
    └─→ depende de csv, os
```

### Fluxo de Dados em Tempo de Execução

```
User Interface (task_control_ui.py)
        ↓
Manager (eeg_visual_task.py)
        ├─────────────────────────┐
        ↓                         ↓
   Visual Display            EEG Logger
   (visual_stimulus.py)    (data_logger.py)
        │                        ↑
        │ "estímulo apareceu"    │
        └────────────────────────┘
                                  
    ↑ Dados EEG
    │ (de udp_receiver.py)
    └─ process_eeg_sample()
```

---

## 📋 Checklist de Componentes

### ✅ Novos Arquivos Criados

- [x] `visual_stimulus.py` - Motor visual (412 linhas)
- [x] `eeg_visual_task.py` - Gerenciador (285 linhas)
- [x] `task_control_ui.py` - Interface UI (320 linhas)
- [x] `README.md` - Documentação principal (480 linhas)
- [x] `TECHNICAL_DOCS.md` - Docs técnicas (650 linhas)
- [x] `QUICK_START.md` - Quick start (250 linhas)
- [x] `PROJECT_STRUCTURE.md` - Este arquivo

### ✅ Arquivos Modificados

- [x] `data_logger.py` - Adicionado `set_marker()` method

### ✅ Arquivos Existentes (Não Modificados)

- [ ] `udp_receiver.py` - Compatível (reuse)
- [ ] `streaming.py` - Compatível (reuse)
- [ ] `eeg_data.py` - Compatível (reuse)
- [ ] `preprocessing.py` - Compatível (reuse)
- [ ] `features.py` - Compatível (reuse)
- [ ] `butter_filter.py` - Compatível (reuse)
- [ ] `streaming_thread.py` - Compatível (reuse)
- [ ] `udp_converter.py` - Compatível (reuse)

---

## 📊 Estatísticas do Código

| Arquivo | Linhas | Tipo | Propósito |
|---------|--------|------|----------|
| visual_stimulus.py | 412 | Python | Apresentação visual |
| eeg_visual_task.py | 285 | Python | Orquestração |
| task_control_ui.py | 320 | Python | Interface UI |
| data_logger.py | 9+ | Python | Modificado (método novo) |
| README.md | 480 | Markdown | Documentação |
| TECHNICAL_DOCS.md | 650 | Markdown | Docs técnicas |
| QUICK_START.md | 250 | Markdown | Guia rápido |
| **TOTAL** | **2396+** | — | — |

---

## 🎯 Responsabilidades por Arquivo

### visual_stimulus.py
**O quê:** Motor de apresentação visual
**Responsável por:**
- Renderizar cruz branca no fundo preto
- Desenhar esferas coloridas
- Gerenciar timers de apresentação
- Emitir sinais quando estímulo aparece/desaparece
- Capturar eventos de teclado (ESPAÇO, ESC)

### eeg_visual_task.py
**O quê:** Orquestrador central
**Responsável por:**
- Inicializar logger de EEG
- Inicializar controlador visual
- Conectar sinais de estímulo a marcadores
- Processar amostras de EEG
- Sincronizar visual ↔ EEG

### task_control_ui.py
**O quê:** Interface gráfica para controle
**Responsável por:**
- Gerenciar entrada de dados de paciente
- Fornecer botões de controle
- Mostrar status em tempo real
- Exibir informações de sessão
- Conectar usuário ao gerenciador

### data_logger.py (existente, aprimorado)
**O quê:** Gravação em CSV OpenBCI
**Responsável por:**
- Abrir/fechar arquivo CSV
- Escrever amostras de EEG
- **[NOVO]** Aceitar marcadores via `set_marker()`
- Formatar dados no padrão OpenBCI

---

## 🔄 Fluxo Operacional

### Inicialização (start-up)

```
1. Usuário executa: python task_control_ui.py
2. QApplication criada
3. TaskControlWindow criada e exibida
4. Aguardando interação do usuário
```

### Criação de Tarefa (new task)

```
1. Usuário clica "Nova Tarefa"
2. TaskControlDialog exibido
3. Usuário preenche: ID, Nome, Tarefa
4. EEGVisualTaskManager criado
5. Logger de EEG inicializado
6. Controlador visual inicializado
7. Status: "Pronto"
```

### Execução de Tarefa (start task)

```
1. Usuário clica "Iniciar Estímulos"
2. VisualStimulusWindow entra em fullscreen
3. Timer de sessão iniciado
4. Primeiro intervalo agendado (5-15s aleatório)
5. [REPETIR A CADA CICLO]:
   a. Estímulo apresentado (1s)
      - Cor aleatória (T1-T5)
      - Quadrante aleatório
      - signal stimulus_appeared()
      - Logger recebe marcador
   b. Intervalo até próximo (5-15s)
   c. Logger registra T0 (baseline)
6. [Ao fim de 60s ou ESPAÇO pressionado]:
   - Logger registra Tz
   - Arquivo fechado
   - Resumo exibido
```

### Finalização (cleanup)

```
1. VisualStimulusWindow fecha
2. Logger fecha arquivo
3. Arquivo salvo em: data/recordings/{ID}_{NAME}/*.csv
4. Status: "Finalizado"
5. Aguardando novo paciente
```

---

## 🔐 Sincronização de Marcadores

### Sequência de Sincronização

```
[visual_stimulus.py] 
    Esfera aparece
    ↓
    emit stimulus_appeared(marker, color)
    ↓
[eeg_visual_task.py]
    callback _on_stimulus_appeared()
    ↓
    eeg_logger.set_marker(marker)
    ↓
[data_logger.py]
    last_marker = marker
    ↓
    próxima amostra EEG processada
    ↓
    marcador inserido na coluna "Annotations"
```

**Latência:** <30ms (aceitável para sincronização)

---

## 📝 Formato de Saída

### Arquivo CSV

**Nome:** `{PATIENT_ID}_{TASK}_{TIMESTAMP}.csv`

**Exemplo:** `PAC001_visual_stimulus_20251113_140530.csv`

**Localização:** `data/recordings/PAC001_Joao Silva/`

**Conteúdo:**
```
%OpenBCI Raw EXG Data
%Number of channels = 16
%Sample Rate = 125 Hz
%Board = OpenBCI_GUI$BoardCytonSerialDaisy

Sample Index,EXG Channel 0,...,Annotations
0,100,-50,75,...,[vazio]
1,101,-51,76,...,T1
2,102,-52,77,...,[vazio]
...
```

**Uso:** Importável em Python (pandas), MATLAB, Leitura Direta, Excel

---

## 🧪 Testes e Validação

### Testes Manuais Sugeridos

```python
# 1. Teste de renderização
python -c "from visual_stimulus import VisualStimulusWindow; w = VisualStimulusWindow(); w.show()"

# 2. Teste de logger
from data_logger import OpenBCICSVLogger
logger = OpenBCICSVLogger("TEST", "test")
logger.set_marker("T1")
logger.log_sample([0]*16, "T1")

# 3. Teste de UI
python task_control_ui.py

# 4. Teste integrado
python eeg_visual_task.py
```

---

## 🚀 Deployment

### Distribuição

1. Copiar pasta `handy/` completa
2. Garantir `data/recordings/` existe
3. Instalar dependências: `pip install PyQt5 numpy`
4. Executar: `python task_control_ui.py`

### Requisitos Mínimos

- Python 3.7+
- PyQt5
- NumPy
- 500MB de espaço em disco
- Tela com resolução ≥ 1024x768

---

## 📚 Documentação por Arquivo

| Arquivo | Documentação |
|---------|--------------|
| visual_stimulus.py | Docstrings + comentários |
| eeg_visual_task.py | Docstrings + comentários |
| task_control_ui.py | Docstrings + comentários |
| data_logger.py | README.md + TECHNICAL_DOCS.md |
| README.md | Guia completo de uso |
| TECHNICAL_DOCS.md | Arquitetura e APIs |
| QUICK_START.md | Exemplos práticos |

---

## 🔧 Customização e Extensão

### Para adicionar nova cor:

1. Adicionar enum em `visual_stimulus.py`
2. Definir RGB e marcador
3. Adicionar à lógica de desenho em `_draw_stimulus()`

### Para adicionar novo quadrante:

1. Adicionar enum em `visual_stimulus.py`
2. Calcular posição em `_draw_stimulus()`
3. Incluir em `_schedule_next_stimulus()`

### Para integrar com otro módulo:

1. Usar `EEGVisualTaskManager` como interface
2. Conectar sinais via `pyqtConnect()`
3. Processar amostras em `process_eeg_sample()`

---

## 📈 Versioning

- **v1.0** (Atual) - Implementação completa com 5 cores, 4 quadrantes, sincronização EEG

### Roadmap v1.1

- [ ] Eye-tracking integration
- [ ] Performance metrics
- [ ] Batch processing
- [ ] Export para BrainVision

---

## 🎓 Referências

- PyQt5: https://doc.qt.io/qt-5/
- OpenBCI: https://docs.openbci.com/
- NumPy: https://numpy.org/

---

**Última atualização:** Novembro 2025
**Mantido por:** Sistema de Estímulo Visual v1.0
