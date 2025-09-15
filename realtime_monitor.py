#!/usr/bin/env python3
"""
Sistema de Monitoramento em Tempo Real para TipMiner Spaceman
Monitora continuamente o site e detecta novos resultados.
"""

import time
import json
import threading
from datetime import datetime
from typing import List, Dict, Set, Optional, Callable
import logging
from selenium_scraper import SeleniumTipMinerScraper

# Configuração de logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class RealTimeMonitor:
    def __init__(self, check_interval: int = 30, headless: bool = True):
        """
        Inicializa o monitor em tempo real.
        
        Args:
            check_interval: Intervalo entre verificações em segundos
            headless: Se deve executar o navegador em modo headless
        """
        self.check_interval = check_interval
        self.headless = headless
        self.scraper = SeleniumTipMinerScraper(headless=headless)
        self.known_results: Set[str] = set()
        self.is_running = False
        self.callbacks: List[Callable] = []
        self.last_results: List[Dict] = []
        
    def add_callback(self, callback: Callable[[List[Dict]], None]):
        """Adiciona um callback para ser chamado quando novos resultados são encontrados."""
        self.callbacks.append(callback)
        
    def remove_callback(self, callback: Callable):
        """Remove um callback."""
        if callback in self.callbacks:
            self.callbacks.remove(callback)
    
    def _generate_result_key(self, result: Dict) -> str:
        """Gera uma chave única para um resultado."""
        return f"{result['multiplier']}_{result['time']}"
    
    def _detect_new_results(self, current_results: List[Dict]) -> List[Dict]:
        """Detecta novos resultados comparando com os conhecidos."""
        new_results = []
        
        for result in current_results:
            key = self._generate_result_key(result)
            if key not in self.known_results:
                new_results.append(result)
                self.known_results.add(key)
        
        return new_results
    
    def _notify_callbacks(self, new_results: List[Dict]):
        """Notifica todos os callbacks sobre novos resultados."""
        for callback in self.callbacks:
            try:
                callback(new_results)
            except Exception as e:
                logger.error(f"Erro ao executar callback: {e}")
    
    def _monitor_loop(self):
        """Loop principal de monitoramento."""
        logger.info("Iniciando loop de monitoramento...")
        
        while self.is_running:
            try:
                # Coletar dados atuais
                current_results = self.scraper.collect_data()
                
                if current_results:
                    # Detectar novos resultados
                    new_results = self._detect_new_results(current_results)
                    
                    if new_results:
                        logger.info(f"Detectados {len(new_results)} novos resultados")
                        self._notify_callbacks(new_results)
                    
                    # Atualizar últimos resultados
                    self.last_results = current_results
                    
                    logger.info(f"Monitoramento concluído. Total de resultados conhecidos: {len(self.known_results)}")
                else:
                    logger.warning("Nenhum resultado foi coletado nesta iteração")
                
                # Aguardar próxima verificação
                if self.is_running:
                    time.sleep(self.check_interval)
                    
            except Exception as e:
                logger.error(f"Erro no loop de monitoramento: {e}")
                if self.is_running:
                    time.sleep(self.check_interval)
    
    def start(self):
        """Inicia o monitoramento em tempo real."""
        if self.is_running:
            logger.warning("Monitor já está em execução")
            return
        
        self.is_running = True
        
        # Fazer uma coleta inicial para popular os resultados conhecidos
        logger.info("Fazendo coleta inicial...")
        initial_results = self.scraper.collect_data()
        
        if initial_results:
            for result in initial_results:
                key = self._generate_result_key(result)
                self.known_results.add(key)
            
            self.last_results = initial_results
            logger.info(f"Coleta inicial concluída. {len(self.known_results)} resultados conhecidos")
        
        # Iniciar thread de monitoramento
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        
        logger.info(f"Monitor iniciado. Verificando a cada {self.check_interval} segundos")
    
    def stop(self):
        """Para o monitoramento."""
        if not self.is_running:
            logger.warning("Monitor não está em execução")
            return
        
        logger.info("Parando monitor...")
        self.is_running = False
        
        if hasattr(self, 'monitor_thread'):
            self.monitor_thread.join(timeout=5)
        
        logger.info("Monitor parado")
    
    def get_status(self) -> Dict:
        """Retorna o status atual do monitor."""
        return {
            'is_running': self.is_running,
            'known_results_count': len(self.known_results),
            'last_check': datetime.now().isoformat(),
            'check_interval': self.check_interval,
            'callbacks_count': len(self.callbacks)
        }
    
    def get_latest_results(self, limit: int = 10) -> List[Dict]:
        """Retorna os últimos resultados coletados."""
        return self.last_results[:limit]

# Callbacks de exemplo
def log_new_results(new_results: List[Dict]):
    """Callback que registra novos resultados no log."""
    for result in new_results:
        logger.info(f"NOVO RESULTADO: {result['multiplier']} às {result['time']}")

def save_new_results_to_file(new_results: List[Dict]):
    """Callback que salva novos resultados em arquivo."""
    if new_results:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"new_results_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(new_results, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Novos resultados salvos em {filename}")

def main():
    """Função principal para demonstração."""
    # Criar monitor
    monitor = RealTimeMonitor(check_interval=60, headless=True)  # Verificar a cada 1 minuto
    
    # Adicionar callbacks
    monitor.add_callback(log_new_results)
    monitor.add_callback(save_new_results_to_file)
    
    try:
        # Iniciar monitoramento
        monitor.start()
        
        # Manter o programa rodando
        logger.info("Monitor em execução. Pressione Ctrl+C para parar...")
        while True:
            time.sleep(10)
            status = monitor.get_status()
            logger.info(f"Status: {status['known_results_count']} resultados conhecidos")
            
    except KeyboardInterrupt:
        logger.info("Interrupção detectada. Parando monitor...")
        monitor.stop()
    except Exception as e:
        logger.error(f"Erro inesperado: {e}")
        monitor.stop()

if __name__ == "__main__":
    main()

