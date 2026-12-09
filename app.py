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

# --- INTERFACE DO USUÁRIO (UI) ---
app_ui = ui.page_fluid(
    ui.tags.head(
        ui.tags.style(
            """
            body { background-color: #f8f9fa; padding-top: 20px; }
            .card { margin-bottom: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
            .resposta-box {
                background-color: #eef4ff;
                border-left: 4px solid #0d6efd;
                padding: 15px;
                border-radius: 4px;
                margin-top: 15px;
            }
            """
        )
    ),
    ui.h2("Reposição 3 — Análise de Vendas e Lucro (2024)"),
    ui.p(f"Base de dados carregada: {arquivo_csv.name} ({len(df)} registros)"),
    ui.navset_card_tab(
        # QUESTÃO 1
        ui.nav_panel(
            "Questão 1: Barras (Produto)",
            ui.h4("Vendas Totais por Produto"),
            output_widget("plot_q1"),
            ui.div(
                ui.h5("Resumo dos Valores:"),
                ui.p(
                    "1º Livros: R$ 29.378,79 | "
                    "2º Roupas: R$ 26.148,39 | "
                    "3º Alimentos: R$ 23.414,17 | "
                    "4º Eletrônicos: R$ 21.858,62"
                ),
                class_="resposta-box",
            ),
        ),
        # QUESTÃO 2
        ui.nav_panel(
            "Questão 2: Barras Empilhadas",
            ui.h4("Total de Vendas por Produto e Categoria"),
            output_widget("plot_q2"),
            ui.div(
                ui.h5("Respostas:"),
                ui.tags.ul(
                    ui.tags.li(
                        ui.strong("Livros: "),
                        "A categoria Econômico domina com R$ 12.352,95 (seguida muito de perto por Premium, com R$ 12.171,01; Standard tem R$ 4.854,83).",
                    ),
                    ui.tags.li(
                        ui.strong("Eletrônicos: "),
                        "A categoria Standard domina com R$ 8.530,81 (seguida por Econômico com R$ 7.113,88 e Premium com R$ 6.213,93).",
                    ),
                ),
                class_="resposta-box",
            ),
        ),
        # QUESTÃO 3
        ui.nav_panel(
            "Questão 3: Scatter (Qtd × Vendas)",
            ui.h4("Relação entre Quantidade e Vendas"),
            output_widget("plot_q3"),
            ui.div(
                ui.h5("Respostas:"),
                ui.p(
                    ui.strong("Existe relação? "),
                    "Não. A nuvem de pontos está totalmente dispersa e a correlação linear de Pearson é praticamente nula (r = -0,019)."
                ),
                ui.p(
                    ui.strong("Faz sentido? Por quê? "),
                    "Em um cenário comercial real, esperaríamos uma correlação positiva (mais unidades vendidas = maior faturamento). "
                    "No entanto, neste conjunto de dados (provavelmente sintético/simulado para fins didáticos), os valores de quantidade e vendas foram gerados de forma independente, sem vínculo de preço unitário fixo."
                ),
                class_="resposta-box",
            ),
        ),
        # QUESTÃO 4
        ui.nav_panel(
            "Questão 4: Histograma (Lucro)",
            ui.h4("Distribuição do Lucro (nbins=20)"),
            output_widget("plot_q4"),
            ui.div(
                ui.h5("Respostas:"),
                ui.p(
                    ui.strong("A distribuição é simétrica? "),
                    "Não. Ela apresenta assimetria positiva (à direita), com coeficiente de assimetria de +0,69. "
                    "A média (R$ 259,96) está deslocada à direita da mediana (R$ 231,12), pois há maior concentração de lucros baixos/moderados e uma cauda longa para valores altos."
                ),
                ui.p(
                    ui.strong("Há outliers? "),
                    "Sim, há 1 outlier superior evidente isolado na extremidade direita do histograma: uma venda de Alimentos (Premium) com lucro de R$ 731,32 (acima do limite superior de R$ 676,25 pelo critério IQR)."
                ),
                class_="resposta-box",
            ),
        ),
        # QUESTÃO 5
        ui.nav_panel(
            "Questão 5: Boxplot (Lucro/Região)",
            ui.h4("Distribuição do Lucro por Região"),
            output_widget("plot_q5"),
            ui.div(
                ui.h5("Respostas:"),
                ui.p(
                    ui.strong("Qual região tem maior mediana de lucro? "),
                    "A região Sul possui a maior mediana de lucro (R$ 268,79), seguida por Oeste (R$ 231,51), Leste (R$ 230,19) e Norte (R$ 205,89)."
                ),
                ui.p(
                    ui.strong("Alguma tem outliers visíveis? "),
                    "Não. Quando analisados separadamente por região, nenhum grupo apresenta pontos fora dos limites dos bigodes (whiskers) do boxplot (o máximo de R$ 731,32 na região Leste ainda fica dentro do limite superior daquele subgrupo)."
                ),
                class_="resposta-box",
            ),
        ),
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
