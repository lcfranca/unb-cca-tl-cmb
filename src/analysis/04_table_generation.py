import sys
import pandas as pd
import numpy as np
import json
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent.parent))
from src.core.config import PROJECT_ROOT

def calculate_indicators(df):
    """Calcula indicadores financeiros avançados."""
    # Fix: Recalculate Total Liabilities (Passivo Exigível) as Assets - Equity
    # The raw data 'total_liabilities_nominal' likely included Equity (Total Liab & Equity)
    df['total_liabilities_real'] = df['total_assets_nominal'] - df['pl_fim']
    
    # 1. Rentabilidade
    df['roe_nominal'] = df['net_income'] / df['pl_fim'] # Using Ending Equity for consistency with text
    df['roe_corrected'] = df['net_income_corrected'] / df['pl_corrected']
    
    df['roa_nominal'] = df['net_income'] / df['total_assets_nominal']
    df['roa_corrected'] = df['net_income_corrected'] / (df['total_assets_nominal'] + df['c_ap'])
    
    df['margin_nominal'] = df['net_income'] / df['net_revenue_nominal']
    df['margin_corrected'] = df['net_income_corrected'] / df['net_revenue_nominal']
    
    # DuPont Components
    df['asset_turnover_nominal'] = df['net_revenue_nominal'] / df['total_assets_nominal']
    df['asset_turnover_corrected'] = df['net_revenue_nominal'] / (df['total_assets_nominal'] + df['c_ap'])
    
    df['leverage_nominal'] = df['total_assets_nominal'] / df['pl_fim']
    df['leverage_corrected'] = (df['total_assets_nominal'] + df['c_ap']) / df['pl_corrected']

    # 2. Estrutura e Solvência
    df['debt_equity_nominal'] = df['total_liabilities_real'] / df['pl_fim']
    df['debt_equity_corrected'] = df['total_liabilities_real'] / df['pl_corrected']
    
    df['imob_pl_nominal'] = df['ap_fim'] / df['pl_fim']
    df['imob_pl_corrected'] = df['ap_corrected'] / df['pl_corrected']
    
    df['debt_asset_nominal'] = df['total_liabilities_real'] / df['total_assets_nominal']
    df['debt_asset_corrected'] = df['total_liabilities_real'] / (df['total_assets_nominal'] + df['c_ap'])

    return df

def format_currency_br(val):
    """Formata moeda no padrão brasileiro (R$ 1.234,56)."""
    s = f"{val:,.2f}"
    s = s.replace(',', 'X').replace('.', ',').replace('X', '.')
    return f"R\$ {s}"

def format_percent_br(val):
    """Formata porcentagem no padrão brasileiro (12,34%)."""
    s = f"{val*100:.2f}"
    s = s.replace('.', ',')
    return f"{s}\%"

def format_number_br(val):
    """Formata número decimal no padrão brasileiro (1,23)."""
    s = f"{val:.2f}"
    s = s.replace('.', ',')
    return s

