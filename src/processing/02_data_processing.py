"""
Módulo de Processamento de Dados e Aplicação da CMB (Lei 6.404/76).

Implementa o algoritmo de correção monetária integral:
RCM = C_AP - C_PL
"""

import sys
import json
import pandas as pd
import numpy as np
import yaml
from pathlib import Path
from datetime import datetime

sys.path.append(str(Path(__file__).parent.parent.parent))
from src.core.config import PROJECT_ROOT

def load_params():
    params_path = PROJECT_ROOT / "configs" / "params.yaml"
    with open(params_path, "r") as f:
        return yaml.safe_load(f)

def process_inflation_data(file_path):
    """Calcula coeficientes de correção (Theta) a partir do IPCA."""
    if not file_path.exists():
        raise FileNotFoundError("Dados de inflação não encontrados.")
        
    with open(file_path, 'r') as f:
        data = json.load(f)
        
    df = pd.DataFrame(data)
    df['data'] = pd.to_datetime(df['data'], format="%d/%m/%Y")
    df['valor'] = pd.to_numeric(df['valor'])
    df = df.sort_values('data')
    
    # Filtrar para 2023
    df_2023 = df[(df['data'] >= '2023-01-01') & (df['data'] <= '2023-12-31')]
    
    # Theta Full: Acumulado do ano
    # Produtorio (1 + taxa) - 1
    theta_full = (1 + df_2023['valor']/100).prod() - 1
    
    # Theta Avg: Média geométrica para fluxos lineares
    # Aproximação: sqrt(1 + theta_full) - 1
    theta_avg = np.sqrt(1 + theta_full) - 1
    
    return theta_full, theta_avg, df_2023

def get_cumulative_inflation(df_ipca, start_date, end_date):
    """Calcula inflação acumulada entre duas datas."""
    mask = (df_ipca['data'] > start_date) & (df_ipca['data'] <= end_date)
    df_period = df_ipca.loc[mask]
    if df_period.empty:
        return 0.0
    return (1 + df_period['valor']/100).prod() - 1

