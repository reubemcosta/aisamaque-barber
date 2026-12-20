import streamlit as st
import streamlit.components.v1 as components
import gspread
from google.oauth2.service_account import Credentials
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo
import urllib.parse
import re
import json
import uuid

st.set_page_config(
    page_title="Aisamaque Filho | Barber Shop",
    page_icon="✂️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

FUSO_BR = ZoneInfo("America/Fortaleza")
NOMES_DIAS = ("Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado", "Domingo")
CABECALHO_AGENDA = ["ID", "Data", "Data_BR", "Hora", "Cliente", "Telefone", "Servico", "Valor", "Status", "Itens_JSON"]

def agora_br() -> datetime:
    return datetime.now(FUSO_BR).replace(tzinfo=None)

@st.cache_resource
def conectar_planilha_completa():
    info = json.loads(st.secrets["google_json"])
    base = "https://www.googleapis" + ".com/auth/"
    escopos = [base + "spreadsheets", base + "drive"]
    creds = Credentials.from_service_account_info(info, scopes=escopos)
    cliente = gspread.authorize(creds)
    doc = cliente.open(st.secrets["nome_planilha"])

    try:
        aba_cfg = doc.worksheet("Config")
    except gspread.WorksheetNotFound:
        aba_cfg = doc.sheet1
        aba_cfg.update_title("Config")

    try:
        aba_ag = doc.worksheet("Agenda")
    except gspread.WorksheetNotFound:
        aba_ag = doc.add_worksheet(title="Agenda", rows=2000, cols=10)
        aba_ag.append_row(CABECALHO_AGENDA)

    return aba_cfg, aba_ag
def config_padrao():
    grade_padrao = {}
    for d in range(7):
        grade_padrao[str(d)] = {
            "ativo": (d != 6),
            "inicio": "08:00",
            "fim": "19:00" if d != 5 else "17:00",
            "almoco_ini": "12:00",
            "almoco_fim": "13:30"
        }
    return {
        "intervalo": 40,
        "grade_semanal": grade_padrao,
        "datas_off": [],
        "servicos": [
            {"nome": "Corte Degradê (Fade)", "preco": "R$ 35,00"},
            {"nome": "Corte Degradê Navalhado", "preco": "R$ 40,00"},
            {"nome": "Corte Social / Tesoura", "preco": "R$ 30,00"},
            {"nome": "Barba Completa", "preco": "R$ 25,00"},
            {"nome": "Combo Corte + Barba", "preco": "R$ 55,00"},
            {"nome": "Sobrancelha na Navalha", "preco": "R$ 10,00"},
        ]
    }

def carregar_tudo():
    aba_cfg, aba_ag = conectar_planilha_completa()
    cfg = config_padrao()
    try:
        val_cfg = aba_cfg.acell("A2").value
        if val_cfg and val_cfg.strip():
            salvo = json.loads(val_cfg)
            agenda_antiga = salvo.pop("agenda", [])
            cfg.update(salvo)
            if agenda_antiga and len(aba_ag.get_all_values()) <= 1:
                linhas_migrar = []
                for it in agenda_antiga:
                    id_item = it.get("id") or str(uuid.uuid4())[:8]
                    itens_j = json.dumps(it.get("itens_lista", []), ensure_ascii=False)
                    linhas_migrar.append([
                        id_item, it.get("data", ""), it.get("data_br", ""), it.get("hora", ""),
                        it.get("cliente", ""), it.get("telefone", ""), it.get("servico", ""),
                        str(it.get("valor_num", 0.0)), it.get("status", "Agendado"), itens_j
                    ])
                if linhas_migrar:
                    aba_ag.append_rows(linhas_migrar)
                salvar_config(cfg)
    except Exception:
        pass

    agenda = []
    try:
        registros = aba_ag.get_all_values()
        if len(registros) > 1:
            for idx_linha, row in enumerate(registros[1:], start=2):
                while len(row) < 10:
                    row.append("")
                try:
                    val_f = float(row[7].replace(",", ".")) if row[7] else 0.0
                except ValueError:
                    val_f = 0.0
                try:
                    itens_l = json.loads(row[9]) if row[9] else []
                except Exception:
                    itens_l = []

                agenda.append({
                    "linha_sheet": idx_linha,
                    "id": row[0],
                    "data": row[1],
                    "data_br": row[2],
                    "hora": row[3],
                    "cliente": row[4],
                    "telefone": row[5],
                    "servico": row[6],
                    "nome_corte": row[6],
                    "valor_num": val_f,
                    "status": row[8] or "Agendado",
                    "itens_lista": itens_l
                })
    except Exception:
        pass

    return cfg, agenda
def salvar_config(cfg):
    aba_cfg, _ = conectar_planilha_completa()
    aba_cfg.update_acell("A1", "json_config")
    aba_cfg.update_acell("A2", json.dumps(cfg, ensure_ascii=False))

def adicionar_agendamento_linha(novo_item: dict):
    _, aba_ag = conectar_planilha_completa()
    id_novo = str(uuid.uuid4())[:8]
    itens_j = json.dumps(novo_item.get("itens_lista", []), ensure_ascii=False)
    nova_linha = [
        id_novo,
        novo_item["data"],
        novo_item["data_br"],
        novo_item["hora"],
        novo_item["cliente"],
        novo_item["telefone"],
        novo_item["servico"],
        str(novo_item["valor_num"]),
        novo_item["status"],
        itens_j
    ]
    aba_ag.append_row(nova_linha)

def atualizar_linha_agendamento(item: dict):
    _, aba_ag = conectar_planilha_completa()
    linha = item["linha_sheet"]
    itens_j = json.dumps(item.get("itens_lista", []), ensure_ascii=False)
    valores = [[
        item["id"],
        item["data"],
        item["data_br"],
        item["hora"],
        item["cliente"],
        item["telefone"],
        item["servico"],
        str(item["valor_num"]),
        item["status"],
        itens_j
    ]]
    aba_ag.update(f"A{linha}:J{linha}", valores)

cfg, agenda = carregar_tudo()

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

def montar_link_zap(numero: str, texto: str = "") -> str:
    url = "https://api.whatsapp" + ".com/send?phone=" + numero
    if texto:
        url += "&text=" + urllib.parse.quote(texto)
    return url

def config_do_dia(dt: date) -> dict:
    if dt.isoformat() in cfg["datas_off"]:
        return {"ativo": False, "inicio": "08:00", "fim": "19:00", "almoco_ini": "12:00", "almoco_fim": "13:30"}
    return cfg["grade_semanal"].get(str(dt.weekday()), {"ativo": False})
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
  .badge-status { display: inline-block; padding: 2px 8px; border-radius: 6px; font-size: 0.78rem; font-weight: 700; margin-top: 4px; }
  .st-agendado { background: #fef3c7; color: #b45309; }
  .st-confirmado { background: #dbeafe; color: #1d4ed8; }
  .st-pago { background: #dcfce7; color: #15803d; }
  .total-box { background: #111111; color: #ffffff; border: 1px solid #c89b3c; border-radius: 10px; padding: 12px; text-align: center; font-weight: 800; font-size: 1.05rem; margin: 10px 0; }
  div.stButton > button:not(:disabled) { width: 100%; background: linear-gradient(135deg, #111111, #27272a); color: #ffffff !important; font-weight: 800; border: 1px solid #c89b3c; border-radius: 10px; padding: 0.65rem 1rem; }
  div.stButton > button:disabled { width: 100%; background: #e4e4e7 !important; color: #71717a !important; border: 1px solid #d4d4d8 !important; border-radius: 10px; padding: 0.65rem 1rem; font-weight: 700; }
  div.stLinkButton > a { width: 100%; background: #16a34a !important; color: #ffffff !important; font-weight: 800 !important; border: 1px solid #15803d !important; border-radius: 10px !important; }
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
dt_agora = agora_br()
hoje = dt_agora.date()
amanha = hoje + timedelta(days=1)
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
        col_top1, col_top2 = st.columns([3, 1])
        col_top1.success("Bem-vindo, Aisamaque Filho!")
        if col_top2.button("Sair"):
            st.session_state.logado = False
            st.rerun()

        tab_agenda, tab_lembretes, tab_fin, tab_precos, tab_folgas = st.tabs([
            "Agenda Limpa",
            "Lembretes Zap",
            "Faturamento",
            "Cortes / Valores",
            "Dias e Horários"
        ])

        ativos = [a for a in agenda if a.get("status") != "Cancelado"]

        with tab_agenda:
            qtd_hoje = len([a for a in ativos if a["data"] == hoje.isoformat()])
            qtd_pendentes = len([a for a in ativos if a.get("status") == "Agendado" and a["data"] >= hoje.isoformat()])
            qtd_confirmados = len([a for a in ativos if a.get("status") in ("Confirmado", "Pago") and a["data"] >= hoje.isoformat()])

            k1, k2, k3 = st.columns(3)
            k1.markdown(f'<div class="metric-card"><div class="metric-title">Clientes Hoje</div><div class="metric-val">{qtd_hoje}</div></div>', unsafe_allow_html=True)
            k2.markdown(f'<div class="metric-card"><div class="metric-title">A Confirmar</div><div class="metric-val metric-gold">{qtd_pendentes}</div></div>', unsafe_allow_html=True)
            k3.markdown(f'<div class="metric-card"><div class="metric-title">Confirmados</div><div class="metric-val">{qtd_confirmados}</div></div>', unsafe_allow_html=True)

            c_filt1, c_filt2 = st.columns([2, 2])
            filtro_dia = c_filt1.date_input("Filtrar por data:", value=hoje, format="DD/MM/YYYY", key="filtro_ag")
            ver_todos = c_filt2.checkbox("Ver de hoje em diante", value=True)

            lista_filtrada = sorted(ativos, key=lambda x: (x["data"], x["hora"]))
            if ver_todos:
                lista_filtrada = [it for it in lista_filtrada if it["data"] >= hoje.isoformat()]
            else:
                lista_filtrada = [it for it in lista_filtrada if it["data"] == filtro_dia.isoformat()]

            if not lista_filtrada:
                st.info("Nenhum cliente agendado para este filtro.")
            else:
                opcoes_extras = [f"{s['nome']} — {s['preco']}" for s in cfg["servicos"]]
                for item in lista_filtrada:
                    uid = item["id"]
                    st_atual = item.get("status", "Agendado")
                    classe_badge = "st-pago" if st_atual == "Pago" else ("st-confirmado" if st_atual == "Confirmado" else "st-agendado")
                    val_anterior = float(item.get("valor_num", 0.0))
                    val_formatado = formatar_reais(val_anterior)

                    st.markdown(
                        f'<div class="agenda-card">'
                        f'<strong>{item["data_br"]} às {item["hora"]}</strong> — {item["cliente"]}<br>'
                        f'<span style="color:#111827; font-weight:600;">Serviços: {item["servico"]}</span><br>'
                        f'<span style="color:#52525b;">Total: <strong>{val_formatado}</strong> • Tel: {item["telefone"] or "Não informado"}</span><br>'
                        f'<span class="badge-status {classe_badge}">Status: {st_atual}</span>'
                        f'</div>',
                        unsafe_allow_html=True
                    )

                    with st.expander(f"+ Adicionar serviço extra na hora para {item['cliente']}"):
                        extra_sel = st.selectbox("Escolha o serviço extra feito na cadeira:", opcoes_extras, key=f"ext_sel_{uid}")
                        if st.button("Somar Extra neste Atendimento", key=f"ext_btn_{uid}"):
                            pe = extra_sel.split(" — ")
                            nome_ext = pe[0]
                            val_ext = extrair_valor(pe[1] if len(pe) > 1 else "0")

                            lista_itens = item.get("itens_lista")
                            if not lista_itens:
                                lista_itens = [{"nome": item.get("nome_corte", item["servico"]), "valor": val_anterior}]
                            lista_itens.append({"nome": nome_ext, "valor": val_ext})

                            item["itens_lista"] = lista_itens
                            item["servico"] += f" + {nome_ext}"
                            item["valor_num"] = val_anterior + val_ext
                            atualizar_linha_agendamento(item)
                            st.success(f"{nome_ext} adicionado!")
                            st.rerun()

                    b1, b2, b3, b4 = st.columns(4)
                    tel_limpo = limpar_telefone(item.get("telefone", ""))

                    if b1.button("Confirmar", key=f"cf_{uid}"):
                        item["status"] = "Confirmado"
                        atualizar_linha_agendamento(item)
                        st.rerun()

                    if tel_limpo:
                        resp_txt = f"Olá {item['cliente']}! Aqui é da *Aisamaque Filho Barber Shop*. Seu horário dia *{item['data_br']} às {item['hora']}* ({item['servico']}) está *CONFIRMADO*! Te aguardo."
                        url_resp = montar_link_zap(tel_limpo, resp_txt)
                        b2.link_button("Avisar Zap", url_resp, use_container_width=True)
                    else:
                        b2.button("Sem Zap", disabled=True, key=f"nozap_{uid}")

                    if b3.button("Marcar Pago", key=f"pg_{uid}"):
                        item["status"] = "Pago"
                        atualizar_linha_agendamento(item)
                        st.rerun()

                    if b4.button("Liberar Vaga", key=f"cn_{uid}"):
                        item["status"] = "Cancelado"
                        atualizar_linha_agendamento(item)
                        st.rerun()
                                with tab_lembretes:
            st.markdown("#### Enviar Lembrete para Clientes (Evitar Faltas)")
            st.caption("Clique no botão verde ao lado do cliente para abrir o WhatsApp com a mensagem de lembrete pronta.")

            lemb_hoje = sorted([a for a in ativos if a["data"] == hoje.isoformat()], key=lambda x: x["hora"])
            lemb_amanha = sorted([a for a in ativos if a["data"] == amanha.isoformat()], key=lambda x: x["hora"])
            lemb_futuros = sorted([a for a in ativos if a["data"] > amanha.isoformat()], key=lambda x: (x["data"], x["hora"]))

            st.markdown("##### 📅 Clientes de Hoje")
            if not lemb_hoje:
                st.info("Nenhum cliente agendado para hoje.")
            else:
                for it in lemb_hoje:
                    tel_ok = limpar_telefone(it.get("telefone", ""))
                    c1, c2 = st.columns([3, 2])
                    c1.markdown(f"**{it['hora']}** — {it['cliente']}<br><small>{it['servico']} ({it.get('status', 'Agendado')})</small>", unsafe_allow_html=True)
                    if tel_ok:
                        txt_hj = (
                            f"Fala {it['cliente']}, tudo certo? Aqui é da *Aisamaque Filho Barber Shop*! ✂️\n\n"
                            f"Passando para lembrar do seu horário *hoje às {it['hora']}* ({it['servico']}).\n\n"
                            f"Te aguardo no horário combinado!"
                        )
                        c2.link_button("📲 Lembrar Hoje", montar_link_zap(tel_ok, txt_hj), use_container_width=True)
                    else:
                        c2.button("Sem Telefone", disabled=True, key=f"lhj_{it['id']}")

            st.divider()
            st.markdown("##### 📅 Clientes de Amanhã (1 dia antes)")
            if not lemb_amanha:
                st.info("Nenhum cliente agendado para amanhã ainda.")
            else:
                for it in lemb_amanha:
                    tel_ok = limpar_telefone(it.get("telefone", ""))
                    c1, c2 = st.columns([3, 2])
                    c1.markdown(f"**{it['hora']}** — {it['cliente']}<br><small>{it['servico']} ({it.get('status', 'Agendado')})</small>", unsafe_allow_html=True)
                    if tel_ok:
                        txt_am = (
                            f"Fala {it['cliente']}, tudo bem? Aqui é da *Aisamaque Filho Barber Shop*! ✂️\n\n"
                            f"Passando só para lembrar do seu horário marcado para *amanhã ({it['data_br']}) às {it['hora']}* ({it['servico']}).\n\n"
                            f"Posso confirmar sua presença? Caso precise remarcar, me avise por aqui!"
                        )
                        c2.link_button("📲 Lembrar Amanhã", montar_link_zap(tel_ok, txt_am), use_container_width=True)
                    else:
                        c2.button("Sem Telefone", disabled=True, key=f"lam_{it['id']}")

            st.divider()
            st.markdown("##### 📅 Próximos Dias Agendados")
            if not lemb_futuros:
                st.info("Nenhum outro agendamento futuro.")
            else:
                for it in lemb_futuros:
                    tel_ok = limpar_telefone(it.get("telefone", ""))
                    c1, c2 = st.columns([3, 2])
                    c1.markdown(f"**{it['data_br']} às {it['hora']}** — {it['cliente']}<br><small>{it['servico']}</small>", unsafe_allow_html=True)
                    if tel_ok:
                        txt_ft = (
                            f"Fala {it['cliente']}, tudo bem? Aqui é da *Aisamaque Filho Barber Shop*! ✂️\n\n"
                            f"Confirmando seu agendamento para o dia *{it['data_br']} às {it['hora']}* ({it['servico']}). Te aguardo!"
                        )
                        c2.link_button("📲 Enviar Lembrete", montar_link_zap(tel_ok, txt_ft), use_container_width=True)
                    else:
                        c2.button("Sem Telefone", disabled=True, key=f"lft_{it['id']}")
        with tab_fin:
            inicio_semana = hoje - timedelta(days=hoje.weekday())
            ganho_dia = sum(float(i.get("valor_num", 0.0)) for i in agenda if i.get("status") != "Cancelado" and i["data"] == hoje.isoformat())
            ganho_semana = sum(float(i.get("valor_num", 0.0)) for i in agenda if i.get("status") != "Cancelado" and inicio_semana.isoformat() <= i["data"] <= hoje.isoformat())
            ganho_mes = sum(float(i.get("valor_num", 0.0)) for i in agenda if i.get("status") != "Cancelado" and i["data"].startswith(hoje.strftime("%Y-%m")))

            m1, m2, m3 = st.columns(3)
            m1.markdown(f'<div class="metric-card"><div class="metric-title">Hoje</div><div class="metric-val metric-gold">{formatar_reais(ganho_dia)}</div></div>', unsafe_allow_html=True)
            m2.markdown(f'<div class="metric-card"><div class="metric-title">Na Semana</div><div class="metric-val metric-gold">{formatar_reais(ganho_semana)}</div></div>', unsafe_allow_html=True)
            m3.markdown(f'<div class="metric-card"><div class="metric-title">No Mês</div><div class="metric-val metric-gold">{formatar_reais(ganho_mes)}</div></div>', unsafe_allow_html=True)

            ranking = {}
            mes_atual_prefix = hoje.strftime("%Y-%m")
            for it in agenda:
                if it.get("status") != "Cancelado" and it["data"].startswith(mes_atual_prefix):
                    itens_det = it.get("itens_lista")
                    if itens_det:
                        for sub in itens_det:
                            ns = sub["nome"]
                            v_sub = float(sub["valor"])
                            ranking[ns] = {"qtd": ranking.get(ns, {"qtd": 0, "total": 0.0})["qtd"] + 1, "total": ranking.get(ns, {"qtd": 0, "total": 0.0})["total"] + v_sub}
                    else:
                        ns = it.get("nome_corte", it["servico"])
                        v_sub = float(it.get("valor_num", 0.0))
                        ranking[ns] = {"qtd": ranking.get(ns, {"qtd": 0, "total": 0.0})["qtd"] + 1, "total": ranking.get(ns, {"qtd": 0, "total": 0.0})["total"] + v_sub}

            st.markdown("#### Serviços Que Mais Geraram Ganho no Mês")
            if not ranking:
                st.info("Nenhum serviço faturado neste mês ainda.")
            else:
                for pos, (sn, inf) in enumerate(sorted(ranking.items(), key=lambda x: x[1]["total"], reverse=True), start=1):
                    st.write(f"**{pos}º {sn}** — {inf['qtd']} vez(es) • Total: **{formatar_reais(inf['total'])}**")

            st.divider()
            av_srvs = st.multiselect("Registrar atendimento de balcão (pode marcar mais de um):", [f"{s['nome']} — {s['preco']}" for s in cfg["servicos"]], key="av_srvs")
            if st.button("+ Somar Ganho Agora") and av_srvs:
                nomes_av = []
                itens_av = []
                total_av = 0.0
                for item_str in av_srvs:
                    pa = item_str.split(" — ")
                    v_item = extrair_valor(pa[1] if len(pa) > 1 else "0")
                    nomes_av.append(pa[0])
                    itens_av.append({"nome": pa[0], "valor": v_item})
                    total_av += v_item
                adicionar_agendamento_linha({
                    "data": hoje.isoformat(),
                    "data_br": hoje.strftime("%d/%m/%Y"),
                    "hora": dt_agora.strftime("%H:%M"),
                    "servico": " + ".join(nomes_av),
                    "itens_lista": itens_av,
                    "valor_num": total_av,
                    "cliente": "Cliente Balcão",
                    "telefone": "",
                    "status": "Pago"
                })
                st.rerun()
        with tab_precos:
            st.markdown("#### Tabela de Serviços e Valores (Aparece para o Cliente)")
            for idx, srv in enumerate(cfg["servicos"]):
                cs1, cs2, cs3 = st.columns([3, 2, 1])
                srv["nome"] = cs1.text_input("Corte", value=srv["nome"], key=f"sn_{idx}", label_visibility="collapsed")
                srv["preco"] = cs2.text_input("Valor", value=srv["preco"], key=f"sp_{idx}", label_visibility="collapsed")
                if cs3.button("X", key=f"del_{idx}"):
                    cfg["servicos"].pop(idx)
                    salvar_config(cfg)
                    st.rerun()
            if st.button("Salvar Novos Valores"):
                salvar_config(cfg)
                st.success("Valores atualizados no Portal do Cliente!")
            st.divider()
            novo_c = st.text_input("Novo corte / serviço:", placeholder="Ex: Degradê + Pigmentação")
            novo_p = st.text_input("Valor:", placeholder="Ex: R$ 45,00")
            if st.button("+ Adicionar Serviço"):
                if novo_c.strip():
                    cfg["servicos"].append({"nome": novo_c.strip(), "preco": novo_p.strip() or "R$ 0,00"})
                    salvar_config(cfg)
                    st.rerun()

        with tab_folgas:
            st.markdown("#### Horário de Trabalho Detalhado por Dia da Semana")
            opcoes_int = [30, 40, 45, 60]
            idx_int = opcoes_int.index(cfg["intervalo"]) if cfg["intervalo"] in opcoes_int else 1
            cfg["intervalo"] = st.selectbox("Duração média de cada atendimento (minutos):", opcoes_int, index=idx_int)

            for d_idx in range(7):
                d_key = str(d_idx)
                cfg_d = cfg["grade_semanal"][d_key]
                with st.expander(f"{NOMES_DIAS[d_idx]} — {'ABERTO (' + cfg_d['inicio'] + ' às ' + cfg_d['fim'] + ')' if cfg_d['ativo'] else 'FECHADO'}"):
                    cfg_d["ativo"] = st.checkbox("Trabalha neste dia", value=cfg_d["ativo"], key=f"at_{d_idx}")
                    if cfg_d["ativo"]:
                        c1, c2 = st.columns(2)
                        t1 = c1.time_input("Abertura:", value=str_para_time(cfg_d["inicio"]), key=f"ini_{d_idx}")
                        t2 = c1.time_input("Início Almoço:", value=str_para_time(cfg_d["almoco_ini"]), key=f"aini_{d_idx}")
                        t3 = c2.time_input("Fechamento:", value=str_para_time(cfg_d["fim"]), key=f"fim_{d_idx}")
                        t4 = c2.time_input("Fim Almoço:", value=str_para_time(cfg_d["almoco_fim"]), key=f"afim_{d_idx}")
                        cfg_d["inicio"], cfg_d["almoco_ini"], cfg_d["fim"], cfg_d["almoco_fim"] = t1.strftime("%H:%M"), t2.strftime("%H:%M"), t3.strftime("%H:%M"), t4.strftime("%H:%M")

            if st.button("Salvar Grade Semanal de Horários"):
                salvar_config(cfg)
                st.success("Grade semanal atualizada para todos os clientes!")

            st.divider()
            st.markdown("#### Bloquear Folga Específica (Feriado / Compromisso)")
            nova_folga = st.date_input("Escolha a data que não vai trabalhar:", value=hoje, format="DD/MM/YYYY", key="folga_dt")
            if st.button("Bloquear Esta Data") and nova_folga.isoformat() not in cfg["datas_off"]:
                cfg["datas_off"].append(nova_folga.isoformat())
                salvar_config(cfg)
                st.rerun()
            if cfg["datas_off"]:
                st.write("Datas bloqueadas:", ", ".join([date.fromisoformat(d).strftime("%d/%m/%Y") for d in sorted(cfg["datas_off"])]))
                if st.button("Limpar Datas Bloqueadas"):
                    cfg["datas_off"] = []
                    salvar_config(cfg)
                    st.rerun()
else:
    cfg_hoje = config_do_dia(hoje)
    if not cfg_hoje.get("ativo", False):
        st.markdown('<div class="banner-closed"><strong>BARBEARIA FECHADA HOJE</strong><br>Hoje não há atendimento. Confira abaixo nossos horários e agende para outro dia.</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="banner-open">ATENDIMENTO NORMAL HOJE ({cfg_hoje["inicio"]} às {cfg_hoje["fim"]})<br>Intervalo de almoço: {cfg_hoje["almoco_ini"]} às {cfg_hoje["almoco_fim"]}</div>', unsafe_allow_html=True)

    num_barbeiro = "5584988151745"
    url_zap_topo = montar_link_zap(num_barbeiro)
    url_insta_topo = "https://www.instagram" + ".com/aisamaque.filho_barber/"
    st.markdown(f'<div class="social-links"><a class="social-btn insta-btn" href="{url_insta_topo}" target="_blank">@aisamaque.filho_barber</a><a class="social-btn zap-btn" href="{url_zap_topo}" target="_blank">WhatsApp (84) 98815-1745</a></div>', unsafe_allow_html=True)

    with st.expander("Ver Dias e Horários de Atendimento da Semana"):
        for d_idx in range(7):
            cd = cfg["grade_semanal"][str(d_idx)]
            if cd["ativo"]:
                st.write(f"**{NOMES_DIAS[d_idx]}:** {cd['inicio']} às {cd['fim']} *(Almoço: {cd['almoco_ini']} às {cd['almoco_fim']})*")
            else:
                st.write(f"**{NOMES_DIAS[d_idx]}:** Fechado")

    st.subheader("1. Escolha os Serviços / Cortes (pode marcar vários)")
    opcoes_servicos = [f"{s['nome']} — {s['preco']}" for s in cfg["servicos"]]
    servicos_escolhidos = st.multiselect("Selecione um ou mais serviços:", opcoes_servicos, default=[opcoes_servicos[0]] if opcoes_servicos else [])

    total_cliente = 0.0
    nomes_selecionados = []
    itens_selecionados = []
    for item_str in servicos_escolhidos:
        ps = item_str.split(" — ")
        v_unit = extrair_valor(ps[1] if len(ps) > 1 else "0")
        nomes_selecionados.append(ps[0])
        itens_selecionados.append({"nome": ps[0], "valor": v_unit})
        total_cliente += v_unit

    if servicos_escolhidos:
        st.markdown(f'<div class="total-box">Total Estimado: {formatar_reais(total_cliente)}</div>', unsafe_allow_html=True)

    st.subheader("2. Escolha o Dia e Horário")
    data_escolhida = st.date_input("Data do atendimento:", value=hoje, min_value=hoje, format="DD/MM/YYYY")
    cfg_data = config_do_dia(data_escolhida)
    if not cfg_data.get("ativo", False):
        st.error("Barbearia fechada nesta data! Não há atendimento neste dia. Escolha outra data acima.")
    else:
        horarios_livres = []
        duracao = timedelta(minutes=cfg["intervalo"])
        atual = datetime.combine(data_escolhida, str_para_time(cfg_data["inicio"]))
        fim_dt = datetime.combine(data_escolhida, str_para_time(cfg_data["fim"]))
        alm_ini = datetime.combine(data_escolhida, str_para_time(cfg_data["almoco_ini"]))
        alm_fim = datetime.combine(data_escolhida, str_para_time(cfg_data["almoco_fim"]))
        ocupados = [a["hora"] for a in agenda if a["data"] == data_escolhida.isoformat() and a.get("status") != "Cancelado"]

        while atual + duracao <= fim_dt:
            fim_atendimento = atual + duracao
            conflito_almoco = not (fim_atendimento <= alm_ini or atual >= alm_fim)
            passou_hoje = (data_escolhida == hoje and atual <= dt_agora)

            if not conflito_almoco and not passou_hoje and atual.strftime("%H:%M") not in ocupados:
                horarios_livres.append(atual.strftime("%H:%M"))
            atual += duracao

        if not horarios_livres:
            st.warning("Todos os horários disponíveis desta data já passaram ou foram preenchidos. Escolha outro dia.")
        else:
            horario_escolhido = st.selectbox("Horários disponíveis:", horarios_livres)
            st.subheader("3. Seus Dados e Confirmação")
            nome_cliente = st.text_input("Seu Nome Completo:", placeholder="Ex: João Silva")
            tel_cliente = st.text_input("Seu WhatsApp (com DDD):", placeholder="Ex: 84 99999-9999")

            if st.button("1º Passo: Reservar Horário no Site"):
                if not servicos_escolhidos:
                    st.warning("Selecione pelo menos um serviço acima.")
                elif not nome_cliente.strip():
                    st.warning("Por favor, digite seu nome para confirmar.")
                elif len(re.sub(r"\D", "", tel_cliente)) < 10:
                    st.warning("Por favor, digite seu número de WhatsApp com DDD (Ex: 84 99999-9999).")
                else:
                    _, agenda_atual = carregar_tudo()
                    if any(a["data"] == data_escolhida.isoformat() and a["hora"] == horario_escolhido and a.get("status") != "Cancelado" for a in agenda_atual):
                        st.error("Esse horário acabou de ser reservado! Escolha outro acima.")
                    else:
                        resumo_servicos = " + ".join(nomes_selecionados)
                        adicionar_agendamento_linha({
                            "data": data_escolhida.isoformat(),
                            "data_br": data_escolhida.strftime("%d/%m/%Y"),
                            "hora": horario_escolhido,
                            "servico": resumo_servicos,
                            "itens_lista": itens_selecionados,
                            "valor_num": total_cliente,
                            "cliente": nome_cliente.strip(),
                            "telefone": tel_cliente.strip(),
                            "status": "Agendado"
                        })
                        msg = (
                            f"Olá *Aisamaque Filho Barber Shop*! Acabei de reservar meu horário no site:\n\n"
                            f"*Cliente:* {nome_cliente.strip()}\n"
                            f"*Serviços:* {resumo_servicos}\n"
                            f"*Valor Total:* {formatar_reais(total_cliente)}\n"
                            f"*Data:* {data_escolhida.strftime('%d/%m/%Y')}\n"
                            f"*Horário:* {horario_escolhido}\n"
                            f"*WhatsApp:* {tel_cliente.strip()}"
                        )
                        link_zap = montar_link_zap(num_barbeiro, msg)

                        st.markdown(
                            f"""
                            <div style="background:#ecfdf5; border:2px solid #16a34a; border-radius:12px; padding:16px; margin-top:12px; margin-bottom:12px;">
                                <div style="color:#15803d; font-weight:800; font-size:1.05rem; margin-bottom:6px;">
                                    ✅ Passo 1 Concluído: Horário {horario_escolhido} reservado!
                                </div>
                                <div style="color:#111827; font-size:0.92rem; line-height:1.4;">
                                    <strong>👉 Passo 2 (Obrigatório):</strong> Toque no botão verde abaixo para abrir o WhatsApp e enviar o comprovante para o barbeiro.
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )
                        st.link_button("📲 Passo 2: Enviar Agendamento no WhatsApp", link_zap, type="primary", use_container_width=True)
