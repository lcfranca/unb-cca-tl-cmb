"""
Módulo de Análise e Geração de Artefatos (Visualizações e Tabelas).

Gera gráficos (Seaborn) e tabelas (Markdown) para o artigo com foco em UX e Data Viz.
"""

import sys
import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import matplotlib.dates as mdates
import seaborn as sns
import yaml
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent.parent))
from src.core.config import PROJECT_ROOT

# =============================================================================
# CONFIGURAÇÃO DE ESTILO (ESTADO DA ARTE)
# =============================================================================

def load_params():
    params_path = PROJECT_ROOT / "configs" / "params.yaml"
    with open(params_path, "r") as f:
        return yaml.safe_load(f)

PARAMS = load_params()
COLORS = PARAMS['visualization']['colors']

def set_style():
    # Academic Style Configuration
    style = PARAMS['visualization']['style']
    font_family = PARAMS['visualization']['font_family']
    font_serif = PARAMS['visualization']['font_serif']
    
    if style == "academic":
        sns.set_theme(style="white", context="paper")
        plt.rcParams['font.family'] = font_family
        plt.rcParams['font.serif'] = font_serif
        plt.rcParams['font.size'] = 12
        plt.rcParams['axes.titlesize'] = 12
        plt.rcParams['axes.labelsize'] = 10
        plt.rcParams['xtick.labelsize'] = 10
        plt.rcParams['ytick.labelsize'] = 10
        plt.rcParams['legend.fontsize'] = 10
        
        # Remove spines
        plt.rcParams['axes.spines.top'] = False
        plt.rcParams['axes.spines.right'] = False
        plt.rcParams['axes.spines.left'] = True
        plt.rcParams['axes.spines.bottom'] = True
        
        # Grid (Minimal or None for academic)
        plt.rcParams['axes.grid'] = False
        
        # Colors
        plt.rcParams['axes.edgecolor'] = 'black'
        plt.rcParams['xtick.color'] = 'black'
        plt.rcParams['ytick.color'] = 'black'
        plt.rcParams['text.color'] = 'black'
        plt.rcParams['axes.labelcolor'] = 'black'

def format_currency(x, pos=None):
    """Formata valores em Bilhões (B)."""
    return f'R$ {x/1e9:.0f}B'

# =============================================================================
# CÁLCULO DE INDICADORES
# =============================================================================
def calculate_indicators(df):
    """Calcula indicadores financeiros avançados."""
    # Cálculo do Passivo Exigível (Total Assets - Equity)
    df['total_liabilities_real'] = df['total_assets_nominal'] - df['pl_fim']

    # 1. Rentabilidade
    df['roe_nominal'] = df['net_income'] / df['pl_fim']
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
    # Endividamento (Passivo / PL) - QUANTO MENOR MELHOR
    df['debt_equity_nominal'] = df['total_liabilities_real'] / df['pl_fim']
    df['debt_equity_corrected'] = df['total_liabilities_real'] / df['pl_corrected']
    
    # Imobilização do PL (Ativo Permanente / PL) - QUANTO MENOR MELHOR (Geralmente, indica liquidez)
    # Mas no contexto de CMB, mostra a exposição à correção.
    df['imob_pl_nominal'] = df['ap_fim'] / df['pl_fim']
    df['imob_pl_corrected'] = df['ap_corrected'] / df['pl_corrected']
    
    # Endividamento Geral (Passivo / Ativo Total) - QUANTO MENOR MELHOR
    df['debt_asset_nominal'] = df['total_liabilities_real'] / df['total_assets_nominal']
    df['debt_asset_corrected'] = df['total_liabilities_real'] / (df['total_assets_nominal'] + df['c_ap'])

    return df

# =============================================================================
# VISUALIZAÇÕES
# =============================================================================

