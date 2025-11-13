"""
EXEMPLOS DE USO - Sistema de Estímulo Visual com EEG

Exemplos práticos mostrando como usar o sistema em diferentes cenários
"""

# ============================================================================
# EXEMPLO 1: Uso Básico via Interface Gráfica (RECOMENDADO)
# ============================================================================

def exemplo_1_interface_grafica():
    """
    Forma mais simples - usar a interface gráfica
    """
    # Terminal:
    # python task_control_ui.py
    #
    # Passos na UI:
    # 1. Clique "Nova Tarefa"
    # 2. Preencha ID e Nome
    # 3. Clique "Iniciar Estímulos"
    # 4. Pressione ESPAÇO para finalizar
    pass


# ============================================================================
# EXEMPLO 2: Uso Programático Simples
# ============================================================================

def exemplo_2_programatico_simples():
    """
    Código Python puro - tarefa básica sem integração EEG
    """
    from PyQt5.QtWidgets import QApplication
    from eeg_visual_task import EEGVisualTaskManager
    import sys
    
    # Criar aplicação Qt
    app = QApplication(sys.argv)
    
    # Criar gerenciador
    manager = EEGVisualTaskManager()
    
    # Configurar com dados do paciente
    manager.initialize(
        patient_id="PAC001",
        patient_name="João Silva",
        task_name="visual_stimulus_v1"
    )
    
    # Iniciar tarefa
    manager.start_task()
    
    # Executar loop de eventos
    sys.exit(app.exec_())


# ============================================================================
# EXEMPLO 3: Com Callbacks para Monitorar Eventos
# ============================================================================

def exemplo_3_com_callbacks():
    """
    Conectar callbacks para reagir a eventos
    """
    from PyQt5.QtWidgets import QApplication
    from eeg_visual_task import EEGVisualTaskManager
    from datetime import datetime
    import sys
    
    app = QApplication(sys.argv)
    manager = EEGVisualTaskManager()
    
    # ===== Callbacks =====
    def quando_tarefa_inicia():
        print(f"[{datetime.now()}] ✓ Tarefa iniciada!")
    
    def quando_estímulo_apresentado(marcador, cor):
        print(f"[{datetime.now()}] Estímulo: {cor} ({marcador})")
    
    def quando_tarefa_termina():
        print(f"[{datetime.now()}] ✓ Tarefa finalizada!")
        
        # Mostrar resumo
        info = manager.get_session_info()
        print(f"\nResumo da Sessão:")
        print(f"  Paciente: {info['patient_id']}")
        print(f"  Estímulos: {info['stimuli_count']}")
        print(f"  Duração: {info['duration_seconds']:.1f}s")
        print(f"  Arquivo: {info['data_file']}")
    
    def quando_erro_ocorre(erro):
        print(f"[ERRO] {erro}")
    
    # ===== Conectar Callbacks =====
    manager.task_started.connect(quando_tarefa_inicia)
    manager.stimulus_presented.connect(quando_estímulo_apresentado)
    manager.task_finished.connect(quando_tarefa_termina)
    manager.error_occurred.connect(quando_erro_ocorre)
    
    # ===== Executar =====
    manager.initialize("PAC001", "João")
    manager.start_task()
    
    sys.exit(app.exec_())


# ============================================================================
# EXEMPLO 4: Integração com UDP Receiver (Dados EEG Reais)
# ============================================================================

def exemplo_4_com_udp_receiver():
    """
    Integrar com receptor UDP para dados EEG em tempo real
    """
    from PyQt5.QtWidgets import QApplication
    from eeg_visual_task import EEGVisualTaskManager
    from udp_receiver import UDPReceiver_BCI
    import sys
    
    app = QApplication(sys.argv)
    
    # ===== Setup do Receptor UDP =====
    receiver = UDPReceiver_BCI(host='localhost', port=12345)
    
    # ===== Setup da Tarefa =====
    manager = EEGVisualTaskManager()
    manager.initialize(
        patient_id="PAC001",
        patient_name="João Silva"
    )
    
    # ===== Callback para dados UDP =====
    def processar_dados_eeg(data):
        """
        Chamado quando dados EEG chegam via UDP
        
        Formato esperado:
        data = {
            "channels": [ch0, ch1, ..., ch15],
            ...
        }
        """
        if "channels" in data and len(data["channels"]) == 16:
            # Processar amostra de EEG
            manager.process_eeg_sample(data["channels"])
    
    # ===== Conectar Receptor =====
    receiver.set_callback(processar_dados_eeg)
    receiver.start()
    
    # ===== Iniciar Tarefa =====
    manager.start_task()
    
    # ===== Executar =====
    sys.exit(app.exec_())


