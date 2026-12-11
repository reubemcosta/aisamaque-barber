import streamlit as st
from datetime import date, datetime, time, timedelta
import urllib.parse
import re
import json
import os

st.set_page_config(page_title="Aisamaque Filho | Barber Shop", page_icon="✂️", layout="centered", initial_sidebar_state="collapsed")

ARQUIVO_DADOS = "dados_barbearia.json"

def carregar_dados():
    padrao = {
        "inicio": "08:00",
        "fim": "19:00",
        "almoco_ini": "12:00",
        "almoco_fim": "13:30",
        "intervalo": 40,
        "dias_semana_off": list((6,)),
        "datas_off": list(),
        "servicos": list((
            {"nome": "Corte Degradê (Fade)", "preco": "R$ 35,00"},
            {"nome": "Corte Degradê Navalhado", "preco": "R$ 40,00"},
            {"nome": "Corte Social / Tesoura", "preco": "R$ 30,00"},
            {"nome": "Barba Completa", "preco": "R$ 25,00"},
            {"nome": "Combo Corte + Barba", "preco": "R$ 55,00"},
            {"nome": "Sobrancelha na Navalha", "preco": "R$ 10,00"},
        )),
        "agenda": list()
    }
    if os.path.exists(ARQUIVO_DADOS):
        try:
            with open(ARQUIVO_DADOS, "r", encoding="utf-8") as f:
                salvo = json.load(f)
                padrao.update(salvo)
        except Exception:
            pass
    return padrao

def salvar_dados(dados):
    with open(ARQUIVO_DADOS, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)

if "dados" not in st.session_state:
    st.session_state.dados = carregar_dados()

dados = st.session_state.dados

def str_para_time(hhmm: str) -> time:
    p = hhmm.split(":")
    return time(int(p[0]), int(p[1]))

def extrair_valor(texto_preco: str) -> float:
    limpo = re.sub(r"[^\d,\.]", "", str(texto_preco)).replace(".", "").replace(",", ".")
    try:
        return float(limpo)
    except ValueError:
        return 0.0

