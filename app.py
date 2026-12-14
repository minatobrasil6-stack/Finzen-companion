import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import io
import math
import requests
import html
from datetime import date, datetime, timedelta

# ============================================================
# FINZEN — app.py
# Versión Definitiva: Automatización Pro, Presupuesto Base Cero,
# Metas Gamificadas, Auditoría de Gastos Hormiga y Spotify Wrapped Financiero.
# Correo administrador: minatobrasil6@gmail.com
# ============================================================

try:
    from supabase import create_client
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False

st.set_page_config(
    page_title="FinZen | La Herramienta Financiera Definitiva",
    layout="wide",
    page_icon="🌱",
    initial_sidebar_state="auto",
)

# ============================================================
# IDIOMA / LANGUAGE — español (por defecto) e inglés.
# Los textos en el código están en español y funcionan como "clave": t() busca
# su traducción en EN. Si falta una traducción, simplemente se muestra el
# español (nunca se rompe nada). El idioma elegido queda en la URL (?lang=en)
# para que sobreviva a recargar la página.
# ============================================================
if "idioma" not in st.session_state:
    _lang_url = st.query_params.get("lang", "es")
    st.session_state["idioma"] = _lang_url if _lang_url in ("es", "en") else "es"

EN = {
    "🎉 ACCESO COMPLETO GRATIS": "🎉 FULL ACCESS, FREE",
    "GRATIS": "FREE",
    "Conectada": "Connected",
    "Modo Demo": "Demo mode",
    "Resumen": "Summary",
    "Registrar": "Record",
    "Contexto": "Context",
    "Presupuesto": "Budget",
    "Metas": "Goals",
    "Auditoría": "Audit",
    "Aprender": "Learn",
    "Hogar": "Household",
    "#### Moneda": "#### Currency",
    "Ver importes en": "Show amounts in",
    "Regla 50/30/20": "50/30/20 rule",
    "50% necesidades básicas, 30% deseos/estilo de vida, 20% ahorro e inversión.": "50% needs, 30% wants and lifestyle, 20% savings and investing.",
    "Fondo de Emergencia": "Emergency fund",
    "Colchón intocable de 3 a 6 meses de gastos esenciales ante imprevistos.": "An untouchable cushion of 3 to 6 months of essential expenses for the unexpected.",
    "Interés Compuesto": "Compound interest",
    "El crecimiento exponencial del dinero cuando los rendimientos se reinvierten con el tiempo.": "The exponential growth of money when returns are reinvested over time.",
    "Presupuesto Base Cero": "Zero-based budget",
    "Asignar un propósito exacto a cada unidad monetaria que ingresa (Ingresos - Gastos - Ahorros = 0).": "Give every unit of money that comes in a specific purpose (Income - Expenses - Savings = 0).",
    "FinZen · Moneda activa: {v1}": "FinZen · Active currency: {v1}",
    "1 USD ≈ {v1:,.2f} COP · actualizado {v2}": "1 USD ≈ {v1:,.2f} COP · updated {v2}",
    "⚠️ 1 USD ≈ {v1:,.2f} COP (tasa de respaldo fija — ninguna fuente en línea respondió en este momento, este valor puede estar desactualizado)": "⚠️ 1 USD ≈ {v1:,.2f} COP (fixed fallback rate — no online source responded just now, so this value may be out of date)",
    "⚠️ Sin conexión a base de datos. Configura Supabase en Secrets.": "⚠️ No database connection. Set up Supabase in Secrets.",
    "Inicia sesión o crea tu cuenta gratis en el menú lateral para empezar. En el celular, ábrelo con la flecha de arriba a la izquierda.": "Sign in or create your free account in the side menu to get started. On mobile, open it with the arrow at the top left.",
    "Registrar un movimiento": "Record a transaction",
    "#### Movimientos recientes": "#### Recent transactions",
    "Los montos se muestran y se editan en **{v1}** (tu moneda seleccionada arriba). Edita fecha, categoría, descripción o monto directo en la tabla, o elimina una fila con 🗑️ — luego dale **Guardar cambios**.": "Amounts are shown and edited in **{v1}** (the currency selected in the side menu). Edit the date, category, description or amount right in the table, or delete a row with 🗑️ — then press **Save changes**.",
    "Contexto económico": "Economic context",
    "A diferencia de tu presupuesto (que mide TU dinero), esto mide el contexto de la economía real usando 3 modelos públicos, académicamente validados. Es información educativa — **no es asesoría de inversión ni una predicción garantizada**. Ningún competidor de presupuesto personal (Monarch, YNAB, Copilot, Rocket Money) ofrece esto.": "Unlike your budget (which measures YOUR money), this measures the backdrop of the real economy using 3 public, academically validated models. It is educational information — **not investment advice or a guaranteed forecast**. No other personal-budget app (Monarch, YNAB, Copilot, Rocket Money) offers this.",
    "Presupuesto mensual": "Monthly budget",
    "La premisa: **Ingresos Totales - Ahorros - Gastos Asignados = 0**. Cada unidad de dinero tiene un propósito.": "The idea: **Total income - Savings - Assigned expenses = 0**. Every unit of money has a purpose.",
    "Metas de ahorro": "Savings goals",
    "Define tus propósitos (Viajes, Fondo de Emergencia, Inversiones) y visualiza exactamente cuándo los cumplirás.": "Define your purposes (Trips, Emergency fund, Investments) and see exactly when you will reach them.",
    "Gastos pequeños y cargos recurrentes": "Small expenses and recurring charges",
    "Detecta patrones reales en tus propios movimientos — no una lista fija de apps famosas. Cualquier cargo que se repita en 2+ meses con monto parecido cuenta, aunque sea un servicio que nadie más conoce.": "Finds real patterns in your own transactions — not a fixed list of famous apps. Any charge that repeats across 2+ months with a similar amount counts, even if it is a service nobody else has heard of.",
    "Aprende y revisa tu mes": "Learn and review your month",
    "Resumen narrativo y principios clave para transformar tu relación con el dinero.": "A narrative summary and key principles to change your relationship with money.",
    "#### Tu mes en una mirada": "#### Your month at a glance",
    "#### Conceptos clave": "#### Key concepts",
    "Mi hogar": "My household",
    "Legal y privacidad": "Legal and privacy",
    "Regla de Sahm (empleo)": "Sahm rule (employment)",
    "{v1:.2f}pp sobre el mínimo de 12 meses — CASI COINCIDENTE, confirma no anticipa": "{v1:.2f}pp above the 12-month low — NEARLY COINCIDENT, it confirms rather than predicts",
    "Modelo Chauvet-Piger (actividad real)": "Chauvet-Piger model (real activity)",
    "{v1:.0f}% probabilidad — COINCIDENTE, sin usar precios de mercado": "{v1:.0f}% probability — COINCIDENT, uses no market prices",
    "Sin alertas puntuales este mes — tus categorías se mantuvieron parecidas al mes anterior y dentro de presupuesto. 🎉": "No specific alerts this month — your categories stayed similar to last month and within budget. 🎉",
    "Fuente: Yahoo Finance — se actualiza con la frecuencia real del mercado de divisas, similar al conversor de Google. Para decisiones donde el centavo importe, verifica en tu banco.": "Source: Yahoo Finance — updated at the real pace of the currency market, similar to Google's converter. For decisions where every cent matters, check with your bank.",
    "Fuente de respaldo (ExchangeRate-API) — se actualiza ~1 vez al día, no en tiempo real. Se usó porque la fuente principal no respondió en este momento.": "Backup source (ExchangeRate-API) — updated about once a day, not in real time. It was used because the main source did not respond just now.",
    "#### Inicia sesión o crea tu cuenta": "#### Sign in or create your account",
    "Correo": "Email",
    "Contraseña": "Password",
    "Acepto los Términos y Aviso de Privacidad.": "I accept the Terms and Privacy Notice.",
    "### Hola, **{v1}**": "### Hi, **{v1}**",
    "Rol: {v1}": "Role: {v1}",
    "Cerrar sesión": "Sign out",
    "Viendo:": "Viewing:",
    "Aún no tienes movimientos registrados.": "You have no transactions yet.",
    "Registra tus ingresos de este mes y aquí verás cuánto te queda para gastar.": "Record your income for this month and you'll see here how much is left to spend.",
    "Ingresos del mes": "Income this month",
    "Gastos del mes": "Expenses this month",
    "A favor": "In your favor",
    "En contra": "Against you",
    "Categoría": "Category",
    "Guardar movimiento": "Save transaction",
    "Sin movimientos todavía.": "No transactions yet.",
    "Guardar cambios": "Save changes",
    "No se pudo obtener el contexto económico en este momento (falla temporal al conectar con FRED). Intenta de nuevo más tarde.": "Couldn't get the economic context right now (temporary failure connecting to FRED). Please try again later.",
    "Señales de recesión activas ahora mismo": "Recession signals active right now",
    "Solo es un conteo de cuántos modelos están en zona de alerta — no es una probabilidad combinada ni un índice nuevo. Cada modelo mide algo distinto (bonos, empleo, actividad real) y tiene su propio historial de aciertos y fallos.": "This is just a count of how many models are in the alert zone — not a combined probability or a new index. Each model measures something different (bonds, employment, real activity) and has its own track record of hits and misses.",
    "⚠️ Ningún modelo de recesión es infalible. El NY Fed puede anticipar con años de rezago variable; la Sahm confirma después de que la recesión ya empezó; el coincidente se revisa con el tiempo. Esto no reemplaza el consejo de un asesor financiero certificado.": "⚠️ No recession model is infallible. The NY Fed can lead by a variable number of years; the Sahm rule confirms after a recession has already started; the coincident model gets revised over time. This does not replace the advice of a certified financial advisor.",
    "#### Qué significa esto para tu fondo de emergencia": "#### What this means for your emergency fund",
    "Esta es la parte que ningún competidor hace: conectar la señal macro con tu situación real, no solo mostrarte un número abstracto.": "This is the part no competitor does: connecting the macro signal to your real situation, not just showing you an abstract number.",
    "✨ El Presupuesto Base Cero y gestión avanzada están en el plan Pro.": "✨ The zero-based budget and advanced management are on the Pro plan.",
    "#### Cuánto asignas a cada categoría": "#### How much you assign to each category",
    "#### Crear una categoría de gasto": "#### Create an expense category",
    "Nombre de la nueva categoría": "New category name",
    "✨ Las metas de ahorro inteligentes están disponibles en el plan Pro.": "✨ Smart savings goals are available on the Pro plan.",
    "Registra transacciones para activar la auditoría.": "Record transactions to turn on the audit.",
    "#### Cargos recurrentes": "#### Recurring charges",
    "#### Gastos hormiga": "#### Small everyday spending",
    "Complemento por palabras clave — microcompras que suelen pasar desapercibidas aunque no sean recurrentes en el mismo concepto exacto.": "A keyword-based complement — small purchases that tend to go unnoticed even when they aren't recurring under the exact same description.",
    "✨ Los hogares compartidos están disponibles en el plan Pro.": "✨ Shared households are available on the Pro plan.",
    "📄 Términos de Servicio": "📄 Terms of Service",
    "**Última actualización:** {v1}\n\nFinZen es una herramienta de organización financiera personal sin carácter de asesoría de inversión profesional.": "**Last updated:** {v1}\n\nFinZen is a personal financial organization tool and does not constitute professional investment advice.",
    "🔒 Aviso de Privacidad": "🔒 Privacy Notice",
    "Tus datos están protegidos. Contáctanos en: **minatobrasil6@gmail.com**": "Your data is protected. Contact us at: **minatobrasil6@gmail.com**",
    "Panel de administración": "Admin panel",
    "Bienvenido, administrador **{v1}**.": "Welcome, administrator **{v1}**.",
    "Base de Datos": "Database",
    "Tasa de Cambio": "Exchange rate",
    "Limpiar caché de la aplicación": "Clear app cache",
    "Modelo NY Fed (curva de rendimientos)": "NY Fed model (yield curve)",
    "{v1:.0f}% prob. de recesión en 12 meses — LÍDER, con rezago de 6-24 meses": "{v1:.0f}% probability of recession in 12 months — LEADING, with a 6-24 month lag",
    "Ahorraste {v1:.0f}% de tus ingresos. La referencia común (regla 50/30/20) sugiere apuntar a 20% — no es obligatorio, pero es un buen punto de comparación.": "You saved {v1:.0f}% of your income. The common benchmark (50/30/20 rule) suggests aiming for 20% — it isn't mandatory, but it's a good point of comparison.",
    "Tus cargos recurrentes suman ~{v1}/mes — más del 15% de tu gasto total. Revisa la pestaña 🔍 Auditoría para ver cuáles siguen valiendo la pena.": "Your recurring charges add up to ~{v1}/month — more than 15% of your total spending. Check the 🔍 Audit tab to see which ones are still worth it.",
    "Entrar": "Sign in",
    "Crear cuenta": "Create account",
    "👤 Perfil Profesional y Seguridad": "👤 Profile and security",
    "Nombre de visualización": "Display name",
    "URL de foto de perfil": "Profile photo URL",
    "#### Cambiar Contraseña": "#### Change password",
    "Nueva contraseña": "New password",
    "Actualizar datos de perfil": "Update profile",
    "Tus gastos superan tus ingresos por {v1}. Mira abajo en qué categorías puedes recortar.": "Your expenses exceed your income by {v1}. See below which categories you could trim.",
    "Gastaste más del 100% de lo que ingresó este mes.": "You spent more than 100% of what came in this month.",
    "Te alcanza para unos {v1} al día durante los {v2} días que quedan del mes.": "You can spend about {v1} a day for the {v2} days left in the month.",
    "Has usado {v1:.0f}% de tus ingresos del mes.": "You've used {v1:.0f}% of this month's income.",
    "#### En qué se fue tu plata": "#### Where your money went",
    "#### Tu ahorro del mes": "#### Your savings this month",
    "Ver el resumen de otro mes": "See another month's summary",
    "Fecha": "Date",
    "Tipo": "Type",
    "Monto ({v1})": "Amount ({v1})",
    "Descripción": "Description",
    "Ej: supermercado, Uber, Netflix": "E.g. groceries, Uber, Netflix",
    "Compartir con mi hogar ({v1})": "Share with my household ({v1})",
    "Sin conexión a base de datos.": "No database connection.",
    "Registra al menos un mes de movimientos para calcular tu gasto mensual promedio.": "Record at least one month of transactions to calculate your average monthly spending.",
    "La cifra de 'meses recomendados' es una referencia educativa común (3-6 meses de gastos), ajustada levemente según cuántas señales macro estén activas — no es una fórmula validada científicamente, es un punto de partida razonable para pensar el tema.": "The 'recommended months' figure is a common educational benchmark (3-6 months of expenses), lightly adjusted by how many macro signals are active — it is not a scientifically validated formula, just a reasonable starting point for thinking about it.",
    "No tienes categorías creadas.": "You have no categories yet.",
    "**Total asignado a gastos:** {v1}": "**Total assigned to expenses:** {v1}",
    "Guardar nueva categoría": "Save new category",
    "#### Tus metas": "#### Your goals",
    "#### Crear una meta": "#### Create a goal",
    "✅ No se detectaron cargos recurrentes todavía (hace falta historial de al menos 2 meses por concepto).": "✅ No recurring charges detected yet (we need at least 2 months of history for each item).",
    "⚠️ Encontramos **{v1}** cargos recurrentes que suman ~**{v2}**/mes. ¿Usas todos activamente?": "⚠️ We found **{v1}** recurring charges adding up to ~**{v2}**/month. Do you actively use all of them?",
    "💡 Tus microcompras en cafeterías, transporte exprés o plataformas de entrega suman **{v1}** este periodo.": "💡 Your small purchases at cafés, ride-hailing and delivery platforms add up to **{v1}** this period.",
    "Sin microcompras detectadas por palabra clave todavía.": "No small purchases detected by keyword yet.",
    "Registra gastos este mes para desbloquear tu Wrapped financiero personalizado.": "Record expenses this month to unlock your personalized financial Wrapped.",
    "#### Crea un espacio compartido": "#### Create a shared space",
    "Nombre del hogar": "Household name",
    "Ej: Familia Pérez": "E.g. The Smith Family",
    "**Miembros actuales:**": "**Current members:**",
    "Caché limpiada correctamente.": "Cache cleared successfully.",
    "{v1} **{v2}** subió {v3:.0f}% respecto al mes anterior (de {v4} a {v5}). Vale la pena revisar qué cambió.": "{v1} **{v2}** went up {v3:.0f}% compared with last month (from {v4} to {v5}). Worth checking what changed.",
    "{v1} Te pasaste del presupuesto de **{v2}** por {v3}.": "{v1} You went over the **{v2}** budget by {v3}.",
    "### Así te fue en {v1}": "### How {v1} went",
    "Todavía no hay gastos este mes. Cuando registres uno, aparecerá aquí.": "There are no expenses this month yet. When you record one, it will show up here.",
    "Registra tus ingresos para calcular cuánto estás ahorrando.": "Record your income to calculate how much you're saving.",
    "Vas por encima del 20% que recomienda la regla 50/30/20. Buen ritmo.": "You're above the 20% recommended by the 50/30/20 rule. Nice pace.",
    "Mes": "Month",
    "El monto debe ser mayor que 0.": "The amount must be greater than 0.",
    "Algunos cambios no se pudieron guardar: {v1}": "Some changes could not be saved: {v1}",
    "Cambios guardados.": "Changes saved.",
    "¿Cuánto tienes hoy en tu fondo de emergencia? ({v1})": "How much do you have today in your emergency fund? ({v1})",
    "Presupuesto {v1}": "Budget for {v1}",
    "Categoría '{v1}' creada.": "Category '{v1}' created.",
    "Aún no has creado metas de ahorro.": "You haven't created any savings goals yet.",
    "Nombre de la meta": "Goal name",
    "Ej: Viaje a Europa": "E.g. Trip to Europe",
    "Monto objetivo ({v1})": "Target amount ({v1})",
    "Fecha objetivo": "Target date",
    "Crear meta": "Create goal",
    "{v1} **{v2}** — ~{v3}/mes · visto en {v4} meses ({v5})": "{v1} **{v2}** — ~{v3}/month · seen in {v4} months ({v5})",
    "Crear hogar": "Create household",
    "Ingresa correo y contraseña.": "Enter your email and password.",
    "Debes aceptar los Términos.": "You must accept the Terms.",
    "No se pudo guardar el perfil: {v1}": "Couldn't save the profile: {v1}",
    "Gastaste": "You spent",
    "Ingresaste": "You earned",
    "Ahorraste": "You saved",
    "#### Qué puedes mejorar": "#### What you can improve",
    "Entendido, marcar como visto": "Got it, mark as seen",
    "Te faltan {v1:.0f} puntos para llegar al 20% que recomienda la regla 50/30/20.": "You're {v1:.0f} points short of the 20% recommended by the 50/30/20 rule.",
    "Este mes no quedó ahorro. Revisa las categorías de la izquierda para encontrar dónde recortar.": "Nothing was left to save this month. Look at the categories on the left to find where to cut back.",
    "**Recomendaciones de ese mes:**": "**Recommendations for that month:**",
    "Sin datos suficientes para ese mes.": "Not enough data for that month.",
    "Movimiento guardado con éxito.": "Transaction saved.",
    "Negativo = gasto, positivo = ingreso": "Negative = expense, positive = income",
    "Meses de gastos que cubres hoy": "Months of expenses you cover today",
    "Ingresa tu ahorro actual y registra gastos para ver el cálculo.": "Enter your current savings and record expenses to see the calculation.",
    "Abonar a {v1}": "Add to {v1}",
    "Abonar": "Add funds",
    "Completa todos los campos correctamente.": "Please fill in all the fields correctly.",
    "Hogar creado con éxito.": "Household created.",
    "Contraseña y perfil actualizados.": "Password and profile updated.",
    "Perfil actualizado con éxito.": "Profile updated.",
    "Error al guardar: {v1}": "Error saving: {v1}",
    "Con **{v1} de {v2}** señales activas, la referencia recomendada ahora es de **{v3} meses** de gastos guardados. Te faltarían aproximadamente {v4} para llegar a eso.": "With **{v1} of {v2}** signals active, the recommended benchmark right now is **{v3} months** of expenses saved. You would need about {v4} more to get there.",
    "Ya cubres los {v1} meses de referencia para el contexto actual. 🎉": "You already cover the {v1} months of benchmark for the current context. 🎉",
    "Categoría eliminada.": "Category deleted.",
    "Meta creada con éxito.": "Goal created.",
    "Credenciales inválidas.": "Invalid credentials.",
    "Error al cambiar la contraseña: {v1}": "Error changing the password: {v1}",
    "¡Abono registrado con éxito!": "Funds added!",
    "Cuenta creada. Ahora inicia sesión.": "Account created. Now sign in.",
    "Error al registrar.": "Error signing up.",
    "Disponible este mes": "Available this month",
    "Ya descontamos {v1} que reservaste en tus presupuestos.": "We've already set aside {v1} that you reserved in your budgets.",
    "Viendo en {v1} · {v2}": "Viewing in {v1} · {v2}",
    "Tipo de cambio no disponible": "Exchange rate unavailable",
    "fecha no disponible": "date unavailable",
    "de {v1}": "of {v1}",
    "Pasaste tu presupuesto por {v1}": "You went over your budget by {v1}",
    "Y {v1} categoría más con montos menores.": "And {v1} more category with smaller amounts.",
    "Y {v1} categorías más con montos menores.": "And {v1} more categories with smaller amounts.",
    "Solo yo": "Just me",
    "Todo el hogar ({v1})": "Whole household ({v1})",
    "Gasto": "Expense",
    "Ingreso": "Income",
    "Dueño": "Owner",
    "Miembro": "Member",
    "mensual": "monthly",
    "irregular": "irregular",
    "Buenos días": "Good morning",
    "Buenas tardes": "Good afternoon",
    "Buenas noches": "Good evening",
    "✨ Pasar a Pro ($6.99/mes)": "✨ Upgrade to Pro ($6.99/mo)",
    "🎵 FinZen Wrapped: Tus hábitos al desnudo": "🎵 FinZen Wrapped: your habits laid bare",
    "• Tu categoría reina este mes fue <b>{v1}</b> con un consumo de <b>{v2}</b>.": "• Your top category this month was <b>{v1}</b> with <b>{v2}</b> spent.",
    "• ¡Mantén la disciplina! Registrar tus movimientos eleva un 40% tu capacidad de ahorro a largo plazo.": "• Keep it up! Recording your transactions raises your long-term saving capacity by 40%.",
    "Idioma": "Language",
    "Supermercado": "Groceries",
    "Restaurantes": "Restaurants",
    "Transporte": "Transport",
    "Suscripciones": "Subscriptions",
    "Vivienda": "Housing",
    "Salud": "Health",
    "Entretenimiento": "Entertainment",
    "Otros gastos": "Other expenses",
    "Salario": "Salary",
    "Otros ingresos": "Other income",
}


