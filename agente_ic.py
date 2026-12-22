import os
import json
import time
import pandas as pd
from google_play_scraper import reviews, Sort
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

# 1. Estrutura exata do JSON que o Power BI vai ler
class AnaliseAvaliacao(BaseModel):
    sentimento: str = Field(description="Classifique estritamente como: Positivo, Neutro ou Negativo")
    nota_sentimento: int = Field(description="Score de 1 (muito negativo) a 5 (muito positivo)")
    resumo_curto: str = Field(description="Resumo do comentário em até 10 palavras")
    motivo_principal_1: str = Field(description="Principal motivo de reclamação ou elogio (ex: 'Entrega Atrasada', 'App Travando', 'Atendimento', 'Preço', 'Nenhum')")
    motivo_principal_2: str = Field(description="Segundo motivo, se houver, senão 'Nenhum'")
    motivo_principal_3: str = Field(description="Terceiro motivo, se houver, senão 'Nenhum'")

# 2. Função de Coleta (Scraping)
def coletar_avaliacoes_app(app_id: str, quantidade: int = 20):
    print(f"Coletando {quantidade} avaliações recentes de: {app_id}...")
    resultado, _ = reviews(
        app_id,
        lang='pt',
        country='br',
        sort=Sort.NEWEST,
        count=quantidade
    )
    
    dados = []
    for r in resultado:
        dados.append({
            "id_review": r["reviewId"],
            "data": r["at"].strftime("%Y-%m-%d"),
            "nota_usuario": r["score"],
            "comentario": r["content"]
        })
    return dados

# 3. Função de Análise com LLM (Gemini)
def analisar_com_gemini(comentario: str, client: genai.Client) -> dict:
    prompt = f"""
    Analise a seguinte avaliação de um cliente sobre um aplicativo concorrente.
    Extraia o sentimento e até 3 motivos principais de reclamação (ou elogio, se for positivo), 
    usando categorias curtas e padronizadas (ex: 'Lentidão/Bugs', 'Atendimento', 'Taxas/Preços', 'Usabilidade', 'Segurança', 'Entrega').
    
    Avaliação: "{comentario}"
    """
    
    response = client.models.generate_content(
        model='gemini-3.5-flash-lite',
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=AnaliseAvaliacao,
            temperature=0.1,
        ),
    ) # <-- Sem vírgula aqui!
    return json.loads(response.text)

# 4. Fluxo Principal (Pipeline)
def executar_pipeline():
    client = genai.Client()
    app_alvo = "com.mercadolibre"
    avaliacoes = coletar_avaliacoes_app(app_alvo, quantidade=15) # 15 para testar rápido dentro do limite gratuito
    
    resultados_finais = []
    
    print("Processando avaliações com Gemini...")
    for i, item in enumerate(avaliacoes):
        try:
            analise = analisar_com_gemini(item["comentario"], client)
            linha = {**item, **analise}
            resultados_finais.append(linha)
            print(f"[{i+1}/{len(avaliacoes)}] Analisado: {analise['sentimento']} | Motivo 1: {analise['motivo_principal_1']}")
            time.sleep(4.5) # Pausa para respeitar o limite de 15 req/min do Free Tier
        except Exception as e:
            print(f"Erro ao processar review {item['id_review']}: {e}")
            time.sleep(5)
            
    df = pd.DataFrame(resultados_finais)
    nome_arquivo = "inteligencia_competitiva_reviews.csv"
    df.to_csv(nome_arquivo, index=False, encoding="utf-8-sig", sep=";")
    print(f"\nConcluído! {len(resultados_finais)} avaliações salvas em: {nome_arquivo}")

if __name__ == "__main__":
    executar_pipeline()