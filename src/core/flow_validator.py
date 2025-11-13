"""
Validador de Fluxo do Sistema EEG
Verifica se o EEG está sendo recebido, passando pelos filtros
e se os marcadores estão sendo aplicados corretamente com a barra de espaço
"""

import logging
import numpy as np
from typing import Dict, List, Optional, Any
from datetime import datetime
from dataclasses import dataclass
import threading
import time

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


@dataclass
class FlowCheckpoint:
    """Representa um ponto de verificação do fluxo"""
    name: str
    timestamp: datetime
    status: str  # 'OK', 'WARNING', 'ERROR'
    message: str
    data_sample: Optional[Any] = None
    
    def __str__(self):
        return f"[{self.status}] {self.name}: {self.message}"


class EEGFlowValidator:
    """
    Validador completo do fluxo EEG
    
    Valida:
    1. Recebimento de dados via UDP
    2. Passagem dos dados pelos filtros
    3. Aplicação correta de marcadores via espaço
    4. Sincronização de timestamps
    """
    
    def __init__(self):
        self.checkpoints: List[FlowCheckpoint] = []
        self.eeg_data_buffer = []
        self.filtered_data_buffer = []
        self.markers_applied = []
        self.is_running = False
        self.lock = threading.Lock()
        
        # Estatísticas
        self.stats = {
            'samples_received': 0,
            'samples_filtered': 0,
            'markers_applied': 0,
            'errors': 0,
            'warnings': 0,
        }
        
        # Limites para detecção de anomalias
        self.anomaly_limits = {
            'max_voltage_mv': 50,  # Máximo de voltagem em mV
            'min_samples_for_filter': 50,  # Mínimo de amostras para usar filtro
            'marker_timeout_seconds': 5,  # Timeout entre marcadores
        }
    
    def start_validation(self):
        """Inicia o processo de validação"""
        self.is_running = True
        self.checkpoints = []
        self.eeg_data_buffer = []
        self.filtered_data_buffer = []
        self.markers_applied = []
        logger.info("🔍 Iniciando validação de fluxo do sistema EEG...")
        self._add_checkpoint("VALIDATION_START", "OK", "Validação iniciada")
    
    def stop_validation(self):
        """Para o processo de validação"""
        self.is_running = False
        self._add_checkpoint("VALIDATION_END", "OK", "Validação finalizada")
        logger.info("✅ Validação de fluxo finalizada")
    
    def check_eeg_reception(self, eeg_data: np.ndarray, 
                           channel_count: int = 16,
                           expected_fs: float = 125.0) -> bool:
        """
        Verifica se os dados EEG estão sendo recebidos corretamente
        
        Args:
            eeg_data: Array com dados EEG
            channel_count: Número de canais esperado (padrão: 16)
            expected_fs: Frequência de amostragem esperada em Hz
            
        Returns:
            True se dados são válidos, False caso contrário
        """
        try:
            if not isinstance(eeg_data, np.ndarray):
                self._add_checkpoint(
                    "EEG_RECEPTION",
                    "ERROR",
                    f"Dados EEG não estão em formato numpy: {type(eeg_data)}"
                )
                return False
            
            # Verificar dimensões
            if eeg_data.ndim != 1 and eeg_data.ndim != 2:
                self._add_checkpoint(
                    "EEG_RECEPTION",
                    "ERROR",
                    f"Formato de dados inválido. Esperado 1D ou 2D, recebido {eeg_data.ndim}D"
                )
                return False
            
            # Se 1D, verificar se tem o número correto de canais
            if eeg_data.ndim == 1:
                if len(eeg_data) != channel_count:
                    self._add_checkpoint(
                        "EEG_RECEPTION",
                        "WARNING",
                        f"Número de canais diferente. Esperado {channel_count}, recebido {len(eeg_data)}"
                    )
            
            # Se 2D, verificar número de canais (primeira dimensão)
            elif eeg_data.ndim == 2:
                if eeg_data.shape[1] != channel_count:
                    self._add_checkpoint(
                        "EEG_RECEPTION",
                        "WARNING",
                        f"Número de canais diferente. Esperado {channel_count}, recebido {eeg_data.shape[1]}"
                    )
            
            # Verificar valores
            mean_voltage = np.mean(np.abs(eeg_data))
            max_voltage = np.max(np.abs(eeg_data))
            
            if max_voltage > self.anomaly_limits['max_voltage_mv']:
                self._add_checkpoint(
                    "EEG_RECEPTION",
                    "WARNING",
                    f"Voltagem alta detectada: {max_voltage:.2f} mV (máx esperado: {self.anomaly_limits['max_voltage_mv']} mV)"
                )
            
            if mean_voltage == 0:
                self._add_checkpoint(
                    "EEG_RECEPTION",
                    "ERROR",
                    "Todos os valores EEG são zero - possível desconexão"
                )
                return False
            
            with self.lock:
                self.eeg_data_buffer.append({
                    'data': eeg_data.copy(),
                    'timestamp': datetime.now(),
                    'shape': eeg_data.shape,
                    'mean': mean_voltage,
                    'max': max_voltage
                })
                self.stats['samples_received'] += 1
            
            self._add_checkpoint(
                "EEG_RECEPTION",
                "OK",
                f"✅ EEG recebido: {eeg_data.shape} | Média: {mean_voltage:.3f} mV | Máx: {max_voltage:.3f} mV"
            )
            
            return True
            
        except Exception as e:
            self._add_checkpoint(
                "EEG_RECEPTION",
                "ERROR",
                f"Erro ao verificar EEG: {str(e)}"
            )
            self.stats['errors'] += 1
            return False
    
    def check_filter_application(self, original_data: np.ndarray,
                                filtered_data: np.ndarray,
                                filter_type: str = "Butterworth") -> bool:
        """
        Verifica se os dados foram filtrados corretamente
        
        Args:
            original_data: Dados brutos antes do filtro
            filtered_data: Dados após aplicação do filtro
            filter_type: Tipo de filtro aplicado
            
        Returns:
            True se filtro foi aplicado corretamente, False caso contrário
        """
        try:
            # Validar que dados foram realmente filtrados
            if np.array_equal(original_data, filtered_data):
                self._add_checkpoint(
                    "FILTER_APPLICATION",
                    "ERROR",
                    "Dados filtrados são idênticos aos originais - filtro não foi aplicado!"
                )
                return False
            
            # Calcular diferença
            diff = original_data - filtered_data
            mean_diff = np.mean(np.abs(diff))
            
            if mean_diff < 0.001:
                self._add_checkpoint(
                    "FILTER_APPLICATION",
                    "WARNING",
                    f"Diferença muito pequena entre dados brutos e filtrados: {mean_diff:.6f}"
                )
            
            # Verificar redução de ruído em alta frequência
            original_energy = np.sum(original_data ** 2)
            filtered_energy = np.sum(filtered_data ** 2)
            energy_reduction = (1 - filtered_energy / original_energy) * 100
            
            if energy_reduction < 5:
                self._add_checkpoint(
                    "FILTER_APPLICATION",
                    "WARNING",
                    f"Redução de energia baixa: {energy_reduction:.1f}% (esperado >5%)"
                )
            elif energy_reduction > 95:
                self._add_checkpoint(
                    "FILTER_APPLICATION",
                    "WARNING",
                    f"Redução de energia muito alta: {energy_reduction:.1f}% (possível sobre-filtro)"
                )
            
            with self.lock:
                self.filtered_data_buffer.append({
                    'original': original_data.copy(),
                    'filtered': filtered_data.copy(),
                    'timestamp': datetime.now(),
                    'filter_type': filter_type,
                    'mean_diff': mean_diff,
                    'energy_reduction': energy_reduction
                })
                self.stats['samples_filtered'] += 1
            
            self._add_checkpoint(
                "FILTER_APPLICATION",
                "OK",
                f"✅ Filtro {filter_type} aplicado | Redução: {energy_reduction:.1f}% | Diff médio: {mean_diff:.4f}"
            )
            
            return True
            
        except Exception as e:
            self._add_checkpoint(
                "FILTER_APPLICATION",
                "ERROR",
                f"Erro ao verificar filtro: {str(e)}"
            )
            self.stats['errors'] += 1
            return False
    
    def check_marker_application(self, marker: str, timestamp: datetime = None,
                                marker_type: str = "SPACEBAR") -> bool:
        """
        Verifica se os marcadores estão sendo aplicados corretamente
        
        Args:
            marker: Código do marcador (ex: "Tz", "T1", "T0")
            timestamp: Timestamp do marcador
            marker_type: Tipo de marcador (SPACEBAR, AUTOMATIC, MANUAL)
            
        Returns:
            True se marcador foi aplicado corretamente
        """
        try:
            if not marker:
                self._add_checkpoint(
                    "MARKER_APPLICATION",
                    "ERROR",
                    "Marcador vazio"
                )
                return False
            
            timestamp = timestamp or datetime.now()
            
            # Validar marcador
            valid_markers = ['T0', 'T1', 'T2', 'T3', 'T4', 'T5', 'Tz', 'baseline']
            if marker not in valid_markers:
                self._add_checkpoint(
                    "MARKER_APPLICATION",
                    "WARNING",
                    f"Marcador desconhecido: {marker}. Válidos: {valid_markers}"
                )
            
            # Verificar timing entre marcadores
            time_since_last_marker = None
            if self.markers_applied:
                time_since_last_marker = (
                    timestamp - self.markers_applied[-1]['timestamp']
                ).total_seconds()
                
                if marker_type == "SPACEBAR" and time_since_last_marker < 0.5:
                    self._add_checkpoint(
                        "MARKER_APPLICATION",
                        "WARNING",
                        f"Marcador via espaço aplicado muito rápido: {time_since_last_marker:.2f}s (mínimo esperado: 0.5s)"
                    )
            
            with self.lock:
                self.markers_applied.append({
                    'marker': marker,
                    'timestamp': timestamp,
                    'type': marker_type,
                    'time_since_last': time_since_last_marker
                })
                self.stats['markers_applied'] += 1
            
            self._add_checkpoint(
                "MARKER_APPLICATION",
                "OK",
                f"✅ Marcador '{marker}' aplicado ({marker_type})"
                + (f" | {time_since_last_marker:.2f}s desde último" if time_since_last_marker else "")
            )
            
            return True
            
        except Exception as e:
            self._add_checkpoint(
                "MARKER_APPLICATION",
                "ERROR",
                f"Erro ao aplicar marcador: {str(e)}"
            )
            self.stats['errors'] += 1
            return False
    
    def check_spacebar_sync(self, spacebar_timestamp: datetime, 
                           eeg_sample_index: int,
                           sample_rate: float = 125.0) -> Dict[str, Any]:
        """
        Verifica se o evento de espaço está sincronizado com o EEG
        
        Args:
            spacebar_timestamp: Timestamp quando espaço foi pressionado
            eeg_sample_index: Índice da amostra EEG no momento
            sample_rate: Taxa de amostragem do EEG
            
        Returns:
            Dicionário com informações de sincronização
        """
        try:
            # Calcular atraso/diferença
            result = {
                'spacebar_time': spacebar_timestamp,
                'eeg_sample_idx': eeg_sample_index,
                'sample_rate': sample_rate,
                'status': 'OK'
            }
            
            # Estimar amostra EEG correspondente ao evento de espaço
            if self.eeg_data_buffer:
                first_eeg_time = self.eeg_data_buffer[0]['timestamp']
                time_elapsed = (spacebar_timestamp - first_eeg_time).total_seconds()
                expected_sample_idx = int(time_elapsed * sample_rate)
                
                result['expected_sample_idx'] = expected_sample_idx
                result['sample_error'] = abs(eeg_sample_index - expected_sample_idx)
                
                # Verificar se há sincronização adequada
                if result['sample_error'] > 100:  # 100 samples @ 125Hz ≈ 0.8s
                    result['status'] = 'WARNING'
                    self._add_checkpoint(
                        "SPACEBAR_SYNC",
                        "WARNING",
                        f"Dessincronização detectada: erro de {result['sample_error']} amostras"
                    )
                else:
                    self._add_checkpoint(
                        "SPACEBAR_SYNC",
                        "OK",
                        f"✅ Espaço sincronizado | Erro: {result['sample_error']} amostras"
                    )
            
            return result
            
        except Exception as e:
            self._add_checkpoint(
                "SPACEBAR_SYNC",
                "ERROR",
                f"Erro ao verificar sincronização de espaço: {str(e)}"
            )
            self.stats['errors'] += 1
            return {'status': 'ERROR', 'message': str(e)}
    
    def generate_report(self) -> str:
        """
        Gera um relatório completo da validação
        
        Returns:
            String formatada com o relatório
        """
        report = []
        report.append("\n" + "="*80)
        report.append("RELATÓRIO DE VALIDAÇÃO DE FLUXO - SISTEMA EEG")
        report.append("="*80)
        
        # Resumo
        report.append("\n📊 RESUMO DA VALIDAÇÃO:")
        report.append(f"  • Total de amostras recebidas: {self.stats['samples_received']}")
        report.append(f"  • Total de amostras filtradas: {self.stats['samples_filtered']}")
        report.append(f"  • Total de marcadores aplicados: {self.stats['markers_applied']}")
        report.append(f"  • Erros detectados: {self.stats['errors']}")
        report.append(f"  • Avisos: {self.stats['warnings']}")
        
        # Detalhes dos checkpoints
        report.append("\n🔍 DETALHES DOS CHECKPOINTS:")
        report.append("-" * 80)
        
        ok_count = 0
        warning_count = 0
        error_count = 0
        
        for checkpoint in self.checkpoints:
            report.append(f"\n{checkpoint}")
            
            if checkpoint.status == "OK":
                ok_count += 1
            elif checkpoint.status == "WARNING":
                warning_count += 1
            elif checkpoint.status == "ERROR":
                error_count += 1
        
        # Estatísticas de checkpoints
        report.append("\n" + "-" * 80)
        report.append(f"\n📈 ESTATÍSTICAS:")
        report.append(f"  • OK: {ok_count}")
        report.append(f"  • Warnings: {warning_count}")
        report.append(f"  • Errors: {error_count}")
        
        # Análise de dados recebidos
        if self.eeg_data_buffer:
            report.append(f"\n📊 DADOS EEG RECEBIDOS:")
            mean_voltages = [d['mean'] for d in self.eeg_data_buffer]
            max_voltages = [d['max'] for d in self.eeg_data_buffer]
            report.append(f"  • Voltagem média: {np.mean(mean_voltages):.3f} mV")
            report.append(f"  • Voltagem máxima: {np.max(max_voltages):.3f} mV")
            report.append(f"  • Voltagem mínima: {np.min(max_voltages):.3f} mV")
        
        # Análise de dados filtrados
        if self.filtered_data_buffer:
            report.append(f"\n🔧 DADOS FILTRADOS:")
            energy_reductions = [d['energy_reduction'] for d in self.filtered_data_buffer]
            report.append(f"  • Redução de energia média: {np.mean(energy_reductions):.1f}%")
            report.append(f"  • Redução máxima: {np.max(energy_reductions):.1f}%")
            report.append(f"  • Redução mínima: {np.min(energy_reductions):.1f}%")
        
        # Análise de marcadores
        if self.markers_applied:
            report.append(f"\n🎯 MARCADORES APLICADOS:")
            markers_by_type = {}
            for m in self.markers_applied:
                marker_name = f"{m['marker']} ({m['type']})"
                markers_by_type[marker_name] = markers_by_type.get(marker_name, 0) + 1
            
            for marker_name, count in markers_by_type.items():
                report.append(f"  • {marker_name}: {count}x")
            
            # Tempo entre marcadores
            if len(self.markers_applied) > 1:
                times_between = [
                    m['time_since_last'] 
                    for m in self.markers_applied[1:] 
                    if m['time_since_last'] is not None
                ]
                if times_between:
                    report.append(f"  • Tempo médio entre marcadores: {np.mean(times_between):.2f}s")
        
        # Recomendações
        report.append("\n" + "="*80)
        report.append("💡 RECOMENDAÇÕES:")
        
        if error_count > 0:
            report.append("  ⚠️  Erros foram detectados! Revise os detalhes acima.")
        
        if warning_count > 0:
            report.append("  ⚠️  Avisos detectados. Pode haver problemas de sincronização ou valores fora do esperado.")
        
        if error_count == 0 and warning_count == 0:
            report.append("  ✅ Sistema funcionando corretamente!")
        
        report.append("\n" + "="*80 + "\n")
        
        return "\n".join(report)
    
    def _add_checkpoint(self, name: str, status: str, message: str, 
                       data_sample: Optional[Any] = None):
        """Adiciona um checkpoint à lista"""
        checkpoint = FlowCheckpoint(
            name=name,
            timestamp=datetime.now(),
            status=status,
            message=message,
            data_sample=data_sample
        )
        
        with self.lock:
            self.checkpoints.append(checkpoint)
            
            if status == "WARNING":
                self.stats['warnings'] += 1
                logger.warning(str(checkpoint))
            elif status == "ERROR":
                self.stats['errors'] += 1
                logger.error(str(checkpoint))
            else:
                logger.info(str(checkpoint))
    
    def export_report(self, filename: str = "eeg_flow_validation.txt"):
        """Exporta o relatório para arquivo"""
        report = self.generate_report()
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report)
        logger.info(f"Relatório exportado para: {filename}")
        return filename
    
    def get_latest_checkpoint(self, name: Optional[str] = None) -> Optional[FlowCheckpoint]:
        """Retorna o checkpoint mais recente"""
        filtered = [c for c in self.checkpoints if name is None or c.name == name]
        return filtered[-1] if filtered else None
