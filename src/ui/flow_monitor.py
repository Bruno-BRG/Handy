"""
Integração do Validador de Fluxo com a Interface Principal
Adiciona um painel de monitoramento de fluxo na janela principal
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                           QGroupBox, QLabel, QPushButton, QTextEdit,
                           QProgressBar, QTabWidget, QTableWidget, 
                           QTableWidgetItem)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QThread, QObject
from PyQt5.QtGui import QFont, QColor, QTextCursor
import numpy as np
from datetime import datetime
import logging

from core.flow_validator import EEGFlowValidator

logger = logging.getLogger(__name__)


class FlowValidatorWorker(QObject):
    """Worker thread para validação de fluxo"""
    
    validation_updated = pyqtSignal(dict)
    error_detected = pyqtSignal(str)
    
    def __init__(self, validator: EEGFlowValidator):
        super().__init__()
        self.validator = validator
        self.is_running = False
    
    def run(self):
        """Executa validação contínua"""
        self.is_running = True
        while self.is_running:
            # Emitir estatísticas
            stats = {
                'samples_received': self.validator.stats['samples_received'],
                'samples_filtered': self.validator.stats['samples_filtered'],
                'markers_applied': self.validator.stats['markers_applied'],
                'errors': self.validator.stats['errors'],
                'warnings': self.validator.stats['warnings']
            }
            self.validation_updated.emit(stats)
    
    def stop(self):
        """Para a validação"""
        self.is_running = False


class FlowMonitoringPanel(QWidget):
    """
    Painel de monitoramento de fluxo para integrar na janela principal
    Exibe estado da validação em tempo real
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.validator = EEGFlowValidator()
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self._update_display)
        
        self._create_ui()
    
    def _create_ui(self):
        """Cria a interface do painel"""
        layout = QVBoxLayout()
        
        # ===== Grupo de Status em Tempo Real =====
        status_group = QGroupBox("🔍 Monitoramento de Fluxo EEG")
        status_layout = QVBoxLayout()
        
        # Status do EEG
        eeg_layout = QHBoxLayout()
        self.eeg_label = QLabel("📶 EEG:")
        self.eeg_status = QLabel("Aguardando...")
        self.eeg_status.setStyleSheet("color: gray;")
        eeg_layout.addWidget(self.eeg_label)
        eeg_layout.addWidget(self.eeg_status)
        eeg_layout.addStretch()
        status_layout.addLayout(eeg_layout)
        
        # Status do Filtro
        filter_layout = QHBoxLayout()
        self.filter_label = QLabel("🔧 Filtro:")
        self.filter_status = QLabel("Aguardando...")
        self.filter_status.setStyleSheet("color: gray;")
        filter_layout.addWidget(self.filter_label)
        filter_layout.addWidget(self.filter_status)
        filter_layout.addStretch()
        status_layout.addLayout(filter_layout)
        
        # Status dos Marcadores
        marker_layout = QHBoxLayout()
        self.marker_label = QLabel("🎯 Marcadores:")
        self.marker_status = QLabel("Aguardando...")
        self.marker_status.setStyleSheet("color: gray;")
        marker_layout.addWidget(self.marker_label)
        marker_layout.addWidget(self.marker_status)
        marker_layout.addStretch()
        status_layout.addLayout(marker_layout)
        
        # Status de Sincronização
        sync_layout = QHBoxLayout()
        self.sync_label = QLabel("⏱️  Sincronização:")
        self.sync_status = QLabel("Aguardando...")
        self.sync_status.setStyleSheet("color: gray;")
        sync_layout.addWidget(self.sync_label)
        sync_layout.addWidget(self.sync_status)
        sync_layout.addStretch()
        status_layout.addLayout(sync_layout)
        
        status_group.setLayout(status_layout)
        layout.addWidget(status_group)
        
        # ===== Grupo de Estatísticas =====
        stats_group = QGroupBox("📊 Estatísticas")
        stats_layout = QHBoxLayout()
        
        # Amostras recebidas
        self.samples_label = QLabel("Amostras EEG: 0")
        self.samples_label.setFont(QFont("Courier", 9))
        stats_layout.addWidget(self.samples_label)
        
        # Amostras filtradas
        self.filtered_label = QLabel("Filtradas: 0")
        self.filtered_label.setFont(QFont("Courier", 9))
        stats_layout.addWidget(self.filtered_label)
        
        # Marcadores aplicados
        self.markers_count_label = QLabel("Marcadores: 0")
        self.markers_count_label.setFont(QFont("Courier", 9))
        stats_layout.addWidget(self.markers_count_label)
        
        # Erros detectados
        self.errors_label = QLabel("Erros: 0")
        self.errors_label.setFont(QFont("Courier", 9))
        self.errors_label.setStyleSheet("color: red;")
        stats_layout.addWidget(self.errors_label)
        
        stats_layout.addStretch()
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)
        
        # ===== Abas de Detalhes =====
        tabs = QTabWidget()
        
        # Aba 1: Log de Checkpoints
        self.checkpoint_text = QTextEdit()
        self.checkpoint_text.setReadOnly(True)
        self.checkpoint_text.setMaximumHeight(150)
        tabs.addTab(self.checkpoint_text, "Checkpoints")
        
        # Aba 2: Dados EEG
        self.eeg_data_text = QTextEdit()
        self.eeg_data_text.setReadOnly(True)
        self.eeg_data_text.setMaximumHeight(150)
        tabs.addTab(self.eeg_data_text, "Dados EEG")
        
        # Aba 3: Marcadores
        self.markers_text = QTextEdit()
        self.markers_text.setReadOnly(True)
        self.markers_text.setMaximumHeight(150)
        tabs.addTab(self.markers_text, "Marcadores Aplicados")
        
        layout.addWidget(tabs)
        
        # ===== Botões de Controle =====
        button_layout = QHBoxLayout()
        
        self.start_button = QPushButton("Iniciar Monitoramento")
        self.start_button.setStyleSheet("background-color: #4CAF50; color: white;")
        self.start_button.clicked.connect(self.start_monitoring)
        button_layout.addWidget(self.start_button)
        
        self.stop_button = QPushButton("Parar Monitoramento")
        self.stop_button.setStyleSheet("background-color: #f44336; color: white;")
        self.stop_button.setEnabled(False)
        self.stop_button.clicked.connect(self.stop_monitoring)
        button_layout.addWidget(self.stop_button)
        
        self.export_button = QPushButton("Exportar Relatório")
        self.export_button.setStyleSheet("background-color: #2196F3; color: white;")
        self.export_button.clicked.connect(self._export_report)
        button_layout.addWidget(self.export_button)
        
        self.clear_button = QPushButton("Limpar")
        self.clear_button.clicked.connect(self._clear_logs)
        button_layout.addWidget(self.clear_button)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def start_monitoring(self):
        """Inicia o monitoramento"""
        self.validator.start_validation()
        self.update_timer.start(500)  # Atualizar a cada 500ms
        
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        
        self._log_checkpoint("Monitoramento iniciado")
    
    def stop_monitoring(self):
        """Para o monitoramento"""
        self.validator.stop_validation()
        self.update_timer.stop()
        
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        
        self._log_checkpoint("Monitoramento parado")
    
    def feed_eeg_data(self, eeg_data: np.ndarray):
        """
        Alimenta dados EEG para validação
        
        Args:
            eeg_data: Array com dados EEG
        """
        self.validator.check_eeg_reception(eeg_data)
    
    def feed_filtered_data(self, original: np.ndarray, filtered: np.ndarray, 
                          filter_type: str = "Butterworth"):
        """
        Alimenta dados filtrados para validação
        
        Args:
            original: Dados originais
            filtered: Dados filtrados
            filter_type: Tipo de filtro
        """
        self.validator.check_filter_application(original, filtered, filter_type)
    
    def feed_spacebar_marker(self, marker: str = "Tz"):
        """
        Registra pressionamento de espaço
        
        Args:
            marker: Código do marcador
        """
        self.validator.check_marker_application(marker, marker_type="SPACEBAR")
        self._log_checkpoint(f"[ESPAÇO] Marcador '{marker}' registrado")
    
    def feed_automatic_marker(self, marker: str):
        """
        Registra marcador automático (gerado pelo sistema)
        
        Args:
            marker: Código do marcador
        """
        self.validator.check_marker_application(marker, marker_type="AUTOMATIC")
    
    def _update_display(self):
        """Atualiza a exibição com dados atualizados"""
        # Atualizar estatísticas
        self.samples_label.setText(f"Amostras EEG: {self.validator.stats['samples_received']}")
        self.filtered_label.setText(f"Filtradas: {self.validator.stats['samples_filtered']}")
        self.markers_count_label.setText(f"Marcadores: {self.validator.stats['markers_applied']}")
        self.errors_label.setText(f"Erros: {self.validator.stats['errors']}")
        
        # Atualizar status
        if self.validator.stats['samples_received'] > 0:
            self.eeg_status.setText("✅ Recebendo dados")
            self.eeg_status.setStyleSheet("color: green;")
        
        if self.validator.stats['samples_filtered'] > 0:
            self.filter_status.setText("✅ Filtrando corretamente")
            self.filter_status.setStyleSheet("color: green;")
        
        if self.validator.stats['markers_applied'] > 0:
            self.marker_status.setText("✅ Marcadores aplicados")
            self.marker_status.setStyleSheet("color: green;")
        
        # Atualizar dados EEG
        if self.validator.eeg_data_buffer:
            latest = self.validator.eeg_data_buffer[-1]
            self.eeg_data_text.setText(
                f"Timestamp: {latest['timestamp'].strftime('%H:%M:%S.%f')[:-3]}\n"
                f"Shape: {latest['shape']}\n"
                f"Voltage Mean: {latest['mean']:.3f} mV\n"
                f"Voltage Max: {latest['max']:.3f} mV"
            )
        
        # Atualizar marcadores
        if self.validator.markers_applied:
            markers_str = ""
            for m in self.validator.markers_applied[-10:]:  # Últimos 10
                time_str = m['timestamp'].strftime('%H:%M:%S')
                markers_str += f"[{time_str}] {m['marker']} ({m['type']})\n"
            self.markers_text.setText(markers_str)
    
    def _log_checkpoint(self, message: str):
        """Adiciona mensagem ao log de checkpoints"""
        timestamp = datetime.now().strftime('%H:%M:%S.%f')[:-3]
        self.checkpoint_text.append(f"[{timestamp}] {message}")
        
        # Manter scroll no final
        cursor = self.checkpoint_text.textCursor()
        cursor.movePosition(QTextCursor.End)
        self.checkpoint_text.setTextCursor(cursor)
    
    def _export_report(self):
        """Exporta o relatório de validação"""
        filename = self.validator.export_report()
        self._log_checkpoint(f"📁 Relatório exportado: {filename}")
    
    def _clear_logs(self):
        """Limpa os logs"""
        self.checkpoint_text.clear()
        self.eeg_data_text.clear()
        self.markers_text.clear()
        self._log_checkpoint("Logs limpos")
    
    def get_validation_report(self) -> str:
        """Retorna o relatório de validação"""
        return self.validator.generate_report()


# Exemplo de uso em main_window.py:
"""
from core.flow_monitor import FlowMonitoringPanel

class TaskControlWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        # ... código existente ...
        
        # Adicionar painel de monitoramento
        self.flow_monitor = FlowMonitoringPanel(self)
        self.main_layout.addWidget(self.flow_monitor)
        
    def on_eeg_data_received(self, eeg_data):
        # Alimentar dados para validação
        self.flow_monitor.feed_eeg_data(eeg_data)
        
    def on_spacebar_pressed(self):
        # Registrar pressionamento de espaço
        self.flow_monitor.feed_spacebar_marker("Tz")
"""