def t(es, **kw):
    """Devuelve el texto en el idioma activo. Con kw, rellena {v1}, {v2}... como str.format."""
    txt = EN.get(es, es) if st.session_state.get("idioma") == "en" else es
    return txt.format(**kw) if kw else txt


def nom_cat(nombre):
    """Nombre de categoría para mostrar. Las categorías por defecto se traducen;
    las que creó el usuario se muestran tal cual. En la base de datos siempre se
    guarda el nombre original."""
    return t(str(nombre))


# ============================================================
# NOTA SOBRE INSTALACIÓN COMO APP (PWA)
# ------------------------------------------------------------
# Streamlit Cloud trae su PROPIO sistema de "Agregar a pantalla de inicio"
# integrado, y no se puede sobrescribir de forma confiable desde adentro de
# la app (ni con components.html, ni con archivos estáticos + enableStaticServing) — es un problema
# documentado por muchos usuarios de Streamlit, no un error nuestro. Cualquier
# intento de inyectar <link rel="manifest"> o un service worker desde aquí
# queda atrapado en un iframe aislado que el navegador ignora.
#
# La solución real que sí funciona: un sitio estático aparte (gratis, en
# GitHub Pages) que muestra esta app dentro de una pantalla completa y trae
# su propio manifest.json de verdad. Ya está armado en la carpeta
# /pwa-shell — instrucciones de despliegue en pwa-shell/README.md.
# ============================================================
import streamlit.components.v1 as components  # se mantiene disponible por si se usa en otra parte de la app

# ============================================================
# CONFIGURACIÓN DE ADMINISTRADOR
# ============================================================
CORREO_ADMIN = "minatobrasil6@gmail.com"

def es_administrador():
    return st.session_state.get("user") == CORREO_ADMIN

# ============================================================
# DISEÑO Y ESTILOS AVANZADOS
# ============================================================
# ── Plan de diseño ─────────────────────────────────────────────
# Idea: una pantalla que responde primero "¿cuánto puedo gastar hoy?".
# Un solo bloque de color pleno (verde selva) en todo el Resumen: el número
# "Disponible este mes". El resto es papel claro, líneas finas y tipografía.
# Sin degradados, sin sombras, sin animaciones; botón sólido solo para la acción principal.
FONDO = "#F3F6F4"        # gris verdoso muy claro
TARJETA = "#FFFFFF"
LINEA = "#D9E2DD"
TINTA = "#13231D"
TINTA_SUAVE = "#5A6B64"
SELVA = "#0E5A45"        # color de marca y acción principal
SELVA_OSCURO = "#0A4333"
CAFETO = "#F2B705"       # amarillo cafetero: solo para resaltar progreso y PRO
TEJA = "#C4472D"         # alertas y excesos
AGUA = "#2F6F9F"
MORA = "#7A4E8C"
MUSGO = "#7FA88F"
BRUMA = "#E6EDE9"        # fondo de barra lateral y rellenos suaves

# Alias para no tocar el resto del código
PAPEL = FONDO
BORDE = LINEA
TEXTO = TINTA
TEXTO_SUAVE = TINTA_SUAVE
PINO = SELVA
PINO_CLARO = SELVA
PINO_OSCURO = SELVA_OSCURO
CORAL = TEJA
SALVIA = MUSGO
ARENA = BRUMA
GOLD = CAFETO
CIELO = AGUA
CIRUELA = MORA
LADRILLO = TEJA

PALETA_CATEGORIAS = [SELVA, CAFETO, AGUA, TEJA, MORA, MUSGO, "#3C4A45", "#B88A44"]

ICONOS_CATEGORIA = {
    "Supermercado": "🛒",
    "Restaurantes": "🍽️",
    "Transporte": "🚗",
    "Suscripciones": "📱",
    "Vivienda": "🏠",
    "Salud": "💊",
    "Entretenimiento": "🎬",
    "Otros gastos": "📦",
    "Salario": "💰",
    "Otros ingresos": "➕",
}

st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700&family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700&display=swap');

html, body, .stApp {{
    background-color: {FONDO} !important;
    color: {TINTA};
    font-family: 'Figtree', system-ui, sans-serif;
    font-variant-numeric: tabular-nums;
}}

#MainMenu, footer {{
    visibility: hidden;
}}

.block-container {{
    max-width: 1080px;
    padding-top: 4rem;
}}

h1, h2, h3, h4 {{
    font-family: 'Bricolage Grotesque', 'Figtree', sans-serif !important;
    font-weight: 700 !important;
    color: {TINTA} !important;
    letter-spacing: -0.01em;
}}

h4 {{
    font-size: 1.05rem !important;
}}

/* ── Encabezado: una línea, sin banner ── */
.encabezado {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    flex-wrap: wrap;
    gap: 4px 16px;
    margin-bottom: 18px;
}}

.encabezado .saludo {{
    font-family: 'Bricolage Grotesque', 'Figtree', sans-serif;
    font-size: 1.35rem;
    font-weight: 700;
    color: {TINTA};
}}

.encabezado .tasa {{
    font-size: 0.82rem;
    color: {TINTA_SUAVE};
}}

/* ── Único bloque de color pleno: dinero disponible ── */
.disponible {{
    background: {SELVA};
    color: #FFFFFF;
    border-radius: 18px;
    padding: 26px 28px 24px;
    margin-bottom: 22px;
}}

.disponible .etiqueta {{
    font-size: 0.95rem;
    font-weight: 500;
    color: rgba(255,255,255,.82);
}}

.disponible .cifra {{
    font-family: 'Bricolage Grotesque', 'Figtree', sans-serif;
    font-size: clamp(2.1rem, 7vw, 3.6rem);
    font-weight: 700;
    line-height: 1.1;
    margin: 4px 0 6px;
    color: #FFFFFF;
}}

