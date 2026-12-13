import streamlit as st
import pandas as pd
import os
import json
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

st.set_page_config(page_title="TallerApp & Baja Block", page_icon="🐶", layout="wide")

DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)
COT_FILE = os.path.join(DATA_DIR, "cotizaciones.json")
FAC_FILE = os.path.join(DATA_DIR, "facturas.json")
CLIENTES_FILE = os.path.join(DATA_DIR, "clientes.json")
CONFIG_FILE = os.path.join(DATA_DIR, "config.json")
LOGO_FILE = os.path.join(DATA_DIR, "logo.png")
LOGO_FOOTER_FILE = os.path.join(DATA_DIR, "logo_footer.png")

# Catálogos oficiales SAT 4.0
REGIMENES_SAT = [
    "601 - General de Ley Personas Morales",
    "603 - Personas Morales con Fines no Lucrativos",
    "605 - Sueldos y Salarios e Ingresos Asimilados a Salarios",
    "606 - Arrendamiento",
    "608 - Demás ingresos",
    "610 - Residentes en el Extranjero sin Establecimiento Permanente en México",
    "611 - Ingresos por Dividendos (Socios y Accionistas)",
    "612 - Personas Físicas con Actividades Empresariales y Profesionales",
    "614 - Ingresos por intereses",
    "615 - Régimen de los ingresos por obtención de premios",
    "616 - Sin obligaciones fiscales",
    "620 - Sociedades Cooperativas de Producción que optan por diferir sus ingresos",
    "621 - Incorporación Fiscal",
    "622 - Actividades Agrícolas, Ganaderas, Silvícolas y Pesqueras",
    "623 - Opcional para Grupos de Sociedades",
    "624 - Coordinados",
    "625 - Régimen de las Actividades Empresariales con ingresos a través de Plataformas Tecnológicas",
    "626 - Régimen Simplificado de Confianza (RESICO)"
]

USOS_CFDI_SAT = [
    "G01 - Adquisición de mercancías",
    "G02 - Devoluciones, descuentos o bonificaciones",
    "G03 - Gastos en general",
    "I01 - Construcciones",
    "I02 - Mobilario y equipo de oficina por inversiones",
    "I03 - Equipo de transporte",
    "I04 - Equipo de cómputo y accesorios",
    "I05 - Dados, troqueles, moldes y matrices",
    "I06 - Comunicaciones telefónicas",
    "I07 - Comunicaciones satelitales",
    "I08 - Otra maquinaria y equipo",
    "D01 - Honorarios médicos, dentales y gastos hospitalarios",
    "D02 - Gastos médicos por incapacidad o discapacidad",
    "D03 - Gastos funerales",
    "D04 - Donativos",
    "D05 - Realizados en pagos reales por servicios educativos (colegiaturas)",
    "D06 - Primas por seguros de gastos médicos",
    "D07 - Gastos de transportación escolar obligatoria",
    "D08 - Depósitos en cuentas para el ahorro, primas que tengan como base planes de pensiones",
    "D09 - Pagos por servicios educativos (colegiaturas)",
    "S01 - Sin efectos fiscales"
]

FORMAS_PAGO_SAT = [
    "01 - Efectivo",
    "02 - Cheque nominativo",
    "03 - Transferencia electrónica de fondos",
    "04 - Tarjeta de crédito",
    "28 - Tarjeta de débito",
    "99 - Por definir"
]

METODOS_PAGO_SAT = [
    "PUE - Pago en una sola exhibición",
    "PPD - Pago en parcialidades o diferido"
]

def load_json(filepath):
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except:
                return []
    return []

def save_json(filepath, data):
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def load_config():
    cfg = {
        "negocio_1": "Taller Mecánico El Rápido",
        "negocio_2": "Baja Block",
        "razon_social_emisor": "Servicios Automotrices y Construcciones S.A. de C.V.",
        "rfc_emisor": "XAXX010101000",
        "regimen_emisor": "601 - General de Ley Personas Morales",
        "emisor_calle": "Av. Insurgentes Sur",
        "emisor_numero": "123",
        "emisor_colonia": "Roma Norte",
        "direccion": "Av. Insurgentes Sur 123, Col. Roma Norte, CDMX",
        "telefono": "55 1234 5678",
        "email": "contacto@email.com",
        "color_primario": "#1f77b4",
        "iva": 16
    }
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
                if isinstance(data, dict):
                    if "nombre_taller" in data and "negocio_1" not in data:
                        data["negocio_1"] = data["nombre_taller"]
                    cfg.update(data)
            except:
                pass
    return cfg

def save_config(config):
    save_json(CONFIG_FILE, config)

config = load_config()

def crear_imagen_proporcional(path_img, max_width, max_height):
    """Crea un objeto Image de ReportLab manteniendo la proporción original para evitar distorsiones."""
    try:
        img = Image(path_img)
        iw, ih = img.imageWidth, img.imageHeight
        if iw > 0 and ih > 0:
            aspect = ih / float(iw)
            if iw > ih:
                width = max_width
                height = width * aspect
                if height > max_height:
                    height = max_height
                    width = height / aspect
            else:
                height = max_height
                width = height / aspect
                if width > max_width:
                    width = max_width
                    height = width * aspect
            img.drawWidth = width
            img.drawHeight = height
        return img
    except:
        return Image(path_img, width=max_width, height=max_height)

