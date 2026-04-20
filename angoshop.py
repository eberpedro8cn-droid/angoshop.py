import streamlit as st
import requests
import pandas as pd
import random

# ==========================================
# 1. IDENTIDADE VISUAL E CONFIGURAÇÃO (UI/UX)
# ==========================================
st.set_page_config(page_title="AngoShop | Marketplace Global Angola", layout="wide", page_icon="🛍️")

# CSS para Interface Tecnológica, Profissional e Fundo Claro
st.markdown("""
    <style>
    .main { background-color: #ffffff; color: #1a1a1a; }
    .stButton>button { 
        background-color: #ff9900; 
        color: white; 
        border-radius: 8px; 
        font-weight: bold; 
        border: none; 
        height: 50px; 
        transition: 0.3s;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .stButton>button:hover { background-color: #e68a00; transform: translateY(-2px); }
    .product-card { 
        border: 1px solid #f0f0f0; 
        padding: 20px; 
        border-radius: 15px; 
        background-color: #ffffff; 
        text-align: center; 
        box-shadow: 0 6px 12px rgba(0,0,0,0.05); 
        margin-bottom: 25px;
        height: 520px;
    }
    .price-tag { color: #B12704; font-size: 26px; font-weight: 800; margin: 10px 0; }
    .payment-section { 
        background-color: #f9f9f9; 
        padding: 25px; 
        border-radius: 12px; 
        border: 2px dashed #ff9900;
        margin-top: 20px;
    }
    .badge-import { background: #00457C; color: white; padding: 4px 12px; border-radius: 5px; font-size: 11px; font-weight: bold; }
    </style>
    """, unsafe_allow_html=True)

# ==========================================
# 2. CONFIGURAÇÕES DO MOTOR FINANCEIRO
# ==========================================
API_KEY = "4b4c277733f98f4658b950db6a133cef159260725c00823f58cc7936fc94b096"
TAXA_CAMBIO = 950.0  # 1 USD = 950 Kz
MARGEM_SITE = 1.20    # 20% de lucro para o site
TAXA_LOGISTICA_BASE = 1.10 # 10% adicional para taxas aduaneiras

# DADOS DE PAGAMENTO (TEU IBAN E EXPRESS)
MEU_IBAN = "0055.0000.8589.5363.1017.5"
MEU_EXPRESS = "939866939"

# Tabela de Transitários por Rota
ROTAS = {
    "EUA (Best Buy/Amazon)": {"preco_kg": 15.0, "prazo": "7-12 dias", "agente": "AngoCargo Express"},
    "China (Alibaba/Global)": {"preco_kg": 12.0, "prazo": "18-25 dias", "agente": "Sino-Angola Ship"},
    "Europa (Portugal/Espanha)": {"preco_kg": 10.0, "prazo": "5-10 dias", "agente": "Luso-Envios"}
}

# ==========================================
# 3. FUNÇÃO DE BUSCA (API MUNDIAL)
# ==========================================
def api_call_global(query):
    url = "https://real-time-product-search.p.rapidapi.com/search"
    headers = {"X-RapidAPI-Key": API_KEY, "X-RapidAPI-Host": "real-time-product-search.p.rapidapi.com"}
    try:
        response = requests.get(url, headers=headers, params={"q": query, "country": "us"})
        if response.status_code == 200:
            return response.json().get('data', [])
    except:
        return []
    return []

# ==========================================
# 4. ESTRUTURA DE NAVEGAÇÃO (SIDEBAR)
# ==========================================
with st.sidebar:
    st.markdown(f"<h1 style='color: #ff9900; text-align: center;'>ANGOSHOP</h1>", unsafe_allow_html=True)
    st.write("A sua ponte tecnológica com o mundo.")
    st.markdown("---")
    menu = st.radio("Menu de Operações", ["🛒 Loja Mundial", "📦 Minha Encomenda", "🤝 Afiliados", "🚛 Logística", "⚙️ Admin"])
    st.markdown("---")
    perfil = st.selectbox("Acesso", ["Comprador", "Intermediário", "Administrador"])