.disponible .apoyo {{
    font-size: 0.98rem;
    color: rgba(255,255,255,.9);
    max-width: 52ch;
}}

.disponible .pista {{
    height: 6px;
    background: rgba(255,255,255,.22);
    border-radius: 3px;
    margin-top: 18px;
    overflow: hidden;
}}

.disponible .pista > span {{
    display: block;
    height: 100%;
    background: {CAFETO};
    border-radius: 3px;
}}

.disponible .nota {{
    font-size: 0.82rem;
    color: rgba(255,255,255,.78);
    margin-top: 8px;
}}

/* ── Filas de categorías con barra ── */
.fila-cat {{
    padding: 10px 0;
    border-top: 1px solid {LINEA};
}}

.fila-cat:first-child {{
    border-top: none;
}}

.fila-cat .linea {{
    display: flex;
    justify-content: space-between;
    gap: 12px;
    font-size: 0.95rem;
}}

.fila-cat .linea b {{
    font-weight: 600;
}}

.fila-cat .linea span {{
    color: {TINTA_SUAVE};
    white-space: nowrap;
}}

.fila-cat .pista {{
    height: 5px;
    background: {BRUMA};
    border-radius: 3px;
    margin-top: 7px;
    overflow: hidden;
}}

.fila-cat .pista > span {{
    display: block;
    height: 100%;
    border-radius: 3px;
}}

.fila-cat .aviso {{
    font-size: 0.8rem;
    color: {TEJA};
    margin-top: 4px;
}}

/* ── Bloque de ahorro ── */
.ahorro .cifra {{
    font-family: 'Bricolage Grotesque', 'Figtree', sans-serif;
    font-size: 2.4rem;
    font-weight: 700;
    line-height: 1.1;
}}

.ahorro .pista {{
    position: relative;
    height: 8px;
    background: {BRUMA};
    border-radius: 4px;
    margin: 10px 0 8px;
}}

.ahorro .pista > span {{
    display: block;
    height: 100%;
    background: {SELVA};
    border-radius: 4px;
}}

.ahorro .meta-marca {{
    position: absolute;
    top: -4px;
    width: 2px;
    height: 16px;
    background: {TINTA};
}}

.ahorro .texto {{
    font-size: 0.93rem;
    color: {TINTA_SUAVE};
}}

/* ── Cifras planas (sin tarjetas repetidas) ── */
div[data-testid="stMetric"] {{
    background: transparent;
    border: none;
    border-top: 1px solid {LINEA};
    border-radius: 0;
    padding: 12px 0 4px;
    box-shadow: none;
}}

div[data-testid="stMetricLabel"] {{
    font-size: 0.88rem !important;
    color: {TINTA_SUAVE} !important;
}}

div[data-testid="stMetricValue"] > div {{
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: clip !important;
    font-size: clamp(1.3rem, 2.6vw, 1.7rem);
    line-height: 1.2;
}}

div[data-testid="stMetricValue"] {{
    font-family: 'Bricolage Grotesque', 'Figtree', sans-serif !important;
    color: {TINTA} !important;
    font-weight: 700 !important;
}}

/* ── Botones: contorno por defecto, sólido solo para la acción principal ── */
.stButton > button, .stDownloadButton > button,
button[data-testid^="stBaseButton-secondary"] {{
    background: {TARJETA};
    color: {SELVA};
    border: 1.5px solid {SELVA};
    border-radius: 10px;
    font-weight: 600;
    min-height: 44px;
    box-shadow: none;
}}

.stButton > button:hover, .stDownloadButton > button:hover,
button[data-testid^="stBaseButton-secondary"]:hover {{
    background: {BRUMA};
    color: {SELVA_OSCURO};
    border-color: {SELVA_OSCURO};
}}

button[data-testid^="stBaseButton-primary"], button[kind="primary"], button[kind="primaryFormSubmit"] {{
    background: {SELVA};
    color: #FFFFFF;
    border: 1.5px solid {SELVA};
    border-radius: 10px;
    font-weight: 600;
    min-height: 44px;
    box-shadow: none;
}}

button[data-testid^="stBaseButton-primary"]:hover, button[kind="primary"]:hover, button[kind="primaryFormSubmit"]:hover {{
    background: {SELVA_OSCURO};
    color: #FFFFFF;
    border-color: {SELVA_OSCURO};
}}

/* ── Pestañas: se desplazan en móvil, subrayado simple ── */
div[data-baseweb="tab-list"] {{
    gap: 4px;
    overflow-x: auto;
    scrollbar-width: none;
    border-bottom: 1px solid {LINEA};
}}

div[data-baseweb="tab-list"]::-webkit-scrollbar {{
    display: none;
}}

button[data-baseweb="tab"] {{
    font-weight: 600;
    color: {TINTA_SUAVE};
    padding: 10px 14px;
    white-space: nowrap;
}}

button[data-baseweb="tab"][aria-selected="true"], button[data-baseweb="tab"][aria-selected="true"] p {{
    color: {SELVA} !important;
}}

div[data-baseweb="tab-highlight"] {{
    background-color: {SELVA} !important;
    height: 3px;
}}

div[data-baseweb="tab-border"] {{
    display: none;
}}

/* ── Campos, alertas, expanders ── */
div[data-baseweb="input"], div[data-baseweb="select"] > div, div[data-baseweb="textarea"] {{
    border-radius: 10px !important;
}}

div[data-testid="stAlert"] {{
    border-radius: 10px;
}}

details[data-testid="stExpander"] {{
    border: 1px solid {LINEA};
    border-radius: 12px;
    background: {TARJETA};
}}

section[data-testid="stSidebar"] {{
    background-color: {BRUMA};
    border-right: 1px solid {LINEA};
}}

/* ── Notas y consejos ── */
.consejo-card {{
    background: {TARJETA};
    border: 1px solid {LINEA};
    border-radius: 12px;
    padding: 16px 18px;
    margin-bottom: 12px;
}}

.consejo-alerta {{
    background: #FBEFEB;
    border-color: #EBC6BB;
}}

.consejo-bueno {{
    background: #EAF3EE;
    border-color: #C5DBCF;
}}

.pro-badge, .admin-badge, .free-badge {{
    color: white;
    padding: 2px 8px;
    border-radius: 6px;
    font-size: 0.75rem;
    font-weight: 600;
}}

.pro-badge {{ background: {SELVA}; }}
.admin-badge {{ background: {TEJA}; }}
.free-badge {{ background: {TINTA_SUAVE}; }}

/* ── Calidad mínima: foco visible, móvil, movimiento reducido ── */
button:focus-visible, input:focus-visible, [role="tab"]:focus-visible, summary:focus-visible {{
    outline: 3px solid {CAFETO} !important;
    outline-offset: 2px;
}}

@media (max-width: 640px) {{
    .block-container {{ padding: 3.4rem 1rem 3rem; }}
    .disponible {{ padding: 20px 18px; border-radius: 14px; }}
    .encabezado .saludo {{ font-size: 1.15rem; }}
}}

