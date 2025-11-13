# 📑 ÍNDICE COMPLETO - Sistema de Estímulo Visual com EEG

## Bem-vindo! 👋

Este é um sistema completo para apresentar estímulos visuais enquanto grava sinais de EEG com marcadores sincronizados.

---

## 🚀 COMEÇAR AGORA (5 minutos)

### Passo 1: Instalar Dependências
```bash
pip install PyQt5 numpy
```

### Passo 2: Iniciar Interface
```bash
python task_control_ui.py
```

### Passo 3: Usar
1. Clique "Nova Tarefa"
2. Clique "Iniciar Estímulos"
3. Pressione ESPAÇO para finalizar

✅ Dados salvos em `data/recordings/`

---

## 📚 DOCUMENTAÇÃO

### Para Usuários Finais
1. **[README.md](README.md)** ⭐ **COMECE AQUI**
   - Visão geral do sistema
   - Como usar
   - Especificações técnicas
   - Troubleshooting

2. **[QUICK_START.md](QUICK_START.md)** - Início Rápido
   - Instalação rápida
   - Primeiros passos
   - Exemplos rápidos

### Para Desenvolvedores
3. **[TECHNICAL_DOCS.md](TECHNICAL_DOCS.md)** - Documentação Técnica
   - Arquitetura
   - Especificação de módulos
   - APIs detalhadas
   - Sincronização

4. **[PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md)** - Organização
   - Estrutura de diretórios
   - Dependências entre módulos
   - Responsabilidades
   - Fluxo de dados

### Exemplos Práticos
5. **[EXAMPLES.py](EXAMPLES.py)** - 8 Exemplos de Uso
   - Interface gráfica
   - Programático
   - Com callbacks
   - Com UDP receiver
   - Simular dados
   - Múltiplas sessões
   - Análise de dados
   - Teste manual

### Informações do Projeto
6. **[IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)** - Sumário
   - O que foi implementado
   - Arquivos entregues
   - Verificação
   - Performance

---

## 💻 ARQUIVOS DO SISTEMA

### 🟢 Novos Módulos

#### Visual
- **[visual_stimulus.py](visual_stimulus.py)** (412 linhas)
  - Motor de apresentação visual
  - Classes: `StimulusColor`, `StimulusQuadrant`, `VisualStimulusWindow`
  - Renderização: Cruz + Esferas coloridas
  - Eventos: Timers, Teclado

#### Controle
- **[eeg_visual_task.py](eeg_visual_task.py)** (285 linhas)
  - Gerenciador integrado
  - Classe: `EEGVisualTaskManager`
  - Sincroniza: Visual ↔ EEG
  - Orquestra: Tarefa inteira

#### Interface
- **[task_control_ui.py](task_control_ui.py)** (320 linhas)
  - Interface gráfica PyQt5
  - Classes: `TaskControlDialog`, `TaskControlWindow`
  - UI: Botões, campos, status
  - Fluxo: Usuário → Sistema

### 🔵 Módulos Existentes (Compatíveis)

- `data_logger.py` - **[MODIFICADO]** Adicionado `set_marker()`
- `udp_receiver.py` - Compatível (sem mudanças)
- `streaming.py` - Compatível (sem mudanças)
- `eeg_data.py` - Compatível (sem mudanças)
- `preprocessing.py` - Compatível (sem mudanças)
- `features.py` - Compatível (sem mudanças)
- `butter_filter.py` - Compatível (sem mudanças)
- `streaming_thread.py` - Compatível (sem mudanças)
- `udp_converter.py` - Compatível (sem mudanças)

---

## 🎯 CASOS DE USO

### Usuário Comum (Pesquisador)
```
Interface Gráfica
    ↓
Criar Tarefa
    ↓
Iniciar Estímulos
    ↓
Finalizar
    ↓
Arquivo CSV com dados + marcadores
```

### Integrador (Desenvolvedor)
```python
from eeg_visual_task import EEGVisualTaskManager

manager = EEGVisualTaskManager()
manager.initialize("PAC001", "João")
manager.start_task()

# Integrar com próprio sistema
```

### Pesquisador Avançado
```python
# Usar em notebook Jupyter
# Analisar dados com pandas
# Plotar com matplotlib
# Machine learning com sklearn
```

---

## 📊 ARQUITETURA

```
task_control_ui.py  ←→  eeg_visual_task.py
(Interface)           (Orquestrador)
                    ↙                 ↘
        visual_stimulus.py      data_logger.py
        (Apresentação)          (Gravação)
```

---

## 🔑 CONCEITOS PRINCIPAIS

### Marcadores de EEG

| Marcador | Significado | Quando |
|----------|------------|--------|
| **T1** | Estímulo Verde | Esfera verde aparece |
| **T2** | Estímulo Azul | Esfera azul aparece |
| **T3** | Estímulo Vermelho | Esfera vermelha aparece |
| **T4** | Estímulo Amarelo | Esfera amarela aparece |
| **T5** | Estímulo Violeta | Esfera violeta aparece |
| **Tz** | Fim de Tarefa | Usuário pressiona ESPAÇO |

### Quadrantes

```
    TOP_LEFT  │  TOP_RIGHT
      ↖       │       ↗
    ────────────────────
      ↙       │       ↘
  BOTTOM_LEFT │ BOTTOM_RIGHT
```

---

## 📁 ESTRUTURA DE DADOS

### Arquivos de Saída

```
data/
└── recordings/
    └── PAC001_Joao Silva/
        └── PAC001_visual_stimulus_20251113_140530.csv
```

### Formato CSV

```
%OpenBCI Raw EXG Data
%Number of channels = 16
%Sample Rate = 125 Hz

Sample Index,EXG Channel 0-15,Accel 0-2,...,Annotations
0,100,-50,75,...,[vazio]
1,101,-51,76,...,T1
2,102,-52,77,...,[vazio]
```

