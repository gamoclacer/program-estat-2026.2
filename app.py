from pathlib import Path
import pandas as pd
import plotly.express as px
from shiny import App, ui
from shinywidgets import output_widget, render_widget

# Carregamento do dataset (suporta ambos os nomes de arquivo)
arquivo_csv = (
    Path("dados_vendas_2024.csv")
    if Path("dados_vendas_2024.csv").exists()
    else Path("vendas.csv")
)
df = pd.read_csv(arquivo_csv)

# --- INTERFACE DO USUÁRIO (UI) — TUDO NA MESMA PÁGINA ---
app_ui = ui.page_fluid(
    ui.tags.head(
        ui.tags.style(
            """
            body { background-color: #f4f6f9; padding: 24px; }
            .questao-card {
                background: #ffffff;
                border-radius: 10px;
                padding: 20px;
                margin-bottom: 28px;
                box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
            }
            .resposta-box {
                background-color: #eef4ff;
                border-left: 4px solid #0d6efd;
                padding: 14px 18px;
                border-radius: 4px;
                margin-top: 14px;
            }
            """
        )
    ),
    ui.div(
        ui.h1("Reposição 3 — Análise de Vendas e Lucro (2024)"),
        ui.p(f"Base carregada: {arquivo_csv.name} ({len(df)} registros)"),
        style="margin-bottom: 24px;",
    ),
    # --- QUESTÃO 1 ---
    ui.div(
        ui.h3("Questão 1 — Barras: vendas totais por produto"),
        output_widget("plot_q1"),
        ui.div(
            ui.strong("Resumo: "),
            "Livros lidera com R$ 29.378,79, seguido por Roupas (R$ 26.148,39), "
            "Alimentos (R$ 23.414,17) e Eletrônicos (R$ 21.858,62).",
            class_="resposta-box",
        ),
        class_="questao-card",
    ),
    # --- QUESTÃO 2 ---
    ui.div(
        ui.h3("Questão 2 — Barras empilhadas: vendas por produto e categoria"),
        output_widget("plot_q2"),
        ui.div(
            ui.strong("Respostas: "),
            "Em Livros, a categoria Econômico domina com R$ 12.352,95 (bem próxima de Premium, com R$ 12.171,01; Standard soma R$ 4.854,83). "
            "Em Eletrônicos, a categoria Standard domina com R$ 8.530,81 (seguida por Econômico com R$ 7.113,88 e Premium com R$ 6.213,93).",
            class_="resposta-box",
        ),
        class_="questao-card",
    ),
    # --- QUESTÃO 3 ---
    ui.div(
        ui.h3("Questão 3 — Scatter: quantidade × vendas"),
        output_widget("plot_q3"),
        ui.div(
            ui.strong("Existe relação? Faz sentido? Por quê? "),
            "Não há relação linear visível nem estatística (correlação de Pearson r = -0,019). "
            "Na prática comercial não faria sentido, já que mais unidades vendidas costumam gerar maior faturamento; "
            "aqui isso ocorre porque os dados são sintéticos e quantidade e vendas foram geradas sem vínculo direto de preço unitário.",
            class_="resposta-box",
        ),
        class_="questao-card",
    ),
    # --- QUESTÃO 4 ---
    ui.div(
        ui.h3("Questão 4 — Histograma: distribuição do lucro"),
        output_widget("plot_q4"),
        ui.div(
            ui.strong("A distribuição é simétrica? Há outliers? "),
            "Não é simétrica: possui assimetria positiva à direita (skew = +0,69), com média (R$ 259,96) acima da mediana (R$ 231,12). "
            "Sim, há 1 outlier superior isolado à direita: uma venda de Alimentos (Premium) com lucro de R$ 731,32.",
            class_="resposta-box",
        ),
        class_="questao-card",
    ),
    # --- QUESTÃO 5 ---
    ui.div(
        ui.h3("Questão 5 — Boxplot: lucro por região"),
        output_widget("plot_q5"),
        ui.div(
            ui.strong("Maior mediana e outliers: "),
            "A região Sul tem a maior mediana de lucro (R$ 268,79), seguida por Oeste (R$ 231,51), Leste (R$ 230,19) e Norte (R$ 205,89). "
            "Nenhuma região apresenta outliers visíveis fora dos bigodes do boxplot quando analisadas separadamente.",
            class_="resposta-box",
        ),
        class_="questao-card",
    ),
)


# --- SERVIDOR (SERVER) ---
def server(input, output, session):
    @render_widget
    def plot_q1():
        df_q1 = (
            df.groupby("produto", as_index=False)["vendas"]
            .sum()
            .sort_values("vendas", ascending=False)
        )
        fig = px.bar(
            df_q1,
            x="produto",
            y="vendas",
            color="produto",
            text_auto=".2f",
            title="Total de Vendas por Produto",
            labels={"produto": "Produto", "vendas": "Total de Vendas (R$)"},
        )
        fig.update_layout(showlegend=False)
        return fig

    @render_widget
    def plot_q2():
        df_q2 = df.groupby(["produto", "categoria"], as_index=False)["vendas"].sum()
        fig = px.bar(
            df_q2,
            x="produto",
            y="vendas",
            color="categoria",
            barmode="stack",
            title="Total de Vendas por Produto e Categoria",
            labels={
                "produto": "Produto",
                "vendas": "Total de Vendas (R$)",
                "categoria": "Categoria",
            },
        )
        return fig

    @render_widget
    def plot_q3():
        fig = px.scatter(
            df,
            x="quantidade",
            y="vendas",
            color="produto",
            hover_data=["regiao", "lucro"],
            title="Quantidade vs. Vendas por Produto",
            labels={
                "quantidade": "Quantidade Vendida",
                "vendas": "Valor das Vendas (R$)",
                "produto": "Produto",
            },
        )
        return fig

    @render_widget
    def plot_q4():
        media_lucro = df["lucro"].mean()
        fig = px.histogram(
            df,
            x="lucro",
            nbins=20,
            title="Distribuição do Lucro",
            labels={"lucro": "Lucro (R$)", "count": "Frequência"},
        )
        fig.add_vline(
            x=media_lucro,
            line_dash="dash",
            line_color="red",
            annotation_text=f"Média: R$ {media_lucro:.2f}",
            annotation_position="top right",
        )
        return fig

    @render_widget
    def plot_q5():
        fig = px.box(
            df,
            x="regiao",
            y="lucro",
            color="regiao",
            title="Distribuição do Lucro por Região",
            labels={"regiao": "Região", "lucro": "Lucro (R$)"},
        )
        return fig


app = App(app_ui, server)