def generate_quarterly_table():
    """Gera a tabela de detalhamento trimestral (Tab 3)."""
    # Load data
    raw_dir = PROJECT_ROOT / "data" / "external"
    quarterly_path = raw_dir / "PETR4_quarterly.json"
    ipca_path = raw_dir / "ipca_series.json"
    output_dir = PROJECT_ROOT / "data" / "outputs" / "tables"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    if not quarterly_path.exists():
        print("Quarterly data not found.")
        return

    with open(quarterly_path, 'r') as f:
        q_data = json.load(f)
    
    with open(ipca_path, 'r') as f:
        ipca_data = json.load(f)
        
    # Re-calculate logic (simplified for table generation)
    df_ipca = pd.DataFrame(ipca_data)
    df_ipca['data'] = pd.to_datetime(df_ipca['data'], format="%d/%m/%Y")
    df_ipca['valor'] = df_ipca['valor'].astype(str).str.replace(',', '.').astype(float)
    
    def get_cum_inf(start, end):
        mask = (df_ipca['data'] > start) & (df_ipca['data'] <= end)
        return (1 + df_ipca.loc[mask, 'valor']/100).prod() - 1

    dates = {
        'start': pd.Timestamp('2022-12-31'),
        'q1': pd.Timestamp('2023-03-31'),
        'q2': pd.Timestamp('2023-06-30'),
        'q3': pd.Timestamp('2023-09-30'),
        'q4': pd.Timestamp('2023-12-31')
    }
    
    factors = {
        '1º Trimestre': get_cum_inf(dates['q1'], dates['q4']),
        '2º Trimestre': get_cum_inf(dates['q2'], dates['q4']),
        '3º Trimestre': get_cum_inf(dates['q3'], dates['q4']),
        '4º Trimestre': 0.0
    }
    
    bs_quarterly = q_data['results'][0]['balanceSheetHistoryQuarterly']
    quarters = {}
    for entry in bs_quarterly:
        quarters[entry.get('endDate')] = entry
        
    # Get AP values
    def get_ap(entry):
        return (entry.get('propertyPlantEquipment', 0) or 0) + \
               (entry.get('intangibleAssets', 0) or 0) + \
               (entry.get('longTermInvestments', 0) or 0)

    # Need start value (from annual or inferred)
    with open(raw_dir / "PETR4_financials.json", 'r') as f:
        annual = json.load(f)
    bs_start = annual['results'][0]['balanceSheetHistory'][1] # 2022
    ap_start = get_ap(bs_start)
    
    ap_q1 = get_ap(quarters['2023-03-31'])
    ap_q2 = get_ap(quarters['2023-06-30'])
    ap_q3 = get_ap(quarters['2023-09-30'])
    ap_q4 = get_ap(quarters['2023-12-31'])
    
    deltas = {
        '1º Trimestre': ap_q1 - ap_start,
        '2º Trimestre': ap_q2 - ap_q1,
        '3º Trimestre': ap_q3 - ap_q2,
        '4º Trimestre': ap_q4 - ap_q3
    }
    
    # Build DataFrame
    rows = []
    for q in ['1º Trimestre', '2º Trimestre', '3º Trimestre', '4º Trimestre']:
        delta = deltas[q]
        factor = factors[q]
        correction = delta * factor
        rows.append({
            'Período': q,
            'Variação AP': delta,
            'Fator IPCA': factor,
            'Correção': correction
        })
        
    df_q = pd.DataFrame(rows)
    
    # Format
    df_q['Variação AP'] = df_q['Variação AP'].apply(format_currency_br)
    df_q['Fator IPCA'] = df_q['Fator IPCA'].apply(format_percent_br)
    df_q['Correção'] = df_q['Correção'].apply(format_currency_br)
    
    latex_q = df_q.to_latex(
        index=False,
        column_format='lccc',
        caption='Detalhamento da Correção Trimestral do Ativo Permanente',
        label='tbl:quarterly',
        position='h',
        escape=False
    )
    
    with open(output_dir / "tab3_quarterly.tex", "w") as f:
        f.write(latex_q)
    print(f"Tabela 3 gerada em {output_dir / 'tab3_quarterly.tex'}")

