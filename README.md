# Agente de Inteligência Competitiva (Web Scraping + LLM + Power BI)

Pipeline automatizado em Python que coleta avaliações públicas de aplicativos na Google Play Store, utiliza a API do Google Gemini para classificar sentimentos e extrair os principais motivos de elogio ou reclamação em JSON estruturado, e alimenta um painel executivo no Power BI.

![Dashboard de Inteligência Competitiva](./dashboard.png)

## O Problema
Empresas gastam horas lendo e categorizando manualmente comentários de clientes e concorrentes para identificar falhas de produto, entrega ou atendimento. Este projeto conecta IA generativa a um problema real de negócio, transformando texto livre em indicadores prontos para decisão.

## Arquitetura do Projeto
1. **Coleta (Web Scraping):** Extração de avaliações recentes via `google-play-scraper` (neste case, o aplicativo do Mercado Livre `com.mercadolibre`).
2. **Processamento com IA (LLM):** Análise via SDK `google-genai` utilizando o modelo `gemini-3.5-flash-lite` com saída estruturada garantida pelo `pydantic` (JSON).
   - Sentimento (`Positivo`, `Neutro` ou `Negativo`)
   - Score de sentimento (`1` a `5`)
   - Resumo curto gerado pela IA
   - Até 3 motivos principais padronizados
3. **Tratamento e Armazenamento:** Exportação para CSV (`utf-8-sig`, separador `;`) com `pandas`, seguida de modelagem no Power Query (tabela auxiliar com `Unpivot` nas 3 colunas de motivos e filtro de valores vazios).
4. **Visualização (BI):** Dashboard executivo em dark mode com background criado no Figma e filtros interativos de sentimento.

## Principais Insights da Amostra
- **Total de avaliações analisadas:** 13
- **Nota média dos usuários:** 3,85
- **Score médio da IA:** 3,62
- **Distribuição de sentimento:** 61,54% Positivo | 30,77% Negativo | 7,69% Neutro
- **Top 3 motivos identificados:** Usabilidade, Entrega e Atendimento

## Tecnologias Utilizadas
- Python
- Google Play Scraper
- Google Gemini API (`google-genai`)
- Pydantic
- Pandas
- Power BI (Power Query e DAX)
- Figma (design do background em dark mode)

## Como Executar Localmente
1. Clone o repositório e instale as dependências:
   ```bash
   pip install google-genai pydantic pandas google-play-scraper
