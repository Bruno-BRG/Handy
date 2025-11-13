# Quick Start Guide - Sistema de Estímulo Visual

## Instalação Rápida

### 1. Instalar Dependências

```bash
# Windows
pip install PyQt5 numpy

# Linux
pip install PyQt5 numpy

# macOS
pip install PyQt5 numpy
```

### 2. Testar Instalação

```bash
python -c "import PyQt5; import numpy; print('OK')"
```

---

## Modo Rápido - Interface Gráfica

### Iniciar Sistema

```bash
python task_control_ui.py
```

### Passos de Uso

1. **Clique "Nova Tarefa"**
   - ID do Paciente: `PAC001` (qualquer ID)
   - Nome: `João Silva` (qualquer nome)
   - Clique OK

2. **Clique "Iniciar Estímulos"**
   - Janela em tela cheia abre automaticamente
   - Fundo preto com cruz branca no centro
   - Esferas coloridas começam a aparecer

3. **Durante a Tarefa**
   - Observe as esferas (1 segundo cada)
   - Intervalos aleatórios entre 5-15 segundos
   - Dados de EEG sendo gravados automaticamente

4. **Finalizar**
   - Pressione **ESPAÇO** para finalizar com marcador Tz
   - OU pressione **ESC** para cancelar
   - Dados salvos em `data/recordings/`

### Arquivo Gerado

```
data/recordings/PAC001_Joao Silva/PAC001_visual_stimulus_20251113_140530.csv
```

---

## Modo Programático - Código Python

### Exemplo Básico

```python
from PyQt5.QtWidgets import QApplication
from eeg_visual_task import EEGVisualTaskManager
import sys

# Iniciar app Qt
app = QApplication(sys.argv)

# Criar gerenciador
manager = EEGVisualTaskManager()

# Configurar
manager.initialize(
    patient_id="PAC001",
    patient_name="João Silva"
)

# Iniciar tarefa
manager.start_task()

# Executar
sys.exit(app.exec_())
```

### Com Callbacks

```python
from PyQt5.QtWidgets import QApplication
from eeg_visual_task import EEGVisualTaskManager
import sys

app = QApplication(sys.argv)
manager = EEGVisualTaskManager()

# Conectar sinais
manager.task_started.connect(
    lambda: print("✓ Tarefa iniciada!")
)

manager.stimulus_presented.connect(
    lambda marker, color: print(f"  Estímulo: {color} ({marker})")
)

manager.task_finished.connect(
    lambda: print("✓ Tarefa finalizada!")
)

# Iniciar
manager.initialize("PAC001", "João")
manager.start_task()

sys.exit(app.exec_())
```

### Com Dados de EEG Simulados

```python
from PyQt5.QtWidgets import QApplication
from eeg_visual_task import EEGVisualTaskManager
from PyQt5.QtCore import QTimer
import random
import sys

app = QApplication(sys.argv)
manager = EEGVisualTaskManager()

manager.initialize("PAC001", "João")
manager.start_task()

# Simular dados de EEG (125 Hz = a cada 8ms)
def send_eeg():
    # Gerar 16 canais aleatórios
    eeg_data = [random.randint(-500, 500) for _ in range(16)]
    manager.process_eeg_sample(eeg_data)

timer = QTimer()
timer.timeout.connect(send_eeg)
timer.start(8)  # A cada 8ms

sys.exit(app.exec_())
```

---

## Verificar Dados Gerados

### Listar Arquivos

```bash
# Windows
dir data\recordings\

# Linux/Mac
ls -la data/recordings/
```

### Visualizar Arquivo CSV

```bash
# Primeiras 20 linhas
head -20 data/recordings/PAC001_Joao Silva/PAC001_visual_stimulus_*.csv

# Últimas 20 linhas
tail -20 data/recordings/PAC001_Joao Silva/PAC001_visual_stimulus_*.csv

# Abrir no Excel/LibreOffice
# data/recordings/PAC001_Joao Silva/PAC001_visual_stimulus_*.csv
```

### Análise com Python

```python
import pandas as pd

# Carregar CSV
df = pd.read_csv('data/recordings/PAC001_Joao Silva/PAC001_visual_stimulus_20251113_140530.csv', 
                  skiprows=4)

# Ver primeiras linhas
print(df.head())

# Filtrar por marcador
estímulos = df[df['Annotations'] != '']
print(f"Total de estímulos: {len(estímulos)}")

# Contar por tipo
print(estímulos['Annotations'].value_counts())

# Extrair dados EEG dos canais
canais = df[[f'EXG Channel {i}' for i in range(16)]]
print(f"Shape: {canais.shape}")  # (amostras, canais)
```

---

## Troubleshooting Rápido

### PyQt5 não encontrado

```bash
pip install --upgrade PyQt5
```

### Permissão negada em data/recordings

```bash
# Windows
mkdir data\recordings

# Linux/Mac
mkdir -p data/recordings
```

### Janela não abre em tela cheia

- Verificar drivers de vídeo
- Testar em modo janelado (modificar `showFullScreen()` → `show()`)

### Arquivo CSV vazio

- Verificar se `process_eeg_sample()` está sendo chamado
- Confirmar que logger foi inicializado

### Marcadores não aparecem

```python
# Debug
print(manager.eeg_logger.last_marker)
```

---

## Estrutura de Pastas Esperada

```
handy/
├── visual_stimulus.py
├── eeg_visual_task.py
├── task_control_ui.py
├── data_logger.py
├── udp_receiver.py
├── streaming.py
├── README.md
├── TECHNICAL_DOCS.md
├── QUICK_START.md (este arquivo)
└── data/
    └── recordings/
        └── [arquivos CSV são salvos aqui]
```

---

## Cores e Marcadores

| Cor | Marcador | RGB |
|-----|----------|-----|
| Verde | T1 | (0, 255, 0) |
| Azul | T2 | (0, 0, 255) |
| Vermelho | T3 | (255, 0, 0) |
| Amarelo | T4 | (255, 255, 0) |
| Violeta | T5 | (128, 0, 128) |
| Fim | Tz | — |

---

## Próximos Passos

1. ✅ Instalar dependências
2. ✅ Executar `python task_control_ui.py`
3. ✅ Criar nova tarefa
4. ✅ Iniciar estímulos
5. ✅ Verificar arquivo gerado em `data/recordings/`
6. ✅ Analisar dados com Python/Excel

Para mais detalhes, veja `README.md` ou `TECHNICAL_DOCS.md`.

---

*Última atualização: Novembro 2025*
