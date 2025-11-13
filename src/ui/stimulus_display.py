"""
Sistema de estímulos visuais para tarefa de EEG
Apresenta esferas coloridas em quadrantes aleatórios da tela
"""
import sys
import random
import time
from datetime import datetime
from typing import Callable, Optional, Tuple
from enum import Enum
import numpy as np

from PyQt5.QtWidgets import QApplication, QWidget
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QThread, QSize
from PyQt5.QtGui import QPainter, QColor, QFont, QBrush, QPen


class StimulusColor(Enum):
    """Cores dos estímulos e seus marcadores EEG"""
    GREEN = ("Verde", "T1", QColor(0, 255, 0))
    BLUE = ("Azul", "T2", QColor(0, 0, 255))
    RED = ("Vermelho", "T3", QColor(255, 0, 0))
    YELLOW = ("Amarelo", "T4", QColor(255, 255, 0))
    VIOLET = ("Violeta", "T5", QColor(128, 0, 128))
    
    def __init__(self, name_pt: str, marker: str, qcolor: QColor):
        self.name_pt = name_pt
        self.marker = marker
        self.qcolor = qcolor


class StimulusQuadrant(Enum):
    """Quadrantes da tela (2-4° acima, 11-23° à direita/esquerda)"""
    TOP_LEFT = "TL"
    TOP_RIGHT = "TR"
    BOTTOM_LEFT = "BL"
    BOTTOM_RIGHT = "BR"