@media (prefers-reduced-motion: reduce) {{
    * {{ transition: none !important; animation: none !important; scroll-behavior: auto !important; }}
}}
</style>
""",
    unsafe_allow_html=True,
)

# ============================================================
# CONFIGURACIÓN Y CONSTANTES
# ============================================================
STRIPE_PAYMENT_LINK = "https://checkout.wompi.co/l/VPOS_nhu0oQ"

# ============================================================
# DECISIÓN DE NEGOCIO: por ahora FinZen es 100% gratis para todos, para
# generar confianza y atraer usuarios antes de activar cobros. Este único
# interruptor controla todo — cuando decidas monetizar, cámbialo a False y
# TODA la lógica de "Pro" que ya está construida (presupuestos, metas,
# patrimonio, hogares compartidos, contexto económico) vuelve a funcionar
# tal cual, sin tener que reconstruir nada.
# ============================================================
APP_GRATIS_TEMPORALMENTE = True

CATEGORIAS_DEFECTO = [
    ("Supermercado", "gasto"),
    ("Restaurantes", "gasto"),
    ("Transporte", "gasto"),
    ("Suscripciones", "gasto"),
    ("Vivienda", "gasto"),
    ("Salud", "gasto"),
    ("Entretenimiento", "gasto"),
    ("Otros gastos", "gasto"),
    ("Salario", "ingreso"),
    ("Otros ingresos", "ingreso"),
]

REGLAS_CATEGORIZACION = {
    "Supermercado": ["walmart", "soriana", "chedraui", "supermercado", "costco", "la comer", "aurrera", "exito", "carulla", "éxito", "grocery", "groceries", "supermarket"],
    "Restaurantes": ["restaurante", "starbucks", "mcdonald", "uber eats", "rappi", "cafe", "café", "domino", "restaurant", "sushi", "coffee", "pizza", "burger", "lunch", "dinner"],
    "Transporte": ["uber", "cabify", "didi", "gasolina", "gasolinera", "metro", "camion", "taxi", "transmilenio", "peaje", "gas station", "fuel", "parking", "toll"],
    "Suscripciones": ["netflix", "spotify", "disney", "hbo", "amazon prime", "youtube premium", "icloud", "chatgpt"],
    "Vivienda": ["renta", "hipoteca", "luz", "agua", "gas natural", "predial", "mantenimiento", "arriendo", "internet", "mortgage", "electricity", "utilities"],
    "Salud": ["farmacia", "doctor", "hospital", "seguro medico", "seguro médico", "dentista", "eps", "pharmacy", "clinic", "dentist"],
    "Entretenimiento": ["cine", "boletos", "concierto", "videojuego", "steam", "playstation", "movie", "movies", "concert"],
}

# ============================================================
# MONEDA Y TIPO DE CAMBIO
# ============================================================
@st.cache_data(ttl=300, show_spinner=False)
def _obtener_tipo_cambio_yahoo():
    """Yahoo Finance publica el par USD/COP con la frecuencia real del mercado
    de divisas (se actualiza varias veces por hora en horario de mercado) —
    es la misma clase de fuente pública que ya usamos en Q-FSI para precios de
    acciones, y se acerca mucho más a lo que muestra el conversor de Google
    que la API de respaldo (que solo actualiza 1 vez al día). Caché de 5
    minutos, no 15, porque esta fuente sí vale la pena refrescar seguido."""
    r = requests.get(
        "https://query1.finance.yahoo.com/v8/finance/chart/COP=X",
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"},
        timeout=8,
    )
    r.raise_for_status()
    data = r.json()
    meta = data["chart"]["result"][0]["meta"]
    precio = meta.get("regularMarketPrice")
    if not precio or float(precio) <= 0:
        raise ValueError("Yahoo Finance no devolvió un precio válido para COP=X")
    marca_tiempo = meta.get("regularMarketTime")
    fecha = pd.to_datetime(marca_tiempo, unit="s", utc=True) if marca_tiempo else pd.Timestamp.now(tz="UTC")
    return float(precio), "Yahoo Finance (mercado)", fecha


@st.cache_data(ttl=900, show_spinner=False)
def _obtener_tipo_cambio_raw():
    """Separada de obtener_tipo_cambio_usd_cop() a propósito: si esta función
    lanza una excepción, Streamlit NO cachea el fallo (solo cachea valores de
    retorno exitosos) — así una falla puntual de red no queda 'pegada' en caché
    durante 15 minutos. Antes, el try/except vivía DENTRO de la función
    cacheada, así que un solo fallo (ej. justo cuando la app despierta en
    Streamlit Cloud) se guardaba en caché como si fuera el resultado real.
    Esta es el RESPALDO cuando Yahoo Finance falla — se actualiza 1 vez al
    día, no en tiempo real."""
    r = requests.get("https://open.er-api.com/v6/latest/USD", timeout=10, headers={"User-Agent": "FinZen/1.0"})
    r.raise_for_status()
    data = r.json()
    cop = data.get("rates", {}).get("COP")
    if not cop or float(cop) <= 0:
        raise ValueError("La API respondió sin una tasa COP válida")
    fecha_actualizacion = data.get("time_last_update_utc")
    fecha_parseada = pd.to_datetime(fecha_actualizacion, utc=True, errors="coerce") if fecha_actualizacion else pd.Timestamp.now()
    return float(cop), "ExchangeRate-API (respaldo diario)", fecha_parseada


def obtener_tipo_cambio_usd_cop():
    """Yahoo Finance primero (actualización de mercado, similar a Google) —
    si falla dos veces, cae a la API de respaldo diaria — si esa también
    falla dos veces, se rinde y se usa la tasa fija de emergencia."""
    for _ in range(2):
        try:
            return _obtener_tipo_cambio_yahoo()
        except Exception:
            continue
    for _ in range(2):
        try:
            return _obtener_tipo_cambio_raw()
        except Exception:
            continue
    return None, None, None


if "moneda" not in st.session_state:
    st.session_state["moneda"] = "COP"

tc_usd_cop, fuente_fx, fecha_fx = obtener_tipo_cambio_usd_cop()

# Respaldo SOLO para que la app no se rompa si la API falla dos veces seguidas
# -- actualízalo de vez en cuando (verificado ~3.130 COP/USD en agosto 2026;
# antes decía 4.000, ya bastante desactualizado, y quedaba invisible porque no
# había ningún aviso de "esto no es en vivo" en pantalla).
TASA_RESPALDO_NO_EN_VIVO = 3130.0


def tasa_usd_cop():
    return tc_usd_cop if tc_usd_cop and tc_usd_cop > 0 else TASA_RESPALDO_NO_EN_VIVO


def a_moneda(valor_cop):
    valor = float(valor_cop or 0)
    if st.session_state["moneda"] == "USD":
        return valor / tasa_usd_cop()
    return valor

def a_cop(valor, moneda=None):
    moneda_real = moneda or st.session_state["moneda"]
    valor = float(valor or 0)
    if moneda_real == "USD":
        return valor * tasa_usd_cop()
    return valor

def dinero(valor_cop, decimales=0):
    """COP se muestra con punto como separador de miles (convención colombiana:
    'COP $1.234.567', no 'COP $1,234,567'). USD mantiene coma (convención EE.UU.)."""
    valor = a_moneda(valor_cop)
    if st.session_state["moneda"] == "USD":
        return f"US$ {valor:,.{decimales}f}"
    texto = f"{valor:,.{decimales}f}".replace(",", ".")
    return f"COP ${texto}"


def dinero_md(valor_cop, decimales=0):
    """Igual que dinero(), con el '$' escapado (\\$) para usar en st.markdown/
    st.info/st.warning/st.success cuando pueda haber DOS montos en la misma línea.
    Streamlit interpreta un par de '$' en una línea de Markdown como el inicio/fin
    de una fórmula LaTeX — con dos montos en una frase, todo lo de en medio se
    renderiza como código crudo en vez de texto normal (bug ya visto antes)."""
    return dinero(valor_cop, decimales).replace("$", "\\$")

MESES_ES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
MESES_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

def mes_es(periodo):
    """Nombre del mes en el idioma activo (strftime depende del idioma del servidor)."""
    nombres = MESES_EN if st.session_state.get("idioma") == "en" else MESES_ES
    return f"{nombres[periodo.month - 1]} {periodo.year}"

def icono_categoria(nombre):
    return ICONOS_CATEGORIA.get(str(nombre), "🏷️")

def estilo_grafico(fig, titulo=None, height=360):
    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Figtree, sans-serif", color=TEXTO_SUAVE, size=12),
        title=dict(text=titulo, font=dict(family="Bricolage Grotesque, Figtree, sans-serif", color=TINTA, size=17)) if titulo else None,
        margin=dict(l=10, r=10, t=48 if titulo else 10, b=10),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=TEXTO_SUAVE, size=11)),
        xaxis=dict(gridcolor=BORDE, zerolinecolor=BORDE),
        yaxis=dict(gridcolor=BORDE, zerolinecolor=BORDE),
    )
    return fig

def grafico_salud_financiera(puntaje):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=puntaje,
        number={"font": {"size": 40, "family": "JetBrains Mono", "color": TEXTO}},
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 0, "tickcolor": BORDE},
            "bar": {"color": PINO, "thickness": 0.3},
            "bgcolor": "rgba(0,0,0,0)",
            "borderwidth": 0,
            "steps": [
                {"range": [0, 40], "color": "rgba(232,115,74,.18)"},
                {"range": [40, 70], "color": "rgba(217,164,65,.18)"},
                {"range": [70, 100], "color": "rgba(127,182,158,.25)"},
            ],
        }
    ))
    fig.update_layout(height=205, margin=dict(l=15, r=15, t=5, b=5), paper_bgcolor="rgba(0,0,0,0)")
    return fig

def auto_categorizar(descripcion):
    if not descripcion:
        return "Otros gastos"
    texto = str(descripcion).lower()
    for categoria, palabras in REGLAS_CATEGORIZACION.items():
        if any(p in texto for p in palabras):
            return categoria
    return "Otros gastos"


# ============================================================
# CONTEXTO ECONÓMICO — 3 modelos públicos, académicamente validados, mismos
# que usa el motor Q-FSI. Nudge educativo, NO consejo de inversión. Se muestran
# por separado porque cada uno mide algo distinto (bonos, empleo, actividad
# real) y combinarlos en un solo número fingiría una precisión que no existe.
# ============================================================
@st.cache_data(ttl=3600, show_spinner=False)
def cargar_fred_csv(series_id, years=None):
    try:
        r = requests.get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}", timeout=10)
        if r.status_code != 200:
            return None
        df = pd.read_csv(io.StringIO(r.text))
        df.columns = ["Date", series_id]
        df["Date"] = pd.to_datetime(df["Date"])
        df[series_id] = pd.to_numeric(df[series_id], errors="coerce")
        df = df.dropna().set_index("Date")
        if years:
            df = df[df.index >= pd.Timestamp.today() - pd.DateOffset(years=years)]
        return df if not df.empty else None
    except Exception:
        return None


@st.cache_data(ttl=3600, show_spinner=False)
def cargar_contexto_economico(idioma="es"):
    """Evalúa los 3 modelos y devuelve (señales_activas, detalle). Fuente: FRED,
    dato público de gobierno de EE.UU. — sin restricción de licencia."""
    señales, detalle = 0, []

    dgs10 = cargar_fred_csv("DGS10", years=1)
    dgs3mo = cargar_fred_csv("DGS3MO", years=1)
    if dgs10 is not None and dgs3mo is not None:
        df = dgs10.join(dgs3mo, how="inner").dropna()
        if not df.empty:
            spread = df["DGS10"].iloc[-1] - df["DGS3MO"].iloc[-1]
            prob = (0.5 * (1 + math.erf((-0.5333 - 0.6330 * spread) / math.sqrt(2)))) * 100
            activo = prob >= 30
            señales += int(activo)
            detalle.append((t("Modelo NY Fed (curva de rendimientos)"), prob, activo,
                             t("{v1:.0f}% prob. de recesión en 12 meses — LÍDER, con rezago de 6-24 meses", v1=prob)))

    sahm = cargar_fred_csv("SAHMREALTIME", years=2)
    if sahm is not None and not sahm.empty:
        valor = sahm["SAHMREALTIME"].iloc[-1]
        activo = valor >= 0.50
        señales += int(activo)
        detalle.append((t("Regla de Sahm (empleo)"), valor, activo,
                         t("{v1:.2f}pp sobre el mínimo de 12 meses — CASI COINCIDENTE, confirma no anticipa", v1=valor)))

    recprob = cargar_fred_csv("RECPROUSM156N", years=2)
    if recprob is not None and not recprob.empty:
        valor = recprob["RECPROUSM156N"].iloc[-1]
        activo = valor >= 50
        señales += int(activo)
        detalle.append((t("Modelo Chauvet-Piger (actividad real)"), valor, activo,
                         t("{v1:.0f}% probabilidad — COINCIDENTE, sin usar precios de mercado", v1=valor)))

    return señales, detalle


def recomendacion_fondo_emergencia(señales, gasto_mensual_promedio, ahorro_actual_estimado):
    """Conecta el contexto macro con los datos REALES del usuario — esto es lo
    que ningún competidor (Monarch, YNAB, Copilot) hace: traduce una señal
    macroeconómica pública en un número concreto y accionable para TU bolsillo."""
    if gasto_mensual_promedio <= 0:
        return None
    meses_cubiertos = (ahorro_actual_estimado / gasto_mensual_promedio) if gasto_mensual_promedio > 0 else 0
    meses_recomendados = 6 if señales >= 2 else (4 if señales == 1 else 3)
    faltante = max(0, (meses_recomendados * gasto_mensual_promedio) - ahorro_actual_estimado)
    return {
        "meses_cubiertos": meses_cubiertos,
        "meses_recomendados": meses_recomendados,
        "faltante": faltante,
    }


# ============================================================
# DETECTOR ALGORÍTMICO DE GASTOS RECURRENTES / SUSCRIPCIONES
# A diferencia de una lista fija de nombres de apps (Netflix, Spotify...), esto
# encuentra CUALQUIER cargo recurrente en TUS datos reales: agrupa por
# descripción normalizada, exige que aparezca en al menos 2 meses distintos con
# montos similares (±15%), y estima si es mensual consecutivo o irregular.
# ============================================================
# RESUMEN MENSUAL AUTOMÁTICO + RECOMENDACIONES
# Se genera solo (no requiere que nadie lo pida) apenas hay datos de un mes
# cerrado. Las recomendaciones son reglas simples y transparentes sobre TUS
# propios datos — no un modelo de "IA" opaco, y en ningún caso sugieren qué
# comprar/vender o dónde invertir (coherente con la pestaña Legal).
# ============================================================
def generar_resumen_mensual(df_tx, df_cat, periodo_mes):
    """Calcula el resumen de UN mes específico (pd.Period) + una lista de
    recomendaciones accionables basadas en patrones reales del usuario."""
    if df_tx.empty:
        return None

    df = df_tx.copy()
    df["mes"] = df["fecha"].dt.to_period("M")
    gasto_cats = set(df_cat[df_cat["tipo"] == "gasto"]["name"]) if not df_cat.empty else set()
    ingreso_cats = set(df_cat[df_cat["tipo"] == "ingreso"]["name"]) if not df_cat.empty else set()

    df_mes = df[df["mes"] == periodo_mes]
    if df_mes.empty:
        return None

    gasto_mask = df_mes["categoria"].isin(gasto_cats) if gasto_cats else df_mes["monto"] < 0
    ingreso_mask = df_mes["categoria"].isin(ingreso_cats) if ingreso_cats else df_mes["monto"] > 0

    total_gasto = -df_mes.loc[gasto_mask, "monto"].sum()
    total_ingreso = df_mes.loc[ingreso_mask, "monto"].sum()
    balance = total_ingreso - total_gasto
    tasa_ahorro = (balance / total_ingreso) if total_ingreso > 0 else 0

    gasto_por_categoria = df_mes[gasto_mask].groupby("categoria")["monto"].sum().abs().sort_values(ascending=False)

    # Comparación con el mes anterior (mismo criterio para cada categoría)
    mes_anterior = periodo_mes - 1
    df_mes_ant = df[df["mes"] == mes_anterior]
    gasto_ant_mask = df_mes_ant["categoria"].isin(gasto_cats) if gasto_cats else df_mes_ant["monto"] < 0
    gasto_por_categoria_ant = df_mes_ant[gasto_ant_mask].groupby("categoria")["monto"].sum().abs() if not df_mes_ant.empty else pd.Series(dtype=float)

    recomendaciones = []

    # 1. Categorías que subieron fuerte vs el mes anterior (≥25%)
    for cat, monto in gasto_por_categoria.items():
        anterior = gasto_por_categoria_ant.get(cat, 0)
        if anterior > 0:
            cambio = (monto / anterior - 1) * 100
            if cambio >= 25:
                recomendaciones.append(t("{v1} **{v2}** subió {v3:.0f}% respecto al mes anterior (de {v4} a {v5}). Vale la pena revisar qué cambió.", v1=icono_categoria(cat), v2=nom_cat(cat), v3=cambio, v4=dinero(anterior), v5=dinero(monto)))

    # 2. Categorías que superaron su presupuesto asignado
    if not df_cat.empty:
        presupuestos = df_cat[(df_cat["tipo"] == "gasto") & df_cat["presupuesto_mensual"].notna() & (df_cat["presupuesto_mensual"] > 0)]
        for _, fila in presupuestos.iterrows():
            gastado = gasto_por_categoria.get(fila["name"], 0)
            if gastado > fila["presupuesto_mensual"]:
                exceso = gastado - fila["presupuesto_mensual"]
                recomendaciones.append(t("{v1} Te pasaste del presupuesto de **{v2}** por {v3}.", v1=icono_categoria(fila['name']), v2=nom_cat(fila['name']), v3=dinero(exceso)))

    # 3. Regla 50/30/20 como referencia (no como obligación)
    if total_ingreso > 0:
        pct_gasto = (total_gasto / total_ingreso) * 100
        if tasa_ahorro < 0.20:
            recomendaciones.append(t("Ahorraste {v1:.0f}% de tus ingresos. La referencia común (regla 50/30/20) sugiere apuntar a 20% — no es obligatorio, pero es un buen punto de comparación.", v1=tasa_ahorro*100))

    # 4. Recurrentes/suscripciones detectadas hasta ese mes
    recurrentes = detectar_recurrentes(df[df["mes"] <= periodo_mes], gasto_cats)
    if recurrentes:
        total_recurrente = sum(r["monto_promedio"] for r in recurrentes)
        if total_recurrente / max(total_gasto, 1) > 0.15:
            recomendaciones.append(t("Tus cargos recurrentes suman ~{v1}/mes — más del 15% de tu gasto total. Revisa la pestaña 🔍 Auditoría para ver cuáles siguen valiendo la pena.", v1=dinero(total_recurrente)))

    if not recomendaciones:
        recomendaciones.append(t("Sin alertas puntuales este mes — tus categorías se mantuvieron parecidas al mes anterior y dentro de presupuesto. 🎉"))

    return {
        "periodo": periodo_mes,
        "total_gasto": total_gasto,
        "total_ingreso": total_ingreso,
        "balance": balance,
        "tasa_ahorro": tasa_ahorro,
        "categoria_top": (gasto_por_categoria.index[0], gasto_por_categoria.iloc[0]) if not gasto_por_categoria.empty else None,
        "gasto_por_categoria": gasto_por_categoria,
        "recomendaciones": recomendaciones,
    }


# ============================================================
# DETECTOR ALGORÍTMICO DE GASTOS RECURRENTES / SUSCRIPCIONES
# A diferencia de una lista fija de nombres de apps (Netflix, Spotify...), esto
# encuentra CUALQUIER cargo recurrente en TUS datos reales: agrupa por
# descripción normalizada, exige que aparezca en al menos 2 meses distintos con
# montos similares (±15%), y estima si es mensual consecutivo o irregular.
# ============================================================
def detectar_recurrentes(df_tx, gasto_categorias):
    if df_tx.empty:
        return []
    df = df_tx[df_tx["categoria"].isin(gasto_categorias)].copy() if gasto_categorias else df_tx[df_tx["monto"] < 0].copy()
    if df.empty:
        return []
    df["desc_norm"] = df["descripcion"].fillna("").astype(str).str.lower().str.strip()
    df = df[df["desc_norm"] != ""]
    df["mes"] = df["fecha"].dt.to_period("M")
    df["monto_abs"] = df["monto"].abs()

    resultados = []
    for desc, grupo in df.groupby("desc_norm"):
        meses_unicos = grupo["mes"].nunique()
        if meses_unicos < 2:
            continue
        monto_prom = grupo["monto_abs"].mean()
        monto_std = grupo["monto_abs"].std() or 0
        if monto_prom > 0 and (monto_std / monto_prom) > 0.15:
            continue  # montos muy variables: no parece un cargo fijo recurrente
        meses_ordenados = sorted(grupo["mes"].unique())
        consecutivo = all((meses_ordenados[i + 1] - meses_ordenados[i]).n == 1 for i in range(len(meses_ordenados) - 1))
        resultados.append({
            "descripcion": grupo["descripcion"].iloc[-1],
            "categoria": grupo["categoria"].iloc[-1] if "categoria" in grupo.columns else "Otros gastos",
            "monto_promedio": monto_prom,
            "meses_detectados": meses_unicos,
            "consecutivo": consecutivo,
        })
    return sorted(resultados, key=lambda r: r["monto_promedio"], reverse=True)

# ============================================================
# SUPABASE Y GESTIÓN DE USUARIOS
# ============================================================
@st.cache_resource
def init_supabase():
    if not SUPABASE_AVAILABLE:
        return None
    try:
        return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])
    except Exception:
        return None

supabase = init_supabase()
db_connected = supabase is not None

for key, default in [
    ("user", None),
    ("plan", "free"),
    ("nombre_usuario", ""),
    ("foto_perfil", ""),
    ("intento_restaurar_sesion", False),
]:
    if key not in st.session_state:
        st.session_state[key] = default


# ============================================================
# SESIÓN PERSISTENTE — vía st.query_params, NO cookies.
# ------------------------------------------------------------
# Streamlit Community Cloud corre cada app dentro de un iframe aislado, y
# NINGUNA librería de cookies (ni siquiera localStorage) puede escribir ahí
# de forma confiable — es una limitación documentada de la plataforma, no un
# bug de nuestro código (confirmado por reportes de otros desarrolladores y
# por el propio equipo de Streamlit). st.query_params sí funciona, porque es
# parte de la URL, no del almacenamiento del navegador.
#
# Por seguridad, NO se pone el refresh_token real en la URL (quedaría visible
# en el historial del navegador o si alguien comparte el link sin querer).
# En su lugar, la URL solo lleva un ID de un solo uso (session_id) que se
# resuelve contra la tabla web_sessions en Supabase — el token real nunca
# sale de la base de datos.
# ============================================================
PARAM_SESION = "s"


def guardar_sesion_en_url(session):
    """Crea una fila de sesión web (vía RPC, requiere estar recién
    autenticado) y guarda solo su ID en la URL."""
    if not (session and getattr(session, "refresh_token", None)):
        return
    try:
        res = supabase.rpc("crear_sesion_web", {"refresh_token_param": session.refresh_token, "duracion_dias": 30}).execute()
        if res.data:
            st.query_params[PARAM_SESION] = str(res.data)
    except Exception:
        pass


def borrar_sesion_de_url():
    if PARAM_SESION in st.query_params:
        del st.query_params[PARAM_SESION]


def restaurar_sesion_desde_url():
    """Se ejecuta una sola vez por sesión de navegador. Si la URL trae un
    session_id válido, lo resuelve contra la base de datos y reconstruye la
    sesión de Supabase sin pedir contraseña."""
    if not supabase or st.session_state["user"] or st.session_state["intento_restaurar_sesion"]:
        return
    st.session_state["intento_restaurar_sesion"] = True

    session_id = st.query_params.get(PARAM_SESION)
    if not session_id:
        return

    try:
        res = supabase.rpc("resolver_sesion_web", {"session_id": session_id}).execute()
        if not res.data:
            borrar_sesion_de_url()
            return
        refresh_token = res.data[0]["refresh_token"]

        res_auth = supabase.auth.refresh_session(refresh_token)
        if res_auth and res_auth.user:
            st.session_state["user"] = res_auth.user.email
            plan, nombre_guardado, foto_guardada = get_user_plan(res_auth.user.email)
            st.session_state["plan"] = plan
            st.session_state["nombre_usuario"] = nombre_guardado or res_auth.user.email.split("@")[0].capitalize()
            st.session_state["foto_perfil"] = foto_guardada
            asegurar_categorias_defecto(res_auth.user.email)
            guardar_sesion_en_url(res_auth.session)  # rota: la anterior ya se borró (de un solo uso), se crea una nueva
            st.rerun()
    except Exception:
        borrar_sesion_de_url()


def get_user_plan(email):
    """Devuelve (status, nombre_usuario, foto_perfil) — antes solo devolvía el
    plan; el nombre y la foto vivían solo en session_state y se perdían en
    cada recarga o reinicio de sesión."""
    if not supabase:
        return "free", "", ""
    try:
        res = supabase.table("subscriptions").select("status, nombre_usuario, foto_perfil").eq("user_email", email).execute()
        if res.data:
            fila = res.data[0]
            return fila.get("status", "free"), fila.get("nombre_usuario") or "", fila.get("foto_perfil") or ""
        supabase.table("subscriptions").insert({"user_email": email, "status": "free"}).execute()
        return "free", "", ""
    except Exception:
        return "free", "", ""


def guardar_perfil(email, nombre, foto):
    if not supabase:
        return False, "Sin conexión a base de datos."
    try:
        supabase.table("subscriptions").update({"nombre_usuario": nombre, "foto_perfil": foto}).eq("user_email", email).execute()
        return True, None
    except Exception as e:
        return False, str(e)


def obtener_ultimo_resumen_visto(email):
    if not supabase:
        return None
    try:
        res = supabase.table("subscriptions").select("ultimo_resumen_visto").eq("user_email", email).execute()
        if res.data:
            return res.data[0].get("ultimo_resumen_visto")
    except Exception:
        pass
    return None


def marcar_resumen_visto(email, periodo_str):
    if not supabase:
        return
    try:
        supabase.table("subscriptions").update({"ultimo_resumen_visto": periodo_str}).eq("user_email", email).execute()
    except Exception:
        pass


def asegurar_categorias_defecto(email):
    if not supabase:
        return
    try:
        existentes = supabase.table("categories").select("name").eq("user_email", email).execute()
        nombres_existentes = {c["name"] for c in (existentes.data or [])}
        faltantes = [
            {"user_email": email, "name": nombre, "tipo": tipo}
            for nombre, tipo in CATEGORIAS_DEFECTO
            if nombre not in nombres_existentes
        ]
        if faltantes:
            supabase.table("categories").insert(faltantes).execute()
    except Exception:
        pass

# ============================================================
# HOGARES Y METAS
# ============================================================
def obtener_hogar(email):
    if not supabase:
        return None
    try:
        membresia = supabase.table("household_members").select("household_id, role").eq("user_email", email).execute()
        if not membresia.data:
            return None
        household_id = membresia.data[0]["household_id"]
        hogar = supabase.table("households").select("*").eq("id", household_id).execute()
        if not hogar.data:
            return None
        miembros = supabase.table("household_members").select("user_email, role").eq("household_id", household_id).execute()
        return {"id": household_id, "nombre": hogar.data[0]["name"], "rol": membresia.data[0]["role"], "miembros": miembros.data or []}
    except Exception:
        return None

def crear_hogar(email, nombre):
    try:
        res = supabase.table("households").insert({"name": nombre, "owner_email": email}).execute()
        household_id = res.data[0]["id"]
        supabase.table("household_members").insert({"household_id": household_id, "user_email": email, "role": "owner"}).execute()
        return True, None
    except Exception as e:
        return False, str(e)

# ============================================================
# CONEXIÓN BANCARIA (Belvo) — todas las llamadas pasan por Edge Functions;
# las credenciales secretas de Belvo NUNCA están en este archivo ni llegan
# al navegador del usuario.
# ============================================================
def _url_funcion(nombre_funcion):
    proyecto_url = st.secrets.get("SUPABASE_URL", "")
    return f"{proyecto_url}/functions/v1/{nombre_funcion}"


def _token_sesion_actual():
    """Token de acceso de la sesión actual, necesario para que las Edge
    Functions verifiquen quién eres de verdad (no lo que el cliente diga)."""
    try:
        sesion = supabase.auth.get_session()
        return sesion.access_token if sesion else None
    except Exception:
        return None


def obtener_conexiones_bancarias(email):
    if not supabase:
        return []
    try:
        res = supabase.table("bank_connections").select("*").eq("user_email", email).execute()
        return res.data or []
    except Exception:
        return []


def belvo_generar_token_widget():
    token = _token_sesion_actual()
    if not token:
        return None, "Sesión no válida, vuelve a iniciar sesión."
    try:
        r = requests.post(_url_funcion("belvo-widget-token"), headers={"Authorization": f"Bearer {token}"}, timeout=15)
        data = r.json()
        if r.status_code != 200:
            return None, data.get("error", "Error desconocido de Belvo.")
        return data, None
    except Exception as e:
        return None, str(e)


def belvo_guardar_link(link_id, institucion):
    token = _token_sesion_actual()
    if not token:
        return False, "Sesión no válida."
    try:
        r = requests.post(_url_funcion("belvo-store-link"), headers={"Authorization": f"Bearer {token}"},
                           json={"link_id": link_id, "institucion": institucion}, timeout=15)
        data = r.json()
        return (r.status_code == 200), data.get("error")
    except Exception as e:
        return False, str(e)


def belvo_sincronizar(link_id):
    token = _token_sesion_actual()
    if not token:
        return None, "Sesión no válida."
    try:
        r = requests.post(_url_funcion("belvo-sync-transactions"), headers={"Authorization": f"Bearer {token}"},
                           json={"link_id": link_id}, timeout=60)
        data = r.json()
        if r.status_code != 200:
            return None, data.get("error", "Error al sincronizar.")
        return data, None
    except Exception as e:
        return None, str(e)

# ============================================================
# CARGA DE DATOS CENTRALIZADA
# ============================================================
@st.cache_data(ttl=60, show_spinner=False)
def cargar_transacciones(email):
    if not supabase:
        return pd.DataFrame(columns=["id", "fecha", "monto", "categoria", "descripcion", "fuente", "user_email", "household_id"])
    try:
        res = supabase.table("transactions").select("*").order("fecha", desc=True).execute()
        cols = ["id", "fecha", "monto", "categoria", "descripcion", "fuente", "user_email", "household_id"]
        df = pd.DataFrame(res.data) if res.data else pd.DataFrame(columns=cols)
        for col in cols:
            if col not in df.columns:
                df[col] = None
        if not df.empty:
            df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
            df["monto"] = pd.to_numeric(df["monto"], errors="coerce").fillna(0)
        return df
    except Exception:
        return pd.DataFrame(columns=["id", "fecha", "monto", "categoria", "descripcion", "fuente", "user_email", "household_id"])

@st.cache_data(ttl=60, show_spinner=False)
def cargar_categorias(email):
    if not supabase:
        return pd.DataFrame(columns=["id", "name", "tipo", "presupuesto_mensual", "user_email", "household_id"])
    try:
        res = supabase.table("categories").select("*").order("name").execute()
        df = pd.DataFrame(res.data) if res.data else pd.DataFrame(columns=["id", "name", "tipo", "presupuesto_mensual", "user_email", "household_id"])
        for col in ["id", "name", "tipo", "presupuesto_mensual", "user_email", "household_id"]:
            if col not in df.columns:
                df[col] = None
        return df
    except Exception:
        return pd.DataFrame(columns=["id", "name", "tipo", "presupuesto_mensual", "user_email", "household_id"])

@st.cache_data(ttl=60, show_spinner=False)
def cargar_metas(email):
    if not supabase:
        return pd.DataFrame(columns=["id", "titulo", "monto_objetivo", "monto_actual", "fecha_objetivo", "user_email"])
    try:
        res = supabase.table("savings_goals").select("*").order("fecha_objetivo").execute()
        df = pd.DataFrame(res.data) if res.data else pd.DataFrame(columns=["id", "titulo", "monto_objetivo", "monto_actual", "fecha_objetivo", "user_email"])
        return df
    except Exception:
        return pd.DataFrame(columns=["id", "titulo", "monto_objetivo", "monto_actual", "fecha_objetivo", "user_email"])

# ============================================================
# SIDEBAR — AUTENTICACIÓN Y PERFIL DE USUARIO
# ============================================================
restaurar_sesion_desde_url()

st.sidebar.markdown(t("### FinZen"))

_idioma_sel = st.sidebar.radio(
    "Idioma / Language", ["Español", "English"],
    index=0 if st.session_state["idioma"] == "es" else 1,
    horizontal=True, label_visibility="collapsed", key="selector_idioma",
)
_idioma_nuevo = "es" if _idioma_sel == "Español" else "en"
if _idioma_nuevo != st.session_state["idioma"]:
    st.session_state["idioma"] = _idioma_nuevo
    st.query_params["lang"] = _idioma_nuevo
    st.rerun()

st.sidebar.markdown(t("#### Moneda"))
moneda_nueva = st.sidebar.radio(
    t("Ver importes en"),
    ["COP", "USD"],
    index=0 if st.session_state["moneda"] == "COP" else 1,
    horizontal=True,
    label_visibility="collapsed",
)
if moneda_nueva != st.session_state["moneda"]:
    st.session_state["moneda"] = moneda_nueva
    st.rerun()

if tc_usd_cop:
    etiqueta_fecha = fecha_fx.strftime("%d/%m %H:%M UTC") if fecha_fx is not None and not pd.isna(fecha_fx) else t("fecha no disponible")
    st.sidebar.caption(t("1 USD ≈ {v1:,.2f} COP · actualizado {v2}", v1=tc_usd_cop, v2=etiqueta_fecha))
    if fuente_fx and "mercado" in fuente_fx.lower():
        st.sidebar.caption(t("Fuente: Yahoo Finance — se actualiza con la frecuencia real del mercado de divisas, similar al conversor de Google. Para decisiones donde el centavo importe, verifica en tu banco."))
    else:
        st.sidebar.caption(t("Fuente de respaldo (ExchangeRate-API) — se actualiza ~1 vez al día, no en tiempo real. Se usó porque la fuente principal no respondió en este momento."))
else:
    st.sidebar.caption(t("⚠️ 1 USD ≈ {v1:,.2f} COP (tasa de respaldo fija — ninguna fuente en línea respondió en este momento, este valor puede estar desactualizado)", v1=TASA_RESPALDO_NO_EN_VIVO))

if not db_connected:
    st.sidebar.warning(t("⚠️ Sin conexión a base de datos. Configura Supabase en Secrets."))
elif not st.session_state["user"]:
    st.sidebar.markdown(t("#### Inicia sesión o crea tu cuenta"))
    correo = st.sidebar.text_input(t("Correo"))
    clave = st.sidebar.text_input(t("Contraseña"), type="password")
    acepta_terminos = st.sidebar.checkbox(t("Acepto los Términos y Aviso de Privacidad."))

    c1, c2 = st.sidebar.columns(2)
    with c1:
        if st.button(t("Entrar"), key="login_btn", type="primary"):
            if correo and clave:
                if supabase:
                    # CORREGIDO: antes había una excepción que dejaba entrar al
                    # admin (CORREO_ADMIN) con CUALQUIER contraseña, sin verificarla
                    # contra Supabase. Ahora TODOS, sin excepción, se autentican de
                    # verdad — incluido el administrador.
                    try:
                        res = supabase.auth.sign_in_with_password({"email": correo, "password": clave})
                        user_obj = res.user if res else None
                        session_obj = res.session if res else None
                    except Exception:
                        user_obj = None
                        session_obj = None

                    if user_obj:
                        st.session_state["user"] = correo
                        plan, nombre_guardado, foto_guardada = get_user_plan(correo)
                        st.session_state["plan"] = plan
                        st.session_state["nombre_usuario"] = nombre_guardado or correo.split("@")[0].capitalize()
                        st.session_state["foto_perfil"] = foto_guardada
                        asegurar_categorias_defecto(correo)
                        guardar_sesion_en_url(session_obj)
                        st.rerun()
                    else:
                        st.sidebar.error(t("Credenciales inválidas."))
                else:
                    st.sidebar.error(t("Sin conexión a base de datos."))
            else:
                st.sidebar.error(t("Ingresa correo y contraseña."))
    with c2:
        if st.button(t("Crear cuenta"), key="signup_btn"):
            if not acepta_terminos:
                st.sidebar.error(t("Debes aceptar los Términos."))
            elif correo and clave:
                try:
                    res = supabase.auth.sign_up({"email": correo, "password": clave})
                    if res.user:
                        st.sidebar.success(t("Cuenta creada. Ahora inicia sesión."))
                    else:
                        st.sidebar.error(t("Error al registrar."))
                except Exception as e:
                    st.sidebar.error(t("Error: {v1}", v1=e))
            else:
                st.sidebar.error(t("Ingresa correo y contraseña."))
else:
    if st.session_state["foto_perfil"]:
        st.sidebar.image(st.session_state["foto_perfil"], width=80)

    nombre_actual = st.session_state.get("nombre_usuario") or st.session_state["user"].split("@")[0]
    st.sidebar.markdown(t("### Hola, **{v1}**", v1=nombre_actual))
    st.sidebar.caption(st.session_state["user"])

    if es_administrador():
        badge = '<span class="admin-badge">ADMIN</span>'
    elif APP_GRATIS_TEMPORALMENTE:
        badge = f'<span class="pro-badge">{t("🎉 ACCESO COMPLETO GRATIS")}</span>'
    elif st.session_state["plan"] == "pro":
        badge = '<span class="pro-badge">PRO</span>'
    else:
        badge = f'<span class="free-badge">{t("GRATIS")}</span>'

    st.sidebar.markdown(t("Rol: {v1}", v1=badge), unsafe_allow_html=True)

    with st.sidebar.expander(t("👤 Perfil Profesional y Seguridad")):
        nuevo_nombre = st.text_input(t("Nombre de visualización"), value=st.session_state.get("nombre_usuario", ""))
        nueva_foto = st.text_input(t("URL de foto de perfil"), value=st.session_state.get("foto_perfil", ""))

        st.markdown("---")
        st.markdown(t("#### Cambiar Contraseña"))
        pass_nueva = st.text_input(t("Nueva contraseña"), type="password", key="pass_nue")

        if st.button(t("Actualizar datos de perfil")):
            ok_perfil, err_perfil = guardar_perfil(st.session_state["user"], nuevo_nombre, nueva_foto)
            if ok_perfil:
                st.session_state["nombre_usuario"] = nuevo_nombre
                st.session_state["foto_perfil"] = nueva_foto
            else:
                st.error(t("No se pudo guardar el perfil: {v1}", v1=err_perfil))

            if pass_nueva and supabase:
                try:
                    supabase.auth.update_user({"password": pass_nueva})
                    st.success(t("Contraseña y perfil actualizados."))
                except Exception as e:
                    st.error(t("Error al cambiar la contraseña: {v1}", v1=e))
            elif ok_perfil:
                st.success(t("Perfil actualizado con éxito."))
            st.rerun()

    # El botón de pago solo se muestra si se desactiva APP_GRATIS_TEMPORALMENTE
    if not APP_GRATIS_TEMPORALMENTE and st.session_state["plan"] != "pro" and not es_administrador():
        st.markdown(
            f"""