def dibujar_franjas_gruesas(canvas, doc):
    """Dibuja franjas decorativas 3 veces más gruesas arriba y abajo (aprox 42 pts)."""
    canvas.saveState()
    hex_color = config.get("color_primario", "#1f77b4").lstrip('#')
    rgb_color = colors.HexColor(f"#{hex_color}")
    canvas.setFillColor(rgb_color)
    canvas.rect(0, 792 - 42, 612, 42, stroke=0, fill=1)
    canvas.rect(0, 0, 612, 42, stroke=0, fill=1)
    canvas.restoreState()

def generar_pdf(doc_tipo, datos, filename):
    doc = SimpleDocTemplate(filename, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=55, bottomMargin=55)
    story = []
    styles = getSampleStyleSheet()

    hex_color = config.get("color_primario", "#1f77b4").lstrip('#')
    rgb_color = colors.HexColor(f"#{hex_color}")

    normal_style = styles['Normal']
    normal_style.leading = 14

    nombre_negocio_activo = datos.get('negocio_seleccionado', config.get('negocio_1', 'Taller Mecánico'))
    n1 = config.get('negocio_1', 'Taller Mecánico')

    logo_a_usar = LOGO_FILE if nombre_negocio_activo == n1 else LOGO_FOOTER_FILE
    if not os.path.exists(logo_a_usar):
        logo_a_usar = LOGO_FILE if os.path.exists(LOGO_FILE) else LOGO_FOOTER_FILE

    razon_social = config.get('razon_social_emisor', 'Mi Empresa S.A. de C.V.')
    rfc_negocio = config.get('rfc_emisor', 'XAXX010101000')
    reg_negocio = config.get('regimen_emisor', '601 - General de Ley Personas Morales')
    e_calle = config.get('emisor_calle', '')
    e_num = config.get('emisor_numero', '')
    e_col = config.get('emisor_colonia', '')
    domicilio_emisor = f"Domicilio: {e_calle} #{e_num}, Col. {e_col}" if e_calle else config.get('direccion', '')

    if os.path.exists(logo_a_usar):
        try:
            logo_img = crear_imagen_proporcional(logo_a_usar, 180, 90)
            logo_img.hAlign = 'LEFT'
            col_izq = [logo_img, Spacer(1, 8), Paragraph(f"<b>{nombre_negocio_activo}</b><br/><b>Razón Social:</b> {razon_social}<br/>RFC: {rfc_negocio}<br/>Régimen: {reg_negocio}<br/>{domicilio_emisor}<br/>Tel: {config['telefono']} | {config['email']}", normal_style)]
        except:
            col_izq = Paragraph(f"<b>{nombre_negocio_activo}</b><br/><b>Razón Social:</b> {razon_social}<br/>RFC: {rfc_negocio}<br/>Régimen: {reg_negocio}<br/>{domicilio_emisor}<br/>Tel: {config['telefono']} | {config['email']}", normal_style)
    else:
        col_izq = Paragraph(f"<b>{nombre_negocio_activo}</b><br/><b>Razón Social:</b> {razon_social}<br/>RFC: {rfc_negocio}<br/>Régimen: {reg_negocio}<br/>{domicilio_emisor}<br/>Tel: {config['telefono']} | {config['email']}", normal_style)

    domicilio_cliente = ""
    if datos.get('cliente_calle'):
        domicilio_cliente = f"<br/>Domicilio: {datos.get('cliente_calle')} #{datos.get('cliente_numero', '')}, Col. {datos.get('cliente_colonia', '')}"

    info_fiscal_extra = ""
    if datos.get('cliente_regimen') or datos.get('cliente_cp'):
        info_fiscal_extra = f"<br/>Régimen: {datos.get('cliente_regimen', 'N/A')} | CP: {datos.get('cliente_cp', 'N/A')} | Uso CFDI: {datos.get('cliente_uso_cfdi', 'N/A')}"
    
    email_cliente_str = f"<br/>Correo: {datos.get('cliente_email', 'N/A')}" if datos.get('cliente_email') else ""

    header_data = [
        [
            col_izq,
            Paragraph(f"<para align=right><b>{doc_tipo.upper()}</b><br/><font size=16 color='{config['color_primario']}'><b>Nº: {datos['numero']}</b></font><br/><font size=10>Fecha: {datos['fecha']}</font></para>", normal_style)
        ]
    ]
    t_header = Table(header_data, colWidths=[260, 272])
    t_header.setStyle(TableStyle([('VALIGN', (0,0), (-1,-1), 'TOP')]))
    story.append(t_header)
    story.append(Spacer(1, 15))

    cliente_data = [
        [Paragraph(f"<b>DATOS DEL CLIENTE:</b><br/>No. de Cliente: {datos.get('numero_cliente', 'N/A')}<br/>RFC: {datos.get('cliente_rfc', 'N/A')}<br/>Nombre: {datos['cliente_nombre']}<br/>Teléfono: {datos['cliente_tel']}{email_cliente_str}{domicilio_cliente}{info_fiscal_extra}", normal_style),
         Paragraph(f"<b>CONDICIONES / PAGO:</b><br/>Método: {datos.get('metodo_pago', 'PUE')}<br/>Forma: {datos.get('forma_pago', '99 - Por definir')}<br/>Validez: 15 días", normal_style)]
    ]
    t_cliente = Table(cliente_data, colWidths=[266, 266])
    t_cliente.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8f9fa")),
        ('PADDING', (0,0), (-1,-1), 10),
        ('BOX', (0,0), (-1,-1), 0.5, colors.lightgrey),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(t_cliente)
    story.append(Spacer(1, 15))

    table_data = [["Descripción del Servicio / Refacción / Material", "Cantidad", "Precio Unit.", "Importe"]]
    subtotal = 0.0
    for item in datos['items']:
        tot_item = item['cantidad'] * item['precio']
        subtotal += tot_item
        table_data.append([item['desc'], str(item['cantidad']), f"${item['precio']:,.2f} MXN", f"${tot_item:,.2f} MXN"])

    t_items = Table(table_data, colWidths=[252, 70, 105, 105])
    t_items.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), rgb_color),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (1,0), (-1,-1), 'CENTER'),
        ('ALIGN', (3,0), (3,-1), 'RIGHT'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 8),
        ('TOPPADDING', (0,0), (-1,0), 8),
        ('BACKGROUND', (0,1), (-1,-1), colors.white),
        ('GRID', (0,0), (-1,-1), 0.5, colors.lightgrey),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,1), (-1,-1), 6),
        ('TOPPADDING', (0,1), (-1,-1), 6),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#fcfcfc")]),
    ]))
    story.append(t_items)
    story.append(Spacer(1, 15))

    iva_porc = config.get("iva", 16)
    iva_val = subtotal * (iva_porc / 100.0)
    total_val = subtotal + iva_val

    totales_data = [
        ["Subtotal:", f"${subtotal:,.2f} MXN"],
        [f"IVA ({iva_porc}%):", f"${iva_val:,.2f} MXN"],
        ["TOTAL A PAGAR:", f"${total_val:,.2f} MXN"]
    ]
    t_totales = Table(totales_data, colWidths=[412, 120])
    t_totales.setStyle(TableStyle([
        ('ALIGN', (0,0), (0,-1), 'RIGHT'),
        ('ALIGN', (1,0), (1,-1), 'RIGHT'),
        ('FONTNAME', (1,-1), (1,-1), 'Helvetica-Bold'),
        ('FONTSIZE', (1,-1), (1,-1), 13),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LINEABOVE', (0,-1), (-1,-1), 1.5, rgb_color),
    ]))
    story.append(t_totales)

    story.append(Spacer(1, 25))
    
    notas_texto = f"<b>Observaciones y Garantía:</b><br/>{datos.get('notas', '¡Gracias por su preferencia! Todo queda al 100.')}"
    p_notas = Paragraph(notas_texto, normal_style)

    if os.path.exists(logo_a_usar):
        try:
            logo_footer_img = crear_imagen_proporcional(logo_a_usar, 180, 90)
            logo_footer_img.hAlign = 'RIGHT'
            footer_data = [[p_notas, logo_footer_img]]
            t_footer = Table(footer_data, colWidths=[312, 220])
            t_footer.setStyle(TableStyle([
                ('VALIGN', (0,0), (-1,-1), 'BOTTOM'),
                ('ALIGN', (1,0), (1,0), 'RIGHT')
            ]))
            story.append(t_footer)
        except:
            story.append(p_notas)
    else:
        story.append(p_notas)

    doc.build(story, onFirstPage=dibujar_franjas_gruesas, onLaterPages=dibujar_franjas_gruesas)