class VisualStimulusWindow(QWidget):
    """Janela para apresentar estímulos visuais"""
    
    # Sinais para comunicação com o EEG logger
    stimulus_appeared = pyqtSignal(str, str)  # marker, color_name
    stimulus_disappeared = pyqtSignal()
    task_finished = pyqtSignal()
    
    def __init__(self, duration_seconds: int = 60, parent=None):
        super().__init__(parent)
        
        self.duration_seconds = duration_seconds
        self.start_time = None
        self.is_running = False
        
        # Configurações visuais
        self.crosshair_color = QColor(255, 255, 255)  # Branco
        self.background_color = QColor(0, 0, 0)  # Preto
        self.crosshair_width = 2
        
        # Estímulo atual
        self.current_stimulus = None
        self.current_color = None
        self.current_quadrant = None
        self.stimulus_start_time = None
        self.stimulus_size = None  # em pixels
        
        # Timers
        self.stimulus_timer = QTimer()
        self.stimulus_timer.timeout.connect(self._on_stimulus_timer)
        
        self.session_timer = QTimer()
        self.session_timer.timeout.connect(self._on_session_timer)
        
        # Configurar janela
        self.setWindowTitle("Estímulo Visual - EEG Task")
        self.setGeometry(0, 0, 1200, 900)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setStyleSheet("background-color: black;")
        
        # Variáveis de controle
        self.stimulus_duration = 1.0  # segundos
        self.inter_stimulus_interval = None  # será gerado aleatoriamente
        
        # Informações para debug
        self.stimuli_presented = []
        
    def keyPressEvent(self, event):
        """Captura eventos de teclado"""
        if event.key() == Qt.Key_Space:
            # Espaço: marca Tz mas NÃO para a sessão
            if self.is_running:
                self.task_finished.emit()
                # Não chama stop() - deixa a sessão continuar por 1 minuto
        elif event.key() == Qt.Key_Escape:
            # ESC: cancela a sessão completamente
            self.stop()
    
    def start(self):
        """Inicia a apresentação de estímulos"""
        if self.is_running:
            return
        
        self.is_running = True
        self.start_time = time.time()
        self.stimuli_presented = []
        
        self.showFullScreen()
        
        # Iniciar primeira apresentação de estímulo
        self._schedule_next_stimulus()
        
        # Iniciar timer de sessão (para monitorar duração)
        self.session_timer.start(100)  # Verificar a cada 100ms
    
    def stop(self):
        """Para a apresentação de estímulos"""
        self.is_running = False
        self.stimulus_timer.stop()
        self.session_timer.stop()
        self.showNormal()
        self.hide()
    
    def _schedule_next_stimulus(self):
        """Agenda a próxima apresentação de estímulo"""
        if not self.is_running:
            return
        
        # Gerar intervalo aleatório entre 5 e 15 segundos
        self.inter_stimulus_interval = random.uniform(5.0, 15.0)
        
        # Agendar apresentação
        self.stimulus_timer.singleShot(
            int(self.inter_stimulus_interval * 1000),
            self._present_stimulus
        )
    
    def _present_stimulus(self):
        """Apresenta um novo estímulo"""
        if not self.is_running:
            return
        
        # 5 tamanhos distribuídos entre 2cm e 8cm
        # 2cm, 3.5cm, 5cm, 6.5cm, 8cm
        sizes_cm = [2, 3.5, 5, 6.5, 8]
        
        # Cada tamanho tem uma cor fixa (na ordem das cores do enum)
        # GREEN (2cm), BLUE (3.5cm), RED (5cm), YELLOW (6.5cm), VIOLET (8cm)
        colors_for_size = [StimulusColor.GREEN, StimulusColor.BLUE, StimulusColor.RED, 
                           StimulusColor.YELLOW, StimulusColor.VIOLET]
        
        # Escolher índice aleatório (0-4)
        size_index = random.randint(0, 4)
        self.stimulus_size = sizes_cm[size_index]
        self.current_color = colors_for_size[size_index]
        
        self.current_quadrant = random.choice(list(StimulusQuadrant))
        
        # Converter cm para pixels (aproximadamente: 1cm ≈ 37.8 pixels em 96 DPI)
        pixel_size = int(self.stimulus_size * 37.8)
        
        self.current_stimulus = {
            'color': self.current_color,
            'quadrant': self.current_quadrant,
            'size_cm': self.stimulus_size,
            'size_px': pixel_size,
            'start_time': time.time()
        }
        
        self.stimulus_start_time = time.time()
        
        # Emitir sinal com marcador
        self.stimulus_appeared.emit(self.current_color.marker, self.current_color.name_pt)
        
        # Armazenar informação
        self.stimuli_presented.append({
            'color': self.current_color.name_pt,
            'marker': self.current_color.marker,
            'quadrant': self.current_quadrant.value,
            'size_cm': self.stimulus_size,
            'time': datetime.now().isoformat()
        })
        
        # Agendar desaparecimento
        self.stimulus_timer.singleShot(
            int(self.stimulus_duration * 1000),
            self._hide_stimulus
        )
        
        # Forçar redesenho
        self.update()
    
    def _hide_stimulus(self):
        """Remove o estímulo da tela"""
        self.current_stimulus = None
        self.stimulus_disappeared.emit()
        
        # Forçar redesenho
        self.update()
        
        # Agendar próximo estímulo
        self._schedule_next_stimulus()
    
    def _on_stimulus_timer(self):
        """Callback do timer de estímulo"""
        pass  # Usar singleShot em vez disso
    
    def _on_session_timer(self):
        """Verifica se a sessão deve terminar"""
        if not self.is_running:
            return
        
        elapsed = time.time() - self.start_time
        
        if elapsed >= self.duration_seconds:
            self.stop()
    
    def paintEvent(self, event):
        """Desenha a interface visual"""
        painter = QPainter(self)
        
        # Fundo preto
        painter.fillRect(self.rect(), self.background_color)
        
        # Desenhar cruz no meio
        self._draw_crosshair(painter)
        
        # Desenhar estímulo se ativo
        if self.current_stimulus:
            self._draw_stimulus(painter)
        
        # Desenhar informações de debug (opcional)
        # self._draw_debug_info(painter)
        
        painter.end()
    
    def _draw_crosshair(self, painter: QPainter):
        """Desenha a cruz divisória no meio da tela"""
        center_x = self.width() // 2
        center_y = self.height() // 2
        
        line_length = 100
        
        pen = QPen(self.crosshair_color, self.crosshair_width)
        painter.setPen(pen)
        
        # Linha horizontal
        painter.drawLine(
            center_x - line_length,
            center_y,
            center_x + line_length,
            center_y
        )
        
        # Linha vertical
        painter.drawLine(
            center_x,
            center_y - line_length,
            center_x,
            center_y + line_length
        )
    
    def _draw_stimulus(self, painter: QPainter):
        """Desenha o estímulo (esfera colorida) no quadrante apropriado"""
        stim = self.current_stimulus
        
        center_x = self.width() // 2
        center_y = self.height() // 2
        
        # Calcular posição baseado no quadrante
        # Aproximadamente: 15-20° de distância = 25-35% do tamanho da tela
        offset_percent = 0.30  # 30% do raio
        
        if stim['quadrant'] == StimulusQuadrant.TOP_LEFT:
            x = center_x - int(center_x * offset_percent)
            y = center_y - int(center_y * offset_percent)
        elif stim['quadrant'] == StimulusQuadrant.TOP_RIGHT:
            x = center_x + int(center_x * offset_percent)
            y = center_y - int(center_y * offset_percent)
        elif stim['quadrant'] == StimulusQuadrant.BOTTOM_LEFT:
            x = center_x - int(center_x * offset_percent)
            y = center_y + int(center_y * offset_percent)
        else:  # BOTTOM_RIGHT
            x = center_x + int(center_x * offset_percent)
            y = center_y + int(center_y * offset_percent)
        
        # Desenhar esfera (círculo)
        size_px = stim['size_px']
        brush = QBrush(stim['color'].qcolor)
        painter.setBrush(brush)
        painter.setPen(Qt.NoPen)
        
        painter.drawEllipse(
            x - size_px // 2,
            y - size_px // 2,
            size_px,
            size_px
        )
    
    def _draw_debug_info(self, painter: QPainter):
        """Desenha informações de debug na tela"""
        font = QFont("Arial", 10)
        painter.setFont(font)
        painter.setPen(QColor(255, 255, 255))
        
        if self.is_running:
            elapsed = time.time() - self.start_time
            text = f"Tempo: {elapsed:.1f}s / {self.duration_seconds}s"
            painter.drawText(10, 20, text)
            
            if self.current_stimulus:
                text = f"Estímulo: {self.current_stimulus['color'].name_pt}"
                painter.drawText(10, 40, text)
    
    def get_session_summary(self) -> dict:
        """Retorna resumo da sessão"""
        return {
            'total_stimuli': len(self.stimuli_presented),
            'stimuli': self.stimuli_presented,
            'duration': time.time() - self.start_time if self.start_time else 0
        }


