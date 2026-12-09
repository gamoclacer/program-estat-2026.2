'''  DEIXAR TUDO NA MESMA PASTA! O script procura o arquivo dados_vendas_2024.csv na mesma pasta do app.py '''

from pathlib import Path
import pandas as pd
from shiny import App, render, ui
from shinywidgets import output_widget, render_widget
import plotly.express as px

# 1. Carregamento e Preparação dos Dados
DATA_PATH = Path(__file__).parent / "dados_vendas_2024.csv"
if not DATA_PATH.exists():
    DATA_PATH = "dados_vendas_2024.csv"

df = pd.read_csv(DATA_PATH)
df["data"] = pd.to_datetime(df["data"])

# Opções para interface
VAR_NUMERICAS = {
    "vendas": "Vendas (R$)",
    "lucro": "Lucro (R$)",
    "quantidade": "Quantidade (unidades)"
}

VAR_CATEGORICAS = {
    "categoria": "Categoria",
    "regiao": "Região",
    "produto": "Produto"
}

REGIOES = sorted(df["regiao"].unique().tolist())
CATEGORIAS = sorted(df["categoria"].unique().tolist())
PRODUTOS = sorted(df["produto"].unique().tolist())

MIN_DATE = df["data"].min().date()
MAX_DATE = df["data"].max().date()

# 2. Interface de Usuário (UI)
app_ui = ui.page_sidebar(
    ui.sidebar(
        ui.h4("⚙️ Painel de Controle"),
        ui.p("Personalize os parâmetros da análise estatística:", style="font-size: 0.85rem; color: #64748b;"),
        ui.hr(),
        
        # Filtro de Variáveis para Gráficos
        ui.h6("1. Variáveis de Análise"),
        ui.input_select("var_x", "Variável Eixo X (Histograma / Scatter):", choices=VAR_NUMERICAS, selected="vendas"),
        ui.input_select("var_y", "Variável Eixo Y (Boxplot / Scatter):", choices=VAR_NUMERICAS, selected="lucro"),
        ui.input_select("var_cor", "Agrupar / Colorir por:", choices=VAR_CATEGORICAS, selected="categoria"),
        
        ui.hr(),
        # Filtros de Dados
        ui.h6("2. Filtros de Dados"),
        ui.input_date_range("filtro_data", "Período das Vendas:", start=MIN_DATE, end=MAX_DATE, min=MIN_DATE, max=MAX_DATE, format="dd/mm/yyyy", language="pt-BR"),
        ui.input_checkbox_group("filtro_regioes", "Regiões:", choices={r: r for r in REGIOES}, selected=REGIOES),
        ui.input_checkbox_group("filtro_categorias", "Categorias:", choices={c: c for c in CATEGORIAS}, selected=CATEGORIAS),
        
        ui.hr(),
        # Ajustes de Gráfico
        ui.h6("3. Opções Avançadas"),
        ui.input_slider("num_bins", "Classes do Histograma (Bins):", min=5, max=30, value=15, step=1),
        ui.input_checkbox("escala_log", "Escala logarítmica no Eixo X", value=False),
        ui.input_checkbox("mostrar_tendencia", "Linha de tendência no Scatter Plot", value=False),
        
        width=330
    ),
    
    # Cabeçalho Principal
    ui.div(
        ui.h2("📈 Painel Analítico de Desempenho de Vendas (2024)", style="font-weight: bold; color: #0f172a;"),
        ui.p(
            "Plataforma interativa para exploração visual e descritiva dos dados de vendas do 1º trimestre de 2024. "
            "Explore distribuições de frequência, relações entre métricas financeiras e dados agrupados por região e categoria.",
            style="color: #475569; font-size: 0.95rem;"
        ),
        style="margin-bottom: 1.2rem;"
    ),
    
    # Navegação por Abas para os Gráficos e Tabelas
    ui.navset_card_tab(
        ui.nav_panel(
            "📊 Distribuição & Dispersão",
            ui.layout_columns(
                ui.card(
                    ui.card_header("Distribuição Frequencial (Histograma)"),
                    output_widget("grafico_histograma")
                ),
                ui.card(
                    ui.card_header("Relação entre Variáveis (Dispersão)"),
                    output_widget("grafico_scatter")
                ),
                col_widths=(6, 6)
            )
        ),
        ui.nav_panel(
            "📦 Comparação entre Grupos",
            ui.layout_columns(
                ui.card(
                    ui.card_header("Boxplot por Categoria / Região / Produto"),
                    output_widget("grafico_boxplot")
                ),
                ui.card(
                    ui.card_header("Total Acumulado de Vendas por Grupo"),
                    output_widget("grafico_barras")
                ),
                col_widths=(6, 6)
            )
        ),
        ui.nav_panel(
            "📋 Sumário Estatístico & Tabela",
            ui.card(
                ui.card_header("Estatísticas Descritivas das Variáveis Numéricas"),
                ui.output_table("tabela_estatisticas")
            ),
            ui.card(
                ui.card_header("Amostra dos Dados Filtrados (10 primeiros registros)"),
                ui.output_table("tabela_amostra_dados")
            )
        )
    ),
    
    title="Análise de Vendas 2024 - Shiny App"
)

