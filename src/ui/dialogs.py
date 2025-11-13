"""
src/ui/dialogs.py
Diálogos da interface
"""
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QFormLayout, 
                           QLineEdit, QDialogButtonBox, QMessageBox)
from PyQt5.QtCore import Qt


class TaskControlDialog(QDialog):
    """Diálogo para criar nova tarefa"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Nova Tarefa")
        self.setGeometry(100, 100, 400, 200)
        
        layout = QFormLayout()
        
        # Inputs
        self.patient_id_input = QLineEdit()
        self.patient_id_input.setPlaceholderText("ex: PAC001")
        layout.addRow("ID do Paciente:", self.patient_id_input)
        
        self.patient_name_input = QLineEdit()
        self.patient_name_input.setPlaceholderText("ex: João Silva")
        layout.addRow("Nome do Paciente:", self.patient_name_input)
        
        self.task_name_input = QLineEdit()
        self.task_name_input.setText("visual_stimulus")
        layout.addRow("Nome da Tarefa:", self.task_name_input)
        
        # Botões
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
        
        self.setLayout(layout)
    
    def get_data(self):
        """Retorna os dados preenchidos"""
        return {
            'patient_id': self.patient_id_input.text(),
            'patient_name': self.patient_name_input.text(),
            'task_name': self.task_name_input.text()
        }
