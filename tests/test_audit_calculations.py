import unittest
import json
import sys
import pandas as pd
from pathlib import Path

# Add project root to path to allow imports
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.append(str(PROJECT_ROOT))

import importlib.util
spec = importlib.util.spec_from_file_location("data_processing", PROJECT_ROOT / "src" / "processing" / "02_data_processing.py")
data_processing = importlib.util.module_from_spec(spec)
sys.modules["data_processing"] = data_processing
spec.loader.exec_module(data_processing)
extract_financial_values = data_processing.extract_financial_values

DATA_PATH = PROJECT_ROOT / "data" / "external" / "PETR4_financials.json"

class TestFinancialAudit(unittest.TestCase):
    
    def setUp(self):
        if not DATA_PATH.exists():
            self.skipTest(f"Data file not found: {DATA_PATH}")
            
        with open(DATA_PATH, "r") as f:
            self.data = json.load(f)
            
        # Extract 2023 data for manual verification
        results = self.data.get("results", [])
        if not results:
            self.fail("No results found in JSON")
            
        history = results[0].get("balanceSheetHistory", [])
        self.data_2023 = None
        for entry in history:
            if entry.get("endDate") == "2023-12-31" or entry.get("date") == "2023-12-31":
                self.data_2023 = entry
                break
        
        if not self.data_2023:
            self.fail("2023 data not found in balanceSheetHistory")

    def test_ativo_permanente_composition(self):
        """
        Verifica se o Ativo Permanente é composto pela soma de:
        Imobilizado + Intangível + Investimentos
        """
        row = self.data_2023
        
        imobilizado = row.get("propertyPlantEquipment", 0) or 0
        intangivel = row.get("intangibleAssets", 0) or 0
        investimentos = row.get("longTermInvestments", 0) or 0
        
        expected_ap = imobilizado + intangivel + investimentos
        
        # Executar a função do sistema
        extracted = extract_financial_values(self.data, year=2023)
        ap_system = extracted["ap_fim"]
        
        self.assertEqual(ap_system, expected_ap, 
                         f"O Ativo Permanente ({ap_system}) deve ser igual à soma das contas ({expected_ap})")

    def test_accounting_identity_assets(self):
        """
        Verifica a identidade: Ativo Total = Ativo Circulante + Ativo Não Circulante (Long Term Assets)
        Nota: A API Brapi possui um campo 'nonCurrentAssets' que parece inconsistente/inflado.
        O campo correto que fecha a conta com o Ativo Total é 'longTermAssets'.
        """
        row = self.data_2023
        
        total_assets = row.get("totalAssets", 0) or 0
        current_assets = row.get("totalCurrentAssets", 0) or 0
        # Na API Brapi, 'longTermAssets' + 'totalCurrentAssets' = 'totalAssets'
        # 'nonCurrentAssets' inclui valores duplicados ou incorretos.
        long_term_assets = row.get("longTermAssets", 0) or 0
        
        calculated_assets = current_assets + long_term_assets
        
        diff = abs(total_assets - calculated_assets)
        tolerance = total_assets * 0.001 
        
        self.assertLess(diff, tolerance, 
                        f"Ativo Total ({total_assets}) diverge da soma Circulante + Longo Prazo ({calculated_assets})")

    def test_accounting_identity_liabilities_equity(self):
        """
        Verifica a identidade: Ativo Total = Passivo Exigível + Patrimônio Líquido
        """
        row = self.data_2023
        
        total_assets = row.get("totalAssets", 0) or 0
        
        # Passivo Exigível
        current_liab = row.get("totalCurrentLiabilities", 0) or 0
        non_current_liab = row.get("nonCurrentLiabilities", 0) or 0
        total_liabilities_real = current_liab + non_current_liab
        
        # Patrimônio Líquido
        equity = row.get("totalStockholderEquity", 0) or 0
        minority_interest = row.get("minorityInterest", 0) or 0
        
        # Total Liabilities & Equity
        total_liab_equity = total_liabilities_real + equity + minority_interest
        
        diff = abs(total_assets - total_liab_equity)
        tolerance = total_assets * 0.01 # 1% tolerance due to potential minority interest or other adjustments
        
        self.assertLess(diff, tolerance,
                        f"Ativo Total ({total_assets}) diverge de Passivo + PL ({total_liab_equity})")

    def test_net_income_consistency(self):
        """
        Verifica se o Lucro Líquido extraído pelo sistema corresponde ao da DRE de 2023.
        """
        # Extract from Income Statement
        results = self.data.get("results", [])[0]
        is_history = results.get("incomeStatementHistory", [])
        is_2023 = None
        for entry in is_history:
            if entry.get("endDate") == "2023-12-31" or entry.get("date") == "2023-12-31":
                is_2023 = entry
                break
                
        if not is_2023:
            self.skipTest("2023 Income Statement data not found")
            
        net_income_api = is_2023.get("netIncome", 0)
        
        extracted = extract_financial_values(self.data, year=2023)
        net_income_system = extracted["net_income"]
        
        self.assertEqual(net_income_system, net_income_api,
                         "Lucro Líquido do sistema deve corresponder ao da API")

if __name__ == "__main__":
    unittest.main()