def plot_inflation_chart(output_dir):
    """Fig 1: Dinâmica da Inflação (Area Chart)."""
    raw_dir = PROJECT_ROOT / "data" / "external"
    with open(raw_dir / "ipca_series.json", "r") as f:
        data = json.load(f)
    
    df = pd.DataFrame(data)
    df['data'] = pd.to_datetime(df['data'], format="%d/%m/%Y")
    df['valor'] = pd.to_numeric(df['valor'])
    df = df.sort_values('data')
    df_2023 = df[(df['data'] >= '2023-01-01') & (df['data'] <= '2023-12-31')].copy()
    
    df_2023['acumulado'] = ((1 + df_2023['valor']/100).cumprod() - 1) * 100
    
    fig, ax1 = plt.subplots(figsize=(10, 6))
    
    ax1.fill_between(df_2023['data'], df_2023['acumulado'], color=COLORS['nominal'], alpha=0.1)
    ax1.plot(df_2023['data'], df_2023['acumulado'], color=COLORS['nominal'], linewidth=3, label='IPCA Acumulado')
    
    ax2 = ax1.twinx()
    ax2.bar(df_2023['data'], df_2023['valor'], color=COLORS['neutral'], alpha=0.3, width=20)
    ax2.set_ylim(0, df_2023['valor'].max() * 3) 
    ax2.axis('off')
    
    final_val = df_2023['acumulado'].iloc[-1]
    ax1.annotate(f'Acumulado:\n{final_val:.2f}%', 
                 xy=(df_2023['data'].iloc[-1], final_val), 
                 xytext=(-40, 10), textcoords='offset points',
                 color=COLORS['nominal'], fontweight='bold', 
                 bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=COLORS['nominal'], alpha=0.8))

    ax1.set_title("Dinâmica Inflacionária - 2023", loc='left', fontsize=16, fontweight='bold', pad=20)
    ax1.set_ylabel("Variação Acumulada (%)")
    ax1.yaxis.set_major_formatter(mtick.PercentFormatter())
    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%b'))
    ax1.xaxis.set_major_locator(mdates.MonthLocator())
    ax1.set_xlabel("Mês", fontsize=12)
    
    plt.tight_layout()
    plt.savefig(output_dir / "fig1_inflation.pdf")
    plt.savefig(output_dir / "fig1_inflation.png", dpi=300)
    plt.close()

def plot_patrimonial_multiples(df, output_dir):
    """Fig 2: Small Multiples Slope Chart (Resolvendo Overlap)."""
    row = df.iloc[0]
    
    items = [
        {'Label': 'Ativo Total', 'Nominal': row['total_assets_nominal'], 'Corrected': row['total_assets_nominal'] + row['c_ap']},
        {'Label': 'Ativo Permanente', 'Nominal': row['ap_fim'], 'Corrected': row['ap_corrected']},
        {'Label': 'Patrimônio Líquido', 'Nominal': row['pl_fim'], 'Corrected': row['pl_corrected']}
    ]
    
    # Criar 3 subplots lado a lado
    fig, axes = plt.subplots(1, 3, figsize=(15, 6), constrained_layout=True)
    
    for ax, item in zip(axes, items):
        nom = item['Nominal']
        cor = item['Corrected']
        change = (cor / nom - 1) * 100
        
        # Linha
        ax.plot([0, 1], [nom, cor], color=COLORS['neutral'], linewidth=3, alpha=0.7, marker='o', markersize=10)
        
        # Cores dos pontos
        ax.scatter([0], [nom], color=COLORS['nominal'], s=150, zorder=3)
        ax.scatter([1], [cor], color=COLORS['corrected'], s=150, zorder=3)
        
        # Labels (Direita das bolas, fonte maior)
        ax.text(0.08, nom, f"{format_currency(nom)}", ha='left', va='center', color=COLORS['nominal'], fontweight='bold', fontsize=14)
        ax.text(1.08, cor, f"{format_currency(cor)}", ha='left', va='center', color=COLORS['corrected'], fontweight='bold', fontsize=14)
        
        # Delta Label (No meio da linha)
        mid_y = (nom + cor) / 2
        ax.text(0.5, mid_y, f"+{change:.1f}%", ha='right', va='bottom', color=COLORS['positive'], fontweight='bold', fontsize=12, bbox=dict(facecolor='white', edgecolor='none', alpha=0.7))

        # Configuração do Eixo
        ax.set_xlim(-0.2, 1.8) # Aumentar limite para caber labels
        ax.set_xticks([0, 1])
        ax.set_xticklabels(['Nominal', 'Corrigido'], fontsize=12)
        ax.set_yticks([])
        ax.spines['left'].set_visible(False)
        ax.spines['bottom'].set_visible(False)
        ax.grid(False)
        
        # Título do Subplot
        ax.set_title(item['Label'], fontsize=15, fontweight='bold', color='#333333')

    fig.suptitle("Reavaliação Patrimonial por Grupo de Contas (2023)", fontsize=18, fontweight='bold', y=1.05)
    
    plt.savefig(output_dir / "fig2_slope.pdf")
    plt.savefig(output_dir / "fig2_slope.png", dpi=300)
    plt.close()

