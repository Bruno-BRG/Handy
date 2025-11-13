"""
src/core/__init__.py
Core module - Gerenciamento principal da tarefa
"""
try:
    from .task_manager import EEGVisualTaskManager
    __all__ = ['EEGVisualTaskManager']
except ImportError:
    __all__ = []
