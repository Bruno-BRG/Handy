"""
Script de Teste do Validador de Fluxo EEG
Demonstra como verificar o fluxo completo do sistema
"""

import numpy as np
import sys
import os
from datetime import datetime, timedelta
import time

# Adicionar src ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.flow_validator import EEGFlowValidator


def generate_mock_eeg_data(num_channels: int = 16, num_samples: int = 125) -> np.ndarray:
    """
    Gera dados EEG simulados para testes
    
    Args:
        num_channels: Número de canais EEG
        num_samples: Número de amostras
        
    Returns:
        Array com dados EEG simulados
    """
    # Simular sinal EEG com ruído
    # Frequência de amostragem: 125 Hz
    t = np.arange(num_samples) / 125.0
    
    # Componentes do sinal
    signal = np.zeros((num_channels, num_samples))
    
    for ch in range(num_channels):
        # Alpha band (~10 Hz) - componente principal
        alpha = 0.5 * np.sin(2 * np.pi * 10 * t)
        
        # Beta band (~20 Hz) - componente secundária
        beta = 0.2 * np.sin(2 * np.pi * 20 * t)
        
        # Ruído de 60Hz (interferência da rede)
        noise_60hz = 0.3 * np.sin(2 * np.pi * 60 * t)
        
        # Ruído aleatório
        random_noise = 0.1 * np.random.randn(num_samples)
        
        # Combinar componentes (antes do filtro)
        signal[ch] = alpha + beta + noise_60hz + random_noise
    
    return signal


def apply_mock_filter(data: np.ndarray) -> np.ndarray:
    """
    Aplica um filtro simulado aos dados (remove 60Hz)
    
    Args:
        data: Dados brutos
        
    Returns:
        Dados filtrados
    """
    from scipy import signal as sp_signal
    
    # Se dados são muito curtos, apenas retornar versão ligeiramente modificada
    if data.shape[-1] < 20:
        return data * 0.95
    
    # Criar filtro notch para remover 60Hz
    fs = 125.0
    f0 = 60.0
    Q = 30
    w0 = f0 / (fs / 2)
    
    b, a = sp_signal.iirnotch(w0, Q)
    
    # Aplicar filtro
    filtered = np.zeros_like(data)
    for i in range(data.shape[0]):
        filtered[i] = sp_signal.filtfilt(b, a, data[i])
    
    return filtered


def test_basic_flow():
    """Teste básico do fluxo completo"""
    print("\n" + "="*80)
    print("TEST 1: FLUXO BASICO DO SISTEMA EEG")
    print("="*80)
    
    # Criar validador
    validator = EEGFlowValidator()
    validator.start_validation()
    
    print("\n[OK] Validador iniciado")
    
    # Simular recebimento de dados EEG
    print("\n[TEST] Testando recebimento de EEG...")
    for i in range(5):
        eeg_data = generate_mock_eeg_data(num_channels=16, num_samples=125)
        result = validator.check_eeg_reception(eeg_data)
        print(f"  * Lote {i+1}: {'OK' if result else 'ERRO'}")
        time.sleep(0.1)
    
    # Simular filtragem
    print("\n[TEST] Testando aplicacao de filtros...")
    for i in range(3):
        original = generate_mock_eeg_data(num_channels=16, num_samples=250)
        filtered = apply_mock_filter(original)
        result = validator.check_filter_application(original, filtered, filter_type="Butterworth")
        print(f"  * Filtro {i+1}: {'OK' if result else 'ERRO'}")
        time.sleep(0.1)
    
    # Simular marcadores de espaço
    print("\n[TEST] Testando aplicacao de marcadores (espaco)...")
    markers = ['baseline', 'T0', 'T1', 'Tz', 'T0']
    for marker in markers:
        result = validator.check_marker_application(
            marker=marker,
            marker_type="SPACEBAR"
        )
        print(f"  * Marcador '{marker}': {'OK' if result else 'ERRO'}")
        time.sleep(0.2)
    
    # Verificar sincronização
    print("\n[TEST] Testando sincronizacao EEG-Espaco...")
    if validator.eeg_data_buffer and validator.markers_applied:
        sync_result = validator.check_spacebar_sync(
            spacebar_timestamp=datetime.now(),
            eeg_sample_index=len(validator.eeg_data_buffer) * 125
        )
        print(f"  * Status: {sync_result['status']}")
        print(f"  * Erro de amostra: {sync_result.get('sample_error', 'N/A')} amostras")
    
    validator.stop_validation()
    
    # Gerar relatório
    print("\n" + "="*80)
    print("RELATORIO FINAL:")
    print("="*80)
    print(validator.generate_report())
    
    return validator