<a href="{STRIPE_PAYMENT_LINK}" target="_blank"
style="background:{PINO};color:white;padding:9px 12px;border-radius:10px;
text-decoration:none;font-weight:700;display:block;text-align:center;margin-top:10px;">
{t('✨ Pasar a Pro ($6.99/mes)')}
</a>
""",
            unsafe_allow_html=True,
        )

    if st.sidebar.button(t("Cerrar sesión"), key="logout_btn"):
        try:
            supabase.auth.sign_out()
        except Exception:
            pass
        borrar_sesion_de_url()
        st.session_state["user"] = None
        st.session_state["plan"] = "free"
        st.session_state["intento_restaurar_sesion"] = False
        st.rerun()

# ============================================================
# CABECERA PRINCIPAL
# ============================================================
nombre_mostrado = st.session_state.get("nombre_usuario") or (st.session_state["user"].split("@")[0].capitalize() if st.session_state["user"] else "")

def obtener_saludo():
    hora = pd.Timestamp.now().hour
    if hora < 12:
        return t("Buenos días")
    if hora < 19:
        return t("Buenas tardes")
    return t("Buenas noches")

_saludo_txt = obtener_saludo() + (f", {html.escape(nombre_mostrado)}" if nombre_mostrado else "")
_tasa_txt = (f"1 USD = {tasa_usd_cop():,.2f} COP" if tc_usd_cop else t("Tipo de cambio no disponible"))
st.markdown(
    f"""