st.title("🐕 TallerApp & Baja Block - Cotizaciones y Facturación")

menu = st.sidebar.selectbox("Menú Principal", ["Cotizaciones", "Facturas", "Clientes", "Nuevo Documento", "Configuración"])

cotizaciones = load_json(COT_FILE)
facturas = load_json(FAC_FILE)
clientes_guardados = load_json(CLIENTES_FILE)

if menu == "Configuración":
    st.header("⚙️ Configuración del Negocio y Domicilio Fiscal Emisor")
    
    col_l1, col_l2 = st.columns(2)
    with col_l1:
        st.subheader("Logo 1 (Para Taller Mecánico)")
        uploaded_logo = st.file_uploader("Sube Logo 1 (PNG/JPG)", type=["png", "jpg", "jpeg"], key="up_logo1")
        if uploaded_logo is not None:
            with open(LOGO_FILE, "wb") as f:
                f.write(uploaded_logo.getbuffer())
            st.success("¡Logo 1 actualizado! 🐾")
        if os.path.exists(LOGO_FILE):
            st.image(LOGO_FILE, width=150)
            if st.button("🗑️ Borrar Logo 1", key="del_l1"):
                os.remove(LOGO_FILE)
                st.rerun()

    with col_l2:
        st.subheader("Logo 2 (Para Baja Block)")
        uploaded_footer_logo = st.file_uploader("Sube Logo 2 (PNG/JPG)", type=["png", "jpg", "jpeg"], key="up_logo2")
        if uploaded_footer_logo is not None:
            with open(LOGO_FOOTER_FILE, "wb") as f:
                f.write(uploaded_footer_logo.getbuffer())
            st.success("¡Logo 2 actualizado! 🐾")
        if os.path.exists(LOGO_FOOTER_FILE):
            st.image(LOGO_FOOTER_FILE, width=150)
            if st.button("🗑️ Borrar Logo 2", key="del_l2"):
                os.remove(LOGO_FOOTER_FILE)
                st.rerun()

    with st.form("config_form"):
        st.subheader("Nombres de los Negocios y Datos Fiscales Emisor")
        negocio_1 = st.text_input("Nombre de Negocio 1 (Usa Logo 1)", config.get("negocio_1", "Taller Mecánico El Rápido"))
        negocio_2 = st.text_input("Nombre de Negocio 2 (Usa Logo 2)", config.get("negocio_2", "Baja Block"))
        
        razon_social_emisor = st.text_input("Razón Social del Emisor (Nombre Fiscal)", config.get("razon_social_emisor", "Servicios S.A. de C.V."))
        rfc_emisor = st.text_input("RFC del Emisor (Tuyo)", config.get("rfc_emisor", "XAXX010101000"))
        
        try:
            reg_emi_idx = REGIMENES_SAT.index(config.get("regimen_emisor", REGIMENES_SAT[0]))
        except:
            reg_emi_idx = 0
        regimen_emisor = st.selectbox("Régimen Fiscal del Emisor", REGIMENES_SAT, index=reg_emi_idx)

        st.markdown("##### 🏠 Domicilio del Emisor")
        emisor_calle = st.text_input("Calle", config.get("emisor_calle", ""))
        emisor_numero = st.text_input("Número (Ext / Int)", config.get("emisor_numero", ""))
        emisor_colonia = st.text_input("Colonia", config.get("emisor_colonia", ""))

        direccion = st.text_input("Dirección Completa (Texto libre o referencia)", config.get("direccion", ""))
        telefono = st.text_input("Teléfono", config.get("telefono", ""))
        email = st.text_input("Correo Electrónico", config.get("email", ""))
        color = st.color_picker("Color Principal del PDF (Franjas y Tablas)", config.get("color_primario", "#1f77b4"))
        iva = st.number_input("IVA por defecto (%)", value=float(config.get("iva", 16)))

        submitted = st.form_submit_button("Guardar Cambios")
        if submitted:
            config["negocio_1"] = negocio_1
            config["negocio_2"] = negocio_2
            config["razon_social_emisor"] = razon_social_emisor.strip()
            config["rfc_emisor"] = rfc_emisor.strip()
            config["regimen_emisor"] = regimen_emisor
            config["emisor_calle"] = emisor_calle.strip()
            config["emisor_numero"] = emisor_numero.strip()
            config["emisor_colonia"] = emisor_colonia.strip()
            config["direccion"] = direccion.strip()
            config["telefono"] = telefono
            config["email"] = email
            config["color_primario"] = color
            config["iva"] = iva
            save_config(config)
            st.success("¡Chulada! Configuración del emisor y domicilio guardados correctamente. 🐾")

