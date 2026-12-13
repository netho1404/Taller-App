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
        "direccion": "Av. Insurgentes Sur 123, CDMX",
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

    if os.path.exists(logo_a_usar):
        try:
            logo_img = crear_imagen_proporcional(logo_a_usar, 180, 90)
            logo_img.hAlign = 'LEFT'
            col_izq = [logo_img, Spacer(1, 8), Paragraph(f"<b>{nombre_negocio_activo}</b><br/>{config['direccion']}<br/>Tel: {config['telefono']} | {config['email']}", normal_style)]
        except:
            col_izq = Paragraph(f"<b>{nombre_negocio_activo}</b><br/>{config['direccion']}<br/>Tel: {config['telefono']} | {config['email']}", normal_style)
    else:
        col_izq = Paragraph(f"<b>{nombre_negocio_activo}</b><br/>{config['direccion']}<br/>Tel: {config['telefono']} | {config['email']}", normal_style)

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
        [Paragraph(f"<b>DATOS DEL CLIENTE:</b><br/>No. de Cliente: {datos.get('numero_cliente', 'N/A')}<br/>RFC: {datos.get('cliente_rfc', 'N/A')}<br/>Nombre: {datos['cliente_nombre']}<br/>Teléfono: {datos['cliente_tel']}", normal_style),
         Paragraph(f"<b>CONDICIONES / INFO:</b><br/>Servicio expedido por {nombre_negocio_activo}<br/>Validez de la cotización: 15 días", normal_style)]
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
    
    notas_texto = f"<b>Observaciones y Garantía:</b><br/>{datos.get('notas', '¡Gracias por su preferencia, caon! Todo queda al 100.')}"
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

menu = st.sidebar.selectbox("Menú Principal", ["Cotizaciones", "Facturas", "Nuevo Documento", "Configuración"])

cotizaciones = load_json(COT_FILE)
facturas = load_json(FAC_FILE)
clientes_guardados = load_json(CLIENTES_FILE)

if menu == "Configuración":
    st.header("⚙️ Configuración de Nombres y Logos")
    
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
        st.subheader("Nombres de los Negocios")
        negocio_1 = st.text_input("Nombre de Negocio 1 (Usa Logo 1)", config.get("negocio_1", "Taller Mecánico El Rápido"))
        negocio_2 = st.text_input("Nombre de Negocio 2 (Usa Logo 2)", config.get("negocio_2", "Baja Block"))
        
        direccion = st.text_input("Dirección", config.get("direccion", ""))
        telefono = st.text_input("Teléfono", config.get("telefono", ""))
        email = st.text_input("Correo Electrónico", config.get("email", ""))
        color = st.color_picker("Color Principal del PDF (Franjas y Tablas)", config.get("color_primario", "#1f77b4"))
        iva = st.number_input("IVA por defecto (%)", value=float(config.get("iva", 16)))

        submitted = st.form_submit_button("Guardar Cambios")
        if submitted:
            config["negocio_1"] = negocio_1
            config["negocio_2"] = negocio_2
            config["direccion"] = direccion
            config["telefono"] = telefono
            config["email"] = email
            config["color_primario"] = color
            config["iva"] = iva
            save_config(config)
            st.success("¡Chulada! Nombres y configuración guardados correctamente. 🐾")