<div class="encabezado">
<span class="saludo">{_saludo_txt}</span>
<span class="tasa">{t("Viendo en {v1} · {v2}", v1=st.session_state["moneda"], v2=_tasa_txt)}</span>
</div>
""",
    unsafe_allow_html=True,
)

if not st.session_state["user"]:
    st.info(t("Inicia sesión o crea tu cuenta gratis en el menú lateral para empezar. En el celular, ábrelo con la flecha de arriba a la izquierda."))
    st.stop()

email = st.session_state["user"]
es_pro = True if APP_GRATIS_TEMPORALMENTE else (st.session_state["plan"] == "pro" or es_administrador())
hogar = obtener_hogar(email) if supabase else None

# ============================================================
# TABS PRINCIPALES (Con Admin condicional)
# ============================================================
tabs_nombres = [
    t("Resumen"), t("Registrar"), t("Contexto"), t("Presupuesto"), t("Metas"), t("Auditoría"), t("Aprender"), t("Hogar"), t("Legal")
]
if es_administrador():
    tabs_nombres.append(t("Admin"))

tabs = st.tabs(tabs_nombres)
tab1, tab2, tab_macro, tab3, tab4, tab5, tab6, tab7, tab8 = tabs[:9]
tab_admin = tabs[9] if es_administrador() else None

df_tx_todo = cargar_transacciones(email)
df_cat_todo = cargar_categorias(email)
df_metas_todo = cargar_metas(email)

vista_hogar = False
if hogar and es_pro:
    vista_hogar = st.radio(
        t("Viendo:"), ["solo", "hogar"], horizontal=True,
        format_func=lambda v: t("Solo yo") if v == "solo" else t("Todo el hogar ({v1})", v1=hogar["nombre"]),
    ) != "solo"

if vista_hogar:
    df_tx = df_tx_todo[df_tx_todo["household_id"] == hogar["id"]] if not df_tx_todo.empty else df_tx_todo
    df_cat = df_cat_todo[df_cat_todo["household_id"] == hogar["id"]] if not df_cat_todo.empty else df_cat_todo
else:
    df_tx = df_tx_todo[df_tx_todo["user_email"] == email] if not df_tx_todo.empty else df_tx_todo
    if not df_cat_todo.empty:
        household_col = df_cat_todo["household_id"]
        df_cat = df_cat_todo[(df_cat_todo["user_email"] == email) & (household_col.isna() | (household_col.astype(str) == "None") | (household_col.astype(str) == ""))]
    else:
        df_cat = df_cat_todo

df_metas = df_metas_todo[df_metas_todo["user_email"] == email] if not df_metas_todo.empty else df_metas_todo

# ============================================================
# TAB 1: RESUMEN Y SEMÁFORO DE DINERO LIBRE
# ============================================================
with tab1:
    hoy = pd.Timestamp.today()
    if df_tx.empty:
        st.info(t("Aún no tienes movimientos registrados."))
    else:
        df_tx = df_tx.copy()
        df_tx["mes"] = df_tx["fecha"].dt.to_period("M")
        mes_actual = hoy.to_period("M")

        # ── RESUMEN MENSUAL AUTOMÁTICO ──
        # Apenas hay datos de un mes ya cerrado (el anterior al actual), se
        # genera el resumen solo — no hay que pedirlo. La primera vez que se ve
        # cada mes aparece destacado; después queda disponible para consultarlo
        # cuando quieras desde el selector de abajo.
        mes_cerrado = mes_actual - 1
        resumen_mes_cerrado = generar_resumen_mensual(df_tx, df_cat, mes_cerrado)
        if resumen_mes_cerrado:
            ya_visto = obtener_ultimo_resumen_visto(email)
            if ya_visto != str(mes_cerrado):
                st.markdown(t("### Así te fue en {v1}", v1=mes_es(mes_cerrado)))
                with st.container():
                    c1, c2, c3 = st.columns(3)
                    c1.metric(t("Gastaste"), dinero(resumen_mes_cerrado["total_gasto"]))
                    c2.metric(t("Ingresaste"), dinero(resumen_mes_cerrado["total_ingreso"]))
                    c3.metric(t("Ahorraste"), f"{resumen_mes_cerrado['tasa_ahorro']*100:.0f}%")
                    st.markdown(t("#### Qué puedes mejorar"))
                    for rec in resumen_mes_cerrado["recomendaciones"]:
                        st.markdown(f"- {rec}")
                    if st.button(t("Entendido, marcar como visto"), key="marcar_resumen_visto", type="primary"):
                        marcar_resumen_visto(email, str(mes_cerrado))
                        st.rerun()
                st.divider()

        df_mes = df_tx[df_tx["mes"] == mes_actual]

        gasto_categorias = set(df_cat[df_cat["tipo"] == "gasto"]["name"]) if not df_cat.empty else set()
        ingreso_categorias = set(df_cat[df_cat["tipo"] == "ingreso"]["name"]) if not df_cat.empty else set()

        gasto_mask = df_mes["categoria"].isin(gasto_categorias) if gasto_categorias else df_mes["monto"] < 0
        ingreso_mask = df_mes["categoria"].isin(ingreso_categorias) if ingreso_categorias else df_mes["monto"] > 0

        total_gasto = -df_mes.loc[gasto_mask, "monto"].sum() if not df_mes.empty else 0
        total_ingreso = df_mes.loc[ingreso_mask, "monto"].sum() if not df_mes.empty else 0
        balance = total_ingreso - total_gasto

        # ── Cuánto puedo gastar: balance menos lo que aún tienes reservado en presupuestos ──
        gasto_por_cat = (
            df_mes[gasto_mask].groupby("categoria")["monto"].sum().abs().sort_values(ascending=False)
            if not df_mes.empty else pd.Series(dtype=float)
        )
        presupuesto_por_cat = {}
        reservado = 0.0
        if not df_cat.empty:
            for _, f in df_cat[df_cat["tipo"] == "gasto"].iterrows():
                pres = float(f["presupuesto_mensual"]) if pd.notna(f["presupuesto_mensual"]) else 0.0
                presupuesto_por_cat[f["name"]] = pres
                reservado += max(0.0, pres - float(gasto_por_cat.get(f["name"], 0.0)))
        dinero_libre_real = max(0.0, balance - reservado)
        dias_restantes = max(1, (mes_actual.end_time.normalize() - hoy.normalize()).days + 1)
        por_dia = dinero_libre_real / dias_restantes

        # ── Bloque principal: la respuesta a "¿cuánto puedo gastar?" ──
        if total_ingreso <= 0:
            apoyo = t("Registra tus ingresos de este mes y aquí verás cuánto te queda para gastar.")
            barra = ""
            nota = ""
        elif balance < 0:
            apoyo = t("Tus gastos superan tus ingresos por {v1}. Mira abajo en qué categorías puedes recortar.", v1=dinero(abs(balance)))
            barra = '<div class="pista"><span style="width:100%"></span></div>'
            nota = t("Gastaste más del 100% de lo que ingresó este mes.")
        else:
            apoyo = t("Te alcanza para unos {v1} al día durante los {v2} días que quedan del mes.", v1=dinero(por_dia), v2=dias_restantes)
            uso_pct = min(100, max(0, total_gasto / total_ingreso * 100))
            barra = f'<div class="pista"><span style="width:{uso_pct:.0f}%"></span></div>'
            nota = t("Has usado {v1:.0f}% de tus ingresos del mes.", v1=uso_pct)
            if reservado > 0:
                nota += " " + t("Ya descontamos {v1} que reservaste en tus presupuestos.", v1=dinero(reservado))
        # Todo en una sola línea: una línea en blanco dentro del HTML rompería el bloque en Markdown.
        bloque_disponible = (
            '<div class="disponible">'
            f'<div class="etiqueta">{t("Disponible este mes")}</div>'
            f'<div class="cifra">{dinero(dinero_libre_real)}</div>'
            f'<div class="apoyo">{apoyo}</div>'
            f'{barra}'
            + (f'<div class="nota">{nota}</div>' if nota else "")
            + '</div>'
        )
        st.markdown(bloque_disponible, unsafe_allow_html=True)

        m1, m2, m3 = st.columns(3)
        m1.metric(t("Ingresos del mes"), dinero(total_ingreso))
        m2.metric(t("Gastos del mes"), dinero(total_gasto))
        m3.metric(t("Balance"), dinero(balance), delta=t("A favor") if balance >= 0 else t("En contra"), delta_color="normal" if balance >= 0 else "inverse")

        tasa_ahorro = balance / total_ingreso if total_ingreso > 0 else 0

        col_cat, col_ahorro = st.columns([1.5, 1])
        with col_cat:
            st.markdown(t("#### En qué se fue tu plata"))
            if gasto_por_cat.empty:
                st.caption(t("Todavía no hay gastos este mes. Cuando registres uno, aparecerá aquí."))
            else:
                tope = float(gasto_por_cat.max()) or 1.0
                filas = ""
                for i, (nombre_cat, valor_cat) in enumerate(gasto_por_cat.head(6).items()):
                    color = PALETA_CATEGORIAS[i % len(PALETA_CATEGORIAS)]
                    pres = presupuesto_por_cat.get(nombre_cat, 0.0)
                    pasado = pres > 0 and valor_cat > pres
                    color_barra = TEJA if pasado else color
                    detalle = t("de {v1}", v1=dinero(pres)) if pres > 0 else ""
                    aviso = f'<div class="aviso">{t("Pasaste tu presupuesto por {v1}", v1=dinero(valor_cat - pres))}</div>' if pasado else ""
                    filas += (
                        f'<div class="fila-cat"><div class="linea"><b>{icono_categoria(nombre_cat)} {html.escape(nom_cat(nombre_cat))}</b>'
                        f'<span>{dinero(valor_cat)} {detalle}</span></div>'
                        f'<div class="pista"><span style="width:{valor_cat / tope * 100:.0f}%;background:{color_barra}"></span></div>{aviso}</div>'
                    )
                st.markdown(filas, unsafe_allow_html=True)
                if len(gasto_por_cat) > 6:
                    st.caption(t("Y {v1} categoría más con montos menores." if len(gasto_por_cat) - 6 == 1 else "Y {v1} categorías más con montos menores.", v1=len(gasto_por_cat) - 6))

        with col_ahorro:
            st.markdown(t("#### Tu ahorro del mes"))
            if total_ingreso <= 0:
                st.caption(t("Registra tus ingresos para calcular cuánto estás ahorrando."))
            else:
                meta_ahorro = 0.20
                # la barra va de 0 a 40% de ahorro; la marca negra señala la meta del 20%
                relleno = min(100.0, max(0.0, tasa_ahorro / 0.40 * 100))
                if tasa_ahorro >= meta_ahorro:
                    mensaje = t("Vas por encima del 20% que recomienda la regla 50/30/20. Buen ritmo.")
                elif tasa_ahorro > 0:
                    faltan = (meta_ahorro - tasa_ahorro) * 100
                    mensaje = t("Te faltan {v1:.0f} puntos para llegar al 20% que recomienda la regla 50/30/20.", v1=faltan)
                else:
                    mensaje = t("Este mes no quedó ahorro. Revisa las categorías de la izquierda para encontrar dónde recortar.")
                st.markdown(
                    f"""
