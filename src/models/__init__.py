"""
src/models/__init__.py
Models module - Estruturas de dados
"""
from .stimulus import Stimulus, StimulusColor, StimulusQuadrant
from .eeg_data import EEGSample, EEGBuffer, EEGSession

__all__ = ['Stimulus', 'StimulusColor', 'StimulusQuadrant', 
           'EEGSample', 'EEGBuffer', 'EEGSession']
