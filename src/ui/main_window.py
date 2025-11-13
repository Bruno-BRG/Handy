"""
Interface gráfica para controlar a tarefa de estímulo visual com EEG
Permite iniciar/parar tarefas, gerenciar pacientes e visualizar dados
"""
from datetime import datetime
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                           QLabel, QPushButton, QLineEdit, QSpinBox,
                           QGroupBox, QFormLayout, QMessageBox, QStatusBar,
                           QTabWidget, QTableWidget, QTableWidgetItem,
                           QComboBox, QDialog, QDialogButtonBox)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QFont, QColor
import sys

from .dialogs import TaskControlDialog
from .udp_connection_dialog import UDPConnectionDialog


class TaskControlWindow(QMainWindow):
    """Janela principal de controle da tarefa"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Controle de Tarefa Visual - EEG")
        self.setGeometry(100, 100, 900, 650)
        
        # Estado
        self.task_manager = None
        self.is_task_running = False
        self.session_timer = QTimer()
        self.session_timer.timeout.connect(self._update_session_time)
        self.session_start_time = None
        
        # Estado UDP
        self.udp_connected = False
        self.udp_host = 'localhost'
        self.udp_port = 12345
        self.udp_receiver = None  # Receptor UDP
        
        # Criar UI
        self._create_ui()
        
        # Conectar eventos
        self.start_button.clicked.connect(self._on_start_task)
        self.stop_button.clicked.connect(self._on_stop_task)
        self.new_task_button.clicked.connect(self._on_new_task)
        self.udp_button.clicked.connect(self._on_udp_connect)
        
    def _create_ui(self):
        """Cria a interface gráfica"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout()
        
        # ===== Seção de Controle =====
        control_group = QGroupBox("Controle da Tarefa")
        control_layout = QFormLayout()
        
        # Info do paciente
        patient_layout = QHBoxLayout()
        self.patient_id_label = QLabel("Nenhum paciente")
        self.patient_id_label.setFont(QFont("Arial", 11, QFont.Bold))
        patient_layout.addWidget(QLabel("Paciente:"))
        patient_layout.addWidget(self.patient_id_label)
        patient_layout.addStretch()
        control_layout.addRow(patient_layout)
        
        # Status
        status_layout = QHBoxLayout()
        self.status_label = QLabel("Inativo")
        self.status_label.setStyleSheet("color: gray;")
        status_layout.addWidget(QLabel("Status:"))
        status_layout.addWidget(self.status_label)
        status_layout.addStretch()
        control_layout.addRow(status_layout)
        
        # Tempo decorrido
        time_layout = QHBoxLayout()
        self.time_label = QLabel("00:00")
        self.time_label.setFont(QFont("Courier", 12, QFont.Bold))
        time_layout.addWidget(QLabel("Tempo:"))
        time_layout.addWidget(self.time_label)
        time_layout.addStretch()
        control_layout.addRow(time_layout)
        
        control_group.setLayout(control_layout)
        main_layout.addWidget(control_group)
        
        # ===== Seção UDP =====
        udp_group = QGroupBox("Conexão UDP - EEG")
        udp_layout = QHBoxLayout()
        
        self.udp_status_label = QLabel("◯ Desconectado")
        self.udp_status_label.setStyleSheet("color: red;")
        self.udp_status_label.setFont(QFont("Arial", 10, QFont.Bold))
        udp_layout.addWidget(self.udp_status_label)
        
        self.udp_info_label = QLabel("localhost:12345")
        self.udp_info_label.setStyleSheet("color: gray;")
        udp_layout.addWidget(self.udp_info_label)
        udp_layout.addStretch()
        
        self.udp_button = QPushButton("Conectar UDP")
        self.udp_button.setStyleSheet("background-color: #FF9800; color: white;")
        udp_layout.addWidget(self.udp_button)
        
        udp_group.setLayout(udp_layout)
        main_layout.addWidget(udp_group)
        
        # ===== Seção de Botões =====
        button_layout = QHBoxLayout()
        
        self.new_task_button = QPushButton("Nova Tarefa")
        self.new_task_button.setStyleSheet("background-color: #4CAF50; color: white;")
        button_layout.addWidget(self.new_task_button)
        
        self.start_button = QPushButton("Iniciar Estímulos")
        self.start_button.setStyleSheet("background-color: #2196F3; color: white;")
        self.start_button.setEnabled(False)
        button_layout.addWidget(self.start_button)
        
        self.stop_button = QPushButton("Parar Tarefa")
        self.stop_button.setStyleSheet("background-color: #f44336; color: white;")
        self.stop_button.setEnabled(False)
        button_layout.addWidget(self.stop_button)
        
        main_layout.addLayout(button_layout)
        
        # ===== Seção de Informações =====
        info_group = QGroupBox("Informações da Sessão")
        info_layout = QVBoxLayout()
        
        self.info_text = QLabel(
            "Nenhuma sessão em andamento\n\n"
            "Passos:\n"
            "1. Conecte ao sistema UDP (botão acima)\n"
            "2. Clique em 'Nova Tarefa' para criar uma nova sessão\n"
            "3. Clique em 'Iniciar Estímulos' para começar\n"
            "4. Durante a tarefa:\n"
            "   - Estímulos aparecem em quadrantes aleatórios\n"
            "   - Cada cor gera um marcador (T1-T5)\n"
            "   - Pressione ESPAÇO para finalizar (Tz)\n"
            "   - Pressione ESC para cancelar\n"
            "5. Dados são salvos automaticamente"
        )
        self.info_text.setStyleSheet("background-color: #f5f5f5; padding: 10px;")
        info_layout.addWidget(self.info_text)
        
        info_group.setLayout(info_layout)
        main_layout.addWidget(info_group)
        
        central_widget.setLayout(main_layout)
        
        # Status bar
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.statusBar.showMessage("Pronto")
    
    def _on_new_task(self):
        """Cria uma nova tarefa"""
        dialog = TaskControlDialog(self)
        
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            
            if not data['patient_id'] or not data['patient_name']:
                QMessageBox.warning(self, "Erro", "Preencha todos os campos!")
                return
            
            try:
                # Importação local para evitar circular import
                from core.task_manager import EEGVisualTaskManager
                
                # Criar gerenciador de tarefa com configurações UDP
                self.task_manager = EEGVisualTaskManager(
                    use_udp_receiver=self.udp_connected,
                    udp_host=self.udp_host,
                    udp_port=self.udp_port,
                    udp_receiver_instance=self.udp_receiver if self.udp_connected else None
                )
                self.task_manager.initialize(
                    patient_id=data['patient_id'],
                    patient_name=data['patient_name'],
                    task_name=data['task_name']
                )
                
                # Conectar sinais
                self.task_manager.task_started.connect(self._on_task_started)
                self.task_manager.task_finished.connect(self._on_task_finished)
                self.task_manager.stimulus_presented.connect(self._on_stimulus_presented)
                self.task_manager.error_occurred.connect(self._on_error)
                
                # Atualizar UI
                self.patient_id_label.setText(f"{data['patient_id']} - {data['patient_name']}")
                self.start_button.setEnabled(True)
                self.stop_button.setEnabled(False)
                self.status_label.setText("Pronto")
                self.status_label.setStyleSheet("color: green;")
                
                info_msg = (
                    f"Tarefa criada para {data['patient_id']}\n"
                    f"Pressione 'Iniciar Estímulos' para começar\n\n"
                    f"Durante a tarefa:\n"
                    f"- ESPAÇO: finalizar com marcador Tz\n"
                    f"- ESC: cancelar tarefa"
                )
                self.info_text.setText(info_msg)
                
                self.statusBar.showMessage(f"Tarefa criada para {data['patient_id']}")
                
            except Exception as e:
                QMessageBox.critical(self, "Erro", f"Erro ao criar tarefa:\n{str(e)}")
    
    def _on_start_task(self):
        """Inicia a tarefa"""
        if not self.task_manager:
            QMessageBox.warning(self, "Erro", "Crie uma tarefa primeiro!")
            return
        
        try:
            self.is_task_running = True
            self.session_start_time = datetime.now()
            self.session_timer.start(1000)  # Atualizar a cada segundo
            
            self.start_button.setEnabled(False)
            self.new_task_button.setEnabled(False)
            self.stop_button.setEnabled(True)
            
            self.status_label.setText("Em execução")
            self.status_label.setStyleSheet("color: blue;")
            
            self.statusBar.showMessage("Tarefa em execução...")
            
            # Iniciar tarefa
            if self.task_manager.start_task():
                info_msg = (
                    "Tarefa iniciada!\n\n"
                    "Estímulos visuais estão sendo apresentados.\n"
                    "Sinais de EEG estão sendo gravados.\n\n"
                    "Controles:\n"
                    "- ESPAÇO: finalizar com marcador Tz\n"
                    "- ESC: cancelar\n\n"
                    "Tempo limite: 60 segundos"
                )
                self.info_text.setText(info_msg)
            
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao iniciar tarefa:\n{str(e)}")
            self.is_task_running = False
            self.session_timer.stop()
    
    def _on_stop_task(self):
        """Para a tarefa"""
        if self.task_manager:
            self.task_manager.stop_task()
    
    def _on_task_started(self):
        """Callback quando tarefa inicia"""
        pass
    
    def _on_task_finished(self):
        """Callback quando tarefa termina"""
        self.is_task_running = False
        self.session_timer.stop()
        
        self.start_button.setEnabled(False)
        self.new_task_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        
        self.status_label.setText("Finalizado")
        self.status_label.setStyleSheet("color: orange;")
        
        if self.task_manager:
            info = self.task_manager.get_session_info()
            info_msg = (
                f"Tarefa finalizada!\n\n"
                f"Estímulos: {info.get('stimuli_count', 0)}\n"
                f"Duração: {info.get('duration_seconds', 0):.1f}s\n\n"
                f"Arquivo salvo em:\n"
                f"{info.get('data_file', 'N/A')}"
            )
            self.info_text.setText(info_msg)
        
        self.statusBar.showMessage("Tarefa finalizada")
        QMessageBox.information(self, "Sucesso", "Tarefa finalizada com sucesso!")
    
    def _on_stimulus_presented(self, marker: str, color_name: str):
        """Callback quando estímulo é apresentado"""
        self.statusBar.showMessage(f"Estímulo: {color_name} ({marker})")
    
    def _on_error(self, error_msg: str):
        """Callback quando erro ocorre"""
        QMessageBox.critical(self, "Erro", error_msg)
        self.is_task_running = False
        self.session_timer.stop()
    
    def _update_session_time(self):
        """Atualiza o tempo da sessão"""
        if self.session_start_time:
            elapsed = (datetime.now() - self.session_start_time).total_seconds()
            minutes = int(elapsed) // 60
            seconds = int(elapsed) % 60
            self.time_label.setText(f"{minutes:02d}:{seconds:02d}")
    
    def _on_udp_connect(self):
        """Abre diálogo de conexão UDP"""
        dialog = UDPConnectionDialog(self)
        
        if dialog.exec_() == QDialog.Accepted:
            params = dialog.get_connection_params()
            self.udp_host = params['host']
            self.udp_port = params['port']
            
            try:
                # Importação local para evitar circular import
                from acquisition.udp_receiver import UDPReceiver_BCI
                
                # Criar receptor UDP
                self.udp_receiver = UDPReceiver_BCI(host=self.udp_host, port=self.udp_port)
                self.udp_receiver.start()
                
                self.udp_connected = True
                self.udp_status_label.setText(f"● Conectado")
                self.udp_status_label.setStyleSheet("color: green;")
                self.udp_info_label.setText(f"{self.udp_host}:{self.udp_port}")
                self.udp_button.setText("Desconectar UDP")
                
                self.statusBar.showMessage(f"Conectado ao sistema UDP em {self.udp_host}:{self.udp_port}")
                QMessageBox.information(self, "Sucesso", f"Conectado ao sistema UDP!\nHost: {self.udp_host}\nPorta: {self.udp_port}")
                
            except Exception as e:
                self.udp_connected = False
                QMessageBox.critical(self, "Erro", f"Erro ao conectar ao UDP:\n{str(e)}")
                self.statusBar.showMessage(f"Erro ao conectar ao UDP")
        else:
            # Se deseja desconectar
            if self.udp_connected:
                try:
                    if hasattr(self, 'udp_receiver'):
                        self.udp_receiver.stop()
                    self.udp_connected = False
                    self.udp_status_label.setText("◯ Desconectado")
                    self.udp_status_label.setStyleSheet("color: red;")
                    self.udp_button.setText("Conectar UDP")
                    self.statusBar.showMessage("Desconectado do sistema UDP")
                except Exception as e:
                    QMessageBox.warning(self, "Aviso", f"Erro ao desconectar:\n{str(e)}")


def main():
    app = QApplication(sys.argv)
    window = TaskControlWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
