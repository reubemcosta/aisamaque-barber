import streamlit as st
from datetime import date, datetime, time, timedelta
import urllib.parse

st.set_page_config(
    page_title="Aisamaque Filho | Barber Shop",
    page_icon="✂️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Estilo escuro e dourado da marca
st.markdown("""
<style>
  .stApp { background-color: #0d0d0d; color: #f5f5f5; }
  .brand-box { text-align: center; padding: 14px 0 18px; border-bottom: 1px solid #2a2a2a; margin-bottom: 16px; }
  .banner-open { background: rgba(22,163,74,0.16); border: 1px solid #16a34a; color: #86efac; padding: 14px; border-radius: 12px; text-align: center; font-weight: 600; margin-bottom: 16px; }
  .banner-closed { background: rgba(220,38,38,0.18); border: 1px solid #dc2626; color: #fca5a5; padding: 14px; border-radius: 12px; text-align: center; font-weight: 600; margin-bottom: 16px; }
  .social-links { display: flex; gap: 10px; justify-content: center; margin-bottom: 18px; }
  .social-btn { flex: 1; text-align: center; padding: 10px; border-radius: 10px; text-decoration: none; font-weight: 600; font-size: 0.85rem; background: #171717; border: 1px solid #2a2a2a; }
  .insta-btn { border-color: #9d174d; color: #f9a8d4 !important; }
  .zap-btn { border-color: #15803d; color: #86efac !important; }
  div.stButton > button {
      width: 100%; background: linear-gradient(135deg, #c89b3c, #e0b85c);
      color: #0d0d0d; font-weight: 800; border: none; border-radius: 10px; padding: 0.65rem 1rem;
  }
</style>
""", unsafe_allow_html=True)

# Estado inicial (serviços, horários, folgas e agenda)
if "cfg" not in st.session_state:
    st.session_state.cfg = {
        "inicio": time(8, 0),
        "fim": time(19, 0),
        "almoco_ini": time(12, 0),
        "almoco_fim": time(13, 30),
        "intervalo": 40,
        "dias_semana_off":,  # 6 = Domingo fechado por padrão
        "datas_off": [],
        "servicos": [
            {"nome": "Corte Degradê (Fade)", "preco": "A definir"},
            {"nome": "Corte Degradê Navalhado", "preco": "A definir"},
            {"nome": "Corte Social / Tesoura", "preco": "A definir"},
            {"nome": "Barba Completa", "preco": "A definir"},
            {"nome": "Combo Corte + Barba", "preco": "A definir"},
            {"nome": "Sobrancelha na Navalha", "preco": "A definir"},
        ]
    }

if "agenda" not in st.session_state:
    st.session_state.agenda = []

cfg = st.session_state.cfg

def dia_fechado(dt: date) -> bool:
    if dt.isoformat() in cfg["datas_off"]:
        return True
    if dt.weekday() in cfg["dias_semana_off"]:
        return True
    return False

# Logotipo SVG Oficial Aisamaque Filho Barber Shop
st.markdown("""
<div class="brand-box">
  <svg width="290" height="115" viewBox="0 0 360 140">
    <text x="134" y="54" font-family="Arial, sans-serif" font-weight="800" font-size="22" fill="#f5f5f5">A</text>
    <text x="212" y="54" font-family="Arial, sans-serif" font-weight="800" font-size="22" fill="#f5f5f5">F</text>
    <g transform="translate(158, 12) scale(0.88)">
      <path d="M8 4 L30 44 L25 47 L4 7 Z" fill="#c89b3c"/>
      <path d="M42 4 L20 44 L25 47 L46 7 Z" fill="#e0b85c"/>
      <circle cx="14" cy="62" r="9" fill="none" stroke="#c89b3c" stroke-width="3.2"/>
      <path d="M22 44 L17 54" stroke="#c89b3c" stroke-width="3.2"/>
      <circle cx="36" cy="62" r="9" fill="none" stroke="#e0b85c" stroke-width="3.2"/>
      <path d="M28 44 L33 54" stroke="#e0b85c" stroke-width="3.2"/>
      <circle cx="25" cy="40" r="2.2" fill="#171717"/>
    </g>
    <text x="180" y="102" text-anchor="middle" font-family="Arial, sans-serif" font-weight="800" font-size="25" letter-spacing="1.5" fill="#ffffff">AISAMAQUE FILHO</text>
    <text x="180" y="126" text-anchor="middle" font-family="Arial, sans-serif" font-weight="400" font-size="13" letter-spacing="5.5" fill="#b5b5b5">BARBER SHOP</text>
  </svg>
</div>
""", unsafe_allow_html=True)

# Banner automático de Aberto ou Fechado Hoje
hoje = date.today()
if dia_fechado(hoje):
    st.markdown('<div class="banner-closed"><strong>BARBEARIA FECHADA HOJE</strong><br>Hoje não há atendimento. Escolha outra data disponível abaixo.</div>', unsafe_allow_html=True)
else:
    st.markdown(f'<div class="banner-open">ATENDIMENTO NORMAL HOJE ({cfg["inicio"].strftime("%H:%M")} às {cfg["fim"].strftime("%H:%M")})<br>Agende seu horário abaixo</div>', unsafe_allow_html=True)

# Botões Instagram e WhatsApp
st.markdown("""
<div class="social-links">
  <a class="social-btn insta-btn" href="https://instagram.com" target="_blank">@aisamaque.filho_barber</a>
  <a class="social-btn zap-btn" href="https://wa.me" target="_blank">WhatsApp (84) 98815-1745</a>
</div>
""", unsafe_allow_html=True)

aba_cliente, aba_barbeiro = st.tabs(["Agendar Horário", "Área do Barbeiro"])

# ================= PORTAL DO CLIENTE =================
with aba_cliente:
    st.subheader("1. Escolha o Serviço / Corte")
    opcoes_servicos = [f"{s['nome']} — {s['preco']}" for s in cfg["servicos"]]
    servico_escolhido = st.selectbox("Serviço desejado:", opcoes_servicos)

    st.subheader("2. Escolha o Dia e Horário")
    data_escolhida = st.date_input("Data do atendimento:", value=hoje, min_value=hoje, format="DD/MM/YYYY")

    if dia_fechado(data_escolhida):
        st.error("Barbearia fechada nesta data! Hoje não há atendimento. Selecione outro dia.")
    else:
        # Gera grade de horários livres
        horarios_livres = []
        atual = datetime.combine(data_escolhida, cfg["inicio"])
        fim_dt = datetime.combine(data_escolhida, cfg["fim"])
        alm_ini = datetime.combine(data_escolhida, cfg["almoco_ini"])
        alm_fim = datetime.combine(data_escolhida, cfg["almoco_fim"])
        ocupados = [a["hora"] for a in st.session_state.agenda if a["data"] == data_escolhida.isoformat()]

        while atual < fim_dt:
            if not (alm_ini <= atual < alm_fim):
                h_str = atual.strftime("%H:%M")
                if h_str not in ocupados:
                    horarios_livres.append(h_str)
            atual += timedelta(minutes=cfg["intervalo"])

        if not horarios_livres:
            st.warning("Todos os horários desta data já foram preenchidos. Escolha outro dia.")
        else:
            horario_escolhido = st.selectbox("Horários disponíveis:", horarios_livres)

            st.subheader("3. Seus Dados e Confirmação")
            nome_cliente = st.text_input("Seu Nome Completo:", placeholder="Ex: João Silva")
            zap_cliente = st.text_input("Seu WhatsApp (com DDD):", placeholder="Ex: 84 99999-9999")

            if st.button("Confirmar Agendamento"):
                if not nome_cliente.strip():
                    st.warning("Por favor, digite seu nome para confirmar.")
                else:
                    st.session_state.agenda.append({
                        "data": data_escolhida.isoformat(),
                        "data_br": data_escolhida.strftime("%d/%m/%Y"),
                        "hora": horario_escolhido,
                        "servico": servico_escolhido,
                        "cliente": nome_cliente.strip(),
                        "zap": zap_cliente.strip()
                    })
                    msg = (
                        f"Olá *Aisamaque Filho Barber Shop*! Gostaria de confirmar meu agendamento:\n\n"
                        f"*Cliente:* {nome_cliente.strip()}\n"
                        f"*Serviço:* {servico_escolhido}\n"
                        f"*Data:* {data_escolhida.strftime('%d/%m/%Y')}\n"
                        f"*Horário:* {horario_escolhido}"
                    )
                    if zap_cliente.strip():
                        msg += f"\n*WhatsApp:* {zap_cliente.strip()}"

                    link_zap = f"https://wa.me{urllib.parse.quote(msg)}"
                    st.success(f"Horário {horario_escolhido} reservado para {nome_cliente.strip()}!")
                    st.link_button("Enviar Confirmação no WhatsApp (84) 98815-1745", link_zap, use_container_width=True)

# ================= PORTAL DO BARBEIRO =================
with aba_barbeiro:
    senha = st.text_input("Senha do Barbeiro (padrão: 1234):", type="password")
    if senha == "1234":
        st.success("Acesso liberado!")

        st.markdown("### Dias que NÃO vai trabalhar (Folgas / Fechado)")
        dias_semana = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
        selecionados_sem = st.multiselect(
            "Dias fixos fechados na semana:",
            options=list(range(7)),
            default=cfg["dias_semana_off"],
            format_func=lambda x: dias_semana[x]
        )
        cfg["dias_semana_off"] = selecionados_sem

        col_f1, col_f2 = st.columns([2, 1])
        with col_f1:
            nova_folga = st.date_input("Bloquear data específica:", value=hoje, format="DD/MM/YYYY", key="folga_dt")
        with col_f2:
            st.write("")
            st.write("")
            if st.button("Bloquear Data"):
                if nova_folga.isoformat() not in cfg["datas_off"]:
                    cfg["datas_off"].append(nova_folga.isoformat())
                    st.rerun()

        if cfg["datas_off"]:
            st.write("Datas bloqueadas:", ", ".join([date.fromisoformat(d).strftime("%d/%m/%Y") for d in cfg["datas_off"]]))
            if st.button("Limpar Datas Específicas"):
                cfg["datas_off"] = []
                st.rerun()

        st.markdown("### Horários de Atendimento")
        c1, c2 = st.columns(2)
        with c1:
            cfg["inicio"] = st.time_input("Abertura:", value=cfg["inicio"])
            cfg["almoco_ini"] = st.time_input("Início Almoço:", value=cfg["almoco_ini"])
        with c2:
            cfg["fim"] = st.time_input("Fechamento:", value=cfg["fim"])
            cfg["almoco_fim"] = st.time_input("Fim Almoço:", value=cfg["almoco_fim"])
