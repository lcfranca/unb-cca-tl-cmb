"""
CMB-TL - Módulo de Análise de Correção Monetária de Balanços
============================================================

Este pacote implementa o framework para análise de efeitos inflacionários
em demonstrações financeiras (Caso Petrobras 2023).

Arquitetura:
    - core/: Módulos centrais (config, data_loader, scoring, capm)
    - assets/: Geradores de figuras e tabelas

Uso:
    from src.core.config import get_config, AnalysisConfig
    from src.core.data_loader import YahooFinanceLoader
"""

from src.core.config import (
    Config,
    AnalysisConfig,
    ProjectPaths,
    get_config,
    get_paths,
    get_analysis,
)

__all__ = [
    "Config",
    "AnalysisConfig",
    "ProjectPaths",
    "get_config",
    "get_paths",
    "get_analysis",
]
