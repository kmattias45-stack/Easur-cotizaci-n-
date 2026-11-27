import re
import uuid
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="EASUR | Soluciones sostenibles",
                   page_icon=":material/eco:", layout="wide")

WEB = "https://www.easur.org/"
SERVICIOS = {
    'Sistema de riego': ('water_drop',
        'Instalación y optimización de sistemas de riego.'),
    'Abono orgánico': ('eco',
        'Nutrición y recuperación natural del suelo.'),
    'Preparación de suelo': ('agriculture',
        'Mejoramiento de terrenos agrícolas.'),
    'Asesoramiento técnico': ('assignment',
        'Orientación técnica para productores.'),
    'Huertos urbanos': ('yard',
        'Producción sostenible en espacios urbanos.'),
    'Gestión de residuos': ('recycling',
        'Aprovechamiento de residuos orgánicos.'),
    'Otro servicio': ('more_horiz',
        'Soluciones según tus necesidades.'),
}


def mostrar_html(archivo):
    """Cargamos el diseño desde un archivo HTML."""
    ruta = Path(__file__).parent / archivo
    st.html(ruta.read_text(encoding="utf-8"))


def mostrar_encabezado():
    """Acá mostramos el nombre y el menú de EASUR."""
    mostrar_html("diseno.html")
    opciones = ["Inicio", "Nosotros", "Soluciones", "Contacto"]
    for columna, opcion in zip(st.columns(4), opciones):
        columna.link_button(opcion, WEB, use_container_width=True)
    mostrar_html("portada.html")


def seccion(numero, titulo):
    st.html(f'<div class="seccion">{numero}. {titulo}</div>')


def mostrar_servicios():
    """El cliente elige los servicios que necesita."""
    seccion("01", "¿Qué servicio necesitás?")
    st.write("Seleccioná uno o varios servicios según tus necesidades.")
    elegidos = []
    columnas = st.columns(2)
    for i, (nombre, (icono, descripcion)) in enumerate(SERVICIOS.items()):
        with columnas[i % 2], st.container(border=True):
            st.markdown(f":green[:material/{icono}:]")
            if st.checkbox(nombre):
                elegidos.append(nombre)
            st.caption(descripcion)
    return elegidos


def datos_terreno():
    """Acá pedimos los datos del terreno."""
    seccion("02", "Información del terreno")
    with st.container(border=True):
        izquierda, derecha = st.columns(2)
        superficie = izquierda.number_input(
            "Superficie aproximada del terreno (m²)", min_value=0, step=10
        )
        ubicacion = derecha.text_input(
            "Ubicación o comunidad", placeholder="Ej. Tolomosa, Tarija"
        )
        tipo = st.selectbox("Tipo de terreno", [
            "Terreno agrícola", "Huerto familiar", "Jardín",
            "Terreno ganadero", "Otro"
        ])
        descripcion = st.text_area(
            "Describí lo que necesitás", max_chars=1000, height=120,
            placeholder="Ej. Necesito instalar un sistema de riego."
        )
    return dict(superficie=superficie, ubicacion=ubicacion.strip(),
                tipo_terreno=tipo, descripcion=descripcion.strip())


def tipo_atencion():
    """Elegimos entre una cotización y una visita."""
    seccion("03", "Tipo de atención")
    with st.container(border=True):
        atencion = st.radio("¿Cómo podemos ayudarte?", [
            "Solicitar una cotización", "Coordinar una visita técnica",
            "Cotización y visita técnica"
        ])
        st.caption("Una evaluación técnica permite determinar "
                   "las necesidades reales del terreno.")
    return atencion


def datos_cliente():
    """Pedimos los datos para poder contactar al cliente."""
    seccion("04", "Datos de contacto")
    with st.container(border=True):
        izquierda, derecha = st.columns(2)
        nombre = izquierda.text_input("Nombre completo",
                                      placeholder="Nombre y apellido")
        telefono = derecha.text_input("Número de WhatsApp",
                                      placeholder="Ej. 70000000")
        correo = st.text_input("Correo electrónico (opcional)",
                               placeholder="correo@ejemplo.com")
    return dict(nombre=nombre.strip(), telefono=telefono.strip(),
                correo=correo.strip())