def plot_indicators_impact(df, output_dir):
    """Fig 3: Impacto nos Indicadores (Diverging Bars)."""
    row = df.iloc[0]
    
    # Dados: (Label, Nominal, Corrected, IsPct)
    data = [
        ('ROE', row['roe_nominal'], row['roe_corrected'], True),
        ('ROA', row['roa_nominal'], row['roa_corrected'], True),
        ('Margem Líquida', row['margin_nominal'], row['margin_corrected'], True),
        ('Imobilização do PL', row['imob_pl_nominal'], row['imob_pl_corrected'], True),
        ('Endividamento Geral', row['debt_asset_nominal'], row['debt_asset_corrected'], True),
    ]
    
    labels = [x[0] for x in data]
    deltas = []
    colors = []
    
    for item in data:
        nom = item[1]
        cor = item[2]
        is_pct = item[3]
        
        diff = cor - nom
        val = diff * 100 if is_pct else diff
        deltas.append(val)
        
        # Color logic: Strict Delta (Positive = Green, Negative = Red)
        # Matching fig7_heatmap pattern
        c = COLORS['positive'] if diff >= 0 else COLORS['negative']
        colors.append(c)

    y = np.arange(len(labels))
    
    fig, ax = plt.subplots(figsize=(13, 7))
    
    # Adjust layout: More space on left for Y-labels, more on right for table
    plt.subplots_adjust(left=0.22, right=0.72)
    
    # Bars
    bars = ax.barh(y, deltas, color=colors, alpha=0.85, height=0.5)
    
    # Center line
    ax.axvline(0, color='black', linewidth=0.8, linestyle='-')
    
    # Delta Labels
    for i, bar in enumerate(bars):
        width = bar.get_width()
        val_fmt = "{:+.2f} pp" if data[i][3] else "{:+.2f}x"
        
        # Position label above the bar to avoid overlap with Y-axis labels
        # Using the tip of the bar as X reference
        ax.text(width, bar.get_y() + bar.get_height() + 0.02, val_fmt.format(width),
                ha='center', va='bottom',
                fontweight='bold', color=colors[i], fontsize=11)

    # Y Axis
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=12, fontweight='bold')
    ax.set_xlabel("Variação (pp ou x)", fontsize=12)
    ax.set_title("Impacto da Inflação nos Indicadores", loc='left', fontsize=16, fontweight='bold', pad=20)
    
    # Right Side Table (Nominal -> Corrigido)
    # Header
    fig.text(0.85, 0.89, "Nominal → Corrigido", ha='center', fontsize=12, fontweight='bold', color='#2c3e50')
    
    for i, item in enumerate(data):
        nom = item[1] * 100 if item[3] else item[1]
        cor = item[2] * 100 if item[3] else item[2]
        fmt = "{:.1f}% → {:.1f}%" if item[3] else "{:.2f}x → {:.2f}x"
        text_str = fmt.format(nom, cor)
        
        # Position further right to avoid overlap with bars/labels
        ax.text(1.25, i, text_str, transform=ax.get_yaxis_transform(),
                ha='center', va='center', fontsize=11,
                bbox=dict(facecolor='white', edgecolor=COLORS['corrected'], linewidth=1, boxstyle='round,pad=0.4'))

    # Spines
    ax.spines['right'].set_visible(False)
    ax.spines['top'].set_visible(False)
    
    plt.savefig(output_dir / "fig3_indicators.pdf")
    plt.savefig(output_dir / "fig3_indicators.png", dpi=300)
    plt.close()

