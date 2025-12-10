# UnB CCA - Teoria do Lucro
## CMB-TL: Análise de Correção Monetária de Balanços (Caso Petrobras 2023)

Este documento técnico descreve a arquitetura, instalação e operação do trabalho de análise desenvolvido para a disciplina de Teoria do Lucro da Universidade de Brasília (UnB).

O projeto implementa um framework reprodutível para avaliar os impactos da inflação nas demonstrações financeiras, aplicando a metodologia da Correção Monetária de Balanços (CMB) da Lei nº 6.404/1976 ao caso da Petrobras (PETR4) no exercício de 2023.

---

## 1. Visão Geral do Projeto

### 1.1 Objetivo Científico
O objetivo central deste trabalho é quantificar a "ilusão nominal" — a distorção causada pela ausência de correção monetária em ambientes inflacionários. A investigação responde à seguinte questão:

> "Qual a magnitude das distorções nos indicadores de rentabilidade e estrutura de capital da Petrobras em 2023 decorrentes da não aplicação da Correção Monetária de Balanços?"

### 1.2 Metodologia
A abordagem metodológica consiste na reconstrução das demonstrações financeiras da Petrobras utilizando o algoritmo de correção integral (Lei nº 6.404/1976), revogado em 1995. O estudo compara os valores nominais (Lei nº 9.249/1995) com os valores corrigidos pelo IPCA, utilizando dados trimestrais para maior precisão (Refino Metodológico).

---

## 2. Arquitetura do Sistema

O sistema foi projetado seguindo o padrão de arquitetura **"Data as Interface"**, priorizando a reprodutibilidade, auditabilidade e desacoplamento de componentes.

### 2.1 Princípios de Design
1.  **Imutabilidade dos Dados Brutos**: Os dados originais (`data/raw` e `data/external`) são preservados para garantir a integridade da fonte.
2.  **Desacoplamento via Sistema de Arquivos**: Módulos de processamento comunicam-se exclusivamente através de arquivos JSON/CSV em disco.
3.  **Orquestração Declarativa**: Todo o fluxo de trabalho é gerenciado via `GNU Make`.
4.  **Idempotência**: A execução repetida do pipeline produz resultados determinísticos.

### 2.2 Estrutura de Diretórios

```plaintext
unb-cca-tl-cmb/
├── configs/                # Parâmetros de configuração (YAML)
├── content/                # Texto do artigo (Markdown)
├── data/                   # Camada de persistência de dados
│   ├── external/           # Dados obtidos via API (Brapi, BCB)
│   ├── processed/          # Dados calculados (CMB, RCM)
│   └── outputs/            # Artefatos finais (Tabelas, Figuras)
├── docs/                   # Documentação auxiliar
├── src/                    # Código-fonte da aplicação
│   ├── analysis/           # Geração de análises e tabelas
│   ├── core/               # Configurações e utilitários
│   └── processing/         # Coleta e processamento de dados (ETL)
├── templates/              # Templates LaTeX para formatação ABNT
├── Makefile                # Orquestrador de build
├── requirements.txt        # Dependências Python
└── README.md               # Documentação principal
```

---

## 3. Requisitos do Sistema

### 3.1 Dependências de Sistema (Nível OS)

O projeto depende de ferramentas de compilação e processamento de texto.

#### Linux (Debian/Ubuntu)
```bash
sudo apt-get update
sudo apt-get install -y make python3-venv python3-pip pandoc texlive-full
```

#### Windows
Recomenda-se a utilização do **WSL2 (Windows Subsystem for Linux)**. Caso utilize Windows nativo, instale Python 3.10+, Make, Pandoc e MiKTeX.

### 3.2 Dependências Python
O projeto requer **Python 3.10+**. As bibliotecas são listadas em `requirements.txt`:

-   **Processamento**: `pandas`, `numpy`
-   **Coleta de Dados**: `requests`
-   **Visualização**: `matplotlib`, `seaborn`
-   **Configuração**: `pyyaml`, `python-dotenv`

---

## 4. Guia de Instalação e Execução

### Passo 1: Clonagem do Repositório

```bash
git clone https://github.com/lcfranca/unb-cca-tl-cmb.git
cd unb-cca-tl-cmb
```

### Passo 2: Configuração do Ambiente

Crie e ative o ambiente virtual:

```bash
python3 -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows
```

### Passo 3: Instalação de Pacotes

```bash
pip install -r requirements.txt
```

### Passo 4: Configuração de Credenciais

Copie o arquivo de exemplo e configure (se necessário, para acesso à API Brapi):

```bash
cp .env.example .env
```

### Passo 5: Execução do Pipeline

O comando abaixo executará todo o fluxo, desde a coleta de dados até a geração do PDF:

```bash
make all
```

---

## 5. Comandos de Operação (Makefile)

| Comando | Descrição Técnica | Artefatos Gerados |
| :--- | :--- | :--- |
| `make all` | **Execução Completa.** Coleta, processa e compila. | `output/artigo.pdf` |
| `make data` | **ETL.** Coleta dados da Brapi/BCB e calcula CMB. | `data/processed/*.csv` |
| `make analysis` | **Análise.** Gera gráficos e tabelas LaTeX. | `data/outputs/figures/*`, `tables/*` |
| `make pdf` | **Compilação.** Converte Markdown para PDF (ABNT). | `output/artigo.pdf` |
| `make clean` | **Limpeza.** Remove artefatos gerados. | *N/A* |

---

**Universidade de Brasília (UnB)**
Departamento de Ciências Contábeis e Atuariais (CCA)
*Disciplina: Teoria do Lucro*
