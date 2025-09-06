import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import re

# Configurações da página
st.set_page_config(
    page_title="Análise de Fatos e Dimensões",
    page_icon="📊",
    layout="wide"
)

# Funções auxiliares para análise
def identificar_tipo_coluna(coluna, df):
    """Identifica se uma coluna é fato ou dimensão com lógica aprimorada"""
    # Total de valores únicos
    valores_unicos = df[coluna].nunique()
    total_linhas = len(df)
    
    # Porcentagem de valores únicos
    porcentagem_unicos = (valores_unicos / total_linhas) * 100
    
    # Verifica tipo de dados
    is_numeric = pd.api.types.is_numeric_dtype(df[coluna])
    is_datetime = pd.api.types.is_datetime64_any_dtype(df[coluna])
    is_bool = pd.api.types.is_bool_dtype(df[coluna])
    
    # Detecta IDs e fatos com regex (word boundaries para evitar falsos positivos)
    nome_lower = coluna.lower()
    id_patterns = r'\b(id|codigo|code|key|uuid|cpf|cnpj|cep)\b|_id$|^id_'
    fact_patterns = r'\b(valor|preco|price|amount|total|vendas|sales|quantidade|qty|count|revenue)\b'
    
    is_id_like = bool(re.search(id_patterns, nome_lower))
    is_fact_like = bool(re.search(fact_patterns, nome_lower))
    
    # Regras de classificação (ordem corrigida)
    if is_datetime or is_bool:
        return "Dimensão"
    elif is_id_like:
        return "Dimensão"  # IDs são sempre dimensão
    elif is_fact_like:
        return "Fato"  # Nome indica fato
    elif is_numeric:
        # Para numéricos, considera cardinalidade apenas para baixa unicidade
        if valores_unicos <= 20 and porcentagem_unicos < 10:
            return "Dimensão"  # Categoria numérica (poucos valores)
        else:
            return "Fato"  # Numéricos contínuos são fatos
    else:
        # Não numérico: verifica se alta cardinalidade pode ser ID
        if porcentagem_unicos > 90:
            return "Dimensão"  # Provavelmente ID textual
        else:
            return "Dimensão"  # Categoria textual

@st.cache_data
def analisar_dados(df):
    """Analisa o DataFrame e categoriza colunas em fatos e dimensões (com cache)"""
    analise = []
    
    for coluna in df.columns:
        tipo = identificar_tipo_coluna(coluna, df)
        valores_unicos = df[coluna].nunique()
        total_linhas = len(df)
        porcentagem_unicos = (valores_unicos / total_linhas) * 100
        dtype = str(df[coluna].dtype)
        tem_nulos = df[coluna].isnull().sum()
        
        analise.append({
            'Coluna': coluna,
            'Tipo': tipo,
            'Tipo_Dados': dtype,
            'Valores_Únicos': valores_unicos,
            'Porcentagem_Únicos': round(porcentagem_unicos, 2),
            'Valores_Nulos': tem_nulos,
            'Exemplo_Valores': str(df[coluna].dropna().head(3).tolist())
        })
    
    return pd.DataFrame(analise)

def gerar_visualizacoes(df, analise_df):
    """Gera visualizações baseadas nos dados"""
    fatos = analise_df[analise_df['Tipo'] == 'Fato']['Coluna'].tolist()
    dimensoes = analise_df[analise_df['Tipo'] == 'Dimensão']['Coluna'].tolist()
    
    # Gráfico de distribuição dos tipos
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Distribuição de Tipos")
        tipo_counts = analise_df['Tipo'].value_counts()
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.pie(tipo_counts.values, labels=tipo_counts.index, autopct='%1.1f%%')
        ax.set_title('Fatos vs Dimensões')
        st.pyplot(fig)
    
    with col2:
        st.subheader("Valores Únicos por Coluna")
        fig, ax = plt.subplots(figsize=(8, 4))
        analise_df.set_index('Coluna')['Valores_Únicos'].plot(kind='bar', ax=ax)
        ax.set_title('Número de Valores Únicos')
        ax.tick_params(axis='x', rotation=45)
        st.pyplot(fig)
    
    # Análise de fatos (se existirem)
    if fatos:
        st.subheader("📊 Análise dos Fatos (Métricas)")
        
        # Estatísticas descritivas dos fatos
        fatos_df = df[fatos]
        st.dataframe(fatos_df.describe())
        
        # Correlação entre fatos
        if len(fatos) > 1:
            st.subheader("Correlação entre Fatos")
            corr = fatos_df.corr()
            fig, ax = plt.subplots(figsize=(8, 6))
            sns.heatmap(corr, annot=True, cmap='coolwarm', ax=ax)
            st.pyplot(fig)
    
    # Análise de dimensões
    if dimensoes:
        st.subheader("📋 Análise das Dimensões")
        
        for dimensao in dimensoes[:3]:  # Limita a 3 dimensões para não sobrecarregar
            st.write(f"**{dimensao}:**")
            valores_top = df[dimensao].value_counts().head(10)
            
            col1, col2 = st.columns(2)
            with col1:
                st.write(valores_top)
            
            with col2:
                fig, ax = plt.subplots(figsize=(6, 4))
                valores_top.plot(kind='bar', ax=ax)
                ax.set_title(f'Top 10 valores - {dimensao}')
                ax.tick_params(axis='x', rotation=45)
                st.pyplot(fig)

