"""
GUIA COMPLETO - VALIDADOR DE FLUXO DO SISTEMA EEG
================================================

Este guia explica como usar o sistema de validação de fluxo que verifica:
1. Recebimento correto de dados EEG
2. Aplicação correta de filtros
3. Aplicação de marcadores via barra de espaço
4. Sincronização entre eventos e EEG
"""

# ==============================================================================
# 1. USANDO O VALIDADOR PROGRAMATICAMENTE
# ==============================================================================

"""
Exemplo 1: Validação Simples
"""
from src.core.flow_validator import EEGFlowValidator
import numpy as np

# Criar validador
validator = EEGFlowValidator()
validator.start_validation()

# Simular recebimento de EEG
eeg_data = np.random.randn(16, 125)  # 16 canais, 125 amostras @ 125Hz
result = validator.check_eeg_reception(eeg_data)

# Simular filtro aplicado
filtered_data = eeg_data * 0.9  # Simulação de filtro
result = validator.check_filter_application(eeg_data, filtered_data)

# Registrar marcador de espaço
result = validator.check_marker_application("Tz", marker_type="SPACEBAR")

# Gerar relatório
print(validator.generate_report())

# Exportar para arquivo
validator.export_report("validacao.txt")


# ==============================================================================
# 2. USANDO O PAINEL DE MONITORAMENTO NA INTERFACE
# ==============================================================================

"""
Para integrar na janela principal da aplicação:
"""

from PyQt5.QtWidgets import QMainWindow
from src.ui.flow_monitor import FlowMonitoringPanel

class TaskControlWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Criar painel de monitoramento
        self.flow_monitor = FlowMonitoringPanel(self)
        
        # Adicionar à interface (onde quiser)
        main_layout.addWidget(self.flow_monitor)
        
        # Conectar eventos
        self.connect_eeg_receiver_to_validator()
        self.connect_spacebar_to_validator()
    
    def connect_eeg_receiver_to_validator(self):
        """Conecta receiver de EEG ao validador"""
        self.eeg_receiver.data_received.connect(self.flow_monitor.feed_eeg_data)
    
    def connect_spacebar_to_validator(self):
        """Conecta pressionamento de espaço ao validador"""
        self.keyPressEvent = self._on_key_press
    
    def _on_key_press(self, event):
        if event.key() == Qt.Key_Space:
            self.flow_monitor.feed_spacebar_marker("Tz")


# ==============================================================================
# 3. PONTOS DE VERIFICAÇÃO DO FLUXO
# ==============================================================================

"""
O validador verifica os seguintes pontos:

A. RECEBIMENTO DE EEG (check_eeg_reception)
   ✓ Tipo de dados: deve ser np.ndarray
   ✓ Número de canais: deve ser 16 para OpenBCI Daisy
   ✓ Valores: não deve conter zeros (desconexão)
   ✓ Voltagem: deve estar entre -50 e +50 mV
   ✓ Taxa de amostragem: ~125 Hz

B. APLICAÇÃO DE FILTROS (check_filter_application)
   ✓ Filtro foi aplicado: dados originais ≠ dados filtrados
   ✓ Tipo de redução: energia reduzida entre 5-95%
   ✓ Frequência de corte: deve remover 60Hz (rede elétrica)
   ✓ Estabilidade: filtro não causa instabilidades

C. MARCADORES (check_marker_application)
   ✓ Marcadores válidos: T0, T1, T2, T3, T4, T5, Tz, baseline
   ✓ Timing: espaço não pode ser pressionado mais de 1x a cada 0.5s
   ✓ Sincronização: marcador deve estar alinhado com amostra EEG

D. SINCRONIZAÇÃO ESPAÇO-EEG (check_spacebar_sync)
   ✓ Alinhamento: erro máximo de 100 amostras (~0.8s @ 125Hz)
   ✓ Latência: pressionamento registrado na amostra correta
   ✓ Consistência: eventos temporais sincronizados
"""


# ==============================================================================
# 4. EXECUTAR TESTES AUTOMATIZADOS
# ==============================================================================

"""
Para executar os testes completos:
"""

