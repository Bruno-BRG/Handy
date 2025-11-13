"""
Diálogo para configuração e teste de conexão UDP com sistema de EEG
"""
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                           QLineEdit, QPushButton, QSpinBox, QGroupBox,
                           QMessageBox, QStatusBar, QFormLayout)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QColor


class UDPConnectionThread(QThread):
    """Thread para testar conexão UDP sem congelar UI"""
    connection_result = pyqtSignal(bool, str)  # (sucesso, mensagem)
    
    def __init__(self, host: str, port: int, timeout: int = 5):
        super().__init__()
        self.host = host
        self.port = port
        self.timeout = timeout
    
    def run(self):
        """Executa o teste de conexão"""
        try:
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(self.timeout)
            
            # Tentar escutar na porta (simula servidor pronto)
            sock.bind((self.host, self.port))
            sock.close()
            
            self.connection_result.emit(True, f"✓ Porta {self.port} disponível e pronta para receber dados")
        except socket.error as e:
            self.connection_result.emit(False, f"✗ Erro: {str(e)}")
        except Exception as e:
            self.connection_result.emit(False, f"✗ Erro inesperado: {str(e)}")


class UDPConnectionDialog(QDialog):
    """Diálogo para configurar conexão UDP"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configurar Conexão UDP - EEG")
        self.setGeometry(100, 100, 500, 300)
        self.connection_thread = None
        self.udp_host = 'localhost'
        self.udp_port = 12345
        
        self._create_ui()
    
    def _create_ui(self):
        """Cria a interface do diálogo"""
        main_layout = QVBoxLayout()
        
        # ===== Título =====
        title = QLabel("Conexão UDP para Sistema de EEG")
        title.setFont(QFont("Arial", 12, QFont.Bold))
        main_layout.addWidget(title)
        
        # ===== Grupo de Configuração =====
        config_group = QGroupBox("Configurações de Conexão")
        config_layout = QFormLayout()
        
        # Host
        self.host_input = QLineEdit()
        self.host_input.setText(self.udp_host)
        self.host_input.setPlaceholderText("localhost ou IP do servidor")
        config_layout.addRow("Host/IP:", self.host_input)
        
        # Porta
        self.port_spinbox = QSpinBox()
        self.port_spinbox.setMinimum(1024)
        self.port_spinbox.setMaximum(65535)
        self.port_spinbox.setValue(self.udp_port)
        config_layout.addRow("Porta UDP:", self.port_spinbox)
        
        config_group.setLayout(config_layout)
        main_layout.addWidget(config_group)
        
        # ===== Grupo de Status =====
        status_group = QGroupBox("Status da Conexão")
        status_layout = QVBoxLayout()
        
        self.status_label = QLabel("Desconectado")
        self.status_label.setStyleSheet("color: gray;")
        self.status_label.setFont(QFont("Arial", 10))
        status_layout.addWidget(self.status_label)
        
        status_group.setLayout(status_layout)
        main_layout.addWidget(status_group)
        
        # ===== Botões =====
        button_layout = QHBoxLayout()
        
        self.test_button = QPushButton("Testar Conexão")
        self.test_button.setStyleSheet("background-color: #FF9800; color: white;")
        self.test_button.clicked.connect(self._test_connection)
        button_layout.addWidget(self.test_button)
        
        self.connect_button = QPushButton("Conectar")
        self.connect_button.setStyleSheet("background-color: #4CAF50; color: white;")
        self.connect_button.clicked.connect(self._on_connect)
        button_layout.addWidget(self.connect_button)
        
        self.cancel_button = QPushButton("Cancelar")
        self.cancel_button.setStyleSheet("background-color: #f44336; color: white;")
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_button)
        
        main_layout.addLayout(button_layout)
        
        self.setLayout(main_layout)
    
    def _test_connection(self):
        """Testa a conexão UDP"""
        host = self.host_input.text().strip()
        port = self.port_spinbox.value()
        
        if not host:
            QMessageBox.warning(self, "Erro", "Digite um host/IP válido!")
            return
        
        self.test_button.setEnabled(False)
        self.status_label.setText("Testando conexão...")
        self.status_label.setStyleSheet("color: orange;")
        
        # Executar teste em thread separada
        self.connection_thread = UDPConnectionThread(host, port, timeout=3)
        self.connection_thread.connection_result.connect(self._on_connection_result)
        self.connection_thread.start()
    
    def _on_connection_result(self, success: bool, message: str):
        """Callback com resultado do teste de conexão"""
        self.test_button.setEnabled(True)
        
        if success:
            self.status_label.setText(message)
            self.status_label.setStyleSheet("color: green;")
        else:
            self.status_label.setText(message)
            self.status_label.setStyleSheet("color: red;")
    
    def _on_connect(self):
        """Confirma a conexão"""
        self.udp_host = self.host_input.text().strip()
        self.udp_port = self.port_spinbox.value()
        
        if not self.udp_host:
            QMessageBox.warning(self, "Erro", "Digite um host/IP válido!")
            return
        
        self.accept()
    
    def get_connection_params(self) -> dict:
        """Retorna os parâmetros de conexão configurados"""
        return {
            'host': self.udp_host,
            'port': self.udp_port
        }
