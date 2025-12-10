"""
Módulo de Coleta de Dados.

Responsável por coletar dados financeiros (Brapi) e inflação (BCB) para o período de 2023.
"""

import os
import sys
import json
import requests
import yaml
from pathlib import Path
from datetime import datetime

sys.path.append(str(Path(__file__).parent.parent.parent))
from src.core.config import EnvConfig, PROJECT_ROOT

def load_params():
    params_path = PROJECT_ROOT / "configs" / "params.yaml"
    with open(params_path, "r") as f:
        return yaml.safe_load(f)

def fetch_brapi_data(ticker: str, token: str) -> dict:
    """Busca dados fundamentais na Brapi API (Anual e Trimestral)."""
    print(f"Coletando dados da Brapi para {ticker}...")
    
    # Módulos necessários para Balanço e DRE (Anual e Trimestral)
    modules = "balanceSheetHistory,incomeStatementHistory,balanceSheetHistoryQuarterly"
    url = f"https://brapi.dev/api/quote/{ticker}"
    
    params = {"modules": modules}
    if token:
        params["token"] = token
        
    response = requests.get(url, params=params)
    if response.status_code != 200:
        raise Exception(f"Erro Brapi: {response.status_code} - {response.text}")
        
    return response.json()

def fetch_bcb_inflation(series_code: int, start_date: str, end_date: str) -> list:
    """Busca série histórica de inflação (IPCA) no BCB."""
    print(f"Coletando inflação (Série {series_code}) do BCB...")
    
    dt_start = datetime.strptime(start_date, "%Y-%m-%d").strftime("%d/%m/%Y")
    dt_end = datetime.strptime(end_date, "%Y-%m-%d").strftime("%d/%m/%Y")
    
    url = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{series_code}/dados"
    params = {
        "formato": "json",
        "dataInicial": dt_start,
        "dataFinal": dt_end
    }
    
    response = requests.get(url, params=params)
    if response.status_code != 200:
        raise Exception(f"Erro BCB: {response.status_code} - {response.text}")
        
    return response.json()

def main():
    params = load_params()
    env = EnvConfig()
    
    analysis_cfg = params["analysis"]
    ticker = analysis_cfg["ticker"]
    # Garantir período 2023 completo para inflação
    start_date = analysis_cfg["start_date"] 
    end_date = analysis_cfg["end_date"]
    inflation_code = analysis_cfg["inflation_series_code"]
    
    # 1. Coleta Financeira
    token = os.getenv("BRAPI_TOKEN", env.brapi_token)
    financial_data = fetch_brapi_data(ticker, token)
    
    # Salvar dados financeiros
    raw_dir = PROJECT_ROOT / "data" / "external"
    raw_dir.mkdir(parents=True, exist_ok=True)
    
    with open(raw_dir / f"{ticker}_financials.json", "w") as f:
        json.dump(financial_data, f, indent=2)
        
    # 2. Coleta Inflação
    inflation_data = fetch_bcb_inflation(inflation_code, start_date, end_date)
    
    with open(raw_dir / "ipca_series.json", "w") as f:
        json.dump(inflation_data, f, indent=2)
        
    print("Coleta finalizada com sucesso.")

if __name__ == "__main__":
    main()