# No terminal, na pasta do projeto:
# python tests/test_flow_validator.py

# Esto ejecutará 3 testes:
# TEST 1: Fluxo básico (recebimento, filtro, marcadores)
# TEST 2: Detecção de erros (simula problemas)
# TEST 3: Monitoramento contínuo (10 segundos de coleta)


# ==============================================================================
# 5. INTERPRETANDO OS RESULTADOS
# ==============================================================================

"""
Relatório de Validação Estrutura:

[OK] CHECKPOINT_NAME: Descrição
  • Informação adicional
  • Valores medidos

[WARNING] CHECKPOINT_NAME: Possível problema
  • Pode estar funcionando, mas fora dos parâmetros ideais

[ERROR] CHECKPOINT_NAME: Problema detectado
  • Sistema não funcionando como esperado
  • Ação requerida


EXEMPLOS DE SAÍDA:
==================

✅ [OK] EEG_RECEPTION: EEG recebido: (16, 125) | Média: 0.245 mV | Máx: 2.342 mV
    → Sistema recebendo dados normalmente

⚠️  [WARNING] EEG_RECEPTION: Voltagem alta detectada: 52.34 mV
    → Possível interferência, artefato ou eletrodo solto

❌ [ERROR] EEG_RECEPTION: Todos os valores EEG são zero
    → Desconexão total ou erro no receptor

✅ [OK] FILTER_APPLICATION: Filtro Butterworth aplicado | Redução: 34.2%
    → Filtro funcionando corretamente

❌ [ERROR] FILTER_APPLICATION: Dados filtrados são idênticos aos originais
    → Filtro não está sendo aplicado!

✅ [OK] MARKER_APPLICATION: Marcador 'Tz' aplicado (SPACEBAR)
    → Espaço registrado como Tz

⚠️  [WARNING] MARKER_APPLICATION: Marcador via espaço aplicado muito rápido: 0.2s
    → Possível clique duplo ou ruído
"""


# ==============================================================================
# 6. DIAGNÓSTICO DE PROBLEMAS COMUNS
# ==============================================================================

"""
PROBLEMA 1: "Todos os valores EEG são zero"
CAUSA: Desconexão da placa OpenBCI ou erro no socket UDP
SOLUÇÃO:
  - Verificar conexão USB da placa OpenBCI
  - Verificar se porta 12345 está aberta
  - Reiniciar a aplicação

PROBLEMA 2: "Dados filtrados são idênticos aos originais"
CAUSA: Filtro não está sendo aplicado ao pipeline
SOLUÇÃO:
  - Verificar se apply_filter() está sendo chamado
  - Verificar se filter_bank está inicializado corretamente
  - Adicionar logs para verificar pipeline

PROBLEMA 3: "Voltagem alta detectada: X mV"
CAUSA: Possível interferência de 60Hz, eletrodo sujo ou desconectado
SOLUÇÃO:
  - Limpar eletrodos com álcool
  - Verifier conexão dos eletrodos
  - Aumentar separação de fontes de interferência
  - Usar blindagem de Faraday

PROBLEMA 4: "Marcador via espaço aplicado muito rápido"
CAUSA: Duplo-clique no espaço ou ruído no teclado
SOLUÇÃO:
  - Ignorar eventos dentro de 0.5s do evento anterior
  - Usar debouncing no handler de teclado
  - Verificar qualidade do teclado

PROBLEMA 5: "Dessincronização detectada: erro de X amostras"
CAUSA: Latência entre evento de espaço e amostra EEG
SOLUÇÃO:
  - Aumentar buffer do sistema
  - Usar timestamps de sistema para sincronização
  - Verificar se há gargalo de processamento
  - Considerar usar relógio RTC
"""


# ==============================================================================
# 7. CASOS DE USO PRÁTICO
# ==============================================================================