def plot_waterfall_chart(df, output_dir):
    """Fig 4: Decomposição do Lucro (Waterfall)."""
    row = df.iloc[0]
    
    net_income = row['net_income']
    rcm = row['rcm']
    adjusted_income = row['net_income_corrected']
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    p1 = ax.bar(0, net_income, color=COLORS['nominal'], width=0.6, label='Nominal')
    color_rcm = COLORS['positive'] if rcm > 0 else COLORS['negative']
    p2 = ax.bar(1, rcm, bottom=net_income, color=color_rcm, width=0.6, label='Efeito Inflacionário')
    p3 = ax.bar(2, adjusted_income, color=COLORS['corrected'], width=0.6, label='Ajustado')
    
    ax.plot([0, 1], [net_income, net_income], color='grey', linestyle='--', linewidth=1)
    ax.plot([1, 2], [net_income + rcm, net_income + rcm], color='grey', linestyle='--', linewidth=1)
    
    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels(['Lucro Líquido\nNominal', 'Resultado da\nCorreção Monetária', 'Lucro Líquido\nAjustado'], fontsize=11)
    
    def annotate_bar(rects, val, is_delta=False):
        for rect in rects:
            height = rect.get_height()
            if is_delta:
                y_pos = rect.get_y() + height/2
                va = 'center'
                color = 'white'
            else:
                y_pos = rect.get_y() + height + (net_income * 0.05)
                va = 'bottom'
                color = 'black'
                
            ax.text(rect.get_x() + rect.get_width()/2., y_pos,
                    f'R$ {val/1e9:.1f}B',
                    ha='center', va=va, fontweight='bold', color=color)

    annotate_bar(p1, net_income)
    annotate_bar(p2, rcm, is_delta=True)
    annotate_bar(p3, adjusted_income)
    
    ax.set_title("Impacto da Inflação no Resultado (2023)", loc='left', fontsize=16, fontweight='bold', pad=20)
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(format_currency))
    ax.set_ylim(0, max(net_income, adjusted_income) * 1.2)
    
    plt.tight_layout()
    plt.savefig(output_dir / "fig4_waterfall.pdf")
    plt.savefig(output_dir / "fig4_waterfall.png", dpi=300)
    plt.close()

def plot_dupont_bridge(df, output_dir):
    """Bridge do ROE via DuPont (Margem, Giro, Alavancagem)."""
    row = df.iloc[0]
    
    margin_n = row['margin_nominal']
    margin_c = row['margin_corrected']
    
    giro_n = row['asset_turnover_nominal']
    giro_c = row['asset_turnover_corrected']
    
    lev_n = row['leverage_nominal']
    lev_c = row['leverage_corrected']
    
    roe_n = row['roe_nominal']
    roe_c = row['roe_corrected']

    blocks_n = [("Margem", margin_n), ("Giro", giro_n), ("Alavancagem", lev_n)]
    blocks_c = [("Margem", margin_c), ("Giro", giro_c), ("Alavancagem", lev_c)]

    labels = [b[0] for b in blocks_n]
    vals_n = [b[1] for b in blocks_n]
    vals_c = [b[1] for b in blocks_c]

    x = np.arange(len(labels))
    width = 0.36

    fig, ax = plt.subplots(figsize=(11, 6))
    ax.bar(x - width/2, vals_n, width, label="Nominal", color=COLORS["nominal"], alpha=0.82)
    ax.bar(x + width/2, vals_c, width, label="Corrigido", color=COLORS["corrected"], alpha=0.82)

    for i, v in enumerate(vals_n):
        ax.text(x[i] - width/2, v + 0.015, f"{v:.2f}", ha="center", va="bottom", fontsize=10, color='black')
    for i, v in enumerate(vals_c):
        ax.text(x[i] + width/2, v + 0.015, f"{v:.2f}", ha="center", va="bottom", fontsize=10, color='black')

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontweight="bold")
    ax.set_ylabel("Fatores do ROE")
    ax.set_title("Decomposição DuPont do ROE (Nominal vs. Corrigido)", loc="left", fontweight="bold")
    ax.legend(frameon=False, loc="upper left", ncol=2)

    # Insight card (Posicionado entre Margem e Giro, na área vazia)
    ax.text(0.5, 1.5, f"ROE Nominal: {roe_n:.1%}\nROE Corrigido: {roe_c:.1%}\nΔ Total: {(roe_c-roe_n):+.1%}",
             ha="center", va="center", fontsize=12,
             bbox={"facecolor": "white", "edgecolor": COLORS["corrected"], "linewidth": 1, "alpha": 0.9, "pad": 8})

    plt.tight_layout()
    plt.savefig(output_dir / "fig5_dupont.pdf")
    plt.savefig(output_dir / "fig5_dupont.png", dpi=300)
    plt.close()