elif menu == "Clientes":
    st.header("👥 Gestión de Clientes y Domicilio Fiscal")
    st.write("Consulta, registra, edita o elimina los clientes, sus domicilios y sus datos fiscales oficiales (SAT 4.0).")

    with st.expander("➕ Registrar Nuevo Cliente Manualmente", expanded=False):
        with st.form("nuevo_cliente_manual_form"):
            nm_num = st.text_input("Número de Cliente (Ej. C-001 o 101)")
            nm_nom = st.text_input("Nombre / Razón Social")
            nm_rfc = st.text_input("RFC")
            nm_tel = st.text_input("Teléfono")
            nm_email = st.text_input("Correo Electrónico")
            
            st.markdown("---")
            st.markdown("##### 🏠 Domicilio del Cliente")
            nm_calle = st.text_input("Calle")
            nm_num_ext = st.text_input("Número (Ext / Int)")
            nm_col = st.text_input("Colonia")

            st.markdown("---")
            st.markdown("##### 🧾 Datos Fiscales SAT 4.0")
            
            nm_reg = st.selectbox("Régimen Fiscal", REGIMENES_SAT, key="reg_new_man")
            nm_cp = st.text_input("Código Postal Fiscal", value="00000")
            nm_uso = st.selectbox("Uso de CFDI", USOS_CFDI_SAT, key="uso_new_man")

            # Condiciones de pago por defecto para este cliente
            st.markdown("---")
            st.markdown("##### 💳 Condiciones de Pago por Defecto")
            nm_metodo = st.selectbox("Método de Pago", METODOS_PAGO_SAT, key="met_new_man")
            nm_forma = st.selectbox("Forma de Pago", FORMAS_PAGO_SAT, key="form_new_man")

            submit_new_cli = st.form_submit_button("💾 Guardar Nuevo Cliente")
            if submit_new_cli:
                if not nm_num.strip():
                    st.error("¡Falta el número de cliente!")
                elif not nm_nom.strip():
                    st.error("¡Falta el nombre del cliente!")
                else:
                    existe = any(c.get("numero_cliente") == nm_num.strip() for c in clientes_guardados)
                    if existe:
                        st.error(f"¡El número de cliente '{nm_num.strip()}' ya existe! Usa otro.")
                    else:
                        clientes_guardados.append({
                            "numero_cliente": nm_num.strip(),
                            "nombre": nm_nom.strip(),
                            "rfc": nm_rfc.strip(),
                            "telefono": nm_tel.strip(),
                            "email": nm_email.strip(),
                            "calle": nm_calle.strip(),
                            "numero": nm_num_ext.strip(),
                            "colonia": nm_col.strip(),
                            "regimen": nm_reg,
                            "cp": nm_cp.strip(),
                            "uso_cfdi": nm_uso,
                            "metodo_pago": nm_metodo,
                            "forma_pago": nm_forma
                        })
                        save_json(CLIENTES_FILE, clientes_guardados)
                        st.success(f"¡Cliente #{nm_num.strip()} registrado con éxito! 🐾")
                        st.rerun()

    st.markdown("---")
    st.subheader("📋 Lista de Clientes Registrados")

    if not clientes_guardados:
        st.info("No hay clientes registrados todavía.")
    else:
        search_cli = st.text_input("🔍 Buscar cliente por nombre, número o RFC", "").lower()
        
        for idx, cli in enumerate(clientes_guardados):
            c_num = cli.get("numero_cliente", "N/A")
            c_nom = cli.get("nombre", "Sin Nombre")
            c_rfc = cli.get("rfc", "N/A")
            c_tel = cli.get("telefono", "N/A")
            c_email = cli.get("email", "")
            c_calle = cli.get("calle", "")
            c_num_ext = cli.get("numero", "")
            c_col = cli.get("colonia", "")
            c_reg = cli.get("regimen", REGIMENES_SAT[10])
            c_cp = cli.get("cp", "00000")
            c_uso = cli.get("uso_cfdi", USOS_CFDI_SAT[2])
            c_metodo = cli.get("metodo_pago", METODOS_PAGO_SAT[0])
            c_forma = cli.get("forma_pago", FORMAS_PAGO_SAT[0])

            if search_cli and search_cli not in c_num.lower() and search_cli not in c_nom.lower() and search_cli not in c_rfc.lower():
                continue

            try:
                reg_idx = REGIMENES_SAT.index(c_reg)
            except:
                reg_idx = 0

            try:
                uso_idx = USOS_CFDI_SAT.index(c_uso)
            except:
                uso_idx = 0

            try:
                met_idx = METODOS_PAGO_SAT.index(c_metodo)
            except:
                met_idx = 0

            try:
                form_idx = FORMAS_PAGO_SAT.index(c_forma)
            except:
                form_idx = 0

            with st.expander(f"Cliente #{c_num} - {c_nom} (RFC: {c_rfc})"):
                with st.form(key=f"edit_cli_form_{idx}"):
                    new_num = st.text_input("Número de Cliente", value=c_num, key=f"ec_num_{idx}")
                    new_nom = st.text_input("Nombre / Razón Social", value=c_nom, key=f"ec_nom_{idx}")
                    new_rfc = st.text_input("RFC", value=c_rfc, key=f"ec_rfc_{idx}")
                    new_tel = st.text_input("Teléfono", value=c_tel, key=f"ec_tel_{idx}")
                    new_email = st.text_input("Correo Electrónico", value=c_email, key=f"ec_email_{idx}")
                    
                    st.markdown("---")
                    st.markdown("##### 🏠 Domicilio del Cliente")
                    new_calle = st.text_input("Calle", value=c_calle, key=f"ec_calle_{idx}")
                    new_num_ext = st.text_input("Número (Ext / Int)", value=c_num_ext, key=f"ec_num_ext_{idx}")
                    new_col = st.text_input("Colonia", value=c_col, key=f"ec_col_{idx}")

                    st.markdown("---")
                    st.markdown("##### 🧾 Datos Fiscales SAT 4.0")
                    new_reg = st.selectbox("Régimen Fiscal", REGIMENES_SAT, index=reg_idx, key=f"ec_reg_{idx}")
                    new_cp = st.text_input("Código Postal Fiscal", value=c_cp, key=f"ec_cp_{idx}")
                    new_uso = st.selectbox("Uso de CFDI", USOS_CFDI_SAT, index=uso_idx, key=f"ec_uso_{idx}")

                    st.markdown("---")
                    st.markdown("##### 💳 Condiciones de Pago por Defecto")
                    new_met = st.selectbox("Método de Pago", METODOS_PAGO_SAT, index=met_idx, key=f"ec_met_{idx}")
                    new_form = st.selectbox("Forma de Pago", FORMAS_PAGO_SAT, index=form_idx, key=f"ec_form_{idx}")

                    col_e1, col_e2 = st.columns(2)
                    with col_e1:
                        save_btn = st.form_submit_button("💾 Guardar Cambios")

                    if save_btn:
                        clientes_guardados[idx] = {
                            "numero_cliente": new_num.strip(),
                            "nombre": new_nom.strip(),
                            "rfc": new_rfc.strip(),
                            "telefono": new_tel.strip(),
                            "email": new_email.strip(),
                            "calle": new_calle.strip(),
                            "numero": new_num_ext.strip(),
                            "colonia": new_col.strip(),
                            "regimen": new_reg,
                            "cp": new_cp.strip(),
                            "uso_cfdi": new_uso,
                            "metodo_pago": new_met,
                            "forma_pago": new_form
                        }
                        save_json(CLIENTES_FILE, clientes_guardados)
                        st.success(f"¡Cliente #{new_num} y sus datos fiscales actualizados con éxito! 🐾")
                        st.rerun()

                if st.button(f"🗑️ Borrar Cliente #{c_num}", key=f"del_cli_{idx}"):
                    clientes_guardados.pop(idx)
                    save_json(CLIENTES_FILE, clientes_guardados)
                    st.success(f"¡Cliente #{c_num} eliminado por completo! 🐾")
                    st.rerun()