def generate_latex_tables(df, output_dir):
    """Gera tabelas em LaTeX (booktabs)."""
    row = df.iloc[0]
    
    # Tabela 1: Comparativo Patrimonial
    data_t1 = {
        'Conta': ['Ativo Total', 'Ativo Permanente', 'Patrimônio Líquido', 'Lucro Líquido'],
        'Valor Nominal': [
            row['total_assets_nominal'],
            row['ap_fim'],
            row['pl_fim'],
            row['net_income']
        ],
        'Valor Corrigido': [
            row['total_assets_nominal'] + row['c_ap'],
            row['ap_corrected'],
            row['pl_corrected'],
            row['net_income_corrected']
        ],
        'Variação': [
            ((row['total_assets_nominal'] + row['c_ap'])/row['total_assets_nominal'])-1,
            (row['ap_corrected']/row['ap_fim'])-1,
            (row['pl_corrected']/row['pl_fim'])-1,
            (row['net_income_corrected']/row['net_income'])-1
        ]
    }
    
    df_t1 = pd.DataFrame(data_t1)
    
    # Formatação
    df_t1['Valor Nominal'] = df_t1['Valor Nominal'].apply(format_currency_br)
    df_t1['Valor Corrigido'] = df_t1['Valor Corrigido'].apply(format_currency_br)
    df_t1['Variação'] = df_t1['Variação'].apply(format_percent_br)
    
    # Exportar Tabela 1
    latex_t1 = df_t1.to_latex(
        index=False,
        column_format='lccc',
        caption='Variação das Principais Contas Patrimoniais',
        label='tbl:comparativo',
        position='h',
        escape=False # Permitir %
    )
    
    with open(output_dir / "tab1_comparativo.tex", "w") as f:
        f.write(latex_t1)
        
    # Markdown Tabela 1
    md_t1 = df_t1.to_markdown(index=False)
    with open(output_dir / "tab1_comparativo.md", "w") as f:
        f.write(md_t1)

    # Tabela 2: Indicadores
    data_t2 = {
        'Indicador': ['ROE', 'Margem Líquida', 'Giro do Ativo', 'Alavancagem Financeira', 'Endividamento Geral'],
        'Nominal': [
            row['roe_nominal'],
            row['margin_nominal'],
            row['asset_turnover_nominal'],
            row['leverage_nominal'],
            row['debt_asset_nominal']
        ],
        'Corrigido': [
            row['roe_corrected'],
            row['margin_corrected'],
            row['asset_turnover_corrected'],
            row['leverage_corrected'],
            row['debt_asset_corrected']
        ]
    }
    
    df_t2 = pd.DataFrame(data_t2)
    df_t2['Diferença'] = df_t2['Corrigido'] - df_t2['Nominal']
    
    # Formatação
    def fmt_ind(val, is_percent=True):
        if is_percent:
            return format_percent_br(val)
        return f"{format_number_br(val)}x"
        
    df_t2['Nominal'] = df_t2.apply(lambda x: fmt_ind(x['Nominal'], x['Indicador'] not in ['Giro do Ativo', 'Alavancagem Financeira']), axis=1)
    df_t2['Corrigido'] = df_t2.apply(lambda x: fmt_ind(x['Corrigido'], x['Indicador'] not in ['Giro do Ativo', 'Alavancagem Financeira']), axis=1)
    
    df_t2['Diferença'] = df_t2.apply(lambda x: f"{format_number_br(x['Diferença']*100)} pp" if x['Indicador'] not in ['Giro do Ativo', 'Alavancagem Financeira'] else format_number_br(x['Diferença']), axis=1)

    latex_t2 = df_t2.to_latex(
        index=False,
        column_format='lccc',
        caption='Impacto da Correção nos Indicadores Financeiros',
        label='tbl:indicadores',
        position='h',
        escape=False
    )
    
    with open(output_dir / "tab2_indicadores.tex", "w") as f:
        f.write(latex_t2)
        
    # Markdown Tabela 2
    md_t2 = df_t2.to_markdown(index=False)
    with open(output_dir / "tab2_indicadores.md", "w") as f:
        f.write(md_t2)

def main():
    processed_dir = PROJECT_ROOT / "data" / "processed"
    output_dir = PROJECT_ROOT / "data" / "outputs" / "tables"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    input_path = processed_dir / "cmb_financials.csv"
    if not input_path.exists():
        print("Dados processados não encontrados.")
        return
        
    df = pd.read_csv(input_path)
    df = calculate_indicators(df)
    
    generate_latex_tables(df, output_dir)
    generate_quarterly_table() # Call the new function
    print("Tabelas geradas com sucesso.")

if __name__ == "__main__":
    main()