def calculate_correction_quarterly(quarterly_path, df_ipca, ap_start, pl_start):
    """Calcula correção usando dados trimestrais (Refino Metodológico)."""
    print("Tentando cálculo refinado (trimestral)...")
    try:
        with open(quarterly_path, 'r') as f:
            q_data = json.load(f)
            
        bs_quarterly = q_data['results'][0]['balanceSheetHistoryQuarterly']
        
        # Mapear trimestres de 2023
        quarters = {}
        for entry in bs_quarterly:
            d = entry.get('endDate')
            if d in ['2023-03-31', '2023-06-30', '2023-09-30', '2023-12-31']:
                quarters[d] = entry
                
        if len(quarters) != 4:
            print(f"Aviso: Dados trimestrais incompletos (encontrados {len(quarters)}/4). Revertendo para anual.")
            return None, None

        # Datas
        dates = {
            'start': pd.Timestamp('2022-12-31'),
            'q1': pd.Timestamp('2023-03-31'),
            'q2': pd.Timestamp('2023-06-30'),
            'q3': pd.Timestamp('2023-09-30'),
            'q4': pd.Timestamp('2023-12-31')
        }
        
        # Fatores de Inflação
        factors = {}
        factors['q1'] = get_cumulative_inflation(df_ipca, dates['q1'], dates['q4'])
        factors['q2'] = get_cumulative_inflation(df_ipca, dates['q2'], dates['q4'])
        factors['q3'] = get_cumulative_inflation(df_ipca, dates['q3'], dates['q4'])
        factors['q4'] = 0.0
        factor_full = get_cumulative_inflation(df_ipca, dates['start'], dates['q4'])

        # Função auxiliar para extrair valores
        def get_vals(entry):
            ap = (entry.get('propertyPlantEquipment', 0) or 0) + \
                 (entry.get('intangibleAssets', 0) or 0) + \
                 (entry.get('longTermInvestments', 0) or 0)
            pl = entry.get('totalStockholderEquity', 0) or 0
            return ap, pl

        # Valores Trimestrais
        vals = {}
        vals['q1'] = get_vals(quarters['2023-03-31'])
        vals['q2'] = get_vals(quarters['2023-06-30'])
        vals['q3'] = get_vals(quarters['2023-09-30'])
        vals['q4'] = get_vals(quarters['2023-12-31'])
        
        # --- Cálculo AP ---
        # Correção Saldo Inicial
        c_ap_initial = ap_start * factor_full
        
        # Correção Adições
        deltas_ap = {}
        deltas_ap['q1'] = vals['q1'][0] - ap_start
        deltas_ap['q2'] = vals['q2'][0] - vals['q1'][0]
        deltas_ap['q3'] = vals['q3'][0] - vals['q2'][0]
        deltas_ap['q4'] = vals['q4'][0] - vals['q3'][0]
        
        c_ap_additions = (deltas_ap['q1'] * factors['q1']) + \
                         (deltas_ap['q2'] * factors['q2']) + \
                         (deltas_ap['q3'] * factors['q3']) + \
                         (deltas_ap['q4'] * factors['q4'])
                         
        c_ap_refined = c_ap_initial + c_ap_additions
        
        # --- Cálculo PL ---
        # Correção Saldo Inicial
        c_pl_initial = pl_start * factor_full
        
        # Correção Adições
        deltas_pl = {}
        deltas_pl['q1'] = vals['q1'][1] - pl_start
        deltas_pl['q2'] = vals['q2'][1] - vals['q1'][1]
        deltas_pl['q3'] = vals['q3'][1] - vals['q2'][1]
        deltas_pl['q4'] = vals['q4'][1] - vals['q3'][1]
        
        c_pl_additions = (deltas_pl['q1'] * factors['q1']) + \
                         (deltas_pl['q2'] * factors['q2']) + \
                         (deltas_pl['q3'] * factors['q3']) + \
                         (deltas_pl['q4'] * factors['q4'])
                         
        c_pl_refined = c_pl_initial + c_pl_additions
        
        print(f"Refino Concluído. C_AP: {c_ap_refined:,.2f}, C_PL: {c_pl_refined:,.2f}")
        return c_ap_refined, c_pl_refined

    except Exception as e:
        print(f"Erro no cálculo refinado: {e}")
        return None, None

def extract_financial_values(financial_data, year=2023):
    """Extrai valores nominais de AP e PL para o início e fim do período."""
    # Navegar na estrutura Brapi
    results = financial_data.get('results', [])[0]
    
    # Brapi retorna listas diretas em balanceSheetHistory e incomeStatementHistory
    bs_history = results.get('balanceSheetHistory', [])
    is_history = results.get('incomeStatementHistory', [])
    
    # Converter para DataFrame para facilitar filtro
    df_bs = pd.DataFrame(bs_history)
    df_is = pd.DataFrame(is_history)
    
    # Normalizar datas
    if 'date' in df_bs.columns:
        df_bs['date'] = pd.to_datetime(df_bs['date'])
    elif 'endDate' in df_bs.columns:
        df_bs['date'] = pd.to_datetime(df_bs['endDate'])
        
    if 'date' in df_is.columns:
        df_is['date'] = pd.to_datetime(df_is['date'])
    elif 'endDate' in df_is.columns:
        df_is['date'] = pd.to_datetime(df_is['endDate'])

    # Filtrar Balanços: Início (fim de 2022) e Fim (fim de 2023)
    # Brapi retorna dados anuais geralmente com data de fim de ano
    bs_end = df_bs[df_bs['date'].dt.year == year].iloc[0]
    bs_start = df_bs[df_bs['date'].dt.year == (year - 1)].iloc[0]
    
    # Filtrar DRE: Ano 2023
    is_curr = df_is[df_is['date'].dt.year == year].iloc[0]
    
    # Mapeamento de Contas (Brapi fields -> Variáveis CMB)
    # Ajustar conforme campos reais da API
    
    # Ativo Permanente (AP) = Ativo Não Circulante - Realizável Longo Prazo
    # Brapi: totalNonCurrentAssets - longTermInvestments (aprox) ou usar campos específicos se disponíveis
    # Vamos usar totalNonCurrentAssets como proxy de AP se não tiver detalhe, ou tentar subtrair
    
    def get_ap(row):
        # Ativo Permanente = Imobilizado + Intangível + Investimentos
        # Correção: Não usar nonCurrentAssets pois inclui outros itens e RLP de forma inconsistente na API
        imob = row.get('propertyPlantEquipment', 0) or 0
        intang = row.get('intangibleAssets', 0) or 0
        invest = row.get('longTermInvestments', 0) or 0
        return imob + intang + invest

    ap_ini = get_ap(bs_start)
    ap_fim = get_ap(bs_end)
    
    # Patrimônio Líquido (PL)
    pl_ini = bs_start.get('totalStockholderEquity', 0)
    pl_fim = bs_end.get('totalStockholderEquity', 0)
    
    # Lucro Líquido Nominal
    net_income = is_curr.get('netIncome', 0)
    
    return {
        "ap_ini": ap_ini,
        "ap_fim": ap_fim,
        "pl_ini": pl_ini,
        "pl_fim": pl_fim,
        "net_income": net_income,
        "total_assets_nominal": bs_end.get('totalAssets', 0),
        "total_liabilities_nominal": bs_end.get('totalLiab', 0), # Passivo Exigível Total
        "net_revenue_nominal": is_curr.get('totalRevenue', 0)
    }