<div class="ahorro">
<div class="cifra">{max(tasa_ahorro, 0) * 100:.0f}%</div>
<div class="pista"><span style="width:{relleno:.0f}%"></span><div class="meta-marca" style="left:50%"></div></div>
<div class="texto">{mensaje}</div>
</div>
""",
                    unsafe_allow_html=True,
                )

        with st.expander(t("Ver el resumen de otro mes")):
            meses_disponibles = sorted(df_tx["mes"].unique(), reverse=True)
            if meses_disponibles:
                mes_elegido = st.selectbox(t("Mes"), meses_disponibles, format_func=mes_es, key="selector_mes_resumen")
                resumen_elegido = generar_resumen_mensual(df_tx, df_cat, mes_elegido)
                if resumen_elegido:
                    c1, c2, c3 = st.columns(3)
                    c1.metric(t("Gastaste"), dinero(resumen_elegido["total_gasto"]))
                    c2.metric(t("Ingresaste"), dinero(resumen_elegido["total_ingreso"]))
                    c3.metric(t("Ahorraste"), f"{resumen_elegido['tasa_ahorro']*100:.0f}%")
                    st.markdown(t("**Recomendaciones de ese mes:**"))
                    for rec in resumen_elegido["recomendaciones"]:
                        st.markdown(f"- {rec}")
                else:
                    st.caption(t("Sin datos suficientes para ese mes."))

# ============================================================
# TAB 2: REGISTRAR MOVIMIENTO
# ============================================================
with tab2:
    st.subheader(t("Registrar un movimiento"))
    with st.form("form_transaccion", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            fecha_tx = st.date_input(t("Fecha"), value=date.today())
            tipo_tx = st.radio(t("Tipo"), ["Gasto", "Ingreso"], horizontal=True, format_func=t)
        with c2:
            monto_tx = st.number_input(t("Monto ({v1})", v1=st.session_state['moneda']), min_value=0.0, step=10.0)
            descripcion_tx = st.text_input(t("Descripción"), placeholder=t("Ej: supermercado, Uber, Netflix"))

        tipo_categoria = "gasto" if tipo_tx == "Gasto" else "ingreso"
        categorias_disponibles = df_cat[df_cat["tipo"] == tipo_categoria]["name"].tolist() if not df_cat.empty else []
        sugerida = auto_categorizar(descripcion_tx) if tipo_tx == "Gasto" else "Salario"
        indice_sugerido = categorias_disponibles.index(sugerida) if sugerida in categorias_disponibles else 0

        categoria_tx = st.selectbox(t("Categoría"), categorias_disponibles or ["Otros gastos"], index=indice_sugerido, format_func=nom_cat)
        compartir_tx = False
        if hogar and es_pro:
            compartir_tx = st.checkbox(t("Compartir con mi hogar ({v1})", v1=hogar['nombre']))

        guardar = st.form_submit_button(t("Guardar movimiento"), type="primary")

    if guardar:
        if not supabase:
            st.error(t("Sin conexión a base de datos."))
        elif monto_tx <= 0:
            st.error(t("El monto debe ser mayor que 0."))
        else:
            monto_cop = a_cop(monto_tx)
            signo = -1 if tipo_tx == "Gasto" else 1
            registro = {
                "user_email": email,
                "fecha": fecha_tx.isoformat(),
                "monto": signo * monto_cop,
                "categoria": categoria_tx,
                "descripcion": descripcion_tx,
                "fuente": "manual",
            }
            if compartir_tx and hogar:
                registro["household_id"] = hogar["id"]
            try:
                supabase.table("transactions").insert(registro).execute()
                st.success(t("Movimiento guardado con éxito."))
                st.cache_data.clear()
                st.rerun()
            except Exception as e:
                st.error(t("Error al guardar: {v1}", v1=e))

    st.divider()
    st.markdown(t("#### Movimientos recientes"))
    st.caption(t("Los montos se muestran y se editan en **{v1}** (tu moneda seleccionada arriba). Edita fecha, categoría, descripción o monto directo en la tabla, o elimina una fila con 🗑️ — luego dale **Guardar cambios**.", v1=st.session_state['moneda']))
    if df_tx.empty:
        st.caption(t("Sin movimientos todavía."))
    else:
        todas_categorias_tabla = df_cat["name"].tolist() if not df_cat.empty else []
        decimales_moneda = 2 if st.session_state["moneda"] == "USD" else 0
        df_editable = df_tx.sort_values("fecha", ascending=False).head(30)[["id", "fecha", "categoria", "descripcion", "monto"]].copy()
        df_editable["fecha"] = df_editable["fecha"].dt.date
        # Se muestra en la moneda seleccionada, pero SIEMPRE se compara y se
        # convierte contra este valor "mostrado" (no contra el COP crudo) --
        # así evitamos el mismo bug de redondeo por tipo de cambio que ya
        # corregimos antes en los presupuestos.
        df_editable["monto"] = df_editable["monto"].apply(lambda m: round(a_moneda(m), decimales_moneda))

        df_editado = st.data_editor(
            df_editable,
            column_order=["fecha", "categoria", "descripcion", "monto"],
            column_config={
                "id": None,
                "fecha": st.column_config.DateColumn(t("Fecha")),
                "categoria": st.column_config.SelectboxColumn(t("Categoría"), options=todas_categorias_tabla),
                "descripcion": st.column_config.TextColumn(t("Descripción")),
                "monto": st.column_config.NumberColumn(t("Monto ({v1})", v1=st.session_state['moneda']), format=f"%.{decimales_moneda}f", help=t("Negativo = gasto, positivo = ingreso")),
            },
            num_rows="dynamic", use_container_width=True, hide_index=True, key="editor_movimientos_tab2",
        )

        if st.button(t("Guardar cambios"), key="btn_guardar_editor_tx"):
            ids_originales = set(df_editable["id"])
            ids_editados = set(df_editado["id"].dropna())
            eliminados = ids_originales - ids_editados
            errores = []

            for id_del in eliminados:
                try:
                    supabase.table("transactions").delete().eq("id", id_del).execute()
                except Exception as e:
                    errores.append(str(e))

            for _, fila in df_editado.iterrows():
                if pd.isna(fila.get("id")):
                    continue  # fila nueva agregada en la tabla sin pasar por el formulario: se ignora
                original = df_editable[df_editable["id"] == fila["id"]]
                if original.empty:
                    continue
                orig = original.iloc[0]
                cambios = {}
                if abs(float(fila["monto"]) - float(orig["monto"])) > (0.001 if decimales_moneda else 0.5):
                    cambios["monto"] = a_cop(float(fila["monto"]))  # convertir de vuelta a COP para guardar
                if fila["categoria"] != orig["categoria"]:
                    cambios["categoria"] = fila["categoria"]
                if fila["descripcion"] != orig["descripcion"]:
                    cambios["descripcion"] = fila["descripcion"]
                if pd.Timestamp(fila["fecha"]) != pd.Timestamp(orig["fecha"]):
                    cambios["fecha"] = fila["fecha"].isoformat()
                if cambios:
                    try:
                        supabase.table("transactions").update(cambios).eq("id", fila["id"]).execute()
                    except Exception as e:
                        errores.append(str(e))

            if errores:
                st.error(t("Algunos cambios no se pudieron guardar: {v1}", v1='; '.join(errores)))
            else:
                st.success(t("Cambios guardados."))
                st.cache_data.clear()
                st.rerun()

# ============================================================
# TAB 3: PRESUPUESTO BASE CERO Y CATEGORÍAS
# ============================================================
# La pestaña "🏦 Conectar Banco" (Belvo) está desactivada por ahora a pedido
# del usuario. Todo el código y la infraestructura (Edge Functions, tabla
# bank_connections en Supabase) siguen intactos — no se borró nada del backend,
# solo se quitó de la navegación. El bloque de interfaz que iba aquí quedó
# guardado en banco_belvo_desactivado.txt para poder reactivarlo fácilmente
# más adelante, sin tener que reconstruirlo desde cero.

with tab_macro:
    st.subheader(t("Contexto económico"))
    st.info(t("A diferencia de tu presupuesto (que mide TU dinero), esto mide el contexto de la economía real usando 3 modelos públicos, académicamente validados. Es información educativa — **no es asesoría de inversión ni una predicción garantizada**. Ningún competidor de presupuesto personal (Monarch, YNAB, Copilot, Rocket Money) ofrece esto."))

    señales, detalle_señales = cargar_contexto_economico(st.session_state["idioma"])

    if not detalle_señales:
        st.warning(t("No se pudo obtener el contexto económico en este momento (falla temporal al conectar con FRED). Intenta de nuevo más tarde."))
    else:
        st.metric(t("Señales de recesión activas ahora mismo"), f"{señales} / {len(detalle_señales)}")
        st.caption(t("Solo es un conteo de cuántos modelos están en zona de alerta — no es una probabilidad combinada ni un índice nuevo. Cada modelo mide algo distinto (bonos, empleo, actividad real) y tiene su propio historial de aciertos y fallos."))

        cols_macro = st.columns(len(detalle_señales))
        for col, (nombre, valor, activo, texto) in zip(cols_macro, detalle_señales):
            col.markdown(f"**{'🔴' if activo else '🟢'} {nombre}**")
            col.caption(texto)

        st.warning(t("⚠️ Ningún modelo de recesión es infalible. El NY Fed puede anticipar con años de rezago variable; la Sahm confirma después de que la recesión ya empezó; el coincidente se revisa con el tiempo. Esto no reemplaza el consejo de un asesor financiero certificado."))

        st.divider()
        st.markdown(t("#### Qué significa esto para tu fondo de emergencia"))
        st.caption(t("Esta es la parte que ningún competidor hace: conectar la señal macro con tu situación real, no solo mostrarte un número abstracto."))

        if df_tx.empty:
            st.caption(t("Registra al menos un mes de movimientos para calcular tu gasto mensual promedio."))
        else:
            df_tx_macro = df_tx.copy()
            df_tx_macro["mes"] = df_tx_macro["fecha"].dt.to_period("M")
            gasto_cat_macro = set(df_cat[df_cat["tipo"] == "gasto"]["name"]) if not df_cat.empty else set()
            gm_mask = df_tx_macro["categoria"].isin(gasto_cat_macro) if gasto_cat_macro else df_tx_macro["monto"] < 0
            gasto_por_mes = df_tx_macro[gm_mask].groupby("mes")["monto"].sum().abs()
            gasto_mensual_promedio = gasto_por_mes.mean() if not gasto_por_mes.empty else 0

            col_ahorro1, col_ahorro2 = st.columns([1, 1.3])
            with col_ahorro1:
                ahorro_actual = st.number_input(t("¿Cuánto tienes hoy en tu fondo de emergencia? ({v1})", v1=st.session_state['moneda']), min_value=0.0, step=100.0, key="fondo_emergencia_input")
            ahorro_actual_cop = a_cop(ahorro_actual)

            resultado = recomendacion_fondo_emergencia(señales, gasto_mensual_promedio, ahorro_actual_cop)
            with col_ahorro2:
                if resultado and gasto_mensual_promedio > 0:
                    st.metric(t("Meses de gastos que cubres hoy"), f"{resultado['meses_cubiertos']:.1f}")
                    if resultado["faltante"] > 0:
                        st.markdown(t("Con **{v1} de {v2}** señales activas, la referencia recomendada ahora es de **{v3} meses** de gastos guardados. Te faltarían aproximadamente {v4} para llegar a eso.", v1=señales, v2=len(detalle_señales), v3=resultado['meses_recomendados'], v4=dinero_md(resultado['faltante'])))
                    else:
                        st.success(t("Ya cubres los {v1} meses de referencia para el contexto actual. 🎉", v1=resultado['meses_recomendados']))
                else:
                    st.caption(t("Ingresa tu ahorro actual y registra gastos para ver el cálculo."))
            st.caption(t("La cifra de 'meses recomendados' es una referencia educativa común (3-6 meses de gastos), ajustada levemente según cuántas señales macro estén activas — no es una fórmula validada científicamente, es un punto de partida razonable para pensar el tema."))

with tab3:
    st.subheader(t("Presupuesto mensual"))
    st.markdown(t("La premisa: **Ingresos Totales - Ahorros - Gastos Asignados = 0**. Cada unidad de dinero tiene un propósito."))

    if not es_pro:
        st.info(t("✨ El Presupuesto Base Cero y gestión avanzada están en el plan Pro."))
    else:
        st.markdown(t("#### Cuánto asignas a cada categoría"))
        if df_cat.empty:
            st.caption(t("No tienes categorías creadas."))
        else:
            total_presupuestado = 0.0
            for _, fila in df_cat[df_cat["tipo"] == "gasto"].iterrows():
                col1, col2, col3 = st.columns([2, 1, 0.8])
                col1.write(f"{icono_categoria(fila['name'])} **{nom_cat(fila['name'])}**")

                valor_base = float(fila["presupuesto_mensual"]) if pd.notna(fila["presupuesto_mensual"]) else 0.0
                total_presupuestado += valor_base

                # CORREGIDO: antes se comparaba el redondeo COP->moneda->COP contra
                # el valor guardado, y una simple fluctuación del tipo de cambio (o
                # el redondeo mismo) podía disparar una escritura en la base de datos
                # sin que el usuario tocara nada. Ahora se compara en el MISMO
                # espacio de unidades que ve el usuario (moneda mostrada), antes de
                # convertir — solo una edición real genera una diferencia.
                valor_mostrado_actual = float(round(a_moneda(valor_base), 2))
                nuevo_valor = col2.number_input(
                    t("Presupuesto {v1}", v1=nom_cat(fila['name'])),
                    min_value=0.0,
                    step=50.0,
                    value=valor_mostrado_actual,
                    key=f"presu_{fila['id']}",
                    label_visibility="collapsed",
                )

                if col3.button("🗑️", key=f"del_cat_{fila['id']}"):
                    try:
                        supabase.table("categories").delete().eq("id", fila["id"]).execute()
                        st.success(t("Categoría eliminada."))
                        st.cache_data.clear()
                        st.rerun()
                    except Exception as e:
                        st.error(t("Error: {v1}", v1=e))

                if abs(nuevo_valor - valor_mostrado_actual) > 0.001:
                    nuevo_base = a_cop(nuevo_valor)
                    try:
                        supabase.table("categories").update({"presupuesto_mensual": nuevo_base}).eq("id", fila["id"]).execute()
                        st.cache_data.clear()
                    except Exception as e:
                        st.error(t("Error: {v1}", v1=e))

            st.markdown(t("**Total asignado a gastos:** {v1}", v1=dinero(total_presupuestado)))

        st.divider()
        st.markdown(t("#### Crear una categoría de gasto"))
        nueva_cat = st.text_input(t("Nombre de la nueva categoría"))
        if st.button(t("Guardar nueva categoría"), key="btn_crear_cat") and nueva_cat.strip():
            try:
                supabase.table("categories").insert({
                    "user_email": email,
                    "name": nueva_cat.strip(),
                    "tipo": "gasto",
                    "presupuesto_mensual": 0.0
                }).execute()
                st.success(t("Categoría '{v1}' creada.", v1=nueva_cat.strip()))
                st.cache_data.clear()
                st.rerun()
            except Exception as e:
                st.error(t("Error: {v1}", v1=e))

# ============================================================
# TAB 4: METAS DE AHORRO CON GAMIFICATION Y PROYECCIONES
# ============================================================
with tab4:
    st.subheader(t("Metas de ahorro"))
    st.markdown(t("Define tus propósitos (Viajes, Fondo de Emergencia, Inversiones) y visualiza exactamente cuándo los cumplirás."))

    if not es_pro:
        st.info(t("✨ Las metas de ahorro inteligentes están disponibles en el plan Pro."))
    else:
        col_mg1, col_mg2 = st.columns([1.2, 1])
        with col_mg1:
            st.markdown(t("#### Tus metas"))
            if df_metas.empty:
                st.info(t("Aún no has creado metas de ahorro."))
            else:
                for _, meta in df_metas.iterrows():
                    actual = float(meta["monto_actual"] or 0)
                    objetivo = float(meta["monto_objetivo"] or 1)
                    progreso = min(1.0, actual / objetivo)
                    porcentaje = progreso * 100

                    # CORREGIDO: dos montos (dinero()) en la misma línea de
                    # st.markdown disparaban el modo LaTeX de Streamlit (ver
                    # comentario en dinero_md). Se usa la versión escapada.
                    st.markdown(f"**{meta['titulo']}** — {dinero_md(actual)} / {dinero_md(objetivo)} ({porcentaje:.1f}%)")
                    st.progress(progreso)

                    # Botón para abonar
                    c_abonar1, c_abonar2 = st.columns([1, 1])
                    abono_val = c_abonar1.number_input(t("Abonar a {v1}", v1=meta['id']), min_value=0.0, step=10.0, key=f"abono_input_{meta['id']}", label_visibility="collapsed")
                    if c_abonar2.button(t("Abonar"), key=f"btn_abono_{meta['id']}"):
                        nuevo_actual = actual + a_cop(abono_val)
                        try:
                            supabase.table("savings_goals").update({"monto_actual": nuevo_actual}).eq("id", meta["id"]).execute()
                            st.success(t("¡Abono registrado con éxito!"))
                            st.cache_data.clear()
                            st.rerun()
                        except Exception as e:
                            st.error(t("Error: {v1}", v1=e))
                    st.markdown("---")

        with col_mg2:
            st.markdown(t("#### Crear una meta"))
            with st.form("form_meta", clear_on_submit=True):
                titulo_meta = st.text_input(t("Nombre de la meta"), placeholder=t("Ej: Viaje a Europa"))
                objetivo_meta = st.number_input(t("Monto objetivo ({v1})", v1=st.session_state['moneda']), min_value=0.0, step=100.0)
                fecha_meta = st.date_input(t("Fecha objetivo"), value=date.today())
                crear_meta_btn = st.form_submit_button(t("Crear meta"), type="primary")

            if crear_meta_btn:
                if titulo_meta and objetivo_meta > 0:
                    try:
                        supabase.table("savings_goals").insert({
                            "user_email": email,
                            "titulo": titulo_meta,
                            "monto_objetivo": a_cop(objetivo_meta),
                            "monto_actual": 0.0,
                            "fecha_objetivo": fecha_meta.isoformat()
                        }).execute()
                        st.success(t("Meta creada con éxito."))
                        st.cache_data.clear()
                        st.rerun()
                    except Exception as e:
                        st.error(t("Error: {v1}", v1=e))
                else:
                    st.error(t("Completa todos los campos correctamente."))

# ============================================================
# TAB 5: AUDITORÍA DE GASTOS HORMIGA Y SUSCRIPCIONES
# ============================================================
with tab5:
    st.subheader(t("Gastos pequeños y cargos recurrentes"))
    st.caption(t("Detecta patrones reales en tus propios movimientos — no una lista fija de apps famosas. Cualquier cargo que se repita en 2+ meses con monto parecido cuenta, aunque sea un servicio que nadie más conoce."))

    if df_tx.empty:
        st.info(t("Registra transacciones para activar la auditoría."))
    else:
        gasto_cat_audit = set(df_cat[df_cat["tipo"] == "gasto"]["name"]) if not df_cat.empty else set()
        recurrentes = detectar_recurrentes(df_tx, gasto_cat_audit)

        st.markdown(t("#### Cargos recurrentes"))
        if not recurrentes:
            st.success(t("✅ No se detectaron cargos recurrentes todavía (hace falta historial de al menos 2 meses por concepto)."))
        else:
            total_recurrente = sum(r["monto_promedio"] for r in recurrentes)
            st.warning(t("⚠️ Encontramos **{v1}** cargos recurrentes que suman ~**{v2}**/mes. ¿Usas todos activamente?", v1=len(recurrentes), v2=dinero_md(total_recurrente)))
            for r in recurrentes:
                etiqueta = t("mensual") if r["consecutivo"] else t("irregular")
                st.markdown(t("{v1} **{v2}** — ~{v3}/mes · visto en {v4} meses ({v5})", v1=icono_categoria(r['categoria']), v2=r['descripcion'], v3=dinero(r['monto_promedio']), v4=r['meses_detectados'], v5=etiqueta))

        st.divider()
        st.markdown(t("#### Gastos hormiga"))
        st.caption(t("Complemento por palabras clave — microcompras que suelen pasar desapercibidas aunque no sean recurrentes en el mismo concepto exacto."))
        df_tx_audit = df_tx.copy()
        mask_hormiga = df_tx_audit["descripcion"].astype(str).str.lower().apply(lambda x: any(p in x for p in ["cafe", "café", "snacks", "uber", "didi", "rappi", "coffee", "snack"]))
        df_hormigas = df_tx_audit[mask_hormiga]
        if not df_hormigas.empty:
            total_hormigas = df_hormigas["monto"].abs().sum()
            st.info(t("💡 Tus microcompras en cafeterías, transporte exprés o plataformas de entrega suman **{v1}** este periodo.", v1=dinero_md(total_hormigas)))
        else:
            st.caption(t("Sin microcompras detectadas por palabra clave todavía."))

# ============================================================
# TAB 6: EDUCACIÓN FINANCIERA (SPOTIFY WRAPPED Y CONSEJOS)
# ============================================================
with tab6:
    st.subheader(t("Aprende y revisa tu mes"))
    st.caption(t("Resumen narrativo y principios clave para transformar tu relación con el dinero."))

    st.markdown(t("#### Tu mes en una mirada"))
    hoy = pd.Timestamp.today()
    if not df_tx.empty:
        df_t_wrap = df_tx.copy()
        df_t_wrap["mes"] = df_t_wrap["fecha"].dt.to_period("M")
        df_mes_wrap = df_t_wrap[df_t_wrap["mes"] == hoy.to_period("M")]

        gasto_cat_w = set(df_cat[df_cat["tipo"] == "gasto"]["name"]) if not df_cat.empty else set()
        gw_mask = df_mes_wrap["categoria"].isin(gasto_cat_w) if gasto_cat_w else df_mes_wrap["monto"] < 0

        if not df_mes_wrap[gw_mask].empty:
            gasto_por_c = df_mes_wrap[gw_mask].groupby("categoria")["monto"].sum().abs()
            cat_reina = gasto_por_c.idxmax()
            monto_reina = gasto_por_c.max()

            st.markdown(
                f"""
                <div class="consejo-card consejo-bueno">
                    <b>{t('🎵 FinZen Wrapped: Tus hábitos al desnudo')}</b><br>
                    {t('• Tu categoría reina este mes fue <b>{v1}</b> con un consumo de <b>{v2}</b>.', v1=nom_cat(cat_reina), v2=dinero(monto_reina))}<br>
                    {t('• ¡Mantén la disciplina! Registrar tus movimientos eleva un 40% tu capacidad de ahorro a largo plazo.')}
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            st.info(t("Registra gastos este mes para desbloquear tu Wrapped financiero personalizado."))

    st.divider()
    st.markdown(t("#### Conceptos clave"))
    conceptos = [
        (t("Regla 50/30/20"), t("50% necesidades básicas, 30% deseos/estilo de vida, 20% ahorro e inversión.")),
        (t("Fondo de Emergencia"), t("Colchón intocable de 3 a 6 meses de gastos esenciales ante imprevistos.")),
        (t("Interés Compuesto"), t("El crecimiento exponencial del dinero cuando los rendimientos se reinvierten con el tiempo.")),
        (t("Presupuesto Base Cero"), t("Asignar un propósito exacto a cada unidad monetaria que ingresa (Ingresos - Gastos - Ahorros = 0)."))
    ]
    for titulo, texto in conceptos:
        with st.expander(titulo):
            st.write(texto)