def validar_datos(datos):
    """Revisamos que los datos estén completos."""
    telefono = re.sub(r"[\s-]", "", datos["telefono"])
    correo = datos["correo"]
    errores = []
    if not datos["servicios"]:
        errores.append("Seleccioná al menos un servicio.")
    if datos["superficie"] <= 0:
        errores.append("Ingresá una superficie mayor a cero.")
    if not datos["ubicacion"]:
        errores.append("Ingresá la ubicación del terreno.")
    if not datos["nombre"]:
        errores.append("Ingresá tu nombre completo.")
    if not re.fullmatch(r"(?:\+591)?[67]\d{7}", telefono):
        errores.append("Ingresá un número de celular boliviano válido.")
    if correo and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", correo):
        errores.append("Ingresá un correo electrónico válido.")
    return errores


def guardar_solicitud(datos):
    """Guardamos la solicitud solo durante la sesión."""
    codigo = uuid.uuid4().hex[:8].upper()
    st.session_state.setdefault("solicitudes", []).append({
        **datos, "codigo": codigo, "estado": "Pendiente de evaluación"
    })
    return codigo


def mostrar_resumen(datos):
    """Mostramos lo que eligió el cliente."""
    seccion("05", "Resumen de tu solicitud")
    with st.container(border=True):
        izquierda, derecha = st.columns(2)
        izquierda.metric("Superficie del terreno", f"{datos['superficie']} m²")
        derecha.metric("Servicios seleccionados", len(datos["servicios"]))
        st.divider()
        st.write("**Servicios solicitados**")
        if datos["servicios"]:
            for servicio in datos["servicios"]:
                st.write(f"✓ {servicio}")
        else:
            st.caption("Todavía no seleccionaste servicios.")
        st.write("**Ubicación:**", datos["ubicacion"] or "Sin especificar")
        st.write("**Tipo de atención:**", datos["atencion"])
        st.info("El precio será determinado después de evaluar "
                "las necesidades del terreno.")


def enviar_solicitud(datos):
    """Si todo está bien, guardamos la solicitud de prueba."""
    errores = validar_datos(datos)
    if errores:
        for error in errores:
            st.error(error)
        return
    codigo = guardar_solicitud(datos)
    st.success(f"¡Solicitud de prueba registrada! Código: {codigo}")
    st.write("**Estado:** Pendiente de evaluación")
    st.info("En la versión oficial, EASUR podría contactarte para enviarte "
            "una cotización o coordinar una visita técnica.")
    st.caption("Esta solicitud es una demostración académica. "
               "No fue enviada a EASUR.")


def mostrar_proceso():
    seccion("06", "¿Cómo funciona?")
    pasos = [
        ("1. Solicitud", "Elegí los servicios y completá tus datos."),
        ("2. Evaluación", "El equipo analiza las necesidades del terreno."),
        ("3. Solución", "Recibí una cotización o coordiná una visita.")
    ]
    for columna, (titulo, descripcion) in zip(st.columns(3), pasos):
        with columna, st.container(border=True):
            st.markdown(f"**{titulo}**")
            st.caption(descripcion)


def main():
    """Acá juntamos todas las partes de la página."""
    mostrar_encabezado()
    st.caption("Prototipo académico. Utilizá datos ficticios.")
    datos = {
        "servicios": mostrar_servicios(),
        **datos_terreno(),
        "atencion": tipo_atencion(),
        **datos_cliente()
    }
    mostrar_resumen(datos)
    if st.button("Enviar solicitud de prueba", type="primary",
                 use_container_width=True):
        enviar_solicitud(datos)
    mostrar_proceso()
    mostrar_html("pie.html")


if __name__ == "__main__":
    main()
