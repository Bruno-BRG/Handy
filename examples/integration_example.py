"""
Exemplo de Integração do Validador na Janela Principal
Mostra como integrar o painel de monitoramento de fluxo
"""

from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                           QTabWidget, QLabel, QPushButton)
from PyQt5.QtCore import Qt, QTimer, QSize
from PyQt5.QtGui import QKeySequence
import sys
import os

# Adicionar src ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from ui.flow_monitor import FlowMonitoringPanel


class IntegratedMainWindow(QMainWindow):
    """
    Janela principal com integração do validador de fluxo
    Exemplo de como integrar o painel de monitoramento
    """
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sistema EEG com Validador de Fluxo")
        self.setGeometry(100, 100, 1200, 800)
        
        # Criar widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal com abas
        main_layout = QVBoxLayout()
        
        # Criar abas
        tabs = QTabWidget()
        
        # Aba 1: Controle de Tarefa (placeholder)
        task_tab = QWidget()
        task_layout = QVBoxLayout()
        task_layout.addWidget(QLabel("Controle de Tarefa - Implementar aqui"))
        task_tab.setLayout(task_layout)
        tabs.addTab(task_tab, "Controle da Tarefa")
        
        # Aba 2: Monitoramento de Fluxo (validador)
        self.flow_monitor = FlowMonitoringPanel(self)
        tabs.addTab(self.flow_monitor, "🔍 Validador de Fluxo")
        
        # Aba 3: Configurações (placeholder)
        config_tab = QWidget()
        config_layout = QVBoxLayout()
        config_layout.addWidget(QLabel("Configurações - Implementar aqui"))
        config_tab.setLayout(config_layout)
        tabs.addTab(config_tab, "Configurações")
        
        main_layout.addWidget(tabs)
        
        # Status bar
        self.statusBar().showMessage("Sistema iniciado. Use Tab 'Validador de Fluxo' para monitorar.")
        
        central_widget.setLayout(main_layout)
        
        # Conectar eventos de teste
        self._setup_test_connections()
    
    def _setup_test_connections(self):
        """Configura conexões para testes"""
        # Simular dados EEG periodicamente
        self.eeg_timer = QTimer()
        self.eeg_timer.timeout.connect(self._simulate_eeg)
        
        # Registrar pressionamento de espaço
        self.setFocus()
    
    def _simulate_eeg(self):
        """Simula recebimento de dados EEG"""
        import numpy as np
        
        # Simular amostra EEG
        eeg_data = np.random.randn(16)
        filtered_data = eeg_data * 0.9
        
        # Enviar para monitor
        self.flow_monitor.feed_eeg_data(eeg_data)
        self.flow_monitor.feed_filtered_data(eeg_data, filtered_data)
    
    def keyPressEvent(self, event):
        """Trata pressionamento de teclas"""
        if event.key() == Qt.Key_Space and not event.isAutoRepeat():
            self.flow_monitor.feed_spacebar_marker("Tz")
            self.statusBar().showMessage("Marcador 'Tz' registrado via ESPAÇO")
        else:
            super().keyPressEvent(event)


def main():
    """Função principal"""
    app = __import__('PyQt5.QtWidgets', fromlist=['QApplication']).QApplication(sys.argv)
    
    # Criar janela
    window = IntegratedMainWindow()
    window.show()
    
    # Iniciar simulação de EEG
    window.eeg_timer.start(50)  # A cada 50ms
    
    # Iniciar monitoramento automaticamente
    window.flow_monitor.start_monitoring()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