# Interface principal
def main():
    st.title("📊 Análise de Fatos e Dimensões com CSV")
    st.write("Faça upload de um arquivo CSV para analisar automaticamente fatos e dimensões nos seus dados.")
    
    # Upload do arquivo
    uploaded_file = st.file_uploader(
        "Escolha um arquivo CSV", 
        type=['csv'],
        help="Selecione um arquivo CSV para análise"
    )
    
    if uploaded_file is not None:
        try:
            # Opções de parsing na sidebar
            with st.sidebar:
                st.subheader("⚙️ Opções de Importação")
                sep = st.selectbox("Separador", [',', ';', '\t', '|'], index=0)
                encoding = st.selectbox("Encoding", ['utf-8', 'latin-1', 'cp1252'], index=0)
                
            # Lendo o arquivo CSV com opções
            df = pd.read_csv(uploaded_file, sep=sep, encoding=encoding)
            
            # Validações básicas
            if df.empty:
                st.error("❌ Arquivo está vazio!")
                return
                
            if len(df.columns) > 50:
                st.warning(f"⚠️ Arquivo com muitas colunas ({len(df.columns)}). Considere usar uma amostra.")
                
            st.success(f"✅ Arquivo carregado com sucesso! {len(df)} linhas e {len(df.columns)} colunas.")
            
            # Tabs para organizar a análise
            tab1, tab2, tab3, tab4 = st.tabs(["📋 Dados Brutos", "🔍 Análise", "📊 Visualizações", "💡 Insights"])
            
            with tab1:
                st.subheader("Dados Brutos")
                st.write(f"**Dimensões:** {df.shape[0]} linhas × {df.shape[1]} colunas")
                
                # Mostra as primeiras linhas
                st.write("**Primeiras 10 linhas:**")
                st.dataframe(df.head(10))
                
                # Informações gerais
                st.write("**Tipos de dados:**")
                tipos_df = pd.DataFrame({
                    'Coluna': df.columns,
                    'Tipo': df.dtypes.astype(str),
                    'Não-nulos': df.count(),
                    'Nulos': df.isnull().sum()
                })
                st.dataframe(tipos_df)
            
            with tab2:
                st.subheader("Análise de Fatos e Dimensões")
                
                # Realiza a análise
                analise_df = analisar_dados(df)
                
                st.write("**Classificação das colunas:**")
                st.dataframe(analise_df)
                
                # Resumo
                fatos_count = len(analise_df[analise_df['Tipo'] == 'Fato'])
                dimensoes_count = len(analise_df[analise_df['Tipo'] == 'Dimensão'])
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("📊 Fatos", fatos_count)
                with col2:
                    st.metric("📋 Dimensões", dimensoes_count)
                with col3:
                    st.metric("📁 Total Colunas", len(df.columns))
            
            with tab3:
                st.subheader("Visualizações")
                analise_df = analisar_dados(df)
                gerar_visualizacoes(df, analise_df)
            
            with tab4:
                st.subheader("💡 Insights e Recomendações")
                analise_df = analisar_dados(df)
                
                fatos = analise_df[analise_df['Tipo'] == 'Fato']['Coluna'].tolist()
                dimensoes = analise_df[analise_df['Tipo'] == 'Dimensão']['Coluna'].tolist()
                
                st.write("**🎯 Fatos identificados (Métricas/KPIs):**")
                if fatos:
                    for fato in fatos:
                        st.write(f"• **{fato}**: Pode ser usado para cálculos, agregações e análises quantitativas")
                else:
                    st.write("Nenhuma coluna de fato identificada. Considere incluir métricas numéricas.")
                
                st.write("**📊 Dimensões identificadas (Atributos descritivos):**")
                if dimensoes:
                    for dimensao in dimensoes:
                        valores_unicos = df[dimensao].nunique()
                        st.write(f"• **{dimensao}**: {valores_unicos} categorias distintas - útil para filtros e segmentação")
                else:
                    st.write("Nenhuma dimensão identificada.")
                
                st.write("**🚀 Sugestões de análise:**")
                if fatos and dimensoes:
                    st.write("• Crie dashboards agrupando fatos por dimensões")
                    st.write("• Calcule métricas agregadas (soma, média, contagem) por categoria")
                    st.write("• Identifique tendências ao longo das dimensões temporais")
                    st.write("• Realize análises de correlação entre diferentes fatos")
                
        except UnicodeDecodeError:
            st.error("❌ Erro de encoding. Tente mudar o encoding nas opções da sidebar.")
        except pd.errors.EmptyDataError:
            st.error("❌ Arquivo CSV vazio ou inválido.")
        except pd.errors.ParserError as e:
            st.error(f"❌ Erro ao analisar CSV: {str(e)}. Verifique o separador nas opções.")
        except Exception as e:
            st.error(f"❌ Erro inesperado: {str(e)}")
            st.write("Verifique se o arquivo está no formato CSV correto.")
    
    else:
        st.info("📤 Faça upload de um arquivo CSV para começar a análise.")
        
        # Exemplo de formato esperado
        st.write("**Exemplo de dados esperados:**")
        exemplo_df = pd.DataFrame({
            'Data': ['2024-01-01', '2024-01-02', '2024-01-03'],
            'Produto': ['Notebook', 'Mouse', 'Teclado'],
            'Categoria': ['Eletrônicos', 'Acessórios', 'Acessórios'],
            'Vendas': [2500, 50, 150],
            'Quantidade': [1, 2, 3],
            'Região': ['Sul', 'Norte', 'Sul']
        })
        st.dataframe(exemplo_df)
        st.write("**Análise esperada:** Vendas e Quantidade = Fatos | Data, Produto, Categoria, Região = Dimensões")

if __name__ == "__main__":
    main()