def test_error_conditions():
    """Teste com condições de erro"""
    print("\n" + "="*80)
    print("TEST 2: DETECCAO DE ERROS")
    print("="*80)
    
    validator = EEGFlowValidator()
    validator.start_validation()
    
    print("\n[ERRO] Testando condicoes de erro...")
    
    # Erro 1: Dados em tipo errado
    print("\n  1. Dados nao em formato numpy:")
    validator.check_eeg_reception([1, 2, 3], channel_count=16)
    
    # Erro 2: Número errado de canais
    print("\n  2. Numero incorreto de canais:")
    wrong_channels = generate_mock_eeg_data(num_channels=8, num_samples=125)
    validator.check_eeg_reception(wrong_channels, channel_count=16)
    
    # Erro 3: Dados zerados
    print("\n  3. Dados EEG zerados (desconexao simulada):")
    zero_data = np.zeros((16, 125))
    validator.check_eeg_reception(zero_data)
    
    # Erro 4: Filtro não aplicado
    print("\n  4. Filtro nao aplicado:")
    data = generate_mock_eeg_data()
    validator.check_filter_application(data, data)  # Mesmo dado = filtro não aplicado
    
    # Erro 5: Marcador inválido
    print("\n  5. Marcador invalido:")
    validator.check_marker_application("X99")  # Marcador não reconhecido
    
    validator.stop_validation()
    
    print("\n" + "-"*80)
    print(validator.generate_report())


def test_continuous_monitoring():
    """Teste de monitoramento contínuo"""
    print("\n" + "="*80)
    print("TEST 3: MONITORAMENTO CONTINUO (10 segundos)")
    print("="*80)
    
    validator = EEGFlowValidator()
    validator.start_validation()
    
    print("\n[MONITORING] Simulando coleta continua de dados...")
    
    start_time = datetime.now()
    sample_count = 0
    
    while (datetime.now() - start_time).total_seconds() < 10:
        # Simular recebimento de amostra a cada 8ms (125 Hz)
        eeg_sample = generate_mock_eeg_data(num_channels=16, num_samples=1)
        
        # Simular filtro aplicado
        filtered_sample = apply_mock_filter(eeg_sample)
        
        # Verificações
        validator.check_eeg_reception(eeg_sample.flatten())
        validator.check_filter_application(eeg_sample.flatten(), filtered_sample.flatten())
        
        # Simular pressionamento de espaço aleatório
        if np.random.random() < 0.05:  # 5% de chance a cada amostra
            marker = np.random.choice(['T0', 'T1', 'Tz'])
            validator.check_marker_application(marker, marker_type="SPACEBAR")
            print(f"    [SPACEBAR] Marcador '{marker}' em {sample_count} amostras")
        
        sample_count += 1
        time.sleep(0.008)  # 125 Hz ~ 8ms
    
    validator.stop_validation()
    
    elapsed = (datetime.now() - start_time).total_seconds()
    expected_samples = 125 * elapsed
    
    print(f"\n[STATS] Estatisticas:")
    print(f"  * Tempo decorrido: {elapsed:.1f}s")
    print(f"  * Amostras coletadas: {validator.stats['samples_received']}")
    print(f"  * Amostras esperadas (~125Hz): {expected_samples:.0f}")
    print(f"  * Marcadores aplicados: {validator.stats['markers_applied']}")
    
    print("\n" + "-"*80)
    print(validator.generate_report())


def main():
    """Função principal"""
    print("\n" + "="*80)
    print("TESTES DO VALIDADOR DE FLUXO DO SISTEMA EEG".center(80))
    print("="*80)
    
    # Executar testes
    try:
        validator1 = test_basic_flow()
        test_error_conditions()
        test_continuous_monitoring()
        
        # Exportar relatório final
        print("\n" + "="*80)
        print("💾 EXPORTANDO RELATÓRIOS...")
        print("="*80)
        import os
        report_dir = os.path.join(os.path.dirname(__file__), '..', 'reports')
        os.makedirs(report_dir, exist_ok=True)
        report_file = os.path.join(report_dir, "eeg_flow_validation_report.txt")
        validator1.export_report(report_file)
        print("✅ Relatório exportado com sucesso!")
        
    except Exception as e:
        print(f"\n[ERRO] Erro durante testes: {str(e)}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*80)
    print("TESTES CONCLUÍDOS")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