elif menu == "Nuevo Documento":
    st.header("📄 Crear Nueva Cotización o Factura")

    if st.button("🔄 Nueva Cotización / Limpiar Formulario"):
        st.session_state.lista_items = [{"desc": "Servicio / Block de concreto", "cantidad": 1.0, "precio": 500.0}]
        if "selected_client_num" in st.session_state:
            st.session_state.selected_client_num = ""
        st.success("¡Formulario reiniciado con éxito! 🐾")
        st.rerun()

    tipo_doc = st.radio("¿Qué tranza, qué vamos a hacer?", ["Cotización", "Factura Directa"])

    st.subheader("0. Selecciona el Negocio Emisor")
    n1 = config.get("negocio_1", "Taller Mecánico El Rápido")
    n2 = config.get("negocio_2", "Baja Block")
    negocio_seleccionado = st.selectbox(
        "¿Qué negocio emite este documento? (Asocia automáticamente su logo arriba y abajo)",
        [n1, n2]
    )

    st.subheader("1. Datos del Cliente")

    clientes_dict = {c.get("numero_cliente", ""): c for c in clientes_guardados if c.get("numero_cliente")}
    lista_cliente_opciones = ["-- Nuevo Cliente / Escribir manualmente --"] + [f"{c.get('numero_cliente')} - {c.get('nombre')}" for c in clientes_guardados if c.get("numero_cliente")]

    selected_option = st.selectbox("Selecciona un cliente existente o escribe uno nuevo", lista_cliente_opciones, key="client_selector")

    if "input_num_cli" not in st.session_state:
        st.session_state.input_num_cli = ""
    if "input_rfc" not in st.session_state:
        st.session_state.input_rfc = ""
    if "input_nombre" not in st.session_state:
        st.session_state.input_nombre = ""
    if "input_tel" not in st.session_state:
        st.session_state.input_tel = ""

    selected_client_data = {}

    if selected_option != "-- Nuevo Cliente / Escribir manualmente --":
        sel_num = selected_option.split(" - ")[0].strip()
        if sel_num in clientes_dict:
            cli_data = clientes_dict[sel_num]
            selected_client_data = cli_data
            st.session_state.input_num_cli = cli_data.get("numero_cliente", "")
            st.session_state.input_rfc = cli_data.get("rfc", "")
            st.session_state.input_nombre = cli_data.get("nombre", "")
            st.session_state.input_tel = cli_data.get("telefono", "")

    num_cliente = st.text_input("Número de Cliente", value=st.session_state.input_num_cli, key="input_num_cli")
    
    if num_cliente.strip() in clientes_dict:
        matched_cli = clientes_dict[num_cliente.strip()]
        selected_client_data = matched_cli
        st.session_state.input_rfc = matched_cli.get("rfc", st.session_state.input_rfc)
        st.session_state.input_nombre = matched_cli.get("nombre", st.session_state.input_nombre)
        st.session_state.input_tel = matched_cli.get("telefono", st.session_state.input_tel)

    rfc = st.text_input("RFC", value=st.session_state.input_rfc, key="input_rfc")
    cli_nombre = st.text_input("Nombre / Razón Social", value=st.session_state.input_nombre, key="input_nombre")
    cli_tel = st.text_input("Teléfono", value=st.session_state.input_tel, key="input_tel")

    st.subheader("2. Conceptos (Refacciones / Block de Concreto / Mano de Obra)")

    if "lista_items" not in st.session_state:
        st.session_state.lista_items = [{"desc": "Servicio / Block de concreto", "cantidad": 1.0, "precio": 500.0}]

    for i, item in enumerate(st.session_state.lista_items):
        c1, c2, c3, c4 = st.columns([3, 1, 1, 1])
        with c1:
            st.session_state.lista_items[i]["desc"] = st.text_input(f"Descripción {i+1}", item["desc"], key=f"desc_{i}")
        with c2:
            st.session_state.lista_items[i]["cantidad"] = st.number_input(f"Cant {i+1}", value=float(item["cantidad"]), min_value=0.1, key=f"cant_{i}")
        with c3:
            st.session_state.lista_items[i]["precio"] = st.number_input(f"Precio Unit. {i+1} ($)", value=float(item["precio"]), min_value=0.0, key=f"prec_{i}")
        with c4:
            if st.button("🗑️ Borrar", key=f"del_{i}"):
                st.session_state.lista_items.pop(i)
                st.rerun()

    if st.button("➕ Agregar otro concepto"):
        st.session_state.lista_items.append({"desc": "", "cantidad": 1.0, "precio": 0.0})
        st.rerun()

    notas = st.text_area("Observaciones o notas chidas para el PDF", "Garantía de calidad. ¡Todo al centavo!")

    if st.button("💾 Guardar y Generar PDF"):
        if not num_cliente.strip():
            st.error("¡Epa! ¡Te faltó poner el Número de Cliente!")
        elif not cli_nombre.strip():
            st.error("¡Falta el nombre del cliente, mi estimado!")
        else:
            # Heredar automáticamente todos los datos fiscales y domicilio del perfil guardado del cliente
            c_email = selected_client_data.get("email", "")
            c_calle = selected_client_data.get("calle", "")
            c_numero = selected_client_data.get("numero", "")
            c_colonia = selected_client_data.get("colonia", "")
            c_regimen = selected_client_data.get("regimen", REGIMENES_SAT[10])
            c_cp = selected_client_data.get("cp", "00000")
            c_uso = selected_client_data.get("uso_cfdi", USOS_CFDI_SAT[2])
            c_metodo = selected_client_data.get("metodo_pago", METODOS_PAGO_SAT[0])
            c_forma = selected_client_data.get("forma_pago", FORMAS_PAGO_SAT[0])

            cliente_encontrado = False
            for c in clientes_guardados:
                if c.get("numero_cliente") == num_cliente.strip():
                    c["rfc"] = rfc.strip()
                    c["nombre"] = cli_nombre.strip()
                    c["telefono"] = cli_tel.strip()
                    cliente_encontrado = True
                    break
            if not cliente_encontrado:
                clientes_guardados.append({
                    "numero_cliente": num_cliente.strip(),
                    "rfc": rfc.strip(),
                    "nombre": cli_nombre.strip(),
                    "telefono": cli_tel.strip(),
                    "email": "",
                    "calle": "",
                    "numero": "",
                    "colonia": "",
                    "regimen": REGIMENES_SAT[10],
                    "cp": "00000",
                    "uso_cfdi": USOS_CFDI_SAT[2],
                    "metodo_pago": METODOS_PAGO_SAT[0],
                    "forma_pago": FORMAS_PAGO_SAT[0]
                })
            save_json(CLIENTES_FILE, clientes_guardados)

            now_str = datetime.now().strftime("%Y-%m-%d")

            if tipo_doc == "Cotización":
                num_cot = f"C-{datetime.now().strftime('%Y%m%d%H%M')}"
                nuevo_doc = {
                    "numero": num_cot,
                    "fecha": now_str,
                    "negocio_seleccionado": negocio_seleccionado,
                    "numero_cliente": num_cliente.strip(),
                    "cliente_rfc": rfc.strip(),
                    "cliente_nombre": cli_nombre.strip(),
                    "cliente_tel": cli_tel.strip(),
                    "cliente_email": c_email,
                    "cliente_calle": c_calle,
                    "cliente_numero": c_numero,
                    "cliente_colonia": c_colonia,
                    "cliente_regimen": c_regimen,
                    "cliente_cp": c_cp,
                    "cliente_uso_cfdi": c_uso,
                    "metodo_pago": c_metodo,
                    "forma_pago": c_forma,
                    "items": st.session_state.lista_items,
                    "notas": notas,
                    "estado": "Pendiente"
                }
                cotizaciones.append(nuevo_doc)
                save_json(COT_FILE, cotizaciones)

                pdf_path = os.path.join(DATA_DIR, f"{num_cot}.pdf")
                generar_pdf("Cotización", nuevo_doc, pdf_path)
                st.success(f"¡Órale! Cotización {num_cot} creada con éxito y datos fiscales heredados. 🐾")
                st.session_state.lista_items = [{"desc": "Servicio / Block de concreto", "cantidad": 1.0, "precio": 500.0}]
            else:
                num_fac = f"F-{datetime.now().strftime('%Y%m%d%H%M')}"
                nuevo_doc = {
                    "numero": num_fac,
                    "fecha": now_str,
                    "negocio_seleccionado": negocio_seleccionado,
                    "numero_cliente": num_cliente.strip(),
                    "cliente_rfc": rfc.strip(),
                    "cliente_nombre": cli_nombre.strip(),
                    "cliente_tel": cli_tel.strip(),
                    "cliente_email": c_email,
                    "cliente_calle": c_calle,
                    "cliente_numero": c_numero,
                    "cliente_colonia": c_colonia,
                    "cliente_regimen": c_regimen,
                    "cliente_cp": c_cp,
                    "cliente_uso_cfdi": c_uso,
                    "metodo_pago": c_metodo,
                    "forma_pago": c_forma,
                    "items": st.session_state.lista_items,
                    "notas": notas
                }
                facturas.append(nuevo_doc)
                save_json(FAC_FILE, facturas)

                pdf_path = os.path.join(DATA_DIR, f"{num_fac}.pdf")
                generar_pdf("Factura", nuevo_doc, pdf_path)
                st.success(f"¡Chulada! Factura {num_fac} creada con éxito y datos fiscales heredados. 🐾")
                st.session_state.lista_items = [{"desc": "Servicio / Block de concreto", "cantidad": 1.0, "precio": 500.0}]

