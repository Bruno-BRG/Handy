"""
Script simples para testar e debugar salvamento de dados UDP em CSV
"""
import sys
import os

# Adicionar src ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from acquisition.udp_converter import RealTimeUDPConverter
import time

def test_udp_converter():
    """Testa o conversor UDP"""
    
    # Criar conversor com caminho específico
    test_dir = "data/recordings/teste_patient"
    os.makedirs(test_dir, exist_ok=True)
    
    csv_path = os.path.join(test_dir, "test_udp_data.csv")
    
    print("=" * 80)
    print("TESTE DE CONVERSOR UDP")
    print("=" * 80)
    print(f"Arquivo será salvo em: {csv_path}")
    print()
    
    # Inicializar conversor
    converter = RealTimeUDPConverter(
        csv_filepath=csv_path,
        host='localhost',
        port=12345
    )
    
    print(f"✓ Conversor criado")
    print(f"  CSV Path: {converter.csv_filepath}")
    print(f"  CSV Filename: {converter.csv_filename}")
    print()
    
    # Iniciar conversor
    print("Iniciando conversor...")
    converter.start_converting()
    
    print("✓ Conversor iniciado")
    print("  Aguardando dados UDP...")
    print("  Configure seu sistema EEG para enviar dados para localhost:12345")
    print()
    
    # Manter rodando por 30 segundos
    try:
        for i in range(30):
            time.sleep(1)
            print(f"  [{i+1}/30s] Pacotes recebidos: {len(converter.udp_receiver.received_data)}", end='\r')
    except KeyboardInterrupt:
        print("\n\nEncerrando...")
    
    print()
    print("Parando conversor...")
    converter.stop_converting()
    
    print()
    print("Verificando arquivo gerado...")
    if os.path.exists(csv_path):
        file_size = os.path.getsize(csv_path)
        print(f"✓ Arquivo criado: {csv_path}")
        print(f"  Tamanho: {file_size} bytes")
        
        # Mostrar primeiras linhas
        with open(csv_path, 'r') as f:
            lines = f.readlines()[:10]
            print(f"  Linhas: {len(lines)}")
            print("\n  Conteúdo:")
            for line in lines:
                print(f"    {line.rstrip()}")
    else:
        print(f"✗ Arquivo NÃO foi criado: {csv_path}")
    
    print()
    print("=" * 80)

if __name__ == "__main__":
    test_udp_converter()
