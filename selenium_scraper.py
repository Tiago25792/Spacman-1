#!/usr/bin/env python3
"""
TipMiner Spaceman Data Scraper usando Selenium
Coleta os resultados do jogo Spaceman da EstrelaBet do site TipMiner.
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
import json
import time
import re
from datetime import datetime
from typing import List, Dict, Optional
import logging

# Configuração de logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SeleniumTipMinerScraper:
    def __init__(self, headless: bool = True):
        self.base_url = "https://www.tipminer.com/br/historico/estrelabet/spaceman"
        self.driver = None
        self.headless = headless
        
    def setup_driver(self):
        """Configura o driver do Selenium."""
        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
        
        try:
            # Usar webdriver-manager para baixar automaticamente o ChromeDriver
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.implicitly_wait(10)
            logger.info("Driver do Selenium configurado com sucesso")
        except Exception as e:
            logger.error(f"Erro ao configurar o driver: {e}")
            raise
    
    def load_page(self) -> bool:
        """Carrega a página do TipMiner."""
        try:
            logger.info(f"Carregando página: {self.base_url}")
            self.driver.get(self.base_url)
            
            # Aguardar o carregamento da página
            WebDriverWait(self.driver, 20).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Aguardar um pouco mais para o JavaScript carregar os dados
            time.sleep(5)
            
            logger.info("Página carregada com sucesso")
            return True
            
        except TimeoutException:
            logger.error("Timeout ao carregar a página")
            return False
        except Exception as e:
            logger.error(f"Erro ao carregar a página: {e}")
            return False
    
    def extract_results(self) -> List[Dict]:
        """Extrai os resultados da página carregada."""
        results = []
        
        try:
            # Aguardar os elementos dos resultados carregarem
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "button"))
            )
            
            # Procurar por botões que contêm os resultados
            buttons = self.driver.find_elements(By.TAG_NAME, "button")
            logger.info(f"Encontrados {len(buttons)} botões na página")
            
            for i, button in enumerate(buttons):
                try:
                    text = button.text.strip()
                    
                    # Padrão para identificar resultados: multiplicador + horário
                    # Exemplo: "1,37x122:31:37" ou similar
                    pattern = r'(\d+[,\.]\d+x)(\d*)(\d{2}:\d{2}:\d{2})'
                    match = re.search(pattern, text)
                    
                    if match:
                        multiplier = match.group(1)
                        sequence = match.group(2) if match.group(2) else str(i)
                        time_str = match.group(3)
                        
                        result = {
                            'multiplier': multiplier,
                            'sequence': int(sequence) if sequence.isdigit() else i,
                            'time': time_str,
                            'timestamp': datetime.now().isoformat(),
                            'raw_text': text
                        }
                        results.append(result)
                        
                except Exception as e:
                    logger.debug(f"Erro ao processar botão {i}: {e}")
                    continue
            
            # Se não encontrou resultados com o padrão anterior, tentar uma abordagem mais ampla
            if not results:
                logger.info("Tentando extrair dados de todo o texto da página...")
                page_text = self.driver.find_element(By.TAG_NAME, "body").text
                
                # Procurar por multiplicadores e horários no texto completo
                multiplier_pattern = r'(\d+[,\.]\d+x)'
                time_pattern = r'(\d{2}:\d{2}:\d{2})'
                
                multipliers = re.findall(multiplier_pattern, page_text)
                times = re.findall(time_pattern, page_text)
                
                logger.info(f"Encontrados {len(multipliers)} multiplicadores e {len(times)} horários no texto")
                
                # Combinar multiplicadores e horários
                min_length = min(len(multipliers), len(times))
                for i in range(min_length):
                    result = {
                        'multiplier': multipliers[i],
                        'sequence': i + 1,
                        'time': times[i],
                        'timestamp': datetime.now().isoformat(),
                        'raw_text': f"{multipliers[i]} {times[i]}"
                    }
                    results.append(result)
            
            # Ordenar por sequência (mais recente primeiro)
            results.sort(key=lambda x: x['sequence'], reverse=True)
            
            logger.info(f"Extraídos {len(results)} resultados")
            return results
            
        except TimeoutException:
            logger.error("Timeout ao aguardar elementos da página")
            return []
        except Exception as e:
            logger.error(f"Erro ao extrair resultados: {e}")
            return []
    
    def collect_data(self) -> List[Dict]:
        """Coleta os dados completos."""
        try:
            self.setup_driver()
            
            if not self.load_page():
                return []
            
            results = self.extract_results()
            return results
            
        finally:
            if self.driver:
                self.driver.quit()
                logger.info("Driver do Selenium fechado")
    
    def save_to_json(self, data: List[Dict], filename: str = None) -> str:
        """Salva os dados em um arquivo JSON."""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"spaceman_results_selenium_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Dados salvos em {filename}")
        return filename

def main():
    """Função principal para teste do scraper."""
    scraper = SeleniumTipMinerScraper(headless=True)
    
    # Coletar dados
    results = scraper.collect_data()
    
    if results:
        # Salvar em arquivo JSON
        filename = scraper.save_to_json(results)
        
        # Exibir alguns resultados
        print(f"\nÚltimos 10 resultados coletados:")
        for i, result in enumerate(results[:10]):
            print(f"{i+1}. {result['multiplier']} às {result['time']} (seq: {result['sequence']})")
    else:
        print("Nenhum resultado foi coletado.")

if __name__ == "__main__":
    main()