# ============================================================
# TAB 7: MI HOGAR
# ============================================================
with tab7:
    st.subheader(t("Mi hogar"))
    if not es_pro:
        st.info(t("✨ Los hogares compartidos están disponibles en el plan Pro."))
    elif not hogar:
        st.markdown(t("#### Crea un espacio compartido"))
        nombre_hogar = st.text_input(t("Nombre del hogar"), placeholder=t("Ej: Familia Pérez"))
        if st.button(t("Crear hogar")) and nombre_hogar.strip():
            ok, err = crear_hogar(email, nombre_hogar.strip())
            if ok:
                st.success(t("Hogar creado con éxito."))
                st.cache_data.clear()
                st.rerun()
            else:
                st.error(t("Error: {v1}", v1=err))
    else:
        st.markdown(f"#### {hogar['nombre']}")
        st.write(t("**Miembros actuales:**"))
        for m in hogar["miembros"]:
            st.write(f"- {m['user_email']} ({t('Dueño') if m['role']=='owner' else t('Miembro')})")

# ============================================================
# TAB 8: LEGAL
# ============================================================
with tab8:
    st.subheader(t("Legal y privacidad"))
    with st.expander(t("📄 Términos de Servicio")):
        st.markdown(t("**Última actualización:** {v1}\n\nFinZen es una herramienta de organización financiera personal sin carácter de asesoría de inversión profesional.", v1=date.today().strftime('%d/%m/%Y')))
    with st.expander(t("🔒 Aviso de Privacidad")):
        st.markdown(t("Tus datos están protegidos. Contáctanos en: **minatobrasil6@gmail.com**"))

# ============================================================
# PANEL DE ADMINISTRADOR (EXCLUSIVO minatobrasil6@gmail.com)
# La verificación real de identidad ocurre al iniciar sesión (Supabase Auth) —
# es_administrador() solo decide qué se MUESTRA, no otorga acceso a datos por
# sí sola. El acceso real a los datos de otros usuarios lo controla el RLS de
# la base de datos (políticas corregidas por separado).
# ============================================================
if es_administrador() and tab_admin is not None:
    with tab_admin:
        st.subheader(t("Panel de administración"))
        st.markdown(t("Bienvenido, administrador **{v1}**.", v1=CORREO_ADMIN))
        col_a, col_b = st.columns(2)
        col_a.metric(t("Base de Datos"), t("Conectada") if db_connected else t("Modo Demo"))
        col_b.metric(t("Tasa de Cambio"), t("1 USD = {v1:,.2f} COP", v1=tasa_usd_cop()))

        st.divider()
        if st.button(t("Limpiar caché de la aplicación")):
            st.cache_data.clear()
            st.success(t("Caché limpiada correctamente."))

# ============================================================
# PIE DE PÁGINA
# ============================================================
st.divider()
st.caption(t("FinZen · Moneda activa: {v1}", v1=st.session_state['moneda']))
