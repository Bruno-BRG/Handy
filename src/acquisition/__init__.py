"""
src/acquisition/__init__.py
Acquisition module - Aquisição de dados EEG
"""
from .udp_receiver import UDPReceiver_BCI
from .data_logger import OpenBCICSVLogger

__all__ = ['UDPReceiver_BCI', 'OpenBCICSVLogger']
