# 📖 REFERÊNCIA RÁPIDA

## Iniciar Rapidamente (30 segundos)

```bash
# 1. Instalar
pip install PyQt5 numpy

# 2. Executar
python task_control_ui.py

# 3. Usar
# - Clique "Nova Tarefa"
# - Preencha dados
# - Clique "Iniciar Estímulos"
# - Pressione ESPAÇO para finalizar
```

---

## Comandos Principais

### Interface Gráfica
```bash
python task_control_ui.py
```

### Exemplos
```bash
python EXAMPLES.py
```

### Teste Manual
```python
from data_logger import OpenBCICSVLogger
logger = OpenBCICSVLogger("TEST", "test", "Test")
logger.set_marker("T1")
logger.log_sample([0]*16)
logger.close()
```

---

## Código Mínimo

```python
from PyQt5.QtWidgets import QApplication
from eeg_visual_task import EEGVisualTaskManager
import sys

app = QApplication(sys.argv)
manager = EEGVisualTaskManager()
manager.initialize("PAC001", "João")
manager.start_task()
sys.exit(app.exec_())
```

---

## Marcadores de EEG

```
T1 = Verde
T2 = Azul
T3 = Vermelho
T4 = Amarelo
T5 = Violeta
Tz = Fim de Tarefa
```

---

## Atalhos de Teclado

```
ESPAÇO = Finalizar tarefa (Tz)
ESC    = Cancelar tarefa
```

---

## Arquivos de Saída

```
data/recordings/{ID}_{NOME}/{ID}_{TASK}_{TIMESTAMP}.csv
```

**Exemplo:**
```
data/recordings/PAC001_Joao Silva/PAC001_visual_stimulus_20251113_140530.csv
```

---

## Estrutura do CSV

```
Colunas: Sample Index | EEG 0-15 | Accel 0-2 | Other | Analog | Annotations
         1            | 16      | 3         | 7     | 3      | Marcador
```

---

## Documentação

| Arquivo | Para Quem |
|---------|-----------|
| README.md | Todos - COMECE AQUI |
| QUICK_START.md | Usuários novatos |
| TECHNICAL_DOCS.md | Desenvolvedores |
| EXAMPLES.py | Programadores |
| PROJECT_STRUCTURE.md | Arquitetos |

---

## Cores RGB

```
Verde:   (0, 255, 0)
Azul:    (0, 0, 255)
Vermelho: (255, 0, 0)
Amarelo: (255, 255, 0)
Violeta: (128, 0, 128)
```

---

## Parâmetros Principais

```
Duração:           60 segundos
Estímulo:          1 segundo
Intervalo:         5-15 segundos (aleatório)
Taxa EEG:          125 Hz
Canais:            16
Latência:          <30ms
```

---

## Diretórios

```
handy/
├── visual_stimulus.py         ← Motor visual
├── eeg_visual_task.py         ← Orquestrador
├── task_control_ui.py         ← Interface
├── data_logger.py             ← Logger (modificado)
├── data/
│   └── recordings/            ← Dados salvos
└── [documentação]
```

---

## Instalar Dependências

```bash
pip install PyQt5
pip install numpy
```

**Verificar:**
```bash
python -c "import PyQt5; import numpy; print('OK')"
```

---

## Criar Arquivo de Teste

```python
from data_logger import OpenBCICSVLogger

logger = OpenBCICSVLogger("PAC001", "test", "João Silva")
for i in range(125):  # 1 segundo
    logger.log_sample([i]*16, "T1" if i==0 else None)
logger.close()
print("Arquivo criado:", logger.get_full_path())
```

---

## API Mínima

```python
# Inicializar
manager = EEGVisualTaskManager()
manager.initialize("PAC001", "João")

# Iniciar
manager.start_task()

# Processar EEG
manager.process_eeg_sample([ch0, ch1, ..., ch15])

# Finalizar
manager.stop_task()

# Informações
info = manager.get_session_info()
```

---

## Sinais (Callbacks)

```python
manager.task_started.connect(funcao)
manager.stimulus_presented.connect(lambda m, c: print(m))
manager.task_finished.connect(funcao)
manager.error_occurred.connect(lambda e: print(e))
```

---

## Analisar Dados

```python
import pandas as pd

df = pd.read_csv("data/recordings/PAC001_João Silva/*.csv", skiprows=4)

# Ver marcadores
print(df[df['Annotations'].notna()])

# Contar por tipo
print(df['Annotations'].value_counts())

# Dados EEG
eeg = df[[f'EXG Channel {i}' for i in range(16)]].values
print(eeg.shape)
```

---

## Erros Comuns

| Erro | Solução |
|------|---------|
| ModuleNotFoundError: PyQt5 | `pip install PyQt5` |
| Janela não abre | Verificar driver de vídeo |
| CSV vazio | Chamar `process_eeg_sample()` |
| Sem marcadores | Chamar `set_marker()` |
| Arquivo não encontrado | Verificar caminho |

---

## Performance

```
CPU:    5-10%
Memória: 50-100MB
FPS:    60
Latência: <30ms
```

---

## Sistema Operacional

✓ Windows
✓ Linux
✓ macOS

---

## Requisitos Mínimos

- Python 3.7+
- PyQt5
- NumPy
- 500MB disco
- 2 cores CPU

---

## Próximas Ações

```
1. Instalar PyQt5 e NumPy
2. Executar python task_control_ui.py
3. Criar uma tarefa
4. Iniciar estímulos
5. Finalizar e verificar arquivo
6. Ler README.md para mais detalhes
```

---

## Links Úteis Internos

- [INDEX.md](INDEX.md) - Mapa completo
- [README.md](README.md) - Documentação completa
- [QUICK_START.md](QUICK_START.md) - Início rápido
- [EXAMPLES.py](EXAMPLES.py) - Exemplos práticos
- [TECHNICAL_DOCS.md](TECHNICAL_DOCS.md) - Documentação técnica

---

*Referência Rápida v1.0*