class VisualStimulusController:
    """Controlador para gerenciar a apresentação de estímulos e comunicação com EEG"""
    
    def __init__(self, eeg_logger=None, duration_seconds: int = 60):
        self.window = VisualStimulusWindow(duration_seconds=duration_seconds)
        self.eeg_logger = eeg_logger
        
        # Conectar sinais
        self.window.stimulus_appeared.connect(self._on_stimulus_appeared)
        self.window.stimulus_disappeared.connect(self._on_stimulus_disappeared)
        self.window.task_finished.connect(self._on_task_finished)
    
    def _on_stimulus_appeared(self, marker: str, color_name: str):
        """Chamado quando um estímulo aparece"""
        print(f"[STIMULUS] {color_name} - Marcador: {marker}")
        
        if self.eeg_logger:
            # Registrar marcador de estímulo
            self.eeg_logger.set_marker(marker)
    
    def _on_stimulus_disappeared(self):
        """Chamado quando um estímulo desaparece"""
        print("[STIMULUS] Desapareceu")
    
    def _on_task_finished(self):
        """Chamado quando a tarefa é finalizada (Tz)"""
        print("[TASK] Finalizado - Marcador: Tz")
        
        if self.eeg_logger:
            self.eeg_logger.set_marker("Tz")
    
    def start(self):
        """Inicia a tarefa"""
        self.window.start()
    
    def stop(self):
        """Para a tarefa"""
        self.window.stop()
    
    def show(self):
        """Mostra a janela"""
        self.window.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Criar janela de estímulos (1 minuto)
    controller = VisualStimulusController(duration_seconds=60)
    controller.show()
    controller.start()
    
    print("Sistema de Estímulo Visual iniciado")
    print("Pressione ESPAÇO para finalizar com marcador Tz")
    print("Pressione ESC para cancelar")
    
    sys.exit(app.exec_())
