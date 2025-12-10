# Introdução

A inflação constitui fenômeno macroeconômico de particular relevância para a contabilidade societária, na medida em que a variação do nível geral de preços corrói o poder aquisitivo da moeda e, consequentemente, compromete a comparabilidade temporal das demonstrações financeiras [@iudicibusManualContabilidade2010]. O modelo contábil predominante, fundamentado no custo histórico, embora dotado de objetividade e verificabilidade, padece de limitação estrutural ao agregar, em uma mesma demonstração, valores monetários de distintos poderes de compra [@hendriksenAccountingTheory2007].

No contexto brasileiro, a Correção Monetária de Balanços (CMB) foi instituída pela Lei nº 6.404/1976 como mecanismo de atualização das demonstrações contábeis, visando expurgar os efeitos distorcivos da inflação sobre o patrimônio das sociedades por ações [@brasil1976lei6404]. O procedimento, disciplinado originalmente pelo artigo 185 da referida lei, determinava a correção integral do Ativo Permanente e do Patrimônio Líquido por índices oficiais de inflação, com apuração do denominado "Resultado da Correção Monetária" (RCM) na Demonstração do Resultado do Exercício.

Contudo, a estabilização monetária proporcionada pelo Plano Real ensejou a revogação da obrigatoriedade da CMB pela Lei nº 9.249/1995, sob a premissa de que níveis inflacionários reduzidos não mais justificariam o procedimento [@brasil1995lei9249]. Esta decisão normativa, embora compreensível no contexto de controle inflacionário da época, desconsiderou o efeito cumulativo da inflação sobre ativos de longa duração — particularmente relevante em empresas intensivas em capital, como as do setor de óleo e gás.

O presente estudo propõe-se a investigar empiricamente as distorções decorrentes da não aplicação da CMB nas demonstrações financeiras da Petrobras S.A. (PETR4) no exercício de 2023. A escolha da empresa justifica-se por três fatores: (i) elevada intensidade de capital, com predominância de ativos imobilizados de longa maturação; (ii) relevância sistêmica no mercado de capitais brasileiro, figurando entre as maiores empresas listadas na B3; e (iii) disponibilidade de dados públicos padronizados.

O objetivo geral consiste em demonstrar que, mesmo em cenários de inflação considerada "controlada", o efeito acumulado sobre o patrimônio e os indicadores financeiros é materialmente relevante, configurando o que denominamos "ilusão nominal" — a percepção distorcida da realidade econômica da entidade a partir de demonstrações não corrigidas.

# Referencial Teórico

### A Ilusão Monetária e suas Implicações Contábeis

O conceito de ilusão monetária, originalmente articulado por Irving Fisher em sua obra seminal *The Money Illusion* [@fisherMoneyIllusion1928], descreve a tendência dos agentes econômicos em raciocinar em termos nominais, desconsiderando variações no poder de compra da moeda. No âmbito contábil, esta ilusão manifesta-se quando as demonstrações financeiras, elaboradas a custo histórico, são interpretadas como representações fidedignas da realidade econômica sem o devido ajuste inflacionário.

A literatura contábil clássica reconhece há décadas as limitações do modelo de custo histórico em ambientes inflacionários. Hendriksen e Van Breda [@hendriksenAccountingTheory2007] argumentam que a agregação de valores monetários de diferentes datas em uma mesma demonstração viola o princípio da homogeneidade das unidades de medida, comprometendo a utilidade informacional das demonstrações. Iudícibus [@iudicibusTeoriaContabilidade2015] enfatiza que o custo histórico, embora objetivo, pode tornar-se irrelevante para a tomada de decisão quando a inflação acumulada é significativa.

### O Arcabouço Normativo da CMB no Brasil

A Lei nº 6.404/1976, conhecida como Lei das Sociedades por Ações, representou marco regulatório para a contabilidade brasileira ao institucionalizar a correção monetária obrigatória. O artigo 185, em sua redação original, estabelecia:

> "Nas demonstrações financeiras deverão ser considerados os efeitos da modificação no poder de compra da moeda nacional sobre o valor dos elementos do patrimônio e os resultados do exercício" [@brasil1976lei6404].

O procedimento técnico envolvia a correção das contas do Ativo Permanente (Imobilizado, Investimentos e Intangível) e do Patrimônio Líquido por coeficientes derivados de índices oficiais de inflação. A diferença entre as correções do ativo e do passivo (patrimônio líquido) configurava o Resultado da Correção Monetária, lançado na DRE como receita ou despesa financeira.