# ==========================================
# 5. MÓDULO: LOJA MUNDIAL
# ==========================================
if menu == "🛒 Loja Mundial":
    st.title("Shopping Internacional AngoShop")
    st.info(f"Cotação: 1 USD = {TAXA_CAMBIO} Kwanza")
    
    busca = st.text_input("Pesquisar produtos (ex: iPhone, Laptop, Peças Auto)", placeholder="Digite o nome do produto...")
    
    if busca:
        with st.spinner("Conectando aos armazéns globais..."):
            produtos = api_call_global(busca)
            if produtos:
                cols = st.columns(3)
                for i, p in enumerate(produtos[:9]):
                    with cols[i % 3]:
                        # Cálculo de Preço Final
                        try:
                            preco_usd = float(p.get('product_price', '$0').replace('$', '').replace(',', ''))
                        except: preco_usd = 0.0
                        
                        # Fórmula: ((Preço + Frete) * Câmbio) * Margens
                        custo_frete = ROTAS["EUA (Best Buy/Amazon)"]["preco_kg"] * 1.5 # Base 1.5kg
                        preco_kz = ((preco_usd + custo_frete) * TAXA_CAMBIO) * TAXA_LOGISTICA_BASE * MARGEM_SITE
                        
                        st.markdown(f"""
                        <div class="product-card">
                            <span class="badge-import">IMPORTAÇÃO DISPONÍVEL</span>
                            <img src="{p.get('product_photos', [''])[0]}" style="width:100%; height:180px; object-fit:contain; margin:15px 0;">
                            <p style="font-weight:600; height:50px; overflow:hidden;">{p.get('product_title')[:65]}...</p>
                            <p class="price-tag">{preco_kz:,.2f} Kz</p>
                            <p style="font-size:11px; color:#666;">Envio via {ROTAS['EUA (Best Buy/Amazon)']['agente']}</p>
                        </div>
                        """, unsafe_allow_html=True)
                        if st.button("Reservar para Importação", key=f"btn_{i}"):
                            st.session_state.carrinho = {"nome": p.get('product_title'), "preco": preco_kz}
                            st.success("Reservado! Finalize em 'Minha Encomenda'.")
            else:
                st.warning("Produto não encontrado. Tente termos mais específicos.")

# ==========================================
# 6. MÓDULO: PAGAMENTO (TEUS DADOS)
# ==========================================
elif menu == "📦 Minha Encomenda":
    st.title("Finalizar Compra e Pagamento")
    
    if 'carrinho' in st.session_state:
        c = st.session_state.carrinho
        st.markdown(f"### Produto Selecionado: {c['nome']}")
        st.markdown(f"<h2 style='color: #B12704;'>Total a Pagar: {c['preco']:,.2f} Kz</h2>", unsafe_allow_html=True)
        
        st.markdown("---")
        st.subheader("💳 Métodos de Pagamento Oficiais")
        
        col_pay1, col_pay2 = st.columns(2)
        with col_pay1:
            st.markdown(f"""
            <div class="payment-section">
                <h4>TRANSFERÊNCIA BANCÁRIA / IBAN</h4>
                <p>Banco: <b>BFA / BAI</b></p>
                <p>IBAN: <b>{MEU_IBAN}</b></p>
                <small>Envie o valor exato para validação automática.</small>
            </div>
            """, unsafe_allow_html=True)
        
        with col_pay2:
            st.markdown(f"""
            <div class="payment-section">
                <h4>MULTICAIXA EXPRESS</h4>
                <p>Número para Pagamento:</p>
                <p style="font-size: 28px; color: #ff9900; font-weight: bold;">{MEU_EXPRESS}</p>
            </div>
            """, unsafe_allow_html=True)
            
        st.write("")
        comprovativo = st.file_uploader("Submeter Foto do Comprovativo")
        if st.button("Já paguei, Confirmar Pedido!"):
            if comprovativo:
                st.balloons()
                st.success("Comprovativo recebido. Validaremos o saldo e iniciaremos a compra no fornecedor em 30 min.")
            else:
                st.error("Por favor, suba a foto do comprovativo.")
    else:
        st.info("O seu carrinho está vazio. Explore a Loja Mundial.")

# ==========================================
# 7. OUTROS MÓDULOS
# ==========================================
elif menu == "🤝 Afiliados":
    st.title("Sistema de Afiliados")
    st.metric("Meus Ganhos", "12.500 Kz")
    if st.button("Gerar Link de Comissão"):
        ref = random.randint(1000, 9999)
        st.code(f"www.angoshop.ao?ref={ref}")

elif menu == "🚛 Logística":
    st.title("Rastreio de Carga")
    st.table(pd.DataFrame(ROTAS).T)

elif menu == "⚙️ Admin":
    if perfil == "Administrador":
        st.title("Painel de Administração")
        st.number_input("Ajustar Câmbio (Kz)", value=TAXA_CAMBIO)
        st.button("Salvar Configurações")
    else:
        st.error("Acesso restrito.")
