# Importa as bibliotecas necessárias
import pandas as pd
import plotly.express as px
import dash
from dash import dcc
from dash import html

# --- Parte 1: Carregamento e Pré-processamento dos Dados ---

# Lê o arquivo CSV em um DataFrame
try:
    df = pd.read_csv('ecommerce_estatistica.csv')
except FileNotFoundError:
    print("Erro: O arquivo 'ecommerce_estatistica.csv' não foi encontrado.")
    print("Certifique-se de que o arquivo está na mesma pasta que este script.")
    exit()

# Mapeamento para converter a coluna 'Qtd_Vendidos' em números
mapping_dict = {
    '+10mil': 10000,
    '+50mil': 50000,
    '+1000': 1000,
    '+100': 100,
    '+50': 50,
    '+10': 10,
    '+500': 500,
    '+5000': 5000
}

df['Qtd_Vendidos_Numerico'] = df['Qtd_Vendidos'].map(mapping_dict)

# --- Parte 2: Criação dos Gráficos Interativos com Plotly ---

# Histograma da Nota
fig_hist = px.histogram(
    df,
    x='Nota',
    nbins=10,
    marginal='box',
    title='Distribuição das Notas dos Produtos',
    labels={'Nota': 'Nota do Produto', 'count': 'Frequência'}
)

# Gráfico de Dispersão (N_Avaliações vs. Nota)
fig_scatter = px.scatter(
    df,
    x='N_Avaliações',
    y='Nota',
    color='Gênero',
    title='Relação entre Número de Avaliações e Nota do Produto',
    labels={'N_Avaliações': 'Número de Avaliações', 'Nota': 'Nota do Produto'},
    hover_data=['Título', 'Preço']
)

# Mapa de Calor da Matriz de Correlação
numerical_cols = ['Nota', 'N_Avaliações', 'Desconto', 'Preço', 'Qtd_Vendidos_Numerico']
corr_matrix = df[numerical_cols].corr()
fig_heatmap = px.imshow(
    corr_matrix,
    text_auto=True,
    aspect='auto',
    title='Mapa de Calor da Matriz de Correlação'
)

# Gráfico de Barras (Preço por Gênero)
avg_price_by_gender = df.groupby('Gênero')['Preço'].mean().reset_index()
fig_bar = px.bar(
    avg_price_by_gender,
    x='Gênero',
    y='Preço',
    title='Preço Médio por Gênero do Produto',
    labels={'Gênero': 'Gênero', 'Preço': 'Preço Médio (R$)'}
)

# Gráfico de Pizza (Distribuição por Gênero)
gender_counts = df['Gênero'].value_counts()
fig_pie = px.pie(
    names=gender_counts.index,
    values=gender_counts.values,
    title='Distribuição de Produtos por Gênero'
)

# Gráfico de Densidade (Preço)
fig_density = px.density_contour(
    df,
    x='Preço',
    title='Distribuição de Densidade de Preços dos Produtos',
    labels={'Preço': 'Preço (R$)'}
)

# Gráfico de Regressão (Nota vs. Preço)
fig_reg = px.scatter(
    df,
    x='Preço',
    y='Nota',
    title='Gráfico de Regressão entre Preço e Nota do Produto',
    labels={'Preço': 'Preço (R$)', 'Nota': 'Nota do Produto'},
    trendline='ols',
    trendline_color_override='red',
    hover_data=['Título']
)

# --- Parte 3: Layout da Aplicação Dash ---

app = dash.Dash(__name__)

app.layout = html.Div(children=[
    html.H1(children='Análise de E-commerce: Estatísticas de Produtos'),

    html.Div(children='''
        Uma aplicação web interativa para visualizar a distribuição e a relação entre as variáveis.
    '''),

    html.Div([
        html.H2('Distribuição das Notas (Histograma)'),
        dcc.Graph(id='histograma-nota', figure=fig_hist),

        html.H2('Relação entre Avaliações e Nota (Dispersão)'),
        dcc.Graph(id='dispersao-avaliacoes-nota', figure=fig_scatter),

        html.H2('Preço Médio por Gênero (Barras)'),
        dcc.Graph(id='barras-preco-genero', figure=fig_bar),

        html.H2('Distribuição por Gênero (Pizza)'),
        dcc.Graph(id='pizza-genero', figure=fig_pie),

        html.H2('Mapa de Calor da Correlação'),
        dcc.Graph(id='mapa-calor-correlacao', figure=fig_heatmap),
        
        html.H2('Distribuição de Densidade de Preços'),
        dcc.Graph(id='densidade-precos', figure=fig_density),

        html.H2('Regressão entre Preço e Nota'),
        dcc.Graph(id='regressao-preco-nota', figure=fig_reg),
    ])
])

# --- Parte 4: Execução da Aplicação ---
if __name__ == '__main__':
    app.run_server(debug=True)