A Lei nº 9.249/1995, em seu artigo 4º, revogou a correção monetária das demonstrações financeiras, estabelecendo que "fica revogada a correção monetária das demonstrações financeiras de que tratam a Lei nº 6.404, de 15 de dezembro de 1976, e o Decreto-lei nº 1.598, de 26 de dezembro de 1977" [@brasil1995lei9249]. Esta revogação fundamentou-se na premissa de estabilidade monetária pós-Plano Real.

### Análise DuPont e Decomposição do ROE

A análise DuPont, desenvolvida pela DuPont Corporation na década de 1920, constitui metodologia consagrada para decomposição do Retorno sobre o Patrimônio Líquido (ROE) em seus componentes fundamentais [@palepu2012business]. A formulação clássica estabelece:

$$ROE = \text{Margem Líquida} \times \text{Giro do Ativo} \times \text{Alavancagem Financeira}$$

Ou, em termos algébricos:

$$ROE = \frac{\text{Lucro Líquido}}{\text{Receita Líquida}} \times \frac{\text{Receita Líquida}}{\text{Ativo Total}} \times \frac{\text{Ativo Total}}{\text{Patrimônio Líquido}}$$

Esta decomposição permite identificar as fontes de variação na rentabilidade do capital próprio, distinguindo entre eficiência operacional (margem), intensidade de uso dos ativos (giro) e estrutura de financiamento (alavancagem). No contexto da CMB, a análise DuPont revela-se particularmente útil para isolar os canais pelos quais a correção impacta o ROE.

# Metodologia

### Desenho da Pesquisa

Seguindo o paradigma de pesquisa reproduzível [@buckheitWaveLab1995], todo o código, dados e procedimentos estão disponíveis em repositório público:

