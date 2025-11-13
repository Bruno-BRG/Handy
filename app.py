"""
app.py
Ponto de entrada da aplicação

Uso:
    python app.py
"""

import sys
from PyQt5.QtWidgets import QApplication

# Adicionar src ao path
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from ui.main_window import TaskControlWindow


def main():
    """Função principal da aplicação"""
    app = QApplication(sys.argv)
    
    # Configurar tema
    app.setStyle('Fusion')
    
    # Criar e mostrar janela principal
    window = TaskControlWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