elif menu == "Cotizaciones":
    st.header("📋 Historial de Cotizaciones")
    if not cotizaciones:
        st.info("No hay cotizaciones guardadas todavía, carnal.")
    else:
        for idx, c_item in enumerate(cotizaciones):
            negocio_asoc = c_item.get('negocio_seleccionado', 'Negocio')
            with st.expander(f"Cotización: {c_item['numero']} | {negocio_asoc} | Cliente: {c_item['cliente_nombre']} ({c_item['fecha']}) - Estado: {c_item.get('estado', 'Pendiente')}"):
                st.write(f"**Negocio Emisor:** {negocio_asoc} | **No. Cliente:** {c_item.get('numero_cliente')} | **RFC:** {c_item.get('cliente_rfc')} | **Tel:** {c_item.get('cliente_tel')}")
                if c_item.get('cliente_email'):
                    st.write(f"**Correo:** {c_item.get('cliente_email')}")
                if c_item.get('cliente_calle'):
                    st.write(f"**Domicilio:** {c_item.get('cliente_calle')} #{c_item.get('cliente_numero')}, Col. {c_item.get('cliente_colonia')}")
                if c_item.get('cliente_regimen'):
                    st.write(f"**Régimen:** {c_item.get('cliente_regimen')} | **CP:** {c_item.get('cliente_cp')} | **Uso CFDI:** {c_item.get('cliente_uso_cfdi')}")
                st.write(f"**Método de Pago:** {c_item.get('metodo_pago', 'PUE')} | **Forma de Pago:** {c_item.get('forma_pago', '99')}")

                tot = sum(item['cantidad'] * item['precio'] for item in c_item['items'])
                tot_con_iva = tot * (1 + config.get("iva", 16)/100.0)
                st.write(f"**Total (con IVA):** ${tot_con_iva:,.2f} MXN")

                col1, col2, col3 = st.columns(3)
                pdf_path = os.path.join(DATA_DIR, f"{c_item['numero']}.pdf")

                with col1:
                    if os.path.exists(pdf_path):
                        with open(pdf_path, "rb") as f:
                            st.download_button("📥 Descargar PDF", f.read(), file_name=f"{c_item['numero']}.pdf", mime="application/pdf", key=f"dl_c_{idx}")
                    else:
                        if st.button("Generar PDF", key=f"gen_c_{idx}"):
                            generar_pdf("Cotización", c_item, pdf_path)
                            st.rerun()

                with col2:
                    if c_item.get("estado") != "Facturado":
                        if st.button("🚀 Facturar Cotización", key=f"fac_{idx}"):
                            num_fac = c_item['numero'].replace("C-", "F-")
                            nueva_factura = {
                                "numero": num_fac,
                                "fecha": datetime.now().strftime("%Y-%m-%d"),
                                "negocio_seleccionado": c_item.get('negocio_seleccionado', ''),
                                "numero_cliente": c_item.get('numero_cliente', ''),
                                "cliente_rfc": c_item.get('cliente_rfc', ''),
                                "cliente_nombre": c_item['cliente_nombre'],
                                "cliente_tel": c_item['cliente_tel'],
                                "cliente_email": c_item.get('cliente_email', ''),
                                "cliente_calle": c_item.get('cliente_calle', ''),
                                "cliente_numero": c_item.get('cliente_numero', ''),
                                "cliente_colonia": c_item.get('cliente_colonia', ''),
                                "cliente_regimen": c_item.get('cliente_regimen', ''),
                                "cliente_cp": c_item.get('cliente_cp', ''),
                                "cliente_uso_cfdi": c_item.get('cliente_uso_cfdi', ''),
                                "metodo_pago": c_item.get('metodo_pago', 'PUE'),
                                "forma_pago": c_item.get('forma_pago', '99 - Por definir'),
                                "items": c_item['items'],
                                "notas": c_item.get('notas', '')
                            }
                            facturas.append(nueva_factura)
                            save_json(FAC_FILE, facturas)

                            c_item["estado"] = "Facturado"
                            save_json(COT_FILE, cotizaciones)

                            fac_pdf_path = os.path.join(DATA_DIR, f"{num_fac}.pdf")
                            generar_pdf("Factura", nueva_factura, fac_pdf_path)
                            st.success(f"¡Fierro! Cotización convertida a factura {num_fac} con éxito. 🎉")
                            st.rerun()
                    else:
                        st.info("✅ Ya está facturado este tiro")

                with col3:
                    if st.button("🗑️ Eliminar", key=f"del_c_{idx}"):
                        cotizaciones.pop(idx)
                        save_json(COT_FILE, cotizaciones)
                        st.rerun()

