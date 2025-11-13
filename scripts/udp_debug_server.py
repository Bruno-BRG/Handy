"""
Script de debug para verificar dados UDP recebidos
Mostra em tempo real o que está chegando via UDP
"""
import socket
import json
import threading
import time
from datetime import datetime

def udp_debug_server(host='localhost', port=12345, duration=60):
    """
    Servidor UDP de debug que mostra dados recebidos
    
    Args:
        host: Host para escutar
        port: Porta para escutar
        duration: Tempo de execução em segundos
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        sock.bind((host, port))
        print(f"✓ Servidor UDP iniciado em {host}:{port}")
        print(f"✓ Aguardando dados por {duration}s...")
        print("-" * 80)
        
        sock.settimeout(1)
        start_time = time.time()
        packet_count = 0
        
        while time.time() - start_time < duration:
            try:
                data, addr = sock.recvfrom(65535)
                packet_count += 1
                elapsed = time.time() - start_time
                
                print(f"\n[{elapsed:.2f}s] Pacote #{packet_count} recebido de {addr}")
                print(f"  Tamanho: {len(data)} bytes")
                
                # Tentar decodificar como JSON
                try:
                    decoded = data.decode('utf-8')
                    json_data = json.loads(decoded)
                    
                    print(f"  ✓ JSON válido")
                    print(f"  Chaves: {list(json_data.keys())}")
                    
                    if 'type' in json_data:
                        print(f"  Type: {json_data['type']}")
                    
                    if 'data' in json_data:
                        data_info = json_data['data']
                        if isinstance(data_info, list):
                            print(f"  Data: Lista com {len(data_info)} elementos")
                            if data_info:
                                print(f"    Primeiro elemento: {str(data_info[0])[:100]}")
                        else:
                            print(f"  Data: {str(data_info)[:100]}")
                    
                    # Mostrar estrutura completa em JSON formatado
                    print(f"\n  Estrutura completa:")
                    print(f"  {json.dumps(json_data, indent=2)[:500]}")
                    
                except json.JSONDecodeError:
                    print(f"  ✗ Não é JSON válido")
                    print(f"  Raw data: {data[:200]}")
                except Exception as e:
                    print(f"  ✗ Erro ao decodificar: {e}")
                
                print("-" * 80)
                
            except socket.timeout:
                continue
            except Exception as e:
                print(f"Erro: {e}")
        
        print(f"\n✓ Total de pacotes recebidos: {packet_count}")
        
    finally:
        sock.close()
        print("✓ Servidor encerrado")


if __name__ == "__main__":
    print("=" * 80)
    print("SERVIDOR UDP DE DEBUG")
    print("=" * 80)
    print("\nEste script mostra dados UDP em tempo real.")
    print("Configure seu sistema EEG para enviar dados para localhost:12345")
    print("\n")
    
    try:
        udp_debug_server(host='localhost', port=12345, duration=300)  # 5 minutos
    except KeyboardInterrupt:
        print("\n\nEncerrando...")
    except Exception as e:
        print(f"Erro: {e}")
