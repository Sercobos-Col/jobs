import streamlit as st
from pathlib import Path
import yaml
from core.store import JobStore
from providers.linkedin import LinkedInEasyApply
from providers.bayt import BaytApply
from typing import Optional

st.set_page_config(page_title="Job Apply Bot", page_icon="🧭", layout="wide")

st.title("🧭 Job Apply Bot — Expat Roles (Playwright)")

with st.expander("ℹ️ Aviso importante", expanded=True):
    st.write("""
- Este bot automatiza **acciones permitidas** de forma responsable. **No intenta evadir** captchas, 2FA ni mecanismos anti-bot.
- Revisa siempre los **Términos y Condiciones** de cada portal. Úsalo bajo tu cuenta y riesgo.
- Recomiendo iniciar con **modo vista previa** (dry-run) para validar campos antes de enviar aplicaciones reales.
""")

colL, colR = st.columns([3,2], gap="large")

with colR:
    st.subheader("⚙️ Configuración")
    cfg_file = st.file_uploader("Cargar config.yaml (opcional)", type=["yaml", "yml"])
    default_cfg = {
        "dry_run": True,
        "headless": True,
        "provider": "linkedin",
        "search": {
            "keywords": "Civil Engineer OR Road Construction OR Oil & Gas",
            "locations": ["Saudi Arabia","United Arab Emirates","Qatar","Germany","Canada","Australia"],
            "seniority": ["Mid-Senior level","Director","Manager"],
            "date_posted": "Past week"
        },
        "cv_filename": "",
        "rate_limit_seconds": [8, 15],
        "apply_limit_per_session": 15
    }
    if cfg_file:
        cfg = yaml.safe_load(cfg_file)
    else:
        cfg = default_cfg

    st.code(yaml.safe_dump(cfg, sort_keys=False), language="yaml")
    dry_run = st.toggle("Dry-run (no envía aplicaciones)", value=cfg.get("dry_run", True))
    headless = st.toggle("Headless browser", value=cfg.get("headless", True))
    provider = st.selectbox("Portal", ["linkedin","bayt"], index=0 if cfg.get("provider","linkedin")=="linkedin" else 1)

    cv_file = st.file_uploader("📄 Cargar Hoja de Vida (PDF o DOCX)", type=["pdf","doc","docx"])
    cv_path: Optional[Path] = None
    if cv_file:
        cv_path = Path("uploads") / cv_file.name
        Path("uploads").mkdir(exist_ok=True)
        with open(cv_path, "wb") as f:
            f.write(cv_file.getbuffer())

    email = st.text_input("Usuario / Email")
    password = st.text_input("Contraseña", type="password")

    st.caption("🔐 Tus credenciales solo se usan localmente en tu sesión para iniciar sesión en el portal seleccionado.")

with colL:
    st.subheader("🔎 Parámetros de búsqueda")
    keywords = st.text_input("Palabras clave", value=cfg["search"]["keywords"])
    locations = st.text_area("Ubicaciones (una por línea)", value="\n".join(cfg["search"]["locations"])).splitlines()
    seniority = st.multiselect("Seniority", ["Internship","Entry level","Associate","Mid-Senior level","Director","Executive"], default=cfg["search"]["seniority"])
    date_posted = st.selectbox("Fecha de publicación", ["Any time","Past 24 hours","Past week","Past month"], index=["Any time","Past 24 hours","Past week","Past month"].index(cfg["search"]["date_posted"]))
    rate_min, rate_max = st.slider("Pausa aleatoria entre acciones (segundos)", 3, 60, (cfg["rate_limit_seconds"][0], cfg["rate_limit_seconds"][1]))
    apply_limit = st.number_input("Límite de aplicaciones por sesión", min_value=1, max_value=200, value=cfg["apply_limit_per_session"])

    st.divider()
    run = st.button("🚀 Ejecutar bot", type="primary")

store = JobStore(db_path="jobbot.sqlite")
applied_df = store.list_applied_df()

st.subheader("🗂️ Historial de aplicaciones")
st.dataframe(applied_df)

if run:
    if not email or not password:
        st.error("Por favor ingresa email y contraseña.")
        st.stop()
    if cv_path is None:
        st.warning("No cargaste CV. Algunos portales lo requieren; el bot continuará si es posible.")
    params = {
        "keywords": keywords,
        "locations": [loc for loc in locations if loc.strip()],
        "seniority": seniority,
        "date_posted": date_posted,
        "cv_path": str(cv_path) if cv_path else "",
        "dry_run": dry_run,
        "headless": headless,
        "rate_min": rate_min,
        "rate_max": rate_max,
        "apply_limit": int(apply_limit)
    }
    if provider == "linkedin":
        bot = LinkedInEasyApply(email=email, password=password, store=store, **params)
    else:
        bot = BaytApply(email=email, password=password, store=store, **params)
    success, summary = bot.run()
    if success:
        st.success("Proceso finalizado.")
    else:
        st.warning("Proceso finalizado con advertencias.")
    st.json(summary)