# ============================================================================
# EXEMPLO 5: Simular Dados de EEG (Sem Hardware Real)
# ============================================================================

def exemplo_5_simular_eeg():
    """
    Simular dados de EEG para teste sem hardware
    """
    from PyQt5.QtWidgets import QApplication
    from PyQt5.QtCore import QTimer
    from eeg_visual_task import EEGVisualTaskManager
    import random
    import sys
    
    app = QApplication(sys.argv)
    
    # ===== Setup da Tarefa =====
    manager = EEGVisualTaskManager()
    manager.initialize("PAC001", "Teste Simulado")
    manager.start_task()
    
    # ===== Simular Dados de EEG (125 Hz) =====
    def enviar_amostra_eeg():
        """Simular amostra de EEG a cada 8ms"""
        # Gerar 16 canais aleatórios
        eeg_data = [random.randint(-500, 500) for _ in range(16)]
        
        # Processar (como se viesse do UDP)
        manager.process_eeg_sample(eeg_data)
    
    # ===== Timer para 125 Hz (8ms por amostra) =====
    timer = QTimer()
    timer.timeout.connect(enviar_amostra_eeg)
    timer.start(8)  # A cada 8ms
    
    print("Gerando dados EEG simulados a 125 Hz...")
    print("Arquivo será salvo em data/recordings/")
    
    sys.exit(app.exec_())


# ============================================================================
# EXEMPLO 6: Múltiplas Sessões do Mesmo Paciente
# ============================================================================

def exemplo_6_multiplas_sessoes():
    """
    Executar múltiplas sessões do mesmo paciente
    """
    from PyQt5.QtWidgets import QApplication
    from eeg_visual_task import EEGVisualTaskManager
    from PyQt5.QtCore import QTimer
    import sys
    
    app = QApplication(sys.argv)
    
    sessoes = [
        {"id": "PAC001", "nome": "João Silva", "tarefa": "baseline_v1"},
        {"id": "PAC001", "nome": "João Silva", "tarefa": "stim_v1"},
        {"id": "PAC001", "nome": "João Silva", "tarefa": "stim_v2"},
    ]
    
    indice_sessao = 0
    
    def iniciar_proxima_sessao():
        nonlocal indice_sessao
        
        if indice_sessao >= len(sessoes):
            print("✓ Todas as sessões completadas!")
            sys.exit(0)
        
        sessao = sessoes[indice_sessao]
        print(f"\n[{indice_sessao + 1}/{len(sessoes)}] Iniciando: {sessao['tarefa']}")
        
        manager = EEGVisualTaskManager()
        manager.initialize(
            patient_id=sessao['id'],
            patient_name=sessao['nome'],
            task_name=sessao['tarefa']
        )
        
        # Conectar ao final
        manager.task_finished.connect(on_sessao_finalizada)
        
        manager.start_task()
        indice_sessao += 1
    
    def on_sessao_finalizada():
        # Aguardar 2 segundos antes de próxima
        QTimer.singleShot(2000, iniciar_proxima_sessao)
    
    # Iniciar primeira sessão
    iniciar_proxima_sessao()
    
    sys.exit(app.exec_())


# ============================================================================
# EXEMPLO 7: Analisar Dados Salvos
# ============================================================================