"""
CASO 1: Iniciar tarefa com verificação de fluxo
"""
def start_task_with_validation():
    validator = EEGFlowValidator()
    validator.start_validation()
    
    # Coletar dados de teste por 5 segundos
    import time
    for i in range(5):
        eeg_data = receive_eeg_from_openbci()
        validator.check_eeg_reception(eeg_data)
        time.sleep(1)
    
    # Verificar se sistema está pronto
    if validator.stats['errors'] == 0:
        print("✅ Sistema pronto para iniciar tarefa")
        return True
    else:
        print(f"❌ {validator.stats['errors']} erros detectados")
        print(validator.generate_report())
        return False


"""
CASO 2: Monitorar sessão em tempo real
"""
def monitor_session():
    from PyQt5.QtWidgets import QMainWindow
    from src.ui.flow_monitor import FlowMonitoringPanel
    
    window = QMainWindow()
    monitor = FlowMonitoringPanel(window)
    monitor.start_monitoring()
    
    # Durante a sessão
    while session_running:
        eeg = receive_eeg()
        filtered = apply_filter(eeg)
        
        monitor.feed_eeg_data(eeg)
        monitor.feed_filtered_data(eeg, filtered)
        
        if spacebar_pressed:
            monitor.feed_spacebar_marker("Tz")
    
    # Final da sessão
    report = monitor.get_validation_report()
    save_report(report)


"""
CASO 3: Exportar relatório de validação
"""
def generate_full_report():
    validator = EEGFlowValidator()
    validator.start_validation()
    
    # Executar testes...
    
    # Exportar relatório
    filename = validator.export_report(f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
    print(f"Relatório salvo em: {filename}")
"""


# ==============================================================================
# 8. REFERÊNCIA RÁPIDA DE MÉTODOS
# ==============================================================================

"""
EEGFlowValidator
================

__init__()
  - Inicializa o validador

start_validation()
  - Inicia o processo de validação
  - Limpa checkpoints anteriores

stop_validation()
  - Para o processo de validação

check_eeg_reception(eeg_data, channel_count=16, expected_fs=125.0)
  - Verifica recebimento de EEG
  - Args:
    * eeg_data: np.ndarray com dados EEG
    * channel_count: número de canais (default: 16)
    * expected_fs: frequência de amostragem (default: 125 Hz)
  - Return: bool (True se OK, False se erro)

check_filter_application(original_data, filtered_data, filter_type="Butterworth")
  - Verifica aplicação de filtro
  - Args:
    * original_data: dados antes do filtro
    * filtered_data: dados após o filtro
    * filter_type: tipo de filtro aplicado
  - Return: bool (True se filtro aplicado, False caso contrário)

check_marker_application(marker, timestamp=None, marker_type="SPACEBAR")
  - Verifica aplicação de marcador
  - Args:
    * marker: código do marcador (ex: "Tz", "T1")
    * timestamp: quando o marcador foi aplicado
    * marker_type: "SPACEBAR", "AUTOMATIC", ou "MANUAL"
  - Return: bool

check_spacebar_sync(spacebar_timestamp, eeg_sample_index, sample_rate=125.0)
  - Verifica sincronização entre espaço e EEG
  - Return: dict com informações de sincronização

generate_report()
  - Gera relatório formatado
  - Return: str com relatório completo

export_report(filename="eeg_flow_validation.txt")
  - Exporta relatório para arquivo
  - Return: nome do arquivo criado

get_latest_checkpoint(name=None)
  - Retorna último checkpoint
  - Return: FlowCheckpoint ou None
"""


# ==============================================================================
# 9. NOTAS IMPORTANTES
# ==============================================================================

"""
✓ SEMPRE ligar a placa OpenBCI ANTES de iniciar a aplicação
✓ Garantir que drivers USB estão instalados corretamente
✓ Verificar conexão de rede antes de usar UDP
✓ Limpar eletrodos regularmente
✓ Usar pasta com boa conectividade para WiFi/rede

✗ NÃO mover a placa durante a coleta
✗ NÃO usar próximo a fontes de interferência eletromagnética
✗ NÃO ignorar avisos do validador
✗ NÃO fazer múltiplas validações simultâneas

PERFORMANCE:
  • Validação não deve impactar performance > 5%
  • Usar monitoramento em segundo plano
  • Exportar relatório após sessão concluída
"""
