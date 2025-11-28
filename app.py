import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import os
import urllib.parse

ARQUIVO = "clientes.xlsx"

# Cria ou carrega a planilha
if os.path.exists(ARQUIVO):
    df = pd.read_excel(ARQUIVO)
else:
    df = pd.DataFrame(columns=["Loja", "CNPJ", "Zona", "Endereço", "Contato", "Bairro", "Última Visita", "Observações", "Representante"])

# Função para salvar
def salvar():
    df.to_excel(ARQUIVO, index=False)

# Interface principal
st.set_page_config(page_title="Sistema de Clientes", page_icon="🛍️", layout="centered")

st.title("🛍️ Sistema de Clientes")
st.write("Gerencie as lojas e visitas do representante comercial de forma prática.")

menu = st.sidebar.radio("Menu", ["Cadastrar Loja", "Listar Lojas", "Relatório", "Gráfico", "Gerar Cartão"])

# ============= CADASTRAR LOJA =============
if menu == "Cadastrar Loja":
    st.header("📋 Cadastrar nova loja")

    with st.form("cadastro"):
        loja = st.text_input("Nome da loja")
        cnpj = st.text_input("CNPJ")
        zona = st.text_input("Zona")
        endereco = st.text_input("Endereço completo (rua, número, cidade)")
        contato = st.text_input("Telefone / WhatsApp")
        bairro = st.text_input("Bairro")
        data = st.date_input("Data da última visita", datetime.today())
        obs = st.text_area("Observações")
        representante = st.text_input("Representante da loja")

        submit = st.form_submit_button("Salvar")

        if submit:
            novo = {
                "Loja": loja,
                "CNPJ": cnpj,
                "Zona": zona,
                "Endereço": endereco,
                "Contato": contato,
                "Bairro": bairro,
                "Última Visita": data.strftime("%d/%m/%Y"),
                "Observações": obs,
                "Representante": representante,
            }
            df = pd.concat([df, pd.DataFrame([novo])], ignore_index=True)
            salvar()
            st.success("✅ Loja cadastrada com sucesso!")

# ============= LISTAR LOJAS =============
elif menu == "Listar Lojas":
    st.header("📖 Lojas Cadastradas")

    if df.empty:
        st.info("Nenhuma loja cadastrada ainda.")
    else:
        st.dataframe(df)

# ============= RELATÓRIO =============
elif menu == "Relatório":
    st.header("📅 Lojas sem visita há mais de 30 dias")

    if df.empty:
        st.info("Nenhuma loja cadastrada ainda.")
    else:
        hoje = datetime.today()
        df_rel = df.copy()
        df_rel["Última Visita"] = pd.to_datetime(df_rel["Última Visita"], errors="coerce", dayfirst=True)
        df_rel["Dias sem visita"] = (hoje - df_rel["Última Visita"]).dt.days

        lojas_antigas = df_rel[df_rel["Dias sem visita"] > 30]
        if lojas_antigas.empty:
            st.success("🎉 Todas as lojas foram visitadas nos últimos 30 dias!")
        else:
            st.dataframe(lojas_antigas[["Loja", "CNPJ", "Zona", "Contato", "Bairro", "Última Visita", "Dias sem visita"]])

# ============= GRÁFICO =============
elif menu == "Gráfico":
    st.header("📊 Gráfico de visitas por mês")

    if df.empty:
        st.info("Nenhuma loja cadastrada ainda.")
    else:
        df_graf = df.copy()
        df_graf["Última Visita"] = pd.to_datetime(df_graf["Última Visita"], errors="coerce", dayfirst=True)
        df_graf["Mês/Ano"] = df_graf["Última Visita"].dt.strftime("%m/%Y")

        visitas_por_mes = df_graf["Mês/Ano"].value_counts().sort_index()

        fig, ax = plt.subplots()
        visitas_por_mes.plot(kind="bar", color="skyblue", edgecolor="black", ax=ax)
        plt.title("Visitas de Lojas por Mês")
        plt.xlabel("Mês/Ano")
        plt.ylabel("Quantidade de Visitas")
        st.pyplot(fig)

# ============= CARTÃO VIRTUAL =============
elif menu == "Gerar Cartão":
    st.header("💳 Gerar Cartão Virtual da Loja")

    if df.empty:
        st.info("Nenhuma loja cadastrada ainda.")
    else:
        loja_sel = st.selectbox("Selecione a loja", df["Loja"].unique())

        if loja_sel:
            loja = df[df["Loja"] == loja_sel].iloc[0]

            endereco_encode = urllib.parse.quote(loja["Endereço"])
            link_maps = f"https://www.google.com/maps?q={endereco_encode}"

            st.markdown("---")
            st.markdown(f"""
            <div style="
                border:2px solid #0099cc;
                border-radius:12px;
                padding:20px;
                background-color:#f9f9f9;
                width:100%;
                text-align:center;
                font-family:Arial, sans-serif;
            ">
                <h2 style="color:#006699;">{loja['Loja']}</h2>
                <p><b>CNPJ:</b> {loja['CNPJ']}</p>
                <p><b>Zona:</b> {loja['Zona']}</p>
                <p><b>Bairro:</b> {loja['Bairro']}</p>
                <p><b>Contato:</b> {loja['Contato']}</p>
                <p><b>Última Visita:</b> {loja['Última Visita']}</p>
                <p><b>Observações:</b> {loja['Observações']}</p>
                <p><b>Representante da Loja:</b> {loja['Representante']}</p>
                <p><b>Endereço:</b> <a href="{link_maps}" target="_blank">{loja['Endereço']}</a></p>
            </div>
            """, unsafe_allow_html=True)

            st.info("📍 Clique no endereço para abrir no Google Maps.")