elif menu == "Nuevo Documento":
    st.header("📄 Crear Nueva Cotización o Factura")

    if st.button("🔄 Nueva Cotización / Limpiar Formulario"):
        if "num_cliente_val" in st.session_state:
            st.session_state.num_cliente_val = ""
        if "rfc_val" in st.session_state:
            st.session_state.rfc_val = ""
        if "cli_nombre_val" in st.session_state:
            st.session_state.cli_nombre_val = ""
        if "cli_tel_val" in st.session_state:
            st.session_state.cli_tel_val = ""
        st.session_state.lista_items = [{"desc": "Servicio / Block de concreto", "cantidad": 1.0, "precio": 500.0}]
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
    
    if "num_cliente_val" not in st.session_state:
        st.session_state.num_cliente_val = ""
    if "rfc_val" not in st.session_state:
        st.session_state.rfc_val = ""
    if "cli_nombre_val" not in st.session_state:
        st.session_state.cli_nombre_val = ""
    if "cli_tel_val" not in st.session_state:
        st.session_state.cli_tel_val = ""

    def on_num_cliente_change():
        val = st.session_state.get("num_cliente_field", "").strip()
        st.session_state.num_cliente_val = val
        if val in clientes_dict:
            st.session_state.rfc_val = clientes_dict[val].get("rfc", "")
            st.session_state.cli_nombre_val = clientes_dict[val].get("nombre", "")
            st.session_state.cli_tel_val = clientes_dict[val].get("telefono", "")

    num_cliente = st.text_input("Número de Cliente (Escríbelo primero)", value=st.session_state.num_cliente_val, key="num_cliente_field", on_change=on_num_cliente_change).strip()

    if num_cliente and num_cliente in clientes_dict:
        if not st.session_state.cli_nombre_val:
            st.session_state.rfc_val = clientes_dict[num_cliente].get("rfc", "")
            st.session_state.cli_nombre_val = clientes_dict[num_cliente].get("nombre", "")
            st.session_state.cli_tel_val = clientes_dict[num_cliente].get("telefono", "")

    rfc = st.text_input("RFC", value=st.session_state.rfc_val, key="rfc_field")
    cli_nombre = st.text_input("Nombre del Cliente", value=st.session_state.cli_nombre_val, key="cli_nombre_field")
    cli_tel = st.text_input("Teléfono", value=st.session_state.cli_tel_val, key="cli_tel_field")

    st.session_state.rfc_val = rfc
    st.session_state.cli_nombre_val = cli_nombre
    st.session_state.cli_tel_val = cli_tel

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
        if not num_cliente:
            st.error("¡Epa! ¡Te faltó poner el Número de Cliente!")
        elif not cli_nombre:
            st.error("¡Falta el nombre del cliente, mi estimado!")
        else:
            cliente_encontrado = False
            for c in clientes_guardados:
                if c.get("numero_cliente") == num_cliente:
                    c["rfc"] = rfc
                    c["nombre"] = cli_nombre
                    c["telefono"] = cli_tel
                    cliente_encontrado = True
                    break
            if not cliente_encontrado:
                clientes_guardados.append({
                    "numero_cliente": num_cliente,
                    "rfc": rfc,
                    "nombre": cli_nombre,
                    "telefono": cli_tel
                })
            save_json(CLIENTES_FILE, clientes_guardados)

            now_str = datetime.now().strftime("%Y-%m-%d")

            if tipo_doc == "Cotización":
                num_cot = f"C-{datetime.now().strftime('%Y%m%d%H%M')}"
                nuevo_doc = {
                    "numero": num_cot,
                    "fecha": now_str,
                    "negocio_seleccionado": negocio_seleccionado,
                    "numero_cliente": num_cliente,
                    "cliente_rfc": rfc,
                    "cliente_nombre": cli_nombre,
                    "cliente_tel": cli_tel,
                    "items": st.session_state.lista_items,
                    "notas": notas,
                    "estado": "Pendiente"
                }
                cotizaciones.append(nuevo_doc)
                save_json(COT_FILE, cotizaciones)

                pdf_path = os.path.join(DATA_DIR, f"{num_cot}.pdf")
                generar_pdf("Cotización", nuevo_doc, pdf_path)
                st.success(f"¡Órale! Cotización {num_cot} creada con éxito y cliente guardado. 🐾")
                st.session_state.lista_items = [{"desc": "Servicio / Block de concreto", "cantidad": 1.0, "precio": 500.0}]
            else:
                num_fac = f"F-{datetime.now().strftime('%Y%m%d%H%M')}"
                nuevo_doc = {
                    "numero": num_fac,
                    "fecha": now_str,
                    "negocio_seleccionado": negocio_seleccionado,
                    "numero_cliente": num_cliente,
                    "cliente_rfc": rfc,
                    "cliente_nombre": cli_nombre,
                    "cliente_tel": cli_tel,
                    "items": st.session_state.lista_items,
                    "notas": notas
                }
                facturas.append(nuevo_doc)
                save_json(FAC_FILE, facturas)

                pdf_path = os.path.join(DATA_DIR, f"{num_fac}.pdf")
                generar_pdf("Factura", nuevo_doc, pdf_path)
                st.success(f"¡Chulada! Factura {num_fac} creada con éxito y cliente guardado. 🐾")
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
