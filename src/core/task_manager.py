"""
Integração completa da tarefa de estímulo visual com gravação de EEG
Gerencia a apresentação de estímulos e sincronização com marcadores
"""
from typing import Optional
import logging
from datetime import datetime
import os

from PyQt5.QtCore import QObject, pyqtSignal

from ui.stimulus_display import VisualStimulusController
from acquisition.data_logger import OpenBCICSVLogger
from acquisition.udp_converter import RealTimeUDPConverter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EEGVisualTaskManager(QObject):
    """
    Gerenciador integrado de tarefa visual com gravação de EEG
    
    Fluxo:
    1. Usuário inicia a tarefa
    2. Sistema começa a gravar EEG e apresentar estímulos
    3. Cada estímulo visual gera um marcador (T1-T5 para cores)
    4. Usuário pressiona ESPAÇO para gerar marcador Tz (fim)
    5. Sistema salva arquivo com dados e marcadores sincronizados
    """
    
    # Sinais
    task_started = pyqtSignal()
    task_finished = pyqtSignal()
    stimulus_presented = pyqtSignal(str, str)  # marker, color_name
    error_occurred = pyqtSignal(str)
    
    def __init__(self, parent=None, use_udp_receiver: bool = True, udp_host: str = 'localhost', udp_port: int = 12345, udp_receiver_instance=None):
        super().__init__(parent)
        
        self.patient_id = None
        self.patient_name = None
        self.eeg_logger = None
        self.stimulus_controller = None
        self.is_recording = False
        self.udp_converter = None
        self.use_udp_receiver = use_udp_receiver
        self.udp_host = udp_host
        self.udp_port = udp_port
        self.base_path = "data/recordings"  # Padrão
        self.udp_receiver_instance = udp_receiver_instance  # Receptor já existente
        
    def initialize(self, patient_id: str, patient_name: str = "Unknown", 
                   task_name: str = "visual_stimulus", base_path: str = "data/recordings"):
        """
        Inicializa o gerenciador
        
        Args:
            patient_id: ID do paciente
            patient_name: Nome do paciente
            task_name: Nome da tarefa (padrão: visual_stimulus)
            base_path: Caminho base para salvar dados
        """
        self.patient_id = patient_id
        self.patient_name = patient_name
        self.base_path = base_path
        
        try:
            # Se usar UDP receiver, usar conversor em tempo real
            if self.use_udp_receiver:
                logger.info(f"Inicializando com UDP receiver ({self.udp_host}:{self.udp_port})")
                
                # Criar diretório para o paciente se não existir
                patient_dir = os.path.join(base_path, patient_id)
                os.makedirs(patient_dir, exist_ok=True)
                
                # Gerar nome do arquivo CSV com timestamp
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                csv_filename = f"{task_name}_{timestamp}.csv"
                csv_filepath = os.path.join(patient_dir, csv_filename)
                
                # Criar conversor UDP que recebe dados e salva em CSV
                self.udp_converter = RealTimeUDPConverter(
                    csv_filepath=csv_filepath,
                    host=self.udp_host,
                    port=self.udp_port,
                    udp_receiver=self.udp_receiver_instance  # Passar receiver existente
                )
                
                # Iniciar recepção UDP
                self.udp_converter.start_converting()
                logger.info(f"✓ UDP converter iniciado em {self.udp_host}:{self.udp_port}")
                logger.info(f"✓ Dados serão salvos em: {self.udp_converter.csv_filepath}")
                
            else:
                # Usar logger CSV tradicional (sem UDP)
                logger.info("Inicializando com logger CSV local (sem UDP)")
                self.eeg_logger = OpenBCICSVLogger(
                    patient_id=patient_id,
                    task=task_name,
                    patient_name=patient_name,
                    base_path=base_path
                )
            
            # Criar controlador de estímulo visual (1 minuto = 60 segundos)
            self.stimulus_controller = VisualStimulusController(
                eeg_logger=self.eeg_logger,
                duration_seconds=60
            )
            
            logger.info(f"Tarefa inicializada para {patient_id} ({patient_name})")
            
        except Exception as e:
            logger.error(f"Erro ao inicializar tarefa: {e}")
            self.error_occurred.emit(f"Erro ao inicializar: {str(e)}")
    
    def start_task(self):
        """Inicia a tarefa (grava EEG + apresenta estímulos)"""
        if not self.stimulus_controller:
            error_msg = "Tarefa não foi inicializada. Use initialize() primeiro."
            logger.error(error_msg)
            self.error_occurred.emit(error_msg)
            return False
        
        # Verificar se tem pelo menos um logger (UDP ou CSV)
        if not self.udp_converter and not self.eeg_logger:
            error_msg = "Nenhuma origem de dados EEG configurada (UDP ou CSV)."
            logger.error(error_msg)
            self.error_occurred.emit(error_msg)
            return False
        
        try:
            self.is_recording = True
            logger.info("Iniciando tarefa visual com EEG...")
            
            # Conectar sinais do controlador de estímulo
            self.stimulus_controller.window.stimulus_appeared.connect(self._on_stimulus_appeared)
            self.stimulus_controller.window.task_finished.connect(self._on_task_finished)
            
            # Iniciar apresentação de estímulos
            self.stimulus_controller.start()
            self.stimulus_controller.show()
            
            self.task_started.emit()
            logger.info("Tarefa iniciada!")
            
            return True
            
        except Exception as e:
            logger.error(f"Erro ao iniciar tarefa: {e}")
            self.error_occurred.emit(f"Erro ao iniciar: {str(e)}")
            self.is_recording = False
            return False
    
    def process_eeg_sample(self, eeg_data: list, marker: Optional[str] = None):
        """
        Processa e registra uma amostra de EEG
        
        Args:
            eeg_data: Lista com 16 valores de EEG
            marker: Marcador opcional (será sobrescrito por marcadores de estímulo)
        """
        if not self.is_recording or not self.eeg_logger:
            return
        
        try:
            self.eeg_logger.log_sample(eeg_data, marker)
        except Exception as e:
            logger.error(f"Erro ao registrar amostra EEG: {e}")
    
    def stop_task(self):
        """Para a tarefa e fecha o arquivo de dados"""
        if not self.is_recording:
            return
        
        try:
            self.is_recording = False
            
            if self.stimulus_controller:
                self.stimulus_controller.stop()
            
            # Parar UDP converter se estiver em uso
            if self.udp_converter:
                logger.info("Parando UDP converter...")
                self.udp_converter.stop_converting()
                logger.info(f"✓ Dados salvos em: {self.udp_converter.csv_filepath}")
            
            if self.eeg_logger:
                self.eeg_logger.close()
            
            logger.info("Tarefa finalizada e dados salvos")
            self.task_finished.emit()
            
        except Exception as e:
            logger.error(f"Erro ao finalizar tarefa: {e}")
            self.error_occurred.emit(f"Erro ao finalizar: {str(e)}")
    
    def _on_stimulus_appeared(self, marker: str, color_name: str):
        """Callback quando um estímulo aparece"""
        logger.info(f"Estímulo apresentado: {color_name} (marcador: {marker})")
        self.stimulus_presented.emit(marker, color_name)
        
        # Adicionar marcador ao UDP converter se estiver em uso
        if self.udp_converter:
            self.udp_converter.add_marker(marker)
    
    def _on_task_finished(self):
        """Callback quando usuário pressiona ESPAÇO (apenas marca Tz, não para a sessão)"""
        logger.info("Marcador Tz registrado (espaço pressionado)")
        
        # Adicionar marcador Tz ao UDP converter
        if self.udp_converter:
            self.udp_converter.add_marker("Tz")
        
        # Também ao logger CSV se estiver usando
        if self.eeg_logger:
            self.eeg_logger.set_marker("Tz")
        
        # Não para a tarefa - deixa continuar até 1 minuto
    
    def get_session_info(self) -> dict:
        """Retorna informações sobre a sessão"""
        if not self.stimulus_controller:
            return {}
        
        summary = self.stimulus_controller.window.get_session_summary()
        
        return {
            'patient_id': self.patient_id,
            'patient_name': self.patient_name,
            'stimuli_count': summary.get('total_stimuli', 0),
            'duration_seconds': summary.get('duration', 0),
            'stimuli_list': summary.get('stimuli', []),
            'data_file': self.eeg_logger.get_full_path() if self.eeg_logger else None
        }


# Exemplo de uso
if __name__ == "__main__":
    from PyQt5.QtWidgets import QApplication
    import sys
    
    app = QApplication(sys.argv)
    
    # Criar gerenciador
    manager = EEGVisualTaskManager()
    
    # Inicializar com dados do paciente
    manager.initialize(
        patient_id="PAC001",
        patient_name="João Silva",
        task_name="visual_stimulus_v1"
    )
    
    # Conectar sinais
    manager.task_started.connect(lambda: print("Tarefa iniciada!"))
    manager.task_finished.connect(lambda: print("Tarefa finalizada!"))
    manager.stimulus_presented.connect(
        lambda m, c: print(f"Estímulo: {c} ({m})")
    )
    
    # Iniciar
    manager.start_task()
    
    sys.exit(app.exec_())