def main():
    params = load_params()
    ticker = params["analysis"]["ticker"]
    
    # Caminhos
    raw_dir = PROJECT_ROOT / "data" / "external"
    processed_dir = PROJECT_ROOT / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)
    
    # 1. Processar Inflação
    theta_full, theta_avg, df_ipca = process_inflation_data(raw_dir / "ipca_series.json")
    print(f"IPCA 2023 - Acumulado: {theta_full:.4f}, Médio: {theta_avg:.4f}")
    
    # 2. Processar Dados Financeiros
    with open(raw_dir / f"{ticker}_financials.json", "r") as f:
        fin_data = json.load(f)
        
    values = extract_financial_values(fin_data, year=2023)
    
    # 3. Calcular CMB
    # Método Principal: Refinado (Trimestral)
    quarterly_file = raw_dir / f"{ticker}_quarterly.json"
    c_ap_refined = None
    c_pl_refined = None
    
    if quarterly_file.exists():
        c_ap_refined, c_pl_refined = calculate_correction_quarterly(quarterly_file, df_ipca, values['ap_ini'], values['pl_ini'])
    else:
        print("AVISO: Arquivo de dados trimestrais não encontrado. Tentando buscar...")
        # Aqui poderia chamar o fetch, mas vamos assumir que o pipeline garante isso.
        pass
        
    if c_ap_refined is not None and c_pl_refined is not None:
        print("Usando valores refinados (trimestrais) para CMB.")
        # Recalcular RCM com valores refinados
        rcm = c_ap_refined - c_pl_refined
        lucro_ajustado = values['net_income'] + rcm
        ap_ajustado = values['ap_fim'] + c_ap_refined
        pl_ajustado = values['pl_fim'] + c_pl_refined
        
        cmb_results = {
            "c_ap": c_ap_refined,
            "c_pl": c_pl_refined,
            "rcm": rcm,
            "net_income_corrected": lucro_ajustado,
            "ap_corrected": ap_ajustado,
            "pl_corrected": pl_ajustado,
            "theta_full": theta_full,
            "theta_avg": theta_avg, # Mantém para referência
            "method": "quarterly_refined"
        }
    else:
        raise Exception("Método trimestral falhou e método antigo foi removido. Verifique os dados trimestrais.")
    
    # 4. Consolidar Resultados
    # Unir dicionários
    final_data = {**values, **cmb_results}
    final_data["ticker"] = ticker
    final_data["year"] = 2023
    
    # Criar DataFrame (uma linha por enquanto, expansível para trimestral)
    df_final = pd.DataFrame([final_data])
    
    # Salvar
    output_path = processed_dir / "cmb_financials.csv"
    df_final.to_csv(output_path, index=False)
    print(f"Dados processados salvos em {output_path}")
    print(df_final.T)

if __name__ == "__main__":
    main()