def formatar_reais(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def dia_fechado(dt: date) -> bool:
    return (dt.isoformat() in dados["datas_off"]) or (dt.weekday() in dados["dias_semana_off"])

st.markdown("""
<style>
  .stApp { background-color: #f4f4f5; color: #111827; }
  .brand-box {
      background-color: #0b0b0b;
      border-radius: 16px;
      text-align: center;
      padding: 20px 12px 22px;
      margin-bottom: 16px;
      box-shadow: 0 6px 18px rgba(0,0,0,0.18);
      border: 1px solid #262626;
  }
  .banner-open { background: #ecfdf5; border: 1px solid #10b981; color: #065f46; padding: 14px; border-radius: 12px; text-align: center; font-weight: 600; margin-bottom: 16px; }
  .banner-closed { background: #fef2f2; border: 1px solid #ef4444; color: #991b1b; padding: 14px; border-radius: 12px; text-align: center; font-weight: 600; margin-bottom: 16px; }
  .social-links { display: flex; gap: 10px; justify-content: center; margin-bottom: 18px; }
  .social-btn { flex: 1; text-align: center; padding: 11px; border-radius: 10px; text-decoration: none; font-weight: 700; font-size: 0.85rem; background: #ffffff; box-shadow: 0 2px 6px rgba(0,0,0,0.06); }
  .insta-btn { border: 1px solid #db2777; color: #be185d !important; }
  .zap-btn { border: 1px solid #16a34a; color: #15803d !important; }
  .metric-card { background: #ffffff; border: 1px solid #e4e4e7; border-radius: 12px; padding: 14px; text-align: center; margin-bottom: 10px; box-shadow: 0 2px 6px rgba(0,0,0,0.05); }
  .metric-title { font-size: 0.8rem; color: #52525b; text-transform: uppercase; letter-spacing: 1px; font-weight: 600; }
  .metric-val { font-size: 1.45rem; font-weight: 800; color: #b45309; margin-top: 4px; }
  div.stButton > button { width: 100%; background: linear-gradient(135deg, #111111, #27272a); color: #ffffff; font-weight: 800; border: 1px solid #c89b3c; border-radius: 10px; padding: 0.65rem 1rem; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="brand-box">
  <svg width="290" height="115" viewBox="0 0 360 140">
    <text x="134" y="54" font-family="Arial, sans-serif" font-weight="800" font-size="22" fill="#ffffff">A</text>
    <text x="212" y="54" font-family="Arial, sans-serif" font-weight="800" font-size="22" fill="#ffffff">F</text>
    <g transform="translate(158, 12) scale(0.88)">
      <path d="M8 4 L30 44 L25 47 L4 7 Z" fill="#c89b3c"/>
      <path d="M42 4 L20 44 L25 47 L46 7 Z" fill="#e0b85c"/>
      <circle cx="14" cy="62" r="9" fill="none" stroke="#c89b3c" stroke-width="3.2"/>
      <path d="M22 44 L17 54" stroke="#c89b3c" stroke-width="3.2"/>
      <circle cx="36" cy="62" r="9" fill="none" stroke="#e0b85c" stroke-width="3.2"/>
      <path d="M28 44 L33 54" stroke="#e0b85c" stroke-width="3.2"/>
      <circle cx="25" cy="40" r="2.2" fill="#0b0b0b"/>
    </g>
    <text x="180" y="102" text-anchor="middle" font-family="Arial, sans-serif" font-weight="800" font-size="25" letter-spacing="1.5" fill="#ffffff">AISAMAQUE FILHO</text>
    <text x="180" y="126" text-anchor="middle" font-family="Arial, sans-serif" font-weight="400" font-size="13" letter-spacing="5.5" fill="#e5e5e5">BARBER SHOP</text>
  </svg>
</div>
""", unsafe_allow_html=True)

hoje = date.today()
modo_admin = st.query_params.get("admin") == "1"
if modo_admin:
    st.subheader("Portal do Barbeiro")
    if "logado" not in st.session_state:
        st.session_state.logado = False

    if not st.session_state.logado:
        usuario_in = st.text_input("Login:", placeholder="Digite seu login")
        senha_in = st.text_input("Senha:", type="password", placeholder="Digite sua senha")
        if st.button("Entrar no Painel"):
            if usuario_in.strip().lower() == "aisamaque" and senha_in == "barber84":
                st.session_state.logado = True
                st.rerun()
            else:
                st.error("Login ou senha incorretos.")
    else:
        col_top1, col_top2 = st.columns(list((3, 1)))
        col_top1.success("Bem-vindo, Aisamaque Filho!")
        if col_top2.button("Sair"):
            st.session_state.logado = False
            st.rerun()

        tab_precos, tab_fin, tab_agenda, tab_folgas = st.tabs(["Cortes / Valores", "Faturamento", "Agenda", "Folgas / Horários"])

        with tab_precos:
            st.markdown("#### Tabela de Preços (Atualiza no Espaço do Cliente)")
            for idx, srv in enumerate(dados["servicos"]):
                cs1, cs2, cs3 = st.columns(list((3, 2, 1)))
                srv["nome"] = cs1.text_input("Corte", value=srv["nome"], key=f"sn_{idx}", label_visibility="collapsed")
                srv["preco"] = cs2.text_input("Valor", value=srv["preco"], key=f"sp_{idx}", label_visibility="collapsed")
                if cs3.button("X", key=f"del_{idx}"):
                    dados["servicos"].pop(idx)
                    salvar_dados(dados)
                    st.rerun()

            if st.button("Salvar Novos Valores"):
                salvar_dados(dados)
                st.success("Valores atualizados para todos os clientes!")

            st.divider()
            novo_c = st.text_input("Novo corte / serviço:", placeholder="Ex: Degradê + Pigmentação")
            novo_p = st.text_input("Valor:", placeholder="Ex: R$ 45,00")
            if st.button("+ Adicionar Serviço"):
                if novo_c.strip():
                    dados["servicos"].append({"nome": novo_c.strip(), "preco": novo_p.strip() or "R$ 0,00"})
                    salvar_dados(dados)
                    st.rerun()

        with tab_fin:
            st.markdown("#### Ganhos Detalhados")
            inicio_semana = hoje - timedelta(days=hoje.weekday())
            ganho_dia = 0.0
            ganho_semana = 0.0
            ganho_mes = 0.0
            ranking = {}

            for item in dados["agenda"]:
                if item.get("status") == "Cancelado":
                    continue
                dt_item = date.fromisoformat(item["data"])
                val = float(item.get("valor_num", 0.0))
                nome_srv = item.get("nome_corte", item["servico"])

                if dt_item == hoje:
                    ganho_dia += val
                if inicio_semana <= dt_item <= hoje:
                    ganho_semana += val
                if dt_item.year == hoje.year and dt_item.month == hoje.month:
                    ganho_mes += val
                    if nome_srv not in ranking:
                        ranking[nome_srv] = {"qtd": 0, "total": 0.0}
                    ranking[nome_srv]["qtd"] += 1
                    ranking[nome_srv]["total"] += val

            m1, m2, m3 = st.columns(3)
            m1.markdown(f'<div class="metric-card"><div class="metric-title">Hoje</div><div class="metric-val">{formatar_reais(ganho_dia)}</div></div>', unsafe_allow_html=True)
            m2.markdown(f'<div class="metric-card"><div class="metric-title">Na Semana</div><div class="metric-val">{formatar_reais(ganho_semana)}</div></div>', unsafe_allow_html=True)
            m3.markdown(f'<div class="metric-card"><div class="metric-title">No Mês</div><div class="metric-val">{formatar_reais(ganho_mes)}</div></div>', unsafe_allow_html=True)

            st.markdown("#### Serviços Que Mais Geraram Ganho no Mês")
            if not ranking:
                st.info("Nenhum ganho registrado neste mês ainda.")
            else:
                ordenado = sorted(ranking.items(), key=lambda x: x[1]["total"], reverse=True)
                for pos, (srv_nome, inf) in enumerate(ordenado, start=1):
                    st.write(f"**{pos}º {srv_nome}** — {inf['qtd']} corte(s) • Total: **{formatar_reais(inf['total'])}**")

            st.markdown("#### Registrar Atendimento de Balcão")
            av_srv = st.selectbox("Corte realizado:", list((f"{s['nome']} — {s['preco']}" for s in dados["servicos"])), key="av_srv")
            if st.button("+ Somar Ganho Agora"):
                partes_av = av_srv.split(" — ")
                dados["agenda"].append({
                    "data": hoje.isoformat(),
                    "data_br": hoje.strftime("%d/%m/%Y"),
                    "hora": datetime.now().strftime("%H:%M"),
                    "servico": av_srv,
                    "nome_corte": partes_av[0],
                    "valor_num": extrair_valor(partes_av[1] if len(partes_av) > 1 else "0"),
                    "cliente": "Cliente Balcão",
                    "telefone": "",
                    "status": "Pago"
                })
                salvar_dados(dados)
                st.rerun()

        with tab_agenda:
            st.markdown("#### Agendamentos dos Clientes")
            if not dados["agenda"]:
                st.info("Nenhum agendamento registrado ainda.")
            else:
                for i, item in enumerate(dados["agenda"]):
                    st.write(f"**{item['data_br']} às {item['hora']}** — {item['cliente']} | {item['servico']} ({item['telefone']}) • **{item.get('status', 'Agendado')}**")
                    ca1, ca2 = st.columns(2)
                    if ca1.button("Concluído / Pago", key=f"pg_{i}"):
                        item["status"] = "Pago"
                        salvar_dados(dados)
                        st.rerun()
                    if ca2.button("Cancelar Horário", key=f"cn_{i}"):
                        item["status"] = "Cancelado"
                        salvar_dados(dados)
                        st.rerun()

        with tab_folgas:
            dias_semana = list(("Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"))
            novos_dias = st.multiselect("Dias fixos fechados na semana:", options=list(range(7)), default=dados["dias_semana_off"], format_func=lambda x: dias_semana[x])
            if novos_dias != dados["dias_semana_off"]:
                dados["dias_semana_off"] = novos_dias
                salvar_dados(dados)

            col_f1, col_f2 = st.columns(list((2, 1)))
            with col_f1:
                nova_folga = st.date_input("Bloquear data específica:", value=hoje, format="DD/MM/YYYY", key="folga_dt")
            with col_f2:
                st.write("")
                st.write("")
                if st.button("Bloquear Data"):
                    if nova_folga.isoformat() not in dados["datas_off"]:
                        dados["datas_off"].append(nova_folga.isoformat())
                        salvar_dados(dados)
                        st.rerun()
            if dados["datas_off"]:
                st.write("Datas bloqueadas:", ", ".join(list((date.fromisoformat(d).strftime("%d/%m/%Y") for d in dados["datas_off"]))))
                if st.button("Limpar Datas"):
                    dados["datas_off"] = list()
                    salvar_dados(dados)
                    st.rerun()

            c1, c2 = st.columns(2)
            with c1:
                t_ini = st.time_input("Abertura:", value=str_para_time(dados["inicio"]))
                t_aini = st.time_input("Início Almoço:", value=str_para_time(dados["almoco_ini"]))
            with c2:
                t_fim = st.time_input("Fechamento:", value=str_para_time(dados["fim"]))
                t_afim = st.time_input("Fim Almoço:", value=str_para_time(dados["almoco_fim"]))
            opcoes_int = list((30, 40, 45, 60))
            t_passo = st.selectbox("Tempo por corte (min):", opcoes_int, index=opcoes_int.index(dados["intervalo"]))
            if st.button("Salvar Horários"):
                dados["inicio"] = t_ini.strftime("%H:%M")
                dados["fim"] = t_fim.strftime("%H:%M")
                dados["almoco_ini"] = t_aini.strftime("%H:%M")
                dados["almoco_fim"] = t_afim.strftime("%H:%M")
                dados["intervalo"] = t_passo
                salvar_dados(dados)
                st.success("Horários salvos!")
else:
    if dia_fechado(hoje):
        st.markdown('<div class="banner-closed"><strong>BARBEARIA FECHADA HOJE</strong><br>Hoje não há atendimento. Escolha outra data disponível abaixo.</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="banner-open">ATENDIMENTO NORMAL HOJE ({dados["inicio"]} às {dados["fim"]})<br>Agende seu horário abaixo</div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="social-links">
      <a class="social-btn insta-btn" href="https://instagram.com" target="_blank">@aisamaque.filho_barber</a>
      <a class="social-btn zap-btn" href="https://wa.me" target="_blank">WhatsApp (84) 98815-1745</a>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("1. Escolha o Serviço / Corte")
    opcoes_servicos = list((f"{s['nome']} — {s['preco']}" for s in dados["servicos"]))
    servico_escolhido = st.selectbox("Serviço desejado:", opcoes_servicos)

    st.subheader("2. Escolha o Dia e Horário")
    data_escolhida = st.date_input("Data do atendimento:", value=hoje, min_value=hoje, format="DD/MM/YYYY")

    if dia_fechado(data_escolhida):
        st.error("Barbearia fechada nesta data! Hoje não há atendimento. Selecione outro dia.")
    else:
        horarios_livres = list()
        atual = datetime.combine(data_escolhida, str_para_time(dados["inicio"]))
        fim_dt = datetime.combine(data_escolhida, str_para_time(dados["fim"]))
        alm_ini = datetime.combine(data_escolhida, str_para_time(dados["almoco_ini"]))
        alm_fim = datetime.combine(data_escolhida, str_para_time(dados["almoco_fim"]))
        ocupados = list((a["hora"] for a in dados["agenda"] if a["data"] == data_escolhida.isoformat() and a.get("status") != "Cancelado"))

        while atual < fim_dt:
            if not (alm_ini <= atual < alm_fim):
                h_str = atual.strftime("%H:%M")
                if h_str not in ocupados:
                    horarios_livres.append(h_str)
            atual += timedelta(minutes=dados["intervalo"])

        if not horarios_livres:
            st.warning("Todos os horários desta data já foram preenchidos. Escolha outro dia.")
        else:
            horario_escolhido = st.selectbox("Horários disponíveis:", horarios_livres)
            st.subheader("3. Seus Dados e Confirmação")
            nome_cliente = st.text_input("Seu Nome Completo:", placeholder="Ex: João Silva")
            tel_cliente = st.text_input("Seu WhatsApp (com DDD):", placeholder="Ex: 84 99999-9999")

            if st.button("Confirmar Agendamento"):
                if not nome_cliente.strip():
                    st.warning("Por favor, digite seu nome para confirmar.")
                else:
                    partes_srv = servico_escolhido.split(" — ")
                    nome_corte_limpo = partes_srv[0]
                    preco_corte_txt = partes_srv[1] if len(partes_srv) > 1 else "0"
                    dados["agenda"].append({
                        "data": data_escolhida.isoformat(),
                        "data_br": data_escolhida.strftime("%d/%m/%Y"),
                        "hora": horario_escolhido,
                        "servico": servico_escolhido,
                        "nome_corte": nome_corte_limpo,
                        "valor_num": extrair_valor(preco_corte_txt),
                        "cliente": nome_cliente.strip(),
                        "telefone": tel_cliente.strip(),
                        "status": "Agendado"
                    })
                    salvar_dados(dados)
                    msg = f"Olá *Aisamaque Filho Barber Shop*! Gostaria de confirmar meu agendamento:\n\n*Cliente:* {nome_cliente.strip()}\n*Serviço:* {servico_escolhido}\n*Data:* {data_escolhida.strftime('%d/%m/%Y')}\n*Horário:* {horario_escolhido}"
                    if tel_cliente.strip():
                        msg += f"\n*WhatsApp:* {tel_cliente.strip()}"
                    link_zap = f"https://wa.me{urllib.parse.quote(msg)}"
                    st.success(f"Horário {horario_escolhido} reservado para {nome_cliente.strip()}!")
                    st.link_button("Enviar Confirmação no WhatsApp (84) 98815-1745", link_zap, use_container_width=True)
