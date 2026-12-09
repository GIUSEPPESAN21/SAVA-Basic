"""Información oficial de SAVA Software y enlaces de soporte por WhatsApp.

Fuente única de los datos de la empresa que muestra el programa (página
«SAVA Software», barra lateral, pie de página, recibo e informe PDF).
Los datos vienen del sitio oficial (`sava-web/content.py`) y del perfil
público del fundador. Si cambian allá, se cambian aquí.

Regla de SAVA (dic-2026): no se publican precios. La cotización se envía
por WhatsApp.
"""
from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import quote

EMPRESA = "SAVA Software"
PRODUCTO = "SAVA Basic"
LEMA = "Software + IA para pymes"
TITULAR = "Tu negocio, bajo control."
DESCRIPCION = (
    "Creamos programas de inventario, ventas y analítica con inteligencia artificial para pequeñas y "
    "medianas empresas del Valle del Cauca. Lo instalamos en tu local, capacitamos a tu equipo y te "
    "respondemos por WhatsApp cuando lo necesites."
)
ZONA = "Buga · Tuluá · Cali"
SEDE = "Buga, Valle del Cauca, Colombia"
FIRMA = "Software e IA para pymes · Inventarios · Ventas · Procesos"
DERECHOS = "© 2026 SAVA Software · Buga, Valle del Cauca, Colombia"

CEO_NOMBRE = "Joseph Javier Sánchez Acuña"
CEO_CARGO = "Fundador y CEO"
CEO_PERFIL = (
    "Estudiante de Ingeniería Industrial e investigador en la Universidad de los Andes y UNIMINUTO. "
    "Investiga inteligencia artificial aplicada a operaciones, inventarios y cadena de suministro, "
    "y la lleva a los negocios de la región con SAVA."
)

WHATSAPP = "573222074527"
TELEFONO = "+57 322 207 4527"
TELEFONO_TEL = "+573222074527"
CORREO = "joseph.sanchez@uniminuto.edu.co"
WEB = "https://savasoftware.streamlit.app"
INSTAGRAM_USUARIO = "savasoftware"
INSTAGRAM = "https://www.instagram.com/savasoftware"
INSTAGRAM_DM = "https://ig.me/m/savasoftware"
TIKTOK_USUARIO = "sava_tech_ia"
TIKTOK = "https://www.tiktok.com/@sava_tech_ia"
LINKEDIN = "https://www.linkedin.com/company/savasoftware/"
YOUTUBE = "https://www.youtube.com/@Giuseppe_san"
GITHUB = "https://github.com/GIUSEPPESAN21"

REDES: list[tuple[str, str]] = [
    ("WhatsApp", f"https://wa.me/{WHATSAPP}"),
    ("Instagram", INSTAGRAM),
    ("TikTok", TIKTOK),
    ("LinkedIn", LINKEDIN),
    ("YouTube", YOUTUBE),
    ("Sitio web", WEB),
]


@dataclass(frozen=True)
class Servicio:
    nombre: str
    etiqueta: str
    linea: str
    incluye: tuple[str, ...]
    mensaje: str


SERVICIOS: tuple[Servicio, ...] = (
    Servicio(
        "SAVA Stock", "Inventario y ventas con tu marca",
        "Sabes qué tienes, qué vendiste y qué debes pedir, cada día.",
        ("Vende escaneando o buscando el producto", "Te avisa antes de que algo se agote",
         "Ventas por tienda, Instagram y WhatsApp", "Cuadre de caja y reportes del mes"),
        "Hola SAVA, quiero saber cómo funciona SAVA Stock para mi negocio. Mi negocio y ciudad: ",
    ),
    Servicio(
        "SAVA NFC", "Más seguidores y reseñas",
        "Tus clientes acercan el celular y llegan a tus redes o a dejarte una reseña.",
        ("Una placa para tu mostrador o tus mesas", "Abre tu Instagram, WhatsApp o reseñas de Google",
         "Funciona sin apps: solo acercar el celular", "La programamos con tu enlace"),
        "Hola SAVA, quiero saber cómo funcionan las etiquetas SAVA NFC para mi negocio. Mi negocio y ciudad: ",
    ),
    Servicio(
        "SAVA Setup", "Instalación y capacitación",
        "Vamos a tu local, dejamos todo funcionando y enseñamos a tu equipo.",
        ("Configuramos tus computadores y celulares", "Cargamos tu inventario inicial",
         "Capacitamos a tu equipo con ejercicios reales", "Te dejamos el manual de uso"),
        "Hola SAVA, quiero saber cómo funciona la instalación SAVA Setup. Mi negocio y ciudad: ",
    ),
    Servicio(
        "SAVA Care", "Soporte y mejoras",
        "Tu programa siempre funcionando, con alguien que te responde.",
        ("Soporte directo por WhatsApp", "Copias de seguridad de tu información",
         "Corrección de fallas", "Mejoras al programa cada mes"),
        "Hola SAVA, quiero saber cómo funciona el soporte SAVA Care. Mi negocio y ciudad: ",
    ),
)