def exemplo_7_analisar_dados():
    """
    Analisar arquivo CSV gerado após sessão
    """
    import pandas as pd
    import numpy as np
    import glob
    
    # ===== Encontrar último arquivo gerado =====
    arquivos = glob.glob("data/recordings/*/*.csv")
    if not arquivos:
        print("Nenhum arquivo encontrado")
        return
    
    arquivo = max(arquivos, key=lambda f: os.path.getmtime(f))
    print(f"Analisando: {arquivo}")
    
    # ===== Carregar CSV =====
    df = pd.read_csv(arquivo, skiprows=4)
    
    print(f"\nArquivo: {arquivo}")
    print(f"Shape: {df.shape}")
    print(f"Colunas: {list(df.columns)}")
    
    # ===== Análise de Marcadores =====
    print("\n=== MARCADORES ===")
    marcadores = df[df['Annotations'].notna()]['Annotations'].value_counts()
    print(marcadores)
    
    # ===== Estatísticas de EEG =====
    print("\n=== ESTATÍSTICAS DE EEG ===")
    canais_eeg = [f'EXG Channel {i}' for i in range(16)]
    eeg_data = df[canais_eeg].values
    
    print(f"Média: {np.mean(eeg_data):.2f}")
    print(f"Desvio Padrão: {np.std(eeg_data):.2f}")
    print(f"Min: {np.min(eeg_data)}")
    print(f"Max: {np.max(eeg_data)}")
    
    # ===== Extração de Épocas (janelas ao redor de estímulos) =====
    print("\n=== ÉPOCAS (1s após estímulo) ===")
    marcador_indices = df[df['Annotations'].notna()].index
    
    for marker_idx in marcador_indices[:3]:  # Primeiros 3 marcadores
        marker = df.loc[marker_idx, 'Annotations']
        
        # Janela: 125 amostras após marcador (1 segundo a 125 Hz)
        inicio = marker_idx
        fim = marker_idx + 125
        
        janela = eeg_data[inicio:fim]
        print(f"Marcador {marker} @ amostra {marker_idx}: shape {janela.shape}")


# ============================================================================
# EXEMPLO 8: Dados de Teste Manual
# ============================================================================

def exemplo_8_teste_manual():
    """
    Teste manual com logger apenas (sem visual)
    """
    from data_logger import OpenBCICSVLogger
    import random
    
    # ===== Criar Logger =====
    logger = OpenBCICSVLogger(
        patient_id="TEST001",
        task="manual_test",
        patient_name="Teste Manual"
    )
    
    print(f"Gravando em: {logger.get_full_path()}")
    
    # ===== Simular amostra de EEG com marcador =====
    logger.set_marker("T1")  # Definir marcador
    
    for i in range(250):  # 2 segundos a 125 Hz
        eeg_data = [random.randint(-500, 500) for _ in range(16)]
        logger.log_sample(eeg_data)
    
    logger.set_marker("Tz")  # Marcador de fim
    
    for i in range(100):
        eeg_data = [random.randint(-500, 500) for _ in range(16)]
        logger.log_sample(eeg_data)
    
    logger.close()
    
    print("✓ Teste concluído!")
    print(f"Arquivo salvo: {logger.get_full_path()}")


# ============================================================================
# COMO EXECUTAR OS EXEMPLOS
# ============================================================================

if __name__ == "__main__":
    import os
    import sys
    
    print("Exemplos de Uso - Sistema de Estímulo Visual com EEG")
    print("=" * 60)
    print("\nExemplos disponíveis:")
    print("1. Interface Gráfica (RECOMENDADO)")
    print("2. Programático Simples")
    print("3. Com Callbacks")
    print("4. Com UDP Receiver")
    print("5. Simular Dados EEG")
    print("6. Múltiplas Sessões")
    print("7. Analisar Dados")
    print("8. Teste Manual")
    
    escolha = input("\nEscolha um exemplo (1-8): ").strip()
    
    try:
        if escolha == "1":
            exemplo_1_interface_grafica()
        elif escolha == "2":
            exemplo_2_programatico_simples()
        elif escolha == "3":
            exemplo_3_com_callbacks()
        elif escolha == "4":
            exemplo_4_com_udp_receiver()
        elif escolha == "5":
            exemplo_5_simular_eeg()
        elif escolha == "6":
            exemplo_6_multiplas_sessoes()
        elif escolha == "7":
            exemplo_7_analisar_dados()
        elif escolha == "8":
            exemplo_8_teste_manual()
        else:
            print("Opção inválida")
    except KeyboardInterrupt:
        print("\nInterrompido pelo usuário")
    except Exception as e:
        print(f"Erro: {e}")
        import traceback
        traceback.print_exc()
