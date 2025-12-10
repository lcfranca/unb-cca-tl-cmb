# ==============================================================================
# Makefile - Automação do projeto UnB CCA
# ==============================================================================

PYTHON := .venv/bin/python
PANDOC := pandoc

# Diretórios
DATA_DIR := data
PROCESSED_DIR := $(DATA_DIR)/processed
OUTPUT_DIR := $(DATA_DIR)/outputs
FIGURES_DIR := $(OUTPUT_DIR)/figures
TABLES_DIR := $(OUTPUT_DIR)/tables

# Arquivos de saída
PDF := output/artigo.pdf

# ==============================================================================
# TARGETS PRINCIPAIS
# ==============================================================================

.PHONY: all data analysis figures tables pdf clean install check help

## all: Pipeline completo (dados → análise → assets → PDF)
all: test pdf
	@echo ""
	@echo "✓ Pipeline completo executado com sucesso!"
	@echo "  PDF gerado em: $(PDF)"

## test: Executa testes de auditoria
test:
	@echo "Executando testes de auditoria..."
	$(PYTHON) tests/test_audit_calculations.py

## data: Processa os dados financeiros
data:
	@echo "Processando dados..."
	$(PYTHON) src/processing/02_data_processing.py

## analysis: Placeholder para análise
analysis:
	@echo "Análise de dados (implementar conforme necessidade)"

## figures: Gera figuras para o artigo
figures: data
	@echo "Gerando figuras..."
	$(PYTHON) src/analysis/03_analysis_generation.py

## tables: Gera tabelas para o artigo
tables: data
	@echo "Gerando tabelas..."
	$(PYTHON) src/analysis/04_table_generation.py

## pdf: Compila documento PDF
pdf: figures tables
	@echo "Compilando PDF..."
	@mkdir -p output
	$(PANDOC) content/artigo.md --defaults=defaults.yaml --defaults=pdf.yaml -o $(PDF)
	@echo "✓ PDF gerado em: $(PDF)"

## clean: Remove artefatos gerados
clean:
	rm -rf output/*
	rm -rf $(FIGURES_DIR)/*
	rm -rf $(TABLES_DIR)/*
