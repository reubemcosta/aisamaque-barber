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

dados = carregar_dados()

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

def limpar_telefone(tel: str) -> str:
    nums = re.sub(r"\D", "", str(tel))
    if len(nums) in (10, 11):
        return "55" + nums
    return nums

def dia_fechado(dt: date) -> bool:
    return (dt.isoformat() in dados["datas_off"]) or (dt.weekday() in dados["dias_semana_off"])
st.markdown("""
<style>
  .stApp { background-color: #f4f4f5; color: #111827; }
  .brand-box { background-color: #0b0b0b; border-radius: 16px; text-align: center; padding: 20px 12px 22px; margin-bottom: 16px; box-shadow: 0 6px 18px rgba(0,0,0,0.18); border: 1px solid #262626; }
  .banner-open { background: #ecfdf5; border: 1px solid #10b981; color: #065f46; padding: 14px; border-radius: 12px; text-align: center; font-weight: 600; margin-bottom: 16px; }
  .banner-closed { background: #fef2f2; border: 1px solid #ef4444; color: #991b1b; padding: 14px; border-radius: 12px; text-align: center; font-weight: 600; margin-bottom: 16px; }
  .social-links { display: flex; gap: 10px; justify-content: center; margin-bottom: 18px; }
  .social-btn { flex: 1; text-align: center; padding: 11px; border-radius: 10px; text-decoration: none; font-weight: 700; font-size: 0.85rem; background: #ffffff; box-shadow: 0 2px 6px rgba(0,0,0,0.06); }
  .insta-btn { border: 1px solid #db2777; color: #be185d !important; }
  .zap-btn { border: 1px solid #16a34a; color: #15803d !important; }
  .metric-card { background: #ffffff; border: 1px solid #e4e4e7; border-radius: 12px; padding: 12px; text-align: center; margin-bottom: 10px; box-shadow: 0 2px 6px rgba(0,0,0,0.05); }
  .metric-title { font-size: 0.75rem; color: #52525b; text-transform: uppercase; letter-spacing: 0.8px; font-weight: 700; }
  .metric-val { font-size: 1.35rem; font-weight: 800; color: #111827; margin-top: 4px; }
  .metric-gold { color: #b45309; }
  .agenda-card { background: #ffffff; border-left: 5px solid #c89b3c; border-radius: 10px; padding: 12px 14px; margin-bottom: 8px; box-shadow: 0 2px 6px rgba(0,0,0,0.05); }
  div.stButton > button { width: 100%; background: linear-gradient(135deg, #111111, #27272a); color: #ffffff; font-weight: 800; border: 1px solid #c89b3c; border-radius: 10px; padding: 0.65rem 1rem; }
</style>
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

        tab_agenda, tab_fin, tab_precos, tab_folgas = st.tabs(["Agenda Limpa", "Faturamento", "Cortes / Valores", "Folgas / Horários"])

        with tab_agenda:
            ativos = list((a for a in dados["agenda"] if a.get("status") != "Cancelado"))
            qtd_hoje = len(list((a for a in ativos if a["data"] == hoje.isoformat())))
            qtd_pendentes = len(list((a for a in ativos if a.get("status") == "Agendado")))
            qtd_confirmados = len(list((a for a in ativos if a.get("status") in ("Confirmado", "Pago"))))
            k1, k2, k3 = st.columns(3)
            k1.markdown(f'<div class="metric-card"><div class="metric-title">Clientes Hoje</div><div class="metric-val">{qtd_hoje}</div></div>', unsafe_allow_html=True)
            k2.markdown(f'<div class="metric-card"><div class="metric-title">A Confirmar</div><div class="metric-val metric-gold">{qtd_pendentes}</div></div>', unsafe_allow_html=True)
            k3.markdown(f'<div class="metric-card"><div class="metric-title">Confirmados</div><div class="metric-val">{qtd_confirmados}</div></div>', unsafe_allow_html=True)

            filtro_dia = st.date_input("Filtrar agenda por data:", value=hoje, format="DD/MM/YYYY", key="filtro_ag")
            ver_todos = st.checkbox("Mostrar todos os dias futuros", value=True)
            lista_filtrada = sorted(list((enumerate(dados["agenda"]))), key=lambda x: (x[1]["data"], x[1]["hora"]))
            if not ver_todos:
                lista_filtrada = list(((idx, it) for idx, it in lista_filtrada if it["data"] == filtro_dia.isoformat()))

            if not lista_filtrada:
                st.info("Nenhum cliente agendado para este filtro.")
            else:
                for idx_real, item in lista_filtrada:
                    st_atual = item.get("status", "Agendado")
                    if st_atual == "Cancelado":
                        continue
                    st.markdown(f'<div class="agenda-card"><strong>{item["data_br"]} às {item["hora"]}</strong> — {item["cliente"]}<br><span style="color:#52525b;">{item["servico"]} • Tel: {item["telefone"] or "Não informado"}</span><br><span style="font-size:0.8rem; font-weight:700; color:#b45309;">Status: {st_atual}</span></div>', unsafe_allow_html=True)
                    b1, b2, b3 = st.columns(3)
                    tel_limpo = limpar_telefone(item.get("telefone", ""))
                    if tel_limpo:
                        resp_txt = f"Olá {item['cliente']}! Aqui é da *Aisamaque Filho Barber Shop*. Seu horário dia *{item['data_br']} às {item['hora']}* ({item['nome_corte']}) está *CONFIRMADO*! Te aguardo."
                        url_resp = f"https://whatsapp.com{tel_limpo}&text={urllib.parse.quote(resp_txt)}"
                        b1.link_button("Confirmar no Zap", url_resp, use_container_width=True)
                    elif b1.button("Confirmar", key=f"cf_{idx_real}"):
                        dados["agenda"][idx_real]["status"] = "Confirmado"
                        salvar_dados(dados)
                        st.rerun()
                    if b2.button("Marcar Pago", key=f"pg_{idx_real}"):
                        dados["agenda"][idx_real]["status"] = "Pago"
                        salvar_dados(dados)
                        st.rerun()
                    if b3.button("Liberar Vaga", key=f"cn_{idx_real}"):
                        dados["agenda"][idx_real]["status"] = "Cancelado"
                        salvar_dados(dados)
                        st.rerun()
        with tab_fin:
            inicio_semana = hoje - timedelta(days=hoje.weekday())
            ganho_dia = sum(float(i.get("valor_num", 0.0)) for i in dados["agenda"] if i.get("status") != "Cancelado" and date.fromisoformat(i["data"]) == hoje)
            ganho_semana = sum(float(i.get("valor_num", 0.0)) for i in dados["agenda"] if i.get("status") != "Cancelado" and inicio_semana <= date.fromisoformat(i["data"]) <= hoje)
            ganho_mes = sum(float(i.get("valor_num", 0.0)) for i in dados["agenda"] if i.get("status") != "Cancelado" and date.fromisoformat(i["data"]).year == hoje.year and date.fromisoformat(i["data"]).month == hoje.month)
            m1, m2, m3 = st.columns(3)
            m1.markdown(f'<div class="metric-card"><div class="metric-title">Hoje</div><div class="metric-val metric-gold">{formatar_reais(ganho_dia)}</div></div>', unsafe_allow_html=True)
            m2.markdown(f'<div class="metric-card"><div class="metric-title">Na Semana</div><div class="metric-val metric-gold">{formatar_reais(ganho_semana)}</div></div>', unsafe_allow_html=True)
            m3.markdown(f'<div class="metric-card"><div class="metric-title">No Mês</div><div class="metric-val metric-gold">{formatar_reais(ganho_mes)}</div></div>', unsafe_allow_html=True)

            ranking = {}
            for it in dados["agenda"]:
                if it.get("status") != "Cancelado" and date.fromisoformat(it["data"]).year == hoje.year and date.fromisoformat(it["data"]).month == hoje.month:
                    ns = it.get("nome_corte", it["servico"])
                    ranking[ns] = {"qtd": ranking.get(ns, {"qtd": 0, "total": 0.0})["qtd"] + 1, "total": ranking.get(ns, {"qtd": 0, "total": 0.0})["total"] + float(it.get("valor_num", 0.0))}
            st.markdown("#### Serviços Que Mais Geraram Ganho no Mês")
            for pos, (sn, inf) in enumerate(sorted(ranking.items(), key=lambda x: x[1]["total"], reverse=True), start=1):
                st.write(f"**{pos}º {sn}** — {inf['qtd']} corte(s) • Total: **{formatar_reais(inf['total'])}**")

            av_srv = st.selectbox("Registrar atendimento de balcão:", list((f"{s['nome']} — {s['preco']}" for s in dados["servicos"])), key="av_srv")
            if st.button("+ Somar Ganho Agora"):
                pa = av_srv.split(" — ")
                dados["agenda"].append({"data": hoje.isoformat(), "data_br": hoje.strftime("%d/%m/%Y"), "hora": datetime.now().strftime("%H:%M"), "servico": av_srv, "nome_corte": pa[0], "valor_num": extrair_valor(pa[1] if len(pa) > 1 else "0"), "cliente": "Cliente Balcão", "telefone": "", "status": "Pago"})
                salvar_dados(dados)
                st.rerun()

        with tab_precos:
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
            novo_c = st.text_input("Novo corte / serviço:", placeholder="Ex: Degradê + Pigmentação")
            novo_p = st.text_input("Valor:", placeholder="Ex: R$ 45,00")
            if st.button("+ Adicionar Serviço"):
                if novo_c.strip():
                    dados["servicos"].append({"nome": novo_c.strip(), "preco": novo_p.strip() or "R$ 0,00"})
                    salvar_dados(dados)
                    st.rerun()

        with tab_folgas:
            dias_semana = list(("Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"))
            novos_dias = st.multiselect("Dias fixos fechados na semana:", options=list(range(7)), default=dados["dias_semana_off"], format_func=lambda x: dias_semana[x])
            if novos_dias != dados["dias_semana_off"]:
                dados["dias_semana_off"] = novos_dias
                salvar_dados(dados)
            nova_folga = st.date_input("Bloquear data específica:", value=hoje, format="DD/MM/YYYY", key="folga_dt")
            if st.button("Bloquear Data") and nova_folga.isoformat() not in dados["datas_off"]:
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
            t_ini = c1.time_input("Abertura:", value=str_para_time(dados["inicio"]))
            t_aini = c1.time_input("Início Almoço:", value=str_para_time(dados["almoco_ini"]))
            t_fim = c2.time_input("Fechamento:", value=str_para_time(dados["fim"]))
            t_afim = c2.time_input("Fim Almoço:", value=str_para_time(dados["almoco_fim"]))
            opcoes_int = list((30, 40, 45, 60))
            t_passo = st.selectbox("Tempo por corte (min):", opcoes_int, index=opcoes_int.index(dados["intervalo"]))
            if st.button("Salvar Horários"):
                dados["inicio"], dados["fim"], dados["almoco_ini"], dados["almoco_fim"], dados["intervalo"] = t_ini.strftime("%H:%M"), t_fim.strftime("%H:%M"), t_aini.strftime("%H:%M"), t_afim.strftime("%H:%M"), t_passo
                salvar_dados(dados)
                st.success("Horários salvos!")
else:
    if dia_fechado(hoje):
        st.markdown('<div class="banner-closed"><strong>BARBEARIA FECHADA HOJE</strong><br>Hoje não há atendimento. Escolha outra data disponível abaixo.</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="banner-open">ATENDIMENTO NORMAL HOJE ({dados["inicio"]} às {dados["fim"]})<br>Agende seu horário abaixo</div>', unsafe_allow_html=True)
    st.markdown('<div class="social-links"><a class="social-btn insta-btn" href="https://instagram.com" target="_blank">@aisamaque.filho_barber</a><a class="social-btn zap-btn" href="https://whatsapp.com" target="_blank">WhatsApp (84) 98815-1745</a></div>', unsafe_allow_html=True)

    st.subheader("1. Escolha o Serviço / Corte")
    servico_escolhido = st.selectbox("Serviço desejado:", list((f"{s['nome']} — {s['preco']}" for s in dados["servicos"])))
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
            if not (alm_ini <= atual < alm_fim) and atual.strftime("%H:%M") not in ocupados:
                horarios_livres.append(atual.strftime("%H:%M"))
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
                    dados_atuais = carregar_dados()
                    if any(a["data"] == data_escolhida.isoformat() and a["hora"] == horario_escolhido and a.get("status") != "Cancelado" for a in dados_atuais["agenda"]):
                        st.error("Esse horário acabou de ser reservado! Escolha outro acima.")
                    else:
                        ps = servico_escolhido.split(" — ")
                        dados_atuais["agenda"].append({"data": data_escolhida.isoformat(), "data_br": data_escolhida.strftime("%d/%m/%Y"), "hora": horario_escolhido, "servico": servico_escolhido, "nome_corte": ps[0], "valor_num": extrair_valor(ps[1] if len(ps) > 1 else "0"), "cliente": nome_cliente.strip(), "telefone": tel_cliente.strip(), "status": "Agendado"})
                        salvar_dados(dados_atuais)
                        msg = f"Olá *Aisamaque Filho Barber Shop*! Gostaria de confirmar meu agendamento:\n\n*Cliente:* {nome_cliente.strip()}\n*Serviço:* {servico_escolhido}\n*Data:* {data_escolhida.strftime('%d/%m/%Y')}\n*Horário:* {horario_escolhido}"
                        if tel_cliente.strip():
                            msg += f"\n*WhatsApp:* {tel_cliente.strip()}"
                                                link_zap = "https://whatsapp.com" + urllib.parse.quote(msg)
                        st.success(f"Horário {horario_escolhido} reservado! Clique abaixo para enviar no WhatsApp do barbeiro:")
                        st.markdown(
                            f'<a href="{link_zap}" target="_blank" style="display:block; text-align:center; background:#16a34a; color:#ffffff; font-weight:800; padding:14px; border-radius:10px; text-decoration:none; margin-top:8px;">Enviar Confirmação no WhatsApp (84) 98815-1745</a>',
                            unsafe_allow_html=True
                        )
                        url_resp = f"https://whatsapp.com{tel_limpo}&text={urllib.parse.quote(resp_txt)}"

