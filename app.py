
'''  DEIXAR TUDO NA MESMA PASTA!
O script procura o arquivo dados_vendas_2024.csv na mesma pasta do app.py
'''

from pathlib import Path
import pandas as pd
from shiny import App, render, ui
from shinywidgets import output_widget, render_widget
import plotly.express as px

DATA_PATH = Path(__file__).parent / "dados_vendas_2024.csv"

if not DATA_PATH.exists():
    DATA_PATH = "dados_vendas_2024.csv"

df = pd.read_csv(DATA_PATH)

# Identificação das variáveis numéricas e opções de filtro
num_vars = ["vendas", "quantidade", "lucro"]
regioes_opcoes = ["Todas"] + sorted(df["regiao"].unique().tolist())

# 2. Interface do Usuário (UI)
app_ui = ui.page_sidebar(
    ui.sidebar(
        ui.h4("Painel de Controle"),
        ui.hr(),
        # Entrada 1: Filtro de Região (Select)
        ui.input_select(
            id="filtro_regiao",
            label="1. Selecione a Região:",
            choices=regioes_opcoes,
            selected="Todas"
        ),
        # Entrada 2: Slider para Filtrar Intervalo de Vendas (Slider)
        ui.input_slider(
            id="filtro_vendas",
            label="2. Intervalo de Vendas (R$):",
            min=float(df["vendas"].min()),
            max=float(df["vendas"].max()),
            value=[float(df["vendas"].min()), float(df["vendas"].max())],
            step=10.0
        ),
        # Entrada 3: Seleção da Variável Categórica para Agrupamento (Select)
        ui.input_select(
            id="var_agrupamento",
            label="3. Agrupar/Colorir por:",
            choices={"produto": "Produto", "categoria": "Categoria", "regiao": "Região"},
            selected="produto"
        ),
        width=320
    ),
    
    # Título e Descrição da Aplicação
    ui.h2("📊 Dashboard de Análise de Vendas 2024"),
    ui.p(
        "Este aplicativo web interativo foi desenvolvido com Shiny para Python e Plotly para explorar "
        "o conjunto de dados de vendas de 2024. Ele permite visualizar a relação entre vendas, lucro "
        "e quantidade, analisar distribuições e acompanhar estatísticas descritivas dinâmicas."
    ),
    ui.hr(),
    
    # Layout de Gráficos (2 Gráficos Plotly lado a lado)
    ui.layout_columns(
        ui.card(
            ui.card_header("Gráfico de Dispersão: Vendas vs. Lucro"),
            output_widget("grafico_scatter")
        ),
        ui.card(
            ui.card_header("Distribuição: Boxplot de Vendas"),
            output_widget("grafico_boxplot")
        ),
        col_widths=(6, 6)
    ),
    
    # Tabela de Estatísticas Descritivas
    ui.card(
        ui.card_header("📈 Estatísticas Descritivas (Atualizadas em Tempo Real)"),
        ui.output_table("tabela_estatisticas")
    )
)

# 3. Lógica do Servidor (Server)
def server(input, output, session):
    
    # Função reativa interna para filtrar o DataFrame
    def dados_filtrados():
        df_sub = df.copy()
        
        # Filtro 1: Região
        if input.filtro_regiao() != "Todas":
            df_sub = df_sub[df_sub["regiao"] == input.filtro_regiao()]
            
        # Filtro 2: Intervalo de Vendas
        val_min, val_max = input.filtro_vendas()
        df_sub = df_sub[(df_sub["vendas"] >= val_min) & (df_sub["vendas"] <= val_max)]
        
        return df_sub

    # Gráfico Plotly 1: Scatter Plot (Dispersão Vendas vs Lucro)
    @render_widget
    def grafico_scatter():
        dados = dados_filtrados()
        var_cor = input.var_agrupamento()
        
        if dados.empty:
            fig = px.scatter(title="Nenhum dado disponível para os filtros selecionados.")
            return fig
            
        fig = px.scatter(
            dados,
            x="vendas",
            y="lucro",
            size="quantidade",
            color=var_cor,
            hover_data=["data", "produto", "categoria", "regiao"],
            title=f"Vendas vs. Lucro (Colorido por {var_cor.capitalize()})",
            labels={
                "vendas": "Valor de Vendas (R$)",
                "lucro": "Lucro (R$)",
                "quantidade": "Qtd",
                var_cor: var_cor.capitalize()
            },
            template="plotly_white"
        )
        fig.update_layout(margin=dict(l=20, r=20, t=40, b=20))
        return fig

    # Gráfico Plotly 2: Boxplot da variável Vendas por grupo
    @render_widget
    def grafico_boxplot():
        dados = dados_filtrados()
        var_cor = input.var_agrupamento()
        
        if dados.empty:
            fig = px.box(title="Nenhum dado disponível para os filtros selecionados.")
            return fig
            
        fig = px.box(
            dados,
            x=var_cor,
            y="vendas",
            color=var_cor,
            points="all",
            title=f"Distribuição de Vendas por {var_cor.capitalize()}",
            labels={
                "vendas": "Valor de Vendas (R$)",
                var_cor: var_cor.capitalize()
            },
            template="plotly_white"
        )
        fig.update_layout(margin=dict(l=20, r=20, t=40, b=20), showlegend=False)
        return fig

    # Tabela reativa de estatísticas descritivas
    @render.table
    def tabela_estatisticas():
        dados = dados_filtrados()
        if dados.empty:
            return pd.DataFrame({"Aviso": ["Nenhum registro encontrado para os filtros aplicados."]})
        
        # Cálculo de estatísticas descritivas das variáveis numéricas
        stats = dados[num_vars].describe().T[["mean", "std", "min", "50%", "max"]]
        stats.columns = ["Média", "Desvio Padrão", "Mínimo", "Mediana", "Máximo"]
        stats.index.name = "Variável Numérica"
        
        res = stats.reset_index()
        for col in ["Média", "Desvio Padrão", "Mínimo", "Mediana", "Máximo"]:
            res[col] = res[col].apply(lambda x: f"{x:,.2f}")
            
        return res

# 4. Criação da Aplicação Shiny
app = App(app_ui, server)