> **Repositório:** [https://github.com/lcfranca/unb-cca-mqac](https://github.com/lcfranca/unb-cca-mqac)

O repositório organiza-se com separação clara entre dados brutos (`data/raw/`), processados (`data/processed/`), outputs (`data/outputs/`) e código-fonte (`src/`). A execução completa do pipeline analítico — da coleta de dados à compilação do documento — é automatizada via `make all`. Dependências são especificadas em `requirements.txt` para garantir reprodutibilidade do ambiente computacional.

### Coleta de Dados

Os dados financeiros da Petrobras S.A. foram obtidos por meio da API Brapi[^1], que disponibiliza demonstrações financeiras padronizadas (Balanço Patrimonial e Demonstração do Resultado) das empresas listadas na B3. O período de análise compreende o exercício fiscal de 2023.

A série histórica do Índice Nacional de Preços ao Consumidor Amplo (IPCA) foi coletada diretamente da API do Banco Central do Brasil[^2] (Série 433 do Sistema Gerenciador de Séries Temporais), garantindo precisão e rastreabilidade dos índices utilizados.

### Procedimento de Correção Monetária

O algoritmo de correção segue a metodologia estabelecida pelo artigo 185 da Lei nº 6.404/1976, utilizando dados trimestrais para capturar a sazonalidade dos fluxos de capital[^3]. As etapas são:

**Etapa 1 — Definição do Ativo Permanente (AP):**
O Ativo Permanente é calculado pela soma das contas de Imobilizado, Intangível e Investimentos, conforme estrutura contábil clássica:
$$AP = \text{Imobilizado} + \text{Intangível} + \text{Investimentos}$$

**Etapa 2 — Cálculo dos Coeficientes de Correção ($K_t$):**
São calculados fatores de inflação acumulada ($K_t$) do final de cada trimestre ($t$) até o encerramento do exercício (31/12/2023), utilizando a série histórica diária do IPCA[^4].

**Etapa 3 — Correção do Ativo Permanente (CAP):**
A correção é aplicada sobre o saldo inicial e sobre as variações trimestrais ($\Delta AP_t$):
$$CAP = (AP_{\text{inicial}} \times K_{\text{anual}}) + \sum_{t=1}^{4} (\Delta AP_t \times K_t)$$

**Etapa 4 — Correção do Patrimônio Líquido (CPL):**
O Patrimônio Líquido é corrigido considerando suas variações trimestrais:
$$CPL = (PL_{\text{inicial}} \times K_{\text{anual}}) + \sum_{t=1}^{4} (\Delta PL_t \times K_t)$$

**Etapa 5 — Apuração do Resultado da Correção Monetária (RCM):**
$$RCM = CAP - CPL$$

Se $RCM > 0$, a empresa apresenta ganho inflacionário (ativo permanente supera PL); se $RCM < 0$, há perda inflacionária.

**Etapa 6 — Demonstrações Corrigidas:**
$$\text{Lucro Líquido Corrigido} = \text{Lucro Líquido Nominal} + RCM$$
$$\text{PL Corrigido} = PL_{\text{nominal}} + CPL$$
$$\text{Ativo Total Corrigido} = \text{Ativo Total Nominal} + CAP$$

### Indicadores Calculados

A partir das demonstrações nominais e corrigidas, foram calculados os seguintes indicadores:

- **Rentabilidade:** ROE[^5], ROA, Margem Líquida
- **Estrutura de Capital:** Alavancagem Financeira, Endividamento Geral[^6]
- **Imobilização:** Imobilização do PL
- **Atividade:** Giro do Ativo

### Análise de Materialidade

Para avaliar a relevância das distorções identificadas, adotamos os limiares de materialidade comumente utilizados em auditoria [@messier2016auditing]:

- 5% do Lucro Líquido
- 1% do Ativo Total
- 1% da Receita Líquida

Distorções que excedam estes limiares são classificadas como materialmente relevantes.

## Resultados

### Contexto Econômico: A Dinâmica Inflacionária de 2023

O ano de 2023 apresentou inflação acumulada de 4,62% pelo IPCA, conforme ilustra a Figura 1. Embora dentro da meta estabelecida pelo Conselho Monetário Nacional, este índice representa erosão não desprezível do poder de compra da moeda — particularmente quando aplicado a ativos imobilizados de empresas intensivas em capital.

\begin{figure}[H]
\centering
\includegraphics[width=0.9\textwidth]{data/outputs/figures/fig1_inflation.pdf}
\caption{Dinâmica Inflacionária - IPCA Acumulado 2023}
\label{fig:inflation}
\small Fonte: Elaborado pelo autor.
\end{figure}

A trajetória mensal do IPCA revela concentração inflacionária no primeiro semestre, com arrefecimento subsequente. Para fins de correção monetária, o índice acumulado de 4,62% foi aplicado integralmente às contas do Ativo Permanente e do Patrimônio Líquido.

### Impacto Patrimonial: Reavaliação das Contas

A aplicação da metodologia CMB revelou discrepâncias expressivas entre os valores nominais divulgados e os valores economicamente corrigidos. A Tabela 1 sintetiza as variações nas principais contas patrimoniais:

\input{data/outputs/tables/tab1_comparativo.tex}

A Tabela 3 detalha a composição trimestral da correção do Ativo Permanente e do Patrimônio Líquido, evidenciando o impacto da granularidade temporal no cálculo das adições:

\input{data/outputs/tables/tab3_quarterly.tex}

A Figura 2 ilustra visualmente a magnitude das reavaliações por grupo de contas. Observa-se que o Patrimônio Líquido apresenta a maior variação relativa (+4,56%), refletindo a correção do capital próprio historicamente subavaliado. O Ativo Total, por sua vez, apresenta incremento de 3,15%, correspondente à atualização do Ativo Permanente.

\begin{figure}[H]
\centering
\includegraphics[width=0.95\textwidth]{data/outputs/figures/fig2_slope.pdf}
\caption{Reavaliação Patrimonial por Grupo de Contas}
\label{fig:slope}
\small Fonte: Elaborado pelo autor.
\end{figure}

A análise da estrutura de capital, apresentada na Figura \ref{fig:butterfly}, revela alteração significativa na composição do financiamento da empresa. No cenário nominal, o Endividamento Geral é de 63,62%, enquanto no cenário corrigido esta participação reduz-se para 61,67%, evidenciando reforço do capital próprio.

\begin{figure}[H]
\centering
\includegraphics[width=0.85\textwidth]{data/outputs/figures/fig6_structure_butterfly.pdf}
\caption{Estrutura de Capital: Antes e Depois da CMB}
\label{fig:butterfly}
\small Fonte: Elaborado pelo autor.
\end{figure}

### Impacto no Resultado: Decomposição do Lucro

A correção monetária gerou Resultado da Correção Monetária (RCM) positivo de R$ 15,7 bilhões, refletindo o fato de que o Ativo Permanente da Petrobras supera seu Patrimônio Líquido inicial — característica típica de empresas com elevada intensidade de capital.

A Figura 4 apresenta a decomposição do lucro em formato de cascata (*waterfall*), partindo do Lucro Líquido Nominal (R$ 125,2 bilhões), adicionando o RCM (R$ 15,7 bilhões) e chegando ao Lucro Líquido Corrigido (R$ 140,9 bilhões).

\begin{figure}[H]
\centering
\includegraphics[width=0.9\textwidth]{data/outputs/figures/fig4_waterfall.pdf}
\caption{Decomposição do Lucro: Impacto da Inflação no Resultado}
\label{fig:waterfall}
\small Fonte: Elaborado pelo autor.
\end{figure}

Este resultado implica que o lucro reportado nominalmente subestima em 12,53% o resultado economicamente realizado, configurando distorção materialmente relevante que supera amplamente os limiares de auditoria convencionais.

### Análise de Indicadores

#### Quadro Síntese

A Tabela 2 apresenta o comparativo completo dos indicadores financeiros nos cenários nominal e corrigido:

\input{data/outputs/tables/tab2_indicadores.tex}

#### Visão Geral das Distorções

A Figura 3 apresenta o impacto da correção em formato de barras divergentes, evidenciando a direção e magnitude das variações. Os indicadores de rentabilidade (ROE, ROA, Margem) apresentam variações positivas, enquanto os indicadores de estrutura (Imobilização, Endividamento) apresentam variações negativas — refletindo o efeito de reforço patrimonial decorrente da correção.

\begin{figure}[H]
\centering
\includegraphics[width=0.95\textwidth]{data/outputs/figures/fig3_indicators.pdf}
\caption{Impacto da Inflação nos Indicadores Financeiros}
\label{fig:indicators}
\small Fonte: Elaborado pelo autor.
\end{figure}

#### Decomposição DuPont

A análise DuPont, apresentada na Figura 5, decompõe a variação do ROE em seus três componentes fundamentais. Observa-se que:

- **Margem Líquida:** Aumenta de 24,45% para 27,51% (+3,06 pp), constituindo o principal driver da variação do ROE.
- **Giro do Ativo:** Reduz ligeiramente de 0,49x para 0,47x (-0,01), refletindo o aumento da base de ativos.
- **Alavancagem Financeira:** Reduz de 2,75x para 2,71x (-0,04), evidenciando menor dependência de capital de terceiros.

\begin{figure}[H]
\centering
\includegraphics[width=0.9\textwidth]{data/outputs/figures/fig5_dupont.pdf}
\caption{Decomposição DuPont do ROE}
\label{fig:dupont}
\small Fonte: Elaborado pelo autor.
\end{figure}

O ROE corrigido (35,23%) supera o nominal (32,74%) em 2,50 pontos percentuais. Paradoxalmente, embora a alavancagem reduza (o que tenderia a diminuir o ROE), o efeito é mais do que compensado pelo aumento expressivo da margem líquida.

#### Síntese Visual: Mapa de Calor

A Figura 7 apresenta síntese visual em formato de mapa de calor (*heatmap*), consolidando as variações relativas de todos os indicadores analisados. A escala de cores (verde para variações positivas, vermelho para negativas) permite identificação imediata da direção e intensidade dos impactos.

\begin{figure}[H]
\centering
\includegraphics[width=0.95\textwidth]{data/outputs/figures/fig7_heatmap.pdf}
\caption{Mapa de Calor: Variação Relativa dos Indicadores}
\label{fig:heatmap}
\small Fonte: Elaborado pelo autor.
\end{figure}

## Discussão

### A Materialidade das Distorções

Os resultados evidenciam que as distorções decorrentes da não aplicação da CMB são materialmente relevantes sob qualquer critério de auditoria convencional. O incremento de R$ 15,7 bilhões no lucro líquido representa:

- 12,53% do próprio Lucro Líquido nominal
- 1,49% do Ativo Total
- 3,06% da Receita Líquida

Todos estes valores superam os limiares de materialidade de 5%, 1% e 1%, respectivamente, configurando distorção que, em contexto de auditoria, demandaria ressalva ou ênfase no parecer.

### Implicações para a Análise Fundamentalista

Do ponto de vista do investidor, a "ilusão nominal" identificada possui implicações práticas significativas:

1. **Avaliação de Rentabilidade:** Um analista que avalie a Petrobras exclusivamente por seus números nominais perceberá ROE de 32,74%, quando a rentabilidade economicamente realizada é de 35,23%. Esta subestimação pode conduzir a subvalorização sistemática do ativo.

2. **Análise de Risco:** O Endividamento Geral nominal de 63,62% sugere empresa alavancada, enquanto o valor corrigido de 61,67% revela estrutura menos arriscada. A percepção de risco derivada de demonstrações não corrigidas é, portanto, pessimista em excesso.

3. **Comparabilidade:** A ausência de correção compromete a comparabilidade com empresas de outros países que adotam contabilidade a nível de preços (*price-level accounting*) ou com séries históricas da própria empresa em períodos de correção obrigatória (pré-1996).

### Limitações do Estudo

O presente estudo possui limitações que devem ser reconhecidas:

- **Período Único:** A análise restringe-se ao exercício de 2023, não permitindo inferências sobre tendências temporais.
- **Empresa Única:** Os resultados referem-se especificamente à Petrobras, podendo não ser generalizáveis a outros setores com diferente composição de ativos.
- **Simplificações Metodológicas:** A correção foi aplicada de forma agregada ao Ativo Permanente, sem distinção por data de aquisição de cada ativo — procedimento que, embora consistente com a prática da CMB original, pode introduzir imprecisões.

## Conclusão

Este estudo demonstrou empiricamente que a ausência de correção monetária nas demonstrações financeiras da Petrobras gera distorções materialmente relevantes nos indicadores de rentabilidade e estrutura de capital. A aplicação da metodologia CMB ao exercício de 2023 revelou que:

1. O **Patrimônio Líquido** está subavaliado em 4,56%, comprometendo a percepção da solidez patrimonial da empresa.

2. O **Lucro Líquido** está subestimado em 12,53%, configurando "ilusão nominal" que oculta parte significativa do resultado economicamente realizado.

3. O **ROE**, principal indicador de rentabilidade do capital próprio, eleva-se de 32,74% para 35,23% quando corrigido, com a **margem líquida** constituindo o principal canal de transmissão do efeito inflacionário.

4. A **estrutura de capital**, quando corrigida, revela empresa menos alavancada do que sugerem os números nominais, com redução do endividamento geral de 63,62% para 61,67%.

Estes achados corroboram a tese de que a revogação da CMB em 1995, embora justificável no contexto de estabilização monetária da época, gerou lacuna informacional que persiste até os dias atuais. Em empresas intensivas em capital, como a Petrobras, o efeito acumulado da inflação sobre ativos de longa duração é significativo e merece consideração por parte de analistas, investidores e reguladores.

Recomenda-se que futuras pesquisas ampliem a análise para múltiplos exercícios e empresas, permitindo identificar padrões setoriais e tendências temporais. Adicionalmente, sugere-se investigar a viabilidade de reintrodução da CMB ou de mecanismos alternativos de ajuste inflacionário nas normas contábeis brasileiras.

[^1]: Os dados foram extraídos especificamente através do módulo `balanceSheetHistoryQuarterly` da API Brapi, permitindo a segregação das adições patrimoniais por trimestre. Para o cálculo do Ativo Permanente, foram somados os campos `propertyPlantEquipment` (Imobilizado), `intangibleAssets` (Intangível) e `longTermInvestments` (Investimentos).
[^2]: Utilizou-se a série temporal nº 433 ("Índice nacional de preços ao consumidor amplo - IPCA - variação mensal") do Sistema Gerenciador de Séries Temporais (SGS) do Banco Central do Brasil.
[^3]: Nos casos onde a data exata da transação não é conhecida dentro do trimestre, assume-se implicitamente uma distribuição linear dos fluxos, embora o cálculo efetivo utilize os saldos de fechamento trimestral como *proxy* para as adições líquidas do período.
[^4]: O fator de correção para cada trimestre ($K_t$) corresponde à inflação acumulada entre a data de encerramento do respectivo trimestre e o final do exercício social (31/12/2023). Para o 4º trimestre, o fator é zero, assumindo-se que as adições ocorreram, em média, próximas ao fechamento ou que a inflação residual é imaterial.
[^5]: O Retorno sobre o Patrimônio Líquido (ROE) foi calculado utilizando o Patrimônio Líquido Final ($PL_{fim}$) como denominador em ambos os cenários. No cenário corrigido, utilizou-se o $PL_{corrigido}$ ($PL_{fim} + \text{Correção do PL}$). Esta abordagem foi escolhida para refletir a rentabilidade sobre o capital total acumulado até o encerramento do exercício.
[^6]: Para garantir a consistência da identidade contábil fundamental ($Ativo = Passivo + PL$), o Passivo Exigível Total foi calculado por dedução: $Passivo Total = Ativo Total - Patrimônio Líquido$. Este procedimento visa mitigar eventuais divergências de agregação na fonte de dados primária.

# Referências
