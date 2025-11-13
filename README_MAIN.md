# 🧠 Sistema de Estímulo Visual com EEG

Sistema profissional para apresentar estímulos visuais enquanto grava sinais EEG com sincronização automática de marcadores.

## 🚀 Instalação e Quick Start

### 1️⃣ Pré-requisitos

- **Python 3.7+** ([Download](https://www.python.org/downloads/))
- **Git** ([Download](https://git-scm.com/))
- 500MB de espaço em disco

### 2️⃣ Clonar e Configurar

```bash
# Clonar o repositório
git clone https://github.com/Bruno-BRG/Handy.git
cd Handy

# Criar ambiente virtual
python -m venv .venv

# Ativar ambiente virtual
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Instalar dependências
pip install -r requirements.txt
```

### 3️⃣ Executar a Aplicação

```bash
python app.py
```

### 4️⃣ Usar a Interface

1. Clique em **"Nova Tarefa"**
2. Preencha:
   - **ID do Paciente**: ex. PAC001
   - **Nome do Paciente**: ex. João Silva
3. Clique em **"Iniciar Estímulos"**
4. Janela fullscreen abrirá com estímulos visuais
5. Pressione **ESPAÇO** para finalizar
6. Arquivo CSV será salvo em `data/recordings/`

---

## 📁 Estrutura do Projeto (Profissional)

```
handy/
├── app.py                    ← PONTO DE ENTRADA
├── config/                   ← CONFIGURAÇÕES
│   └── settings.py
├── src/                      ← CÓDIGO FONTE
│   ├── ui/                   # Interface (PyQt5)
│   ├── core/                 # Lógica de negócio
│   ├── acquisition/          # Aquisição de dados EEG
│   └── models/               # Estruturas de dados
├── docs/                     ← DOCUMENTAÇÃO
├── scripts/                  ← EXEMPLOS E UTILITÁRIOS
├── tests/                    ← TESTES
└── data/                     ← DADOS (gerado em runtime)
    ├── recordings/           # Sessões gravadas
    └── logs/                 # Logs
```

---

## 🏗️ Arquitetura em Camadas

```
┌─────────────────────────────────┐
│   UI Layer (src/ui/)            │  Apresentação
│   - Interface gráfica           │
│   - Diálogos                    │
│   - Widgets                     │
└────────────┬────────────────────┘
             │
┌────────────▼────────────────────┐
│   Core Layer (src/core/)        │  Lógica
│   - Task Manager                │
│   - Processing                  │
│   - Features                    │
└────────────┬────────────────────┘
             │
┌────────────▼────────────────────┐
│   Acquisition Layer (src/      │  Dados
│   acquisition/)                 │
│   - UDP Receiver                │
│   - Data Logger                 │
│   - Streaming                   │
└────────────┬────────────────────┘
             │
┌────────────▼────────────────────┐
│   Models Layer (src/models/)    │  Estruturas
│   - EEG Data                    │
│   - Filters                     │
└─────────────────────────────────┘
```

---

## 📚 Documentação

| Arquivo | Conteúdo |
|---------|----------|
| [docs/README.md](docs/README.md) | Guia completo |
| [docs/QUICK_START.md](docs/QUICK_START.md) | Início rápido |
| [docs/TECHNICAL_DOCS.md](docs/TECHNICAL_DOCS.md) | Arquitetura técnica |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Design do projeto |
| [scripts/examples.py](scripts/examples.py) | Exemplos de uso |

---

## ⚙️ Configuração

Editar `config/settings.py`:

```python
class StimulusConfig:
    SESSION_DURATION = 60          # Duração em segundos
    STIMULUS_DURATION = 1.0        # Duração do estímulo
    MIN_INTERVAL = 5.0             # Intervalo mínimo
    MAX_INTERVAL = 15.0            # Intervalo máximo
```

---

## 🎯 Recursos Principais

✅ Apresentação de estímulos (5 cores aleatórias)
✅ Quadrantes aleatórios na tela
✅ Sincronização automática de marcadores EEG (T1-T5, Tz)
✅ Gravação em formato OpenBCI CSV
✅ Interface gráfica intuitiva
✅ Integração com UDP receiver
✅ Configuração centralizada
✅ Código bem organizado e profissional

---

## 🎮 Controles

| Comando | Ação |
|---------|------|
| `ESPAÇO` | Finalizar tarefa (marca Tz) |
| `ESC` | Cancelar tarefa |

---

## 📊 Marcadores de EEG

| Marcador | Cor | Significado |
|----------|-----|------------|
| **T1** | Verde | Estímulo verde |
| **T2** | Azul | Estímulo azul |
| **T3** | Vermelho | Estímulo vermelho |
| **T4** | Amarelo | Estímulo amarelo |
| **T5** | Violeta | Estímulo violeta |
| **Tz** | — | Fim de tarefa |

---

## 📁 Saída de Dados

```
data/recordings/
└── PAC001_Joao Silva/
    └── PAC001_visual_stimulus_20251113_140530.csv
```

Formato: OpenBCI CSV com 34 colunas (16 EEG + metadata + marcadores)

---

## 📋 Requisitos do Sistema

- **Python**: 3.7+
- **Disco**: 500MB livres
- **RAM**: 4GB recomendado

**Dependências principais:**
- PyQt5 (5.15.11) - Interface gráfica
- NumPy (2.0.2) - Processamento numérico
- Pandas (2.3.3) - Análise de dados
- SciPy (1.13.1) - Algoritmos científicos

Todas estão listadas em `requirements.txt`

---

## 🧪 Testes

```bash
# Executar exemplos
python scripts/examples.py

# Escolher exemplo (1-8):
# 1. Interface gráfica
# 2. Programático simples
# 3. Com callbacks
# 4. Com UDP receiver
# 5. Simular dados
# 6. Múltiplas sessões
# 7. Analisar dados
# 8. Teste manual
```

---

## 📋 Requisitos

- Python 3.7+
- PyQt5 >= 5.15
- NumPy >= 1.19
- 500MB de espaço em disco

---

## 📖 Modo de Uso Detalhado

### Via Interface Gráfica (Recomendado) ✨

```bash
python app.py
```

**Passo a passo:**

| Passo | Ação | Detalhes |
|-------|------|----------|
| 1 | Clique "Nova Tarefa" | Abre diálogo de configuração |
| 2 | Preencha os dados | ID e Nome do paciente |
| 3 | Clique "Iniciar Estímulos" | Inicia a sessão |
| 4 | Observe a tela | Estímulos visuais aparecem aleatoriamente |
| 5 | Pressione ESPAÇO | Marca fim da tarefa (Tz) |
| 6 | Verifique os dados | CSV salvo em `data/recordings/` |

### Modo Programático 💻

Para integração em scripts Python:

```python
from src.core import EEGVisualTaskManager

# Criar gerenciador
manager = EEGVisualTaskManager()

# Inicializar com dados do paciente
manager.initialize(patient_id="PAC001", patient_name="João Silva")

# Iniciar tarefa
manager.start_task()

# Processar dados EEG (via callback)
def on_eeg_sample(data):
    manager.process_eeg_sample(data)
    print(f"Amostra recebida: {data[:16]}")  # 16 canais EEG

# Conectar callback
manager.on_eeg_sample_received.connect(on_eeg_sample)
```

### Exemplos Práticos 🎯

Execute os exemplos inclusos:

```bash
python scripts/examples.py
```

Escolha entre:
1. **Interface gráfica completa** - Demonstração da UI
2. **Modo programático simples** - Exemplo básico
3. **Com callbacks** - Processamento de eventos
4. **Com UDP receiver** - Aquisição de EEG
5. **Simular dados** - Teste sem hardware
6. **Múltiplas sessões** - Batch processing
7. **Analisar dados** - Leitura de CSV salvo
8. **Teste manual** - Debug interativo

---

## 🔍 Troubleshooting

### Problema: Janela não abre
**Solução:** `pip install --upgrade PyQt5`

### Problema: Arquivo CSV vazio
**Solução:** Chamar `process_eeg_sample()` com dados

### Problema: Marcadores não aparecem
**Solução:** Verificar se signal é emitido corretamente

Veja [docs/QUICK_START.md](docs/QUICK_START.md) para mais detalhes.

---

## 📞 Suporte

- 📖 Documentação completa em `docs/`
- 💻 Exemplos em `scripts/examples.py`
- 🏗️ Arquitetura em [ARCHITECTURE.md](ARCHITECTURE.md)

---

## ✅ Checklist de Iniciantes

- [ ] Python 3.7+ instalado
- [ ] PyQt5 e NumPy instalados
- [ ] Executou `python app.py`
- [ ] Criou primeira tarefa
- [ ] Viu estímulos na tela
- [ ] Finalizou e viu arquivo salvo
- [ ] Leu [docs/README.md](docs/README.md)

---

## 🎓 Próximos Passos

1. Ler [docs/README.md](docs/README.md) - Documentação completa
2. Revisar [ARCHITECTURE.md](ARCHITECTURE.md) - Entender arquitetura
3. Executar `python scripts/examples.py` - Ver exemplos
4. Modificar `config/settings.py` - Customizar

---

**Sistema Pronto para Produção** ✅
*v1.0 - Arquitetura Profissional*