# 3. Lógica do Servidor (Server)
def server(input, output, session):

    # Reatividade: Filtragem centralizada do DataFrame
    @render.reactive
    def dados_filtrados():
        d = df.copy()
        
        # Filtro de datas
        dt_inicio, dt_fim = input.filtro_data()
        if dt_inicio and dt_fim:
            d = d[(d["data"].dt.date >= dt_inicio) & (d["data"].dt.date <= dt_fim)]
            
        # Filtro de regiões
        regioes_sel = input.filtro_regioes()
        if regioes_sel:
            d = d[d["regiao"].isin(regioes_sel)]
        else:
            d = d.iloc[0:0] # Retorna vazio se nenhuma selecionada
            
        # Filtro de categorias
        cat_sel = input.filtro_categorias()
        if cat_sel:
            d = d[d["categoria"].isin(cat_sel)]
        else:
            d = d.iloc[0:0]
            
        return d

    # Gráfico 1: Histograma
    @render_widget
    def grafico_histograma():
        data = dados_filtrados()
        vx = input.var_x()
        vcor = input.var_cor()
        bins = input.num_bins()
        log_x = input.escala_log()
        
        if data.empty:
            return px.scatter(title="Nenhum registro selecionado.")
            
        fig = px.histogram(
            data,
            x=vx,
            color=vcor,
            nbins=bins,
            log_x=log_x,
            title=f"Distribuição de {VAR_NUMERICAS[vx]} por {VAR_CATEGORICAS[vcor]}",
            labels={vx: VAR_NUMERICAS[vx], vcor: VAR_CATEGORICAS[vcor]},
            template="plotly_white",
            barmode="overlay",
            opacity=0.75
        )
        fig.update_layout(margin=dict(l=20, r=20, t=40, b=20), hovermode="x unified")
        return fig

    # Gráfico 2: Scatter Plot
    @render_widget
    def grafico_scatter():
        data = dados_filtrados()
        vx = input.var_x()
        vy = input.var_y()
        vcor = input.var_cor()
        trend = "ols" if input.mostrar_tendencia() else None
        
        if data.empty:
            return px.scatter(title="Nenhum registro selecionado.")
            
        fig = px.scatter(
            data,
            x=vx,
            y=vy,
            color=vcor,
            size="quantidade",
            trendline=trend,
            hover_data=["data", "produto", "regiao", "categoria"],
            title=f"{VAR_NUMERICAS[vx]} vs. {VAR_NUMERICAS[vy]}",
            labels={vx: VAR_NUMERICAS[vx], vy: VAR_NUMERICAS[vy], vcor: VAR_CATEGORICAS[vcor]},
            template="plotly_white"
        )
        fig.update_layout(margin=dict(l=20, r=20, t=40, b=20))
        return fig

    # Gráfico 3: Boxplot
    @render_widget
    def grafico_boxplot():
        data = dados_filtrados()
        vy = input.var_y()
        vcor = input.var_cor()
        
        if data.empty:
            return px.box(title="Nenhum registro selecionado.")
            
        fig = px.box(
            data,
            x=vcor,
            y=vy,
            color=vcor,
            points="all",
            title=f"Distribuição de {VAR_NUMERICAS[vy]} por {VAR_CATEGORICAS[vcor]}",
            labels={vy: VAR_NUMERICAS[vy], vcor: VAR_CATEGORICAS[vcor]},
            template="plotly_white"
        )
        fig.update_layout(margin=dict(l=20, r=20, t=40, b=20), showlegend=False)
        return fig

    # Gráfico 4: Barras Agrupadas por Produto
    @render_widget
    def grafico_barras():
        data = dados_filtrados()
        vcor = input.var_cor()
        vy = input.var_y()
        
        if data.empty:
            return px.bar(title="Nenhum registro selecionado.")
            
        df_bar = data.groupby([vcor, "produto"], as_index=False)[vy].sum()
        
        fig = px.bar(
            df_bar,
            x=vcor,
            y=vy,
            color="produto",
            barmode="group",
            title=f"Total de {VAR_NUMERICAS[vy]} Agrupado por {VAR_CATEGORICAS[vcor]} e Produto",
            labels={vy: f"Total ({VAR_NUMERICAS[vy]})", vcor: VAR_CATEGORICAS[vcor], "produto": "Produto"},
            template="plotly_white"
        )
        fig.update_layout(margin=dict(l=20, r=20, t=40, b=20))
        return fig

    # Tabela 1: Estatísticas Descritivas
    @render.table
    def tabela_estatisticas():
        data = dados_filtrados()
        if data.empty:
            return pd.DataFrame({"Mensagem": ["Nenhum dado selecionado para exibição."]})
            
        num_cols = ["vendas", "quantidade", "lucro"]
        desc = data[num_cols].describe().T[["mean", "std", "min", "50%", "max"]]
        desc.columns = ["Média", "Desvio Padrão", "Mínimo", "Mediana", "Máximo"]
        desc.index = [VAR_NUMERICAS[col] for col in desc.index]
        desc.index.name = "Variável Numérica"
        
        res = desc.reset_index()
        for col in ["Média", "Desvio Padrão", "Mínimo", "Mediana", "Máximo"]:
            res[col] = res[col].apply(lambda x: f"{x:,.2f}")
            
        return res

    # Tabela 2: Amostra dos Dados
    @render.table
    def tabela_amostra_dados():
        data = dados_filtrados()
        if data.empty:
            return pd.DataFrame({"Mensagem": ["Nenhum dado selecionado."]})
            
        df_display = data.head(10).copy()
        df_display["data"] = df_display["data"].dt.strftime("%d/%m/%Y")
        df_display["vendas"] = df_display["vendas"].apply(lambda x: f"R$ {x:,.2f}")
        df_display["lucro"] = df_display["lucro"].apply(lambda x: f"R$ {x:,.2f}")
        df_display.columns = ["Data", "Produto", "Categoria", "Vendas (R$)", "Quantidade", "Região", "Lucro (R$)"]
        return df_display

# 4. Instanciação do App
app = App(app_ui, server)