@dataclass(frozen=True)
class Plan:
    nombre: str
    para_quien: str
    incluye: tuple[str, ...]


PLANES: tuple[Plan, ...] = (
    Plan(
        "SAVA Basic", "Para empezar a ordenar el negocio hoy mismo, con un programa listo.",
        ("Venta con lector de código de barras", "Inventario con alertas y pedido sugerido",
         "Cuadre de caja y reportes en PDF", "Un acceso con clave · identidad SAVA"),
    ),
    Plan(
        "SAVA Stock", "Para el negocio que quiere el programa con su propia marca y a su medida.",
        ("Todo lo de Basic", "Logo, colores y catálogo de tu negocio",
         "Campos y flujos a la medida", "Resumen del negocio con IA"),
    ),
    Plan(
        "Licencia SAVA", "Para operaciones con varios usuarios, bodega y mostrador.",
        ("Uso permanente del programa", "Usuarios por rol (vendedor, administrador)",
         "Trazabilidad entre usuarios", "Implementación personalizada"),
    ),
)


@dataclass(frozen=True)
class Cliente:
    nombre: str
    logo: str
    descripcion: str
    instagram: str


# Solo negocios con autorización escrita del dueño (misma lista de la web oficial).
CLIENTES: tuple[Cliente, ...] = (
    Cliente("Ola Tata", "clientes/olatata.jpg", "Bolsos y accesorios · Buga y Tuluá",
            "https://www.instagram.com/olatata_1"),
    Cliente("Apple CellPro", "clientes/applecellpro.png", "Celulares y servicio técnico · Buga",
            "https://www.instagram.com/applecellpro"),
    Cliente("Buga Accesorios", "clientes/bugaaccesorios.png", "Accesorios y servicio técnico · Buga",
            "https://www.instagram.com/bugaaccesorios"),
    Cliente("NuwandaPlay", "clientes/nuwandaplay.jpg", "Figuras y videojuegos · Buga",
            "https://www.instagram.com/nuwandaplay"),
    Cliente("Forro Motos", "clientes/forromotos.png", "Tapizados de motocicleta · Buga",
            "https://www.instagram.com/forro_motos_"),
    Cliente("Humo & Grill", "clientes/humogrill.png", "Ahumados y parrilla · Buga",
            "https://www.instagram.com/humogrill09"),
)

NOTA_DIAN = "SAVA trabaja junto a tu facturador electrónico (Alegra, Siigo u otro); no emite factura ante la DIAN."


def enlace_whatsapp(mensaje: str = "") -> str:
    """Enlace directo al WhatsApp de SAVA con el mensaje ya escrito."""
    texto = " ".join(str(mensaje).split())
    return f"https://wa.me/{WHATSAPP}" + (f"?text={quote(texto)}" if texto else "")


def mensaje_soporte(negocio: str = "", pantalla: str = "", detalle: str = "") -> str:
    """Mensaje para reportar una falla: dice qué programa, qué negocio y dónde pasó."""
    partes = [f"Hola SAVA, necesito soporte con {PRODUCTO}."]
    if negocio:
        partes.append(f"Negocio: {negocio}.")
    if pantalla:
        partes.append(f"Pantalla: {pantalla}.")
    if detalle:
        partes.append(f"Qué pasó: {str(detalle)[:300]}")
    else:
        partes.append("Qué pasó: ")
    return " ".join(partes)


def enlace_soporte(negocio: str = "", pantalla: str = "", detalle: str = "") -> str:
    return enlace_whatsapp(mensaje_soporte(negocio, pantalla, detalle))


def enlace_cotizacion(plan: str = "SAVA Basic") -> str:
    return enlace_whatsapp(f"Hola SAVA, vi la demo de {PRODUCTO} y quiero cotizar {plan} para mi negocio. "
                           "Mi negocio y ciudad: ")


def enlace_diagnostico() -> str:
    return enlace_whatsapp("Hola SAVA, quiero mi diagnóstico gratis de 30 min. Mi negocio y ciudad: ")
