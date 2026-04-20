import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import random

# ==========================================
# 1. CONFIGURAÇÃO DE UI E ESTILO (TECNOLÓGICO)
# ==========================================
st.set_page_config(page_title="AngoShop | Real-Time Marketplace", layout="wide", page_icon="🛍️")

st.markdown("""
    <style>
    .main { background-color: #ffffff; }
    .stButton>button { 
        background-color: #ff9900; 
        color: white; 
        border-radius: 8px; 
        font-weight: bold; 
        border: none; 
        height: 50px; 
        width: 100%; 
        transition: 0.3s;
    }
    .stButton>button:hover { background-color: #e68a00; transform: scale(1.02); }
    .card { 
        border: 1px solid #f0f0f0; 
        padding: 20px; 
        border-radius: 15px; 
        background: #fff; 
        box-shadow: 0 4px 12px rgba(0,0,0,0.05); 
        margin-bottom: 20px;
        height: 550px;
    }
    .price-real { color: #B12704; font-size: 24px; font-weight: bold; margin: 10px 0; }
    .live-indicator { color: #008000; font-size: 13px; font-weight: bold; display: flex; align-items: center; }
    .payment-box { 
        background-color: #f8f9fa; 
        padding: 20px; 
        border-radius: 12px; 
        border-left: 6px solid #ff9900;
        margin-top: 15px;
    }
    </style>
    """, unsafe_allow_html=True)

# ==========================================
# 2. MOTORES DE DADOS EM TEMPO REAL
# ==========================================
API_KEY = "4b4c277733f98f4658b950db6a133cef159260725c00823f58cc7936fc94b096"

@st.cache_data(ttl=3600) # Atualiza o câmbio automaticamente a cada 1 hora
def obter_cambio_aoa():
    try:
        url = "https://open.er-api.com/v6/latest/USD"
        data = requests.get(url).json()
        return data['rates']['AOA']
    except:
        return 950.0 # Backup caso a API falhe

def buscar_produtos_mundo(query):
    url = "https://real-time-product-search.p.rapidapi.com/search"
    headers = {"X-RapidAPI-Key": API_KEY, "X-RapidAPI-Host": "real-time-product-search.p.rapidapi.com"}
    params = {"q": query, "country": "us", "language": "en"}
    try:
        res = requests.get(url, headers=headers, params=params)
        return res.json().get('data', [])
    except:
        return []

# Configurações de Negócio
CAMBIO_ATUAL = obter_cambio_aoa()
IBAN_REAL = "0055.0000.8589.5363.1017.5"
EXPRESS_REAL = "939866939"
MARGEM_LUCRO = 1.25 # 25% (Cobre taxas, frete e teu lucro)

# ==========================================
# 3. NAVEGAÇÃO LATERAL
# ==========================================
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3081/3081840.png", width=80)
    st.title("ANGOSHOP")
    st.markdown(f"<div class='live-indicator'>● Câmbio Real: {CAMBIO_ATUAL:,.2f} Kz</div>", unsafe_allow_html=True)
    st.markdown("---")
    menu = st.radio("Menu Principal", ["🛒 Loja Global", "📦 Minha Encomenda", "🤝 Portal Afiliados", "⚙️ Admin"])
    st.markdown("---")
    st.caption(f"Sincronizado: {datetime.now().strftime('%d/%m/%Y %H:%M')}")

