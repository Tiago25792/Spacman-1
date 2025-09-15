from flask import Blueprint, jsonify, request
from flask_cors import cross_origin
import logging
import threading
import time
from datetime import datetime
import json
import os

# Importar os módulos do scraper
from src.selenium_scraper import SeleniumTipMinerScraper
from src.realtime_monitor import RealTimeMonitor

spaceman_bp = Blueprint('spaceman', __name__)

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Variáveis globais para o monitor
monitor_instance = None
monitor_thread = None
latest_results = []
monitor_status = {
    'is_running': False,
    'last_check': None,
    'interval': 60,
    'total_checks': 0
}

def save_results_to_file(results):
    """Salva os resultados em um arquivo JSON"""
    try:
        results_file = os.path.join(os.path.dirname(__file__), '..', 'database', 'latest_results.json')
        os.makedirs(os.path.dirname(results_file), exist_ok=True)
        
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Resultados salvos em {results_file}")
    except Exception as e:
        logger.error(f"Erro ao salvar resultados: {e}")

def load_results_from_file():
    """Carrega os resultados do arquivo JSON"""
    try:
        results_file = os.path.join(os.path.dirname(__file__), '..', 'database', 'latest_results.json')
        
        if os.path.exists(results_file):
            with open(results_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        
        return []
    except Exception as e:
        logger.error(f"Erro ao carregar resultados: {e}")
        return []

def monitor_callback(new_results):
    """Callback chamado quando novos resultados são detectados"""
    global latest_results, monitor_status
    
    if new_results:
        logger.info(f"Novos resultados detectados: {len(new_results)}")
        latest_results = new_results
        save_results_to_file(new_results)
    
    monitor_status['last_check'] = datetime.now().isoformat()
    monitor_status['total_checks'] += 1

@spaceman_bp.route('/spaceman/health', methods=['GET'])
@cross_origin()
def health_check():
    """Health check da API"""
    return jsonify({
        'success': True,
        'message': 'TipMiner Spaceman API está funcionando',
        'timestamp': datetime.now().isoformat()
    })

@spaceman_bp.route('/spaceman/collect', methods=['GET'])
@cross_origin()
def collect_data():
    """Coleta dados uma única vez"""
    try:
        logger.info("Iniciando coleta de dados...")
        
        scraper = SeleniumTipMinerScraper()
        results = scraper.collect_data()
        
        if results:
            global latest_results
            latest_results = results
            save_results_to_file(results)
            
            logger.info(f"Coleta concluída: {len(results)} resultados")
            
            return jsonify({
                'success': True,
                'message': f'Coletados {len(results)} resultados',
                'results': results,
                'timestamp': datetime.now().isoformat()
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Nenhum resultado encontrado',
                'results': [],
                'timestamp': datetime.now().isoformat()
            })
            
    except Exception as e:
        logger.error(f"Erro na coleta: {e}")
        return jsonify({
            'success': False,
            'message': f'Erro na coleta: {str(e)}',
            'results': [],
            'timestamp': datetime.now().isoformat()
        }), 500

@spaceman_bp.route('/spaceman/monitor/start', methods=['POST'])
@cross_origin()
def start_monitor():
    """Inicia o monitoramento em tempo real"""
    global monitor_instance, monitor_thread, monitor_status
    
    try:
        if monitor_status['is_running']:
            return jsonify({
                'success': False,
                'message': 'Monitor já está em execução'
            })
        
        # Obter intervalo do request
        data = request.get_json() or {}
        interval = data.get('interval', 60)
        
        # Validar intervalo
        if interval < 30 or interval > 3600:
            interval = 60
        
        logger.info(f"Iniciando monitor com intervalo de {interval} segundos...")
        
        # Criar instância do monitor
        monitor_instance = RealTimeMonitor(check_interval=interval)
        monitor_instance.add_callback(monitor_callback)
        
        # Iniciar em thread separada
        monitor_thread = threading.Thread(target=monitor_instance.start, daemon=True)
        monitor_thread.start()
        
        # Atualizar status
        monitor_status.update({
            'is_running': True,
            'interval': interval,
            'last_check': None,
            'total_checks': 0
        })
        
        return jsonify({
            'success': True,
            'message': f'Monitor iniciado com intervalo de {interval} segundos',
            'status': monitor_status
        })
        
    except Exception as e:
        logger.error(f"Erro ao iniciar monitor: {e}")
        return jsonify({
            'success': False,
            'message': f'Erro ao iniciar monitor: {str(e)}'
        }), 500

@spaceman_bp.route('/spaceman/monitor/stop', methods=['POST'])
@cross_origin()
def stop_monitor():
    """Para o monitoramento em tempo real"""
    global monitor_instance, monitor_thread, monitor_status
    
    try:
        if not monitor_status['is_running']:
            return jsonify({
                'success': False,
                'message': 'Monitor não está em execução'
            })
        
        logger.info("Parando monitor...")
        
        # Parar o monitor
        if monitor_instance:
            monitor_instance.stop()
            monitor_instance = None
        
        # Aguardar thread terminar
        if monitor_thread and monitor_thread.is_alive():
            monitor_thread.join(timeout=5)
        
        monitor_thread = None
        
        # Atualizar status
        monitor_status['is_running'] = False
        
        return jsonify({
            'success': True,
            'message': 'Monitor parado com sucesso',
            'status': monitor_status
        })
        
    except Exception as e:
        logger.error(f"Erro ao parar monitor: {e}")
        return jsonify({
            'success': False,
            'message': f'Erro ao parar monitor: {str(e)}'
        }), 500

@spaceman_bp.route('/spaceman/monitor/status', methods=['GET'])
@cross_origin()
def get_monitor_status():
    """Retorna o status do monitor"""
    global monitor_status
    
    # Verificar se a thread ainda está viva
    if monitor_thread and not monitor_thread.is_alive():
        monitor_status['is_running'] = False
    
    return jsonify(monitor_status)

@spaceman_bp.route('/spaceman/results/latest', methods=['GET'])
@cross_origin()
def get_latest_results():
    """Retorna os últimos resultados coletados"""
    global latest_results
    
    try:
        # Carregar resultados do arquivo se não estiverem em memória
        if not latest_results:
            latest_results = load_results_from_file()
        
        # Obter limite do query parameter
        limit = request.args.get('limit', 50, type=int)
        
        # Limitar resultados
        limited_results = latest_results[:limit] if latest_results else []
        
        return jsonify({
            'success': True,
            'results': limited_results,
            'total': len(latest_results),
            'limit': limit,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Erro ao buscar resultados: {e}")
        return jsonify({
            'success': False,
            'message': f'Erro ao buscar resultados: {str(e)}',
            'results': []
        }), 500

# Carregar resultados existentes na inicialização
latest_results = load_results_from_file()
logger.info(f"Carregados {len(latest_results)} resultados existentes")