---

## ⚙️ CONFIGURAÇÃO

### Modificar Duração

Em `visual_stimulus.py`:
```python
duration_seconds = 120  # em vez de 60
```

### Modificar Intervalo entre Estímulos

Em `visual_stimulus.py`:
```python
self.inter_stimulus_interval = random.uniform(3.0, 20.0)  # em vez de 5-15
```

### Customizar Cores

Em `visual_stimulus.py`:
```python
class StimulusColor(Enum):
    CUSTOM = ("Cor", "T1", QColor(R, G, B))
```

---

## 🔧 TROUBLESHOOTING

### Problema: Janela não abre
**Solução:** Verificar driver de vídeo ou driver GPU

### Problema: Marcadores não aparecem
**Solução:** Verificar se `process_eeg_sample()` está sendo chamado

### Problema: Arquivo CSV vazio
**Solução:** Aguardar dados EEG via UDP ou simular com `process_eeg_sample()`

### Problema: PyQt5 não encontrado
**Solução:** `pip install --upgrade PyQt5`

---

## 📈 FLUXO COMPLETO

```
1. USUÁRIO INICIA
   └─→ python task_control_ui.py

2. CRIA TAREFA
   └─→ ID + Nome do Paciente

3. INICIA ESTÍMULOS
   └─→ Janela fullscreen abre
   └─→ Logger EEG iniciado
   └─→ Timers iniciados

4. ESTÍMULOS APRESENTADOS (60s)
   └─→ 1s estímulo, 5-15s intervalo
   └─→ Cores aleatórias (T1-T5)
   └─→ Quadrantes aleatórios
   └─→ Marcadores sincronizados

5. FINALIZA
   └─→ Pressiona ESPAÇO (Tz)
   └─→ Arquivo fechado
   └─→ Resumo exibido

6. RESULTADO
   └─→ CSV com dados + marcadores
       └─→ data/recordings/PAC001_Joao/...
```

---

## 💡 DICAS

### Dica 1: Testar sem Hardware
```python
# Usar exemplo 5 em EXAMPLES.py para simular dados
python EXAMPLES.py
# Escolher opção 5
```

### Dica 2: Analisar Dados
```python
import pandas as pd
df = pd.read_csv("data/recordings/PAC001_Joao Silva/PAC001_*.csv", skiprows=4)
print(df[df['Annotations'].notna()])  # Ver apenas linhas com marcadores
```

### Dica 3: Múltiplas Sessões
```python
# Usar exemplo 6 em EXAMPLES.py
python EXAMPLES.py
# Escolher opção 6
```

---

## 🎓 APRENDER MAIS

### Para Iniciantes
1. Ler [README.md](README.md)
2. Executar `python task_control_ui.py`
3. Acompanhar um experimento completo

### Para Desenvolvedores
1. Ler [TECHNICAL_DOCS.md](TECHNICAL_DOCS.md)
2. Revisar código em `visual_stimulus.py`
3. Rodar exemplos em [EXAMPLES.py](EXAMPLES.py)

### Para Pesquisadores Avançados
1. Ler [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md)
2. Integrar com próprio pipeline de análise
3. Modificar conforme necessário

---

## 📞 CONTATO & SUPORTE

### Documentação Disponível
- [x] README.md - Guia completo
- [x] TECHNICAL_DOCS.md - Especificações
- [x] QUICK_START.md - Início rápido
- [x] EXAMPLES.py - Código de exemplo
- [x] Comentários no código

### Revisar
1. Consultar README.md (seção Troubleshooting)
2. Verificar EXAMPLES.py para casos similares
3. Ler comentários no código-fonte

---

## ✅ CHECKLIST ANTES DE USAR

- [ ] Python 3.7+ instalado
- [ ] PyQt5 instalado (`pip install PyQt5`)
- [ ] NumPy instalado (`pip install numpy`)
- [ ] Pasta `data/recordings/` existe (será criada automaticamente)
- [ ] Arquivo `task_control_ui.py` existe

---

## 🎉 ESTÁ PRONTO!

### Próximo Passo

```bash
# 1. Instalar
pip install PyQt5 numpy

# 2. Executar
python task_control_ui.py

# 3. Usar
# Clique "Nova Tarefa" → "Iniciar Estímulos" → ESPAÇO para finalizar
```

---

## 📌 MAPA MENTAL

```
SISTEMA DE ESTÍMULO VISUAL
│
├─ 📘 DOCUMENTAÇÃO
│  ├─ README.md ⭐ COMECE AQUI
│  ├─ QUICK_START.md
│  ├─ TECHNICAL_DOCS.md
│  ├─ PROJECT_STRUCTURE.md
│  ├─ EXAMPLES.py
│  └─ IMPLEMENTATION_SUMMARY.md
│
├─ 💻 CÓDIGO
│  ├─ task_control_ui.py (UI)
│  ├─ eeg_visual_task.py (Orquestrador)
│  ├─ visual_stimulus.py (Motor Visual)
│  └─ data_logger.py (Gravação) [MODIFICADO]
│
├─ 📊 DADOS
│  └─ data/recordings/
│     └─ {PATIENT_ID}_{NAME}/
│        └─ *.csv
│
└─ 🎯 USAR
   1. python task_control_ui.py
   2. Criar Tarefa
   3. Iniciar Estímulos
   4. Finalizar
```

---

## 🚀 READY TO GO!

**Você está pronto para usar o sistema.**

**Próximo passo:** Abra [README.md](README.md) ou execute `python task_control_ui.py`

---

*Sistema de Estímulo Visual com EEG - v1.0*  
*Desenvolvido Novembro 2025*  
*Pronto para produção*
