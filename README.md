# Job Apply Bot — Playwright + Streamlit

Bot responsable para **postularse a trabajos** alineados con tu perfil (ingeniería civil, oil & gas, infraestructura) en portales seleccionados.

## ⚠️ Uso responsable
- Respeta **Términos y Condiciones** de cada plataforma.
- No incluye evasión de captcha/2FA ni mecanismos anti-detección.
- Empieza con **Dry-run** para validar el flujo.

## 🚀 Cómo ejecutar localmente
1. Python 3.10+ y Node (para instalar navegadores de Playwright).
2. Instala dependencias:
   ```bash
   pip install -r requirements.txt
   playwright install
   ```
3. Lanza la app:
   ```bash
   streamlit run app.py
   ```

## 🧩 Proveedores incluidos
- **LinkedIn (Easy Apply)**: Búsqueda por keywords/ubicación, filtros simples, y flujo de *Easy Apply* paso a paso.
- **Bayt.com**: Plantilla inicial (stub) para Medio Oriente. Requiere implementar el flujo de aplicación según tus anuncios objetivo.

## 🗄️ Persistencia
Se guarda un registro en `jobbot.sqlite` con las vacantes procesadas/aplicadas para evitar duplicados.

## 🔐 Credenciales
Se introducen en la UI y **no** se almacenan en disco por el bot. Considera usar 2FA y sesiones cortas.

## 🛠️ Personalización rápida
- Ajusta palabras clave, ubicaciones y seniority en la UI o `config.yaml`.
- Coloca tu CV desde la UI (PDF o DOCX).
- Edita `providers/linkedin.py` para mapear preguntas específicas de formularios de LinkedIn (checkboxes, dropdowns, etc.).

## 🌐 Despliegue (opcional)
- **Streamlit Cloud**: sube este repo privado y configura secretos. Ejecuta `playwright install` en un paso de *postBuild* (ver docs de Streamlit).
- **Docker** (ejemplo básico):
  ```Dockerfile
  FROM python:3.11-slim
  WORKDIR /app
  COPY . .
  RUN pip install -r requirements.txt && playwright install --with-deps
  EXPOSE 8501
  CMD ["streamlit","run","app.py","--server.port=8501","--server.address=0.0.0.0"]
  ```

## ✅ Recomendaciones para tu perfil
- Keywords sugeridas: `"Civil Engineer" OR "Road Construction" OR "Highways" OR "Earthworks" OR "Oil & Gas" OR "Pipelines" OR "EPC" OR "Project Manager"`
- Ubicaciones target: Arabia Saudita, EAU, Qatar, Omán, Alemania, Canadá, Australia.
- Seniority: Mid-Senior, Manager, Director (según tu experiencia).

---

Hecho con 💪 para postular **sin rodeos** y con control total.