elif menu == "Facturas":
    st.header("💰 Historial de Facturas")
    if not facturas:
        st.info("No hay facturas registradas todavía, mi buen.")
    else:
        for idx, f_item in enumerate(facturas):
            negocio_asoc = f_item.get('negocio_seleccionado', 'Negocio')
            with st.expander(f"Factura: {f_item['numero']} | {negocio_asoc} | Cliente: {f_item['cliente_nombre']} ({f_item['fecha']})"):
                st.write(f"**Negocio Emisor:** {negocio_asoc} | **No. Cliente:** {f_item.get('numero_cliente')} | **RFC:** {f_item.get('cliente_rfc')} | **Tel:** {f_item.get('cliente_tel')}")
                if f_item.get('cliente_email'):
                    st.write(f"**Correo:** {f_item.get('cliente_email')}")
                if f_item.get('cliente_calle'):
                    st.write(f"**Domicilio:** {f_item.get('cliente_calle')} #{f_item.get('cliente_numero')}, Col. {f_item.get('cliente_colonia')}")
                if f_item.get('cliente_regimen'):
                    st.write(f"**Régimen:** {f_item.get('cliente_regimen')} | **CP:** {f_item.get('cliente_cp')} | **Uso CFDI:** {f_item.get('cliente_uso_cfdi')}")
                st.write(f"**Método de Pago:** {f_item.get('metodo_pago', 'PUE')} | **Forma de Pago:** {f_item.get('forma_pago', '99')}")

                tot = sum(item['cantidad'] * item['precio'] for item in f_item['items'])
                tot_con_iva = tot * (1 + config.get("iva", 16)/100.0)
                st.write(f"**Total (con IVA):** ${tot_con_iva:,.2f} MXN")

                pdf_path = os.path.join(DATA_DIR, f"{f_item['numero']}.pdf")
                if os.path.exists(pdf_path):
                    with open(pdf_path, "rb") as f_file:
                        st.download_button("📥 Descargar PDF Factura", f_file.read(), file_name=f"{f_item['numero']}.pdf", mime="application/pdf", key=f"dl_f_{idx}")
                else:
                    if st.button("Generar PDF", key=f"gen_f_{idx}"):
                        generar_pdf("Factura", f_item, pdf_path)
                        st.rerun()