def plot_leverage_butterfly(df, output_dir):
    """Gráfico butterfly: estrutura de capital antes/depois (passivo vs PL)."""
    row = df.iloc[0]
    
    debt_n = row["total_liabilities_real"]
    equity_n = row["pl_fim"]
    assets_n = row["total_assets_nominal"]

    debt_c = row["total_liabilities_real"]
    equity_c = row["pl_corrected"]
    assets_c = row["total_assets_nominal"] + row["c_ap"]

    pct_n = [debt_n / assets_n * 100, equity_n / assets_n * 100]
    pct_c = [debt_c / assets_c * 100, equity_c / assets_c * 100]
    labels = ["Passivo", "Patrimônio"]

    fig, ax = plt.subplots(figsize=(9, 6))
    y = np.arange(len(labels))
    ax.barh(y - 0.18, pct_n, color=COLORS["nominal"], height=0.32, label="Nominal")
    ax.barh(y + 0.18, pct_c, color=COLORS["corrected"], height=0.32, label="Corrigido")

    for i, v in enumerate(pct_n):
        ax.text(v + 0.5, y[i] - 0.18, f"{v:.1f}%", va="center", ha="left", fontsize=10)
    for i, v in enumerate(pct_c):
        ax.text(v + 0.5, y[i] + 0.18, f"{v:.1f}%", va="center", ha="left", fontsize=10)

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontweight="bold")
    ax.set_xlabel("Participação no Ativo")
    ax.set_title("Estrutura de Capital: antes vs. depois da CMB", loc="left", fontweight="bold")
    ax.legend(frameon=False)
    ax.set_xlim(0, 120)
    plt.tight_layout()
    plt.savefig(output_dir / "fig6_structure_butterfly.pdf")
    plt.savefig(output_dir / "fig6_structure_butterfly.png", dpi=300)
    plt.close()

def plot_metric_heatmap(df, output_dir):
    """Heatmap de deltas relativos para múltiplos indicadores-chave."""
    row = df.iloc[0]
    metrics = {
        "ROE": (row["roe_nominal"], row["roe_corrected"]),
        "ROA": (row["roa_nominal"], row["roa_corrected"]),
        "Margem": (row["margin_nominal"], row["margin_corrected"]),
        "Alavancagem": (row["leverage_nominal"], row["leverage_corrected"]),
        "Endividamento": (row["debt_equity_nominal"], row["debt_equity_corrected"]),
    }
    records = []
    for name, (n, c) in metrics.items():
        records.append({"Indicador": name, "Nominal": n, "Corrigido": c, "Delta": (c - n) / abs(n) * 100})
    
    df_metrics = pd.DataFrame(records)
    df_melt = df_metrics.melt(id_vars="Indicador", value_vars=["Nominal", "Corrigido"], var_name="Cenário", value_name="Valor")

    fig, axes = plt.subplots(1, 2, figsize=(12, 6), gridspec_kw={"width_ratios": [2, 1]})
    
    sns.heatmap(df_metrics.set_index("Indicador")[['Delta']], annot=True, fmt="+.1f",
                cmap="RdYlGn", center=0, cbar=False, ax=axes[0])
    axes[0].set_title("Delta Relativo (%) Corrigido vs Nominal", loc="left", fontweight="bold")

    sns.barplot(data=df_melt, x="Valor", y="Indicador", hue="Cenário", palette=[COLORS["nominal"], COLORS["corrected"]], ax=axes[1])
    axes[1].set_title("Níveis Absolutos", loc="left", fontweight="bold")
    axes[1].legend(frameon=False)
    plt.tight_layout()
    plt.savefig(output_dir / "fig7_heatmap.pdf")
    plt.savefig(output_dir / "fig7_heatmap.png", dpi=300)
    plt.close()

def main():
    set_style()
    
    input_dir = PROJECT_ROOT / "data" / "processed"
    output_fig_dir = PROJECT_ROOT / "data" / "outputs" / "figures"
    
    output_fig_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = input_dir / "cmb_financials.csv"
    if not file_path.exists():
        print("Arquivo processado não encontrado.")
        return
        
    df = pd.read_csv(file_path)
    df = calculate_indicators(df)
    
    plot_inflation_chart(output_fig_dir)
    plot_patrimonial_multiples(df, output_fig_dir)
    plot_indicators_impact(df, output_fig_dir)
    plot_waterfall_chart(df, output_fig_dir)
    plot_dupont_bridge(df, output_fig_dir)
    plot_leverage_butterfly(df, output_fig_dir)
    plot_metric_heatmap(df, output_fig_dir)
    
    print("Análise Visual concluída. Artefatos gerados em data/outputs/")

if __name__ == "__main__":
    main()