# ==========================================
# 4. MÓDULO: LOJA REAL-TIME
# ==========================================
if menu == "🛒 Loja Global":
    st.title("Mercado Internacional Direto")
    st.write("Pesquise produtos em tempo real nos maiores fornecedores mundiais.")
    
    query = st.text_input("O que deseja importar?", placeholder="Ex: iPhone 15 Pro, Camera Sony, Peças Auto...")
    
    if query:
        with st.spinner("Acedendo aos servidores internacionais..."):
            produtos = buscar_produtos_mundo(query)
            if produtos:
                cols = st.columns(3)
                for i, p in enumerate(produtos[:12]):
                    with cols[i % 3]:
                        # Cálculo de Preço Real
                        try:
                            usd_price = float(p.get('product_price', '$0').replace('$', '').replace(',', ''))
                        except: usd_price = 0.0
                        
                        # Preço Final = (Preço USD + 15$ frete base) * Câmbio * Lucro
                        total_kz = (usd_price + 15.0) * CAMBIO_ATUAL * MARGEM_LUCRO
                        
                        st.markdown(f"""
                        <div class="card">
                            <img src="{p.get('product_photos', [''])[0]}" style="width:100%; height:200px; object-fit:contain; margin-bottom:15px;">
                            <p style="height:50px; overflow:hidden;"><b>{p.get('product_title')[:60]}...</b></p>
                            <p class="price-real">{total_kz:,.2f} Kz</p>
                            <p style="font-size:11px; color:gray;">✈️ Chega a Luanda em 10-15 dias</p>
                            <p style="font-size:10px; color:green;">● Stock Confirmado</p>
                        </div>
                        """, unsafe_allow_html=True)
                        if st.button("🛒 Encomendar", key=f"btn_{i}"):
                            st.session_state.carrinho = {"nome": p.get('product_title'), "preco": total_kz}
                            st.success("Adicionado! Vá a 'Minha Encomenda'.")
            else:
                st.error("Não foi possível carregar produtos. Verifique a sua conexão ou API Key.")

# ==========================================
# 5. MÓDULO: PAGAMENTO (DADOS REAIS)
# ==========================================
elif menu == "📦 Minha Encomenda":
    st.title("Finalizar Compra")
    
    if 'carrinho' in st.session_state:
        c = st.session_state.carrinho
        st.subheader(f"Produto: {c['nome']}")
        st.markdown(f"<h2 style='color:#B12704;'>Total a Pagar: {c['preco']:,.2f} Kz</h2>", unsafe_allow_html=True)
        
        st.write("---")
        st.subheader("💳 Instruções de Pagamento")
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"""
            <div class="payment-box">
                <h4>IBAN (BFA/BAI)</h4>
                <p>Transfira para:</p>
                <p><b>{IBAN_REAL}</b></p>
                <small>Titular: AngoShop Negócios</small>
            </div>
            """, unsafe_allow_html=True)
            
        with col2:
            st.markdown(f"""
            <div class="payment-box">
                <h4>Multicaixa Express</h4>
                <p>Número de Telefone:</p>
                <p style="font-size:24px; color:#ff9900;"><b>{EXPRESS_REAL}</b></p>
            </div>
            """, unsafe_allow_html=True)
            
        st.write("---")
        comprovativo = st.file_uploader("Carregue o Comprovativo (Foto ou PDF)")
        if st.button("Confirmar Pagamento"):
            if comprovativo:
                st.balloons()
                st.success("Pagamento enviado! Validaremos o saldo e iniciaremos a importação do seu produto.")
            else:
                st.warning("Por favor, suba o comprovativo para validar a sua compra.")
    else:
        st.info("O seu carrinho está vazio. Explore a Loja Global.")

# ==========================================
# 6. MÓDULOS EXTRAS
# ==========================================
elif menu == "🤝 Portal Afiliados":
    st.title("Ganhe com a AngoShop")
    st.write("Partilhe links e ganhe 5% de comissão por cada venda.")
    st.metric("O seu Saldo", "0,00 Kz")
    if st.button("Gerar Link de Afiliado"):
        st.code(f"https://angoshop.streamlit.app/?ref={random.randint(1000,9999)}")

elif menu == "⚙️ Admin":
    st.title("Painel Administrativo")
    st.write(f"Câmbio atual da API: **{CAMBIO_ATUAL} Kz**")
    st.slider("Ajustar Margem de Lucro (%)", 10, 50, 25)
    st.button("Salvar Configurações")
