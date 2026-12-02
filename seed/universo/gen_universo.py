"""Genera el universo ficticio de Keepsy (determinístico, semilla fija).

Salida en seed/universo/data/:
  personas.json    – cada persona con vida, personalidad, apariencia, estilo de escritura
  relaciones.json  – vínculos (familia, amistad, odio, parejas, trabajo, fans...)
  famosos.json     – subconjunto influyente con categoría, alcance y polémicas
  empresas.json    – empresas ficticias con reputación, empleados y productos

    python seed/universo/gen_universo.py
"""
from __future__ import annotations

import json
import random
import unicodedata
from datetime import date, timedelta
from pathlib import Path

R = random.Random(2026)
HOY = date(2026, 11, 29)
OUT = Path(__file__).parent / "data"

# ---------------------------------------------------------------- pools
NOM_M = """Mateo Santiago Benjamín Joaquín Tomás Lautaro Thiago Bautista Felipe Valentín Agustín Nicolás
Facundo Franco Gonzalo Ignacio Juan Lucas Martín Matías Maximiliano Pablo Rodrigo Sebastián Tobías
Bruno Emiliano Ezequiel Federico Gastón Hernán Julián Leandro Marcos Mariano Ramiro Simón Alejo
Ciro Dante Elías Gael Iván Jeremías Lisandro Manuel Octavio Renzo Salvador Teo Uriel Vicente
Diego Carlos Jorge Roberto Ricardo Alberto Eduardo Héctor Osvaldo Rubén Raúl Norberto Hugo Oscar
Daniel Fernando Gustavo Sergio Claudio Marcelo Andrés Esteban Damián Cristian Luciano Patricio""".split()
NOM_F = """Sofía Valentina Martina Catalina Emilia Olivia Isabella Mía Delfina Lucía Agustina Camila
Julieta Florencia Micaela Victoria Antonella Josefina Milagros Rocío Abril Pilar Renata Morena
Zoe Bianca Ámbar Jazmín Lola Malena Paloma Candela Clara Constanza Daniela Elena Guadalupe
Inés Juana Lara Luz Magdalena Nina Paula Romina Sabrina Tamara Ursula Vera Ximena Ailén
María Silvia Graciela Norma Susana Beatriz Marta Liliana Alicia Mónica Patricia Claudia Laura
Gabriela Verónica Carolina Andrea Natalia Mariana Cecilia Soledad Lorena Vanesa Celeste Noelia""".split()
NOM_NB = "Alex Ari Cami Sasha Noa Tali Robin Juli Eli Andy".split()
APELLIDOS = """González Rodríguez Fernández López Martínez Díaz Pérez Sánchez Romero Sosa Álvarez Torres
Ruiz Ramírez Flores Benítez Acosta Medina Herrera Suárez Aguirre Giménez Gutiérrez Pereyra Rojas
Molina Castro Ortiz Silva Núñez Luna Juárez Cabrera Ríos Ferreyra Godoy Morales Domínguez Moreno
Peralta Vega Carrizo Quiroga Castillo Ledesma Muñoz Ojeda Ponce Vera Vázquez Villalba Cardozo
Navarro Coronel Figueroa Correa Cáceres Vargas Paz Bustos Miranda Arias Ibáñez Mansilla Rossi
Ferrari Bianchi Romano Colombo Ricci Marino Greco Bruno Gallo Conti Costa Mancini Lombardi
Fontana Moretti Barbieri Esposito Rinaldi Caruso Ferraro Galli Martini Leone Longo Gentile
Schmidt Müller Weber Fischer Wagner Becker Hoffmann Klein Cohen Levy Friedman Katz Goldberg
Nakamura Tanaka Kim Park Chen Wang Khoury Haddad Saab Nasser O'Connor Murphy Kelly Walsh Dubois
Lefebvre Moreau Laurent Petit Durand Kowalski Novak Ivanov Popescu Santos Oliveira Souza Lima""".split()
CIUDADES = [("Palermo, CABA", 18), ("Belgrano, CABA", 8), ("Caballito, CABA", 8), ("Villa Crespo, CABA", 7),
            ("San Telmo, CABA", 4), ("Recoleta, CABA", 6), ("Almagro, CABA", 5), ("Núñez, CABA", 4),
            ("Vicente López", 5), ("San Isidro", 5), ("Tigre", 3), ("Quilmes", 4), ("Lanús", 3), ("Morón", 3),
            ("La Plata", 6), ("Rosario", 7), ("Córdoba", 8), ("Mendoza", 5), ("Mar del Plata", 4),
            ("Bariloche", 2), ("Salta", 2), ("Neuquén", 2), ("Montevideo", 2), ("Madrid", 2), ("Barcelona", 1),
            ("Miami", 1), ("Berlín", 1)]
INTERESES = """fútbol running yoga crossfit escalada surf skate ciclismo pádel tenis básquet ajedrez
fotografía analógica cine de autor anime k-pop trap argentino rock nacional jazz tango cumbia techno
cocina vegana asado pastelería café de especialidad vino natural cerveza artesanal mixología
videojuegos retro esports Minecraft rol de mesa programación IA cripto finanzas personales
jardinería plantas de interior gatos perros astrología tarot meditación lectura poesía escritura
moda vintage thrifting tatuajes maquillaje skincare arquitectura diseño gráfico ilustración
viajes mochileros camping astronomía historia política memes true crime podcasts teatro stand-up
coleccionar vinilos Fórmula 1 autos clásicos pesca bricolaje voluntariado reciclaje""".split()
# algunos intereses son de 2+ palabras: rearmar
INTERESES = [i.replace("_", " ") for i in """fútbol running yoga crossfit escalada surf skate ciclismo pádel tenis
básquet ajedrez fotografía_analógica cine_de_autor anime k-pop trap_argentino rock_nacional jazz tango cumbia
techno cocina_vegana asado pastelería café_de_especialidad vino_natural cerveza_artesanal mixología videojuegos
retrogaming esports Minecraft rol_de_mesa programación IA cripto finanzas_personales jardinería plantas gatos
perros astrología tarot meditación lectura poesía escritura moda_vintage thrifting tatuajes maquillaje skincare
arquitectura diseño_gráfico ilustración viajes camping astronomía historia política memes true_crime podcasts
teatro stand-up vinilos Fórmula_1 autos_clásicos pesca bricolaje voluntariado reciclaje""".split()]

RASGOS = {  # rasgo: (valencia, efecto en escritura)
    "extrovertide": (1, "emojis"), "introvertide": (0, "corto"), "sarcástique": (0, "ironía"),
    "dulce": (1, "cariñoso"), "competitive": (0, "intenso"), "perfeccionista": (0, "formal"),
    "caótique": (0, "typos"), "leal": (1, "cariñoso"), "chismose": (0, "chisme"), "dramátique": (0, "mayúsculas"),
    "generose": (1, "cariñoso"), "envidiose": (-1, "ironía"), "ambiciose": (0, "formal"), "relajade": (1, "minúsculas"),
    "ansiose": (0, "muchos mensajes"), "optimista": (1, "emojis"), "pesimista": (-1, "corto"), "rencorose": (-1, "frío"),
    "divertide": (1, "jaja"), "nerd": (0, "precisión"), "romántique": (1, "cariñoso"), "impulsive": (0, "mayúsculas"),
    "tímide": (0, "corto"), "manipuladore": (-1, "formal"), "honeste": (1, "directo"), "mentirose": (-1, "evasivo"),
    "hipocondríaque": (0, "muchos mensajes"), "aventurere": (1, "emojis"), "controladore": (-1, "intenso"),
    "solidarie": (1, "cariñoso"), "vanidose": (-1, "emojis"), "terco": (0, "directo"), "curiose": (1, "preguntas"),
}

def genero_txt(palabra: str, g: str) -> str:
    """'dulce'→igual; 'extrovertide'→extrovertido/a/e según género."""
    if palabra.endswith("ide") or palabra.endswith("ique") or palabra.endswith("ose") or palabra.endswith("ade") or palabra.endswith("ere") or palabra.endswith("ore") or palabra.endswith("ie") or palabra.endswith("ive") or palabra == "competitive":
        base = palabra[:-1]
        if palabra.endswith("ique"):
            base = palabra[:-3]
            return base + {"m": "co", "f": "ca", "nb": "que"}[g]
        if palabra.endswith("ore"):
            return palabra[:-1] + {"m": "", "f": "a", "nb": "e"}[g]
        return base + {"m": "o", "f": "a", "nb": "e"}[g]
    return palabra

PELO = ["pelo castaño corto", "pelo negro largo y lacio", "pelo rubio ondulado", "pelo rizado castaño oscuro",
        "rapado", "pelo pelirrojo con flequillo", "pelo canoso corto", "pelo teñido de rosa pastel",
        "rastas largas", "melena castaña con reflejos", "pelo negro corto con fade", "calvo con barba tupida",
        "pelo platinado", "trenzas cosidas", "mullet castaño", "rodete despeinado", "pelo azul eléctrico corto",
        "pelo gris plateado largo", "bob negro recto", "pelo castaño claro atado en cola"]
OJOS = ["ojos marrones", "ojos verdes", "ojos celestes", "ojos color miel", "ojos negros", "ojos grises"]
PIEL = ["piel muy clara con pecas", "piel clara", "piel trigueña", "piel morena", "piel oscura", "piel oliva"]
CONTEXTURA = ["delgade", "atlétique", "robuste", "de contextura media", "alte y flaque", "baje y fornide", "con curvas"]
CONTEXTURA_G = {"m": ["delgado", "atlético", "robusto", "de contextura media", "alto y flaco", "bajo y fornido"],
                "f": ["delgada", "atlética", "robusta", "de contextura media", "alta y flaca", "baja y fornida", "con curvas"],
                "nb": ["delgade", "atlétique", "de contextura media", "alte y flaque"]}
DISTINTIVO = ["anteojos de marco grueso", "un piercing en la nariz", "tatuajes en el brazo", "una sonrisa con hoyuelos",
              "una cicatriz en la ceja", "lunar sobre el labio", "pecas marcadas", "barba candado", "aros grandes dorados",
              "gorra de lana siempre puesta", "anteojos redondos finos", "un diente un poco torcido", "septum",
              "ojeras marcadas", "bigote prolijo", "uñas largas pintadas", "nada en especial"]
ROPA = ["streetwear oversize", "ropa deportiva", "estilo minimalista en tonos neutros", "camisas de lino",
        "look vintage de feria americana", "traje formal", "ropa de trabajo manchada de pintura", "estética dark total black",
        "colores vibrantes y estampados", "estilo preppy", "buzos de bandas de rock", "look boho con accesorios",
        "uniforme de oficina", "ropa técnica de montaña"]

OCUPACIONES = {  # ocupación: sector
    "desarrollador/a de software": "tech", "diseñador/a UX": "tech", "data scientist": "tech", "QA tester": "tech",
    "product manager": "tech", "community manager": "medios", "periodista": "medios", "editor/a de video": "medios",
    "fotógrafo/a": "medios", "contador/a": "finanzas", "analista financiero/a": "finanzas", "cajero/a de banco": "finanzas",
    "abogado/a": "servicios", "médico/a clínico/a": "salud", "enfermero/a": "salud", "psicólogo/a": "salud",
    "odontólogo/a": "salud", "farmacéutico/a": "salud", "docente de primaria": "educacion", "profesor/a de secundaria": "educacion",
    "investigador/a del CONICET": "educacion", "chef": "gastronomia", "mozo/a": "gastronomia", "barista": "gastronomia",
    "bartender": "gastronomia", "repartidor/a": "logistica", "chofer de app": "logistica", "camionero/a": "logistica",
    "arquitecto/a": "construccion", "albañil": "construccion", "electricista": "construccion", "plomero/a": "construccion",
    "vendedor/a de ropa": "retail", "encargado/a de local": "retail", "emprendedor/a de e-commerce": "retail",
    "agente inmobiliario/a": "servicios", "peluquero/a": "belleza", "maquillador/a": "belleza", "tatuador/a": "belleza",
    "personal trainer": "deporte", "músico/a de sesión": "entretenimiento", "actor/actriz de teatro": "entretenimiento",
    "estudiante universitario/a": "estudiante", "estudiante secundario/a": "estudiante", "jubilado/a": "jubilado",
    "ama/o de casa": "hogar", "desempleado/a buscando trabajo": "ninguno", "veterinario/a": "salud", "mecánico/a": "servicios",
    "ingeniero/a agrónomo/a": "agro", "productor/a agropecuario/a": "agro", "empleado/a público/a": "estado",
    "policía": "estado", "bombero/a voluntario/a": "estado", "piloto de avión": "logistica", "azafata/o": "logistica",
}
UNIVERSIDADES = ["UBA", "UTN", "ITBA", "UNLP", "UNC", "UNR", "Di Tella", "UADE", "UCA", "San Andrés", "UNCuyo"]

# ---------------------------------------------------------------- famosos y empresas (escritos a mano)
FAMOSOS = [
    dict(nombre="Valentina", apellido="Ferraro", username="valeferraro", genero="f", edad=29, cat="actriz",
         alcance=4_200_000, ciudad="Palermo, CABA",
         resumen="Protagonista de la serie 'Medianoche en Boedo'. Ganó un Martín Fierro a los 24. Vive bajo el ojo de los paparazzi.",
         polemica="Rumores de romance con su coprotagonista casado, Tomás Reyes."),
    dict(nombre="Tomás", apellido="Reyes", username="tomasreyes.ok", genero="m", edad=38, cat="actor",
         alcance=2_100_000, ciudad="San Isidro",
         resumen="Galán de telenovelas de los 2010, hoy actor de cine independiente. Casado con la chef Lucía Bianchi.",
         polemica="Las fotos con Valentina Ferraro en Punta del Este."),
    dict(nombre="Bruno", apellido="Galli", username="brunoplays", genero="m", edad=24, cat="streamer",
         alcance=3_600_000, ciudad="Villa Crespo, CABA",
         resumen="Streamer de variedades y Minecraft. Organiza 'La Isla de Bruno', un evento con 40 creadores. Hijo de un taxista de Lanús.",
         polemica="Promocionó un casino online y después pidió perdón llorando en vivo."),
    dict(nombre="Ámbar", apellido="Kim", username="ambarkim", genero="f", edad=22, cat="streamer",
         alcance=1_800_000, ciudad="Belgrano, CABA",
         resumen="Streamer de esports y cosplay. Capitana del equipo femenino de Valorant 'Nébula'.",
         polemica="Pelea pública eterna con Bruno Galli por un torneo amañado en 2024."),
    dict(nombre="Ricardo", apellido="Montenegro", username="rmontenegro", genero="m", edad=57, cat="empresario",
         alcance=650_000, ciudad="Recoleta, CABA",
         resumen="Fundador de Grupo Montenegro (inmobiliaria Altura y cadena Super Cielo). Hizo su primera fortuna con lavaderos de autos.",
         polemica="Investigado por despidos masivos y un edificio sin habilitación que se derrumbó parcialmente."),
    dict(nombre="Camila", apellido="Nakamura", username="caminakamura", genero="f", edad=33, cat="empresaria",
         alcance=900_000, ciudad="Palermo, CABA",
         resumen="CEO y cofundadora de Pampa Pay, la fintech unicornio. Ex ITBA, dio una TED sobre fracasar rápido.",
         polemica="Ex socios la acusan de haberlos sacado de la empresa con una cláusula oculta."),
    dict(nombre="Lucía", apellido="Bianchi", username="lubianchi.cocina", genero="f", edad=36, cat="chef",
         alcance=1_300_000, ciudad="San Isidro",
         resumen="Chef con programa propio 'Fuego Lento' y restaurante Brasa Bianchi. Esposa de Tomás Reyes.",
         polemica="Ex empleados denunciaron jornadas de 14 horas en su restaurante."),
    dict(nombre="Dante", apellido="Ojeda", username="dante.ojeda", genero="m", edad=41, cat="polémico",
         alcance=1_100_000, ciudad="Morón",
         resumen="Ex panelista de TV convertido en 'opinólogo' digital. Sus videos indignados son tendencia cada semana.",
         polemica="Fue suspendido de dos plataformas. Tiene juicios con media farándula."),
    dict(nombre="Renata", apellido="Sosa", username="renatasosa", genero="f", edad=27, cat="cantante",
         alcance=5_000_000, ciudad="Córdoba",
         resumen="Cantante de cuarteto-pop. Su tema 'Fernet y Lágrimas' fue el más escuchado del año.",
         polemica="Su ex productor dice que él escribió todos sus hits."),
    dict(nombre="Lisandro", apellido="Paz", username="lichapaz10", genero="m", edad=26, cat="futbolista",
         alcance=2_800_000, ciudad="Rosario",
         resumen="Volante de Atlético Rosario Central... perdón, del Club Atlético Ribera. Convocado a la selección sub-23.",
         polemica="Video en un boliche la noche antes de la final perdida."),
    dict(nombre="Paloma", apellido="Lombardi", username="palomalombardi", genero="f", edad=31, cat="influencer",
         alcance=2_400_000, ciudad="Nordelta" if False else "Tigre",
         resumen="Influencer de lifestyle y maternidad. Muestra su casa en Nordelta y a sus mellizos.",
         polemica="Le descubrieron fotos retocadas y una 'rutina natural' patrocinada por cirugías."),
    dict(nombre="Hernán", apellido="Castillo", username="hernancastillo.periodista", genero="m", edad=49, cat="periodista",
         alcance=780_000, ciudad="Caballito, CABA",
         resumen="Periodista de investigación. Destapó el caso de los edificios de Montenegro.",
         polemica="Lo acusan de operar para un partido político."),
    dict(nombre="Graciela", apellido="Medina", username="gracemedina.oficial", genero="f", edad=58, cat="política",
         alcance=430_000, ciudad="La Plata",
         resumen="Concejala y precandidata a intendenta. Ex maestra rural. Tiene fama de incorruptible.",
         polemica="Su sobrino trabaja en el municipio y la oposición no lo suelta."),
    dict(nombre="Ezequiel", apellido="Weber", username="ezeweber.fit", genero="m", edad=30, cat="fitness",
         alcance=1_500_000, ciudad="Mar del Plata",
         resumen="Coach fitness y dueño de la marca de suplementos Forja. Rutinas a las 5 AM.",
         polemica="ANMAT clausuró un lote de su proteína por contener cafeína no declarada."),
    dict(nombre="Sasha", apellido="Moreau", username="sasha.moreau", genero="nb", edad=25, cat="artista",
         alcance=620_000, ciudad="San Telmo, CABA",
         resumen="Ilustradore y artista digital. Sus murales están en medio Buenos Aires. Activista de diversidad.",
         polemica="Una marca grande le copió un diseño y le ganó el juicio."),
    dict(nombre="Federico", apellido="Haddad", username="fedehaddad", genero="m", edad=35, cat="comediante",
         alcance=1_900_000, ciudad="Almagro, CABA",
         resumen="Stand-up con especial en streaming 'Mi Vieja Tenía Razón'. Hace giras por todo el país.",
         polemica="Un chiste sobre los cordobeses le costó un boicot de dos semanas."),
    dict(nombre="Abril", apellido="Rossi", username="abrilrossi.moda", genero="f", edad=23, cat="modelo",
         alcance=1_200_000, ciudad="Recoleta, CABA",
         resumen="Modelo y cara de la marca de ropa Trama. Hija de un ex futbolista.",
         polemica="Se peleó en vivo con Paloma Lombardi en una gala."),
    dict(nombre="Martín", apellido="Kowalski", username="martinkowalski.dev", genero="m", edad=28, cat="tech influencer",
         alcance=450_000, ciudad="Córdoba",
         resumen="Programador y divulgador. Videos de IA y 'cómo conseguí trabajo remoto en USD'. Trabaja en Pampa Pay.",
         polemica="Vendía un curso de 'trading con IA' que nadie terminó."),
    dict(nombre="Norma", apellido="Fontana", username="abuela.norma", genero="f", edad=79, cat="influencer",
         alcance=980_000, ciudad="Quilmes",
         resumen="Abuela viral que cocina y reta a sus nietos en cámara. Su frase 'eso no es masa, querido' es meme.",
         polemica="Ninguna. Todo el mundo la ama. Salvo Dante Ojeda."),
    dict(nombre="Iván", apellido="Ivanov", username="ivan.ivanov.dj", genero="m", edad=32, cat="DJ",
         alcance=870_000, ciudad="Berlín",
         resumen="DJ de techno nacido en Mar del Plata, residente en Berlín. Toca en festivales de Europa.",
         polemica="Canceló una fecha en Buenos Aires con las entradas vendidas."),
]

EMPRESAS = [
    dict(id="pampapay", nombre="Pampa Pay", username="pampapay", rubro="fintech", sector="finanzas", fundacion=2019,
         ciudad="Palermo, CABA", fundador="caminakamura", tamano=120,
         descripcion="Billetera virtual y tarjeta prepaga con cashback. Unicornio argentino.",
         reputacion=dict(score=3.6, nota="Querida por los usuarios jóvenes, criticada por bloqueos de cuenta sin aviso."),
         productos=["Tarjeta Pampa Black", "Pampa Invest (FCI en 1 click)", "Pagos con QR sin comisión"]),
    dict(id="supercielo", nombre="Super Cielo", username="supercielo", rubro="supermercados", sector="retail", fundacion=1998,
         ciudad="Recoleta, CABA", fundador="rmontenegro", tamano=900,
         descripcion="Cadena de supermercados de barrio con 140 sucursales.",
         reputacion=dict(score=2.4, nota="Precios competitivos, pero conflictos sindicales y quejas por fruta podrida."),
         productos=["Miércoles de Cielo -30%", "Marca propia Celeste", "Delivery en 30 minutos"]),
    dict(id="altura", nombre="Altura Desarrollos", username="altura.desarrollos", rubro="inmobiliaria", sector="construccion",
         fundacion=2005, ciudad="Recoleta, CABA", fundador="rmontenegro", tamano=60,
         descripcion="Desarrolladora de torres premium con amenities.",
         reputacion=dict(score=1.8, nota="Caso del derrumbe parcial en Núñez. Compradores con obras paradas."),
         productos=["Torre Altura Libertador", "Lofts Altura Villa Crespo"]),
    dict(id="brasabianchi", nombre="Brasa Bianchi", username="brasabianchi", rubro="restaurante", sector="gastronomia",
         fundacion=2017, ciudad="San Isidro", fundador="lubianchi.cocina", tamano=35,
         descripcion="Restaurante de fuegos de la chef Lucía Bianchi. Reservas con 2 meses de espera.",
         reputacion=dict(score=4.1, nota="Comida espectacular; denuncias laborales en 2025."),
         productos=["Menú de pasos 'Ceniza'", "Provoleta ahumada", "Brunch de domingos"]),
    dict(id="forja", nombre="Forja Nutrition", username="forja.nutrition", rubro="suplementos", sector="deporte",
         fundacion=2021, ciudad="Mar del Plata", fundador="ezeweber.fit", tamano=25,
         descripcion="Suplementos deportivos 'hechos en Argentina'.",
         reputacion=dict(score=2.9, nota="Lote clausurado por ANMAT. Fans leales igual."),
         productos=["Whey Forja Dulce de Leche", "Pre-entreno Volcán", "Creatina Pura"]),
    dict(id="trama", nombre="Trama", username="trama.ropa", rubro="moda", sector="retail", fundacion=2012,
         ciudad="Palermo, CABA", fundador=None, tamano=80,
         descripcion="Marca de ropa urbana con locales en shoppings. Cara: Abril Rossi.",
         reputacion=dict(score=3.2, nota="Diseños lindos; acusada de copiarle a Sasha Moreau."),
         productos=["Colección Invierno 'Niebla'", "Campera puffer Trama Oversize", "Jeans Barrio"]),
    dict(id="nebula", nombre="Nébula Esports", username="nebula.gg", rubro="esports", sector="entretenimiento",
         fundacion=2020, ciudad="Belgrano, CABA", fundador="ambarkim", tamano=18,
         descripcion="Club de esports con equipos de Valorant, LoL y FIFA.",
         reputacion=dict(score=3.8, nota="Referente en esports femenino."),
         productos=["Camiseta oficial 2027", "Bootcamp Nébula Academy"]),
    dict(id="mate", nombre="Mate&Code", username="mateandcode", rubro="software factory", sector="tech", fundacion=2014,
         ciudad="Córdoba", fundador=None, tamano=150,
         descripcion="Software factory que exporta servicios a USA y Europa.",
         reputacion=dict(score=3.9, nota="Buen ambiente, sueldos en dólares, pero crunch en cada entrega."),
         productos=["Bootcamp Junior gratuito", "Mate&Code Cloud"]),
    dict(id="ribera", nombre="Club Atlético Ribera", username="clubribera", rubro="club de fútbol", sector="deporte",
         fundacion=1911, ciudad="Rosario", fundador=None, tamano=200,
         descripcion="Club de fútbol de primera división con 110 años de historia.",
         reputacion=dict(score=3.5, nota="Hinchada fiel, dirigencia polémica."),
         productos=["Camiseta Centenario", "Socio Digital Ribera"]),
    dict(id="cafeorbita", nombre="Café Órbita", username="cafeorbita", rubro="cafetería de especialidad", sector="gastronomia",
         fundacion=2018, ciudad="Villa Crespo, CABA", fundador=None, tamano=40,
         descripcion="Cadena de cafeterías de especialidad con tostadero propio.",
         reputacion=dict(score=4.4, nota="La favorita de los que trabajan remoto."),
         productos=["Blend Galaxia", "Alfajor de pistacho", "Cold brew de lata"]),
    dict(id="vialactea", nombre="Vía Láctea", username="vialactea.ar", rubro="lácteos", sector="agro", fundacion=1952,
         ciudad="Córdoba", fundador=None, tamano=600,
         descripcion="Láctea tradicional de Córdoba. Su dulce de leche está en todas las alacenas.",
         reputacion=dict(score=4.0, nota="Marca de confianza; criticada por subir precios por encima de la inflación."),
         productos=["Dulce de leche Repostero", "Yogur Proteico Vía+", "Leche Larga Vida Familiar"]),
    dict(id="rayo", nombre="Rayo Delivery", username="rayo.delivery", rubro="app de delivery", sector="logistica",
         fundacion=2020, ciudad="Caballito, CABA", fundador=None, tamano=300,
         descripcion="App de delivery y mandados.",
         reputacion=dict(score=2.1, nota="Repartidores en conflicto por las tarifas. Envíos rápidos, eso sí."),
         productos=["Rayo Plus (envíos gratis)", "Rayo Farmacia 24h"]),
    dict(id="noctambulo", nombre="Noctámbulo Records", username="noctambulo.records", rubro="sello discográfico",
         sector="entretenimiento", fundacion=2010, ciudad="Córdoba", fundador=None, tamano=22,
         descripcion="Sello de cuarteto y pop. Lanzó a Renata Sosa.",
         reputacion=dict(score=2.7, nota="Contratos leoninos, según varios artistas."),
         productos=["Gira 'Fernet y Lágrimas'", "Vinilo edición limitada"]),
    dict(id="canal9", nombre="Señal Urbana TV", username="senalurbana", rubro="canal de TV y streaming", sector="medios",
         fundacion=1989, ciudad="Palermo, CABA", fundador=None, tamano=250,
         descripcion="Canal de TV abierta que se reinventó como streaming. Produce 'Medianoche en Boedo'.",
         reputacion=dict(score=3.0, nota="Buenas series, programas de chimentos tóxicos."),
         productos=["Medianoche en Boedo T3", "Fuego Lento T5", "Urbana+ (suscripción)"]),
    dict(id="verdeurbano", nombre="Verde Urbano", username="verdeurbano.vivero", rubro="vivero", sector="retail",
         fundacion=2016, ciudad="Almagro, CABA", fundador=None, tamano=12,
         descripcion="Vivero de plantas de interior y talleres de huerta.",
         reputacion=dict(score=4.7, nota="Atención impecable. Los dueños son un amor."),
         productos=["Monstera variegata", "Kit huerta de balcón", "Taller de kokedamas"]),
    dict(id="hospitalsur", nombre="Hospital Privado del Sur", username="hospitaldelsur", rubro="salud", sector="salud",
         fundacion=1976, ciudad="Quilmes", fundador=None, tamano=400,
         descripcion="Hospital privado de alta complejidad del sur del conurbano.",
         reputacion=dict(score=3.4, nota="Buenos médicos, guardia colapsada."),
         productos=["Plan de chequeos anuales", "Telemedicina 24h"]),
    dict(id="escuelaalba", nombre="Colegio Alba", username="colegioalba", rubro="educación", sector="educacion",
         fundacion=1964, ciudad="Caballito, CABA", fundador=None, tamano=90,
         descripcion="Colegio bilingüe de jornada completa.",
         reputacion=dict(score=3.7, nota="Exigente. Los padres del grupo de WhatsApp son otra historia."),
         productos=["Inscripciones 2027 abiertas", "Campamento de 5to año"]),
    dict(id="andes", nombre="Aerolíneas Andes", username="aerolineas.andes", rubro="aerolínea low cost", sector="logistica",
         fundacion=2017, ciudad="Mendoza", fundador=None, tamano=350,
         descripcion="Low cost con vuelos a todo el país y Chile.",
         reputacion=dict(score=2.6, nota="Barata, pero cobra hasta por respirar. Demoras frecuentes."),
         productos=["Pasajes desde $19.999", "Ruta nueva Mendoza–Florianópolis"]),
    dict(id="bodegaluna", nombre="Bodega Luna Alta", username="bodegalunaalta", rubro="bodega", sector="agro",
         fundacion=1931, ciudad="Mendoza", fundador=None, tamano=70,
         descripcion="Bodega familiar de cuarta generación. Malbec de altura.",
         reputacion=dict(score=4.5, nota="Premiada internacionalmente."),
         productos=["Malbec Luna Alta Reserva", "Espumante Eclipse", "Visitas con almuerzo"]),
    dict(id="pixelforge", nombre="Pixel Forge Games", username="pixelforge.games", rubro="estudio de videojuegos",
         sector="tech", fundacion=2015, ciudad="La Plata", fundador=None, tamano=45,
         descripcion="Estudio indie. Su juego 'Pampa Noir' ganó premios en festivales.",
         reputacion=dict(score=4.2, nota="Comunidad muy fan; crunch en los lanzamientos."),
         productos=["Pampa Noir 2 (preventa)", "DLC 'La Cumbre'"]),
    dict(id="taller", nombre="Taller Mecánico Ponce Hnos.", username="ponce.hnos", rubro="taller mecánico",
         sector="servicios", fundacion=1984, ciudad="Lanús", fundador=None, tamano=8,
         descripcion="Taller familiar de barrio. 'Si no lo arreglamos, no se cobra'.",
         reputacion=dict(score=4.6, nota="Honestos, lentos, imprescindibles."),
         productos=["Service completo", "Revisión pre-VTV"]),
    dict(id="glow", nombre="Glow Lab", username="glowlab.skin", rubro="cosmética", sector="belleza", fundacion=2022,
         ciudad="Palermo, CABA", fundador="palomalombardi", tamano=20,
         descripcion="Skincare 'clean' de Paloma Lombardi.",
         reputacion=dict(score=2.8, nota="Packaging divino, precios inflados y dudas sobre los resultados."),
         productos=["Sérum Rocío", "Protector Solar Brisa FPS 50", "Kit Glow de 3 pasos"]),
]

# ---------------------------------------------------------------- helpers
def sin_tildes(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")

USADOS: set[str] = set()

def username_para(nombre: str, apellido: str, nac: int) -> str:
    n, a = sin_tildes(nombre).lower(), sin_tildes(apellido).lower().replace("'", "")
    opciones = [f"{n}.{a}", f"{n}{a}", f"{n}_{a}", f"{n[:4]}{a}", f"{n}.{a}{nac % 100:02d}", f"{a}.{n}",
                f"soy{n}{a[:3]}", f"{n}{R.choice(['_ok', '.real', 'xx', '.ok', '_ar', '.oficial'])}",
                f"{n}.{R.choice(['mate', 'chill', 'vibes', 'pampa', 'luz', 'nube', 'fuego', 'sur'])}", f"{n}{a}{R.randint(1, 999)}"]
    R.shuffle(opciones)
    opciones.sort(key=lambda u: len(u) > 18)
    for u in opciones:
        u = u[:30]
        if u not in USADOS:
            USADOS.add(u)
            return u
    u = f"{n}{a}{len(USADOS)}"[:30]
    USADOS.add(u)
    return u

def ciudad() -> str:
    return R.choices([c for c, _ in CIUDADES], [w for _, w in CIUDADES])[0]

def ocupacion_por_edad(edad: int) -> str:
    if edad < 18:
        return "estudiante secundario/a"
    if edad >= 67:
        return "jubilado/a" if R.random() < 0.8 else R.choice(["abogado/a", "médico/a clínico/a", "chef", "productor/a agropecuario/a"])
    if edad < 24 and R.random() < 0.55:
        return "estudiante universitario/a"
    return R.choice([o for o in OCUPACIONES if o not in ("jubilado/a", "estudiante secundario/a")])

def ocup_g(o: str, g: str) -> str:
    """'desarrollador/a' → según género."""
    if "/" not in o:
        return o
    palabras = []
    for w in o.split(" "):
        if "/" in w:
            a, b = w.split("/", 1)
            if b in ("a", "o"):
                fem = a[:-1] + "a" if a.endswith("o") else a + "a" if b == "a" else a[:-1] + "o"
                if b == "a":
                    w = {"m": a, "f": a[:-1] + "a" if a.endswith("o") else a + "a", "nb": a[:-1] + "e" if a.endswith("o") else a + "e"}[g]
                else:  # ama/o
                    w = {"m": a[:-1] + "o", "f": a, "nb": a[:-1] + "e"}[g]
            else:  # actor/actriz
                w = {"m": a, "f": b, "nb": a}[g]
        palabras.append(w)
    return " ".join(palabras)

def estilo_escritura(rasgos: list[str], edad: int) -> dict:
    efectos = {RASGOS[r][1] for r in rasgos}
    return dict(
        emojis=("emojis" in efectos or edad < 30) and "corto" not in efectos,
        minusculas=edad < 35 and ("minúsculas" in efectos or R.random() < 0.5),
        abrevia=edad < 30 or "typos" in efectos,
        risa=R.choice(["jajaja", "jsjsjs", "JAJAJA", "jajsjajs", "jaja"]) if edad < 45 else R.choice(["jaja", "ja ja", "jajaja"]),
        formal="formal" in efectos or edad > 60,
        mayus="mayúsculas" in efectos,
        audios=edad > 50 and R.random() < 0.5,
        tics=R.sample(["boludo", "posta", "nada", "re", "tipo", "literal", "dale", "obvio", "ni idea", "bueno",
                       "che", "mal", "a full", "un montón", "qué sé yo", "igual"], 3),
    )

def apariencia(g: str, edad: int) -> dict:
    pelo = R.choice(PELO)
    if edad > 60 and R.random() < 0.7:
        pelo = R.choice(["pelo canoso corto", "pelo gris plateado largo", "pelo blanco con permanente", "calvo con barba tupida" if g == "m" else "pelo canoso recogido"])
    if g == "m" and "uñas" in pelo:
        pelo = "pelo castaño corto"
    return dict(pelo=pelo, ojos=R.choice(OJOS), piel=R.choice(PIEL),
                contextura=R.choice(CONTEXTURA_G[g]),
                distintivo=R.choice(DISTINTIVO), ropa=R.choice(ROPA))

EVENTOS_VIDA = [
    "se mudó de {origen} a {ciudad} a los {e1} años", "perdió a su {fam} cuando tenía {e1}", "vivió dos años en {lejos}",
    "abandonó {carrera} en {uni} y no se arrepiente", "se recibió de {carrera} en {uni}", "ganó un torneo de {interes} a los {e1}",
    "tuvo un accidente en moto a los {e1} y se recuperó de milagro", "sobrevivió a un incendio en su primer departamento",
    "fue a Qatar 2022 con plata ahorrada en 5 años", "trabajó en un crucero por el Caribe", "estuvo en un reality que nadie vio",
    "adoptó un {mascota} llamado {nombre_mascota}", "se casó a los {e1} y se divorció a los {e2}", "tiene un emprendimiento de {emprende}",
    "fue campeón/a provincial de {deporte} en la secundaria", "superó una depresión con terapia y {interes}",
    "le robaron el celular 4 veces el mismo año", "hizo el Camino de Santiago", "se ganó un auto en una rifa del club",
    "vivió en una van durante 8 meses", "aprendió japonés solo/a por el anime", "fundó una banda que tocó en Cosquín Rock",
    "renunció a un trabajo corporativo para dedicarse a {interes}", "cuida a su {fam} enfermo/a", "fue abanderado/a en el colegio",
    "lo/la echaron de un trabajo por un tuit", "estuvo a punto de casarse y cancelaron todo a una semana",
    "descubrió a los {e1} que tenía un/a medio/a hermano/a", "se cruzó con Renata Sosa en un aeropuerto y no la reconoció",
]
MASCOTAS = ["gato", "perro", "conejo", "loro", "galgo rescatado", "salchicha", "gato negro"]
N_MASCOTA = ["Milanesa", "Pancho", "Luna", "Toto", "Ñoqui", "Frida", "Messi", "Pepa", "Batata", "Chimi", "Olivia", "Fideo"]
CARRERAS = ["Ingeniería Informática", "Medicina", "Derecho", "Diseño Gráfico", "Psicología", "Arquitectura", "Economía",
            "Comunicación", "Letras", "Biología", "Ingeniería Industrial", "Bioquímica", "Música", "Cine"]
EMPRENDE = ["velas aromáticas", "tortas por encargo", "remeras estampadas", "cerveza casera", "joyería de plata",
            "macetas pintadas", "clases de guitarra online", "budines", "ropa para perros", "stickers"]

def historia(p: dict) -> list[str]:
    n = R.randint(2, 4)
    evs = []
    for plantilla in R.sample(EVENTOS_VIDA, n):
        e1 = R.randint(max(6, p["edad"] - 40), max(7, p["edad"] - 1))
        e2 = min(p["edad"], e1 + R.randint(2, 9))
        if "se casó" in plantilla and p["edad"] < 25:
            continue
        evs.append(plantilla.format(origen=ciudad(), ciudad=p["ciudad"], e1=e1, e2=e2, fam=R.choice(["padre", "madre", "abuelo", "abuela", "hermano", "mejor amigo"]),
                                    lejos=R.choice(["Barcelona", "Sídney", "Berlín", "Ciudad de México", "Nueva Zelanda", "Tokio", "Miami"]),
                                    carrera=R.choice(CARRERAS), uni=R.choice(UNIVERSIDADES), interes=R.choice(p["intereses"]),
                                    mascota=R.choice(MASCOTAS), nombre_mascota=R.choice(N_MASCOTA), emprende=R.choice(EMPRENDE),
                                    deporte=R.choice(["natación", "hockey", "vóley", "atletismo", "judo", "básquet"])))
    return [ajustar_genero(e, p["genero"]) for e in evs]

def ajustar_genero(t: str, g: str) -> str:
    for a, b in [("campeón/a", ("campeón", "campeona", "campeone")), ("solo/a", ("solo", "sola", "sole")),
                 ("abanderado/a", ("abanderado", "abanderada", "abanderade")), ("lo/la", ("lo", "la", "le")),
                 ("enfermo/a", ("enfermo", "enferma", "enfermo")), ("un/a medio/a hermano/a", ("un medio hermano",) * 3)]:
        t = t.replace(a, b[{"m": 0, "f": 1, "nb": 2}[g]])
    return t

BIOS = [
    "{emoji} {interes1} · {interes2}\n📍 {ciudad_corta}", "{ocupacion} de día, {interes1} de noche {emoji}",
    "{frase}", "{ocupacion} · {uni}\n{emoji} {interes1}", "📍{ciudad_corta} | {interes1} | {interes2} | {interes3}",
    "si me ves en {lugar}, saludá {emoji}", "{frase}\n{ocupacion}", "mamá/papá de {nombre_mascota} 🐾 · {interes1}",
    "{interes1} 🫶 {interes2}\nno contesto DMs de cripto", "{ocupacion}. Opiniones mías. {emoji}",
]
FRASES_BIO = ["la vida es corta, comé el postre", "en modo avión desde 1998", "hablo mucho, escucho más", "nunca digas nunca (salvo a la mayonesa)",
              "intentando no ser el personaje secundario de mi propia vida", "café, caos y buena música", "todo pasa, menos la birome que presté",
              "yo no elegí ser así, me eligió el horóscopo", "fan de las siestas largas y los planes cortos", "un día a la vez ✨",
              "acá subo lo que no le muestro a mi vieja", "de Boedo al mundo", "a veces poeta, siempre impuntual", "vivo de mates y buenas intenciones"]
EMOJIS = "✨🌿🔥🌙☕🎧📷🍷⚽🎮🖤💫🌊🌻🍕🐾🎨🧉🎸"

def bio_para(p: dict) -> str:
    b = R.choice(BIOS).format(emoji=R.choice(EMOJIS), interes1=p["intereses"][0], interes2=p["intereses"][1],
                              interes3=p["intereses"][-1], ciudad_corta=p["ciudad"].split(",")[0], ocupacion=p["ocupacion"].capitalize(),
                              uni=R.choice(UNIVERSIDADES), frase=R.choice(FRASES_BIO), lugar=R.choice(["el super", "Cosquín", "la cancha", "un recital", "el gym"]),
                              nombre_mascota=R.choice(N_MASCOTA))
    b = b.replace("mamá/papá", {"m": "papá", "f": "mamá", "nb": "mapadre"}[p["genero"]])
    if p["edad"] > 60:
        b = R.choice([f"Orgullosa abuela de {R.randint(2, 7)} nietos 💕" if p["genero"] == "f" else f"Abuelo chocho de {R.randint(2, 7)} nietos",
                      f"{p['ocupacion'].capitalize()}. {p['ciudad']}.", "Dios, familia y asado.", f"Hincha de Ribera desde {HOY.year - p['edad'] + 6}"])
    return b[:255]

# ---------------------------------------------------------------- construcción de personas
PERSONAS: list[dict] = []

def nueva_persona(*, genero=None, edad=None, apellido=None, ciudad_=None, nombre=None, extra=None) -> dict:
    g = genero or R.choices(["m", "f", "nb"], [48, 48, 4])[0]
    nombre = nombre or R.choice({"m": NOM_M, "f": NOM_F, "nb": NOM_NB}[g])
    if g == "nb" and R.random() < 0.4:
        nombre = R.choice(NOM_M + NOM_F)
    apellido = apellido or R.choice(APELLIDOS)
    edad = edad if edad is not None else R.choices([R.randint(14, 19), R.randint(20, 29), R.randint(30, 44), R.randint(45, 64), R.randint(65, 88)], [12, 34, 28, 18, 8])[0]
    nac = HOY - timedelta(days=edad * 365 + R.randint(0, 364))
    rasgos = R.sample(list(RASGOS), 3)
    p = dict(id=len(PERSONAS) + 1, nombre=nombre, apellido=apellido, genero=g, edad=edad, fecha_nacimiento=nac.isoformat(),
             ciudad=ciudad_ or ciudad(), intereses=R.sample(INTERESES, 4),
             personalidad=dict(rasgos=[genero_txt(r, g) for r in rasgos], rasgos_base=rasgos,
                               valencia=sum(RASGOS[r][0] for r in rasgos)),
             apariencia=apariencia(g, edad))
    p["ocupacion"] = ocup_g(ocupacion_por_edad(edad), g)
    p["username"] = username_para(nombre, apellido, nac.year)
    p["email"] = f"{p['username']}@demo.gaelcloud.org"
    p["estilo"] = estilo_escritura(rasgos, edad)
    p["historia"] = historia(p)
    p["es_privada"] = R.random() < (0.35 if edad < 25 else 0.2)
    p["famoso"] = None
    p["empresa_id"] = None
    if extra:
        p.update(extra)
    p["bio"] = bio_para(p)
    PERSONAS.append(p)
    return p

RELS: list[dict] = []
_pares: set[tuple] = set()

def rel(a: dict, b: dict, tipo: str, historia_: str = "", dirigido=False, intensidad=None):
    if a["id"] == b["id"]:
        return
    k = (a["id"], b["id"], tipo) if dirigido else (min(a["id"], b["id"]), max(a["id"], b["id"]), tipo)
    if k in _pares:
        return
    _pares.add(k)
    RELS.append(dict(a=a["id"], b=b["id"], tipo=tipo, dirigido=dirigido,
                     intensidad=intensidad if intensidad is not None else R.randint(3, 10), historia=historia_))

def tiene_rel(a, b, tipos=None):
    for r in RELS:
        if {r["a"], r["b"]} == {a["id"], b["id"]} and (tipos is None or r["tipo"] in tipos):
            return True
    return False

# --- famosos primero (para que tengan ids bajos y familias propias)
FAM_BY_USER = {}
for f in FAMOSOS:
    USADOS.add(f["username"])
    p = nueva_persona(genero=f["genero"], edad=f["edad"], apellido=f["apellido"], nombre=f["nombre"], ciudad_=f["ciudad"])
    USADOS.discard(p["username"])
    p["username"], p["email"] = f["username"], f"{f['username']}@demo.gaelcloud.org"
    p["famoso"] = dict(categoria=f["cat"], seguidores_reales=f["alcance"], resumen=f["resumen"], polemica=f["polemica"])
    p["historia"] = [f["resumen"]] + p["historia"][:2]
    p["es_privada"] = False
    p["ocupacion"] = f["cat"]
    p["bio"] = {"actriz": "Actriz 🎬 'Medianoche en Boedo' · Management: prensa@ferraro.test",
                "actor": "Actor. Padre. Lector lento.", "streamer": "🔴 en vivo todas las noches · /brunoplays",
                "empresario": "Fundador Grupo Montenegro. Trabajo, familia, Argentina.",
                "empresaria": "CEO @pampapay · ex-ITBA · Fracasá rápido, aprendé más rápido.",
                "chef": "Chef 🔥 'Fuego Lento' · @brasabianchi", "polémico": "Digo lo que nadie se anima. Bancame o bloqueame.",
                "cantante": "🎤 'Fernet y Lágrimas' ya disponible · Gira 2027 🎟️", "futbolista": "⚽ #10 @clubribera · 🇦🇷 Sub-23",
                "influencer": "lifestyle · mellizos 👶👶 · @glowlab.skin" if f["username"] == "palomalombardi" else "La abuela Norma 👵 Cocino, reto y bendigo.",
                "periodista": "Periodista. Las fuentes no se revelan.", "política": "Concejala La Plata. Maestra rural siempre. 💚",
                "fitness": "Coach 💪 5AM club · @forja.nutrition", "artista": "ilustradore · muralista · elle/they 🌈",
                "comediante": "Stand-up 🎤 'Mi Vieja Tenía Razón' en streaming", "modelo": "@trama.ropa face · Recoleta",
                "tech influencer": "dev @pampapay · IA, carrera y USD remoto 💻", "DJ": "techno · Berlin / Mar del Plata 🖤"}.get(f["cat"], f["resumen"][:120])
    if f["username"] == "valeferraro":
        p["bio"] = "Actriz 🎬 'Medianoche en Boedo' · 🏆 Martín Fierro 2021"
    FAM_BY_USER[f["username"]] = p

# --- clanes familiares de 3 generaciones
def pareja_de(p: dict, edad_rango=4, misma_ciudad=True) -> dict:
    g = {"m": "f", "f": "m", "nb": R.choice(["m", "f"])}[p["genero"]]
    if R.random() < 0.08:
        g = p["genero"] if p["genero"] != "nb" else "f"
    return nueva_persona(genero=g, edad=max(18, p["edad"] + R.randint(-edad_rango, edad_rango)),
                         ciudad_=p["ciudad"] if misma_ciudad else None)

CLANES = []
HIST_PAREJA = ["se conocieron en un casamiento de amigos", "se conocieron en la facultad", "se conocieron por una app y ninguno lo admite",
               "son novios desde la secundaria", "se conocieron en un recital de {banda}", "él/ella le chocó el auto y terminaron cenando",
               "se conocieron en el laburo y lo ocultaron un año", "se conocieron en un viaje a Bariloche"]
BANDAS = ["Los Piojos", "Soda", "Babasónicos", "Renata Sosa", "Iván Ivanov", "Divididos", "Los Redondos (tributo)"]

def casar(a, b, tipo="casados"):
    rel(a, b, tipo, R.choice(HIST_PAREJA).format(banda=R.choice(BANDAS)).replace("él/ella", "uno"), intensidad=R.randint(5, 10))

def hijos_de(padre, madre, n, apellido, edad_padres):
    hijos = []
    for _ in range(n):
        e = edad_padres - R.randint(22, 38)
        if e < 13:
            continue
        h = nueva_persona(edad=e, apellido=apellido, ciudad_=padre["ciudad"] if R.random() < 0.7 else None)
        for pa in (padre, madre):
            if pa:
                rel(pa, h, "padre" if pa["genero"] == "m" else "madre", dirigido=True, intensidad=R.randint(4, 10))
        hijos.append(h)
    for i, a in enumerate(hijos):
        for b in hijos[i + 1:]:
            rel(a, b, "hermanos", R.choice(["", "se pelean por todo", "inseparables", "no se hablan desde la herencia de la abuela",
                                             "uno es el favorito y el otro lo sabe", "comparten departamento"]))
    return hijos

for _ in range(34):
    abuelo = nueva_persona(genero="m", edad=R.randint(66, 86))
    abuela = nueva_persona(genero="f", edad=abuelo["edad"] + R.randint(-5, 3), apellido=R.choice(APELLIDOS), ciudad_=abuelo["ciudad"])
    casar(abuelo, abuela)
    hijos = hijos_de(abuelo, abuela, R.randint(2, 4), abuelo["apellido"], abuelo["edad"])
    clan = dict(apellido=abuelo["apellido"], abuelos=[abuelo["id"], abuela["id"]], ramas=[])
    for h in hijos:
        if h["edad"] < 26 or R.random() < 0.15:
            clan["ramas"].append(dict(hijo=h["id"], pareja=None, nietos=[]))
            continue
        par = pareja_de(h)
        sep = R.random() < 0.25
        casar(h, par, "ex_pareja" if sep else "casados")
        if sep:
            RELS[-1]["historia"] = R.choice(["divorcio horrible por la tenencia", "se separaron bien, siguen siendo amigos",
                                             "él/ella le fue infiel".replace("él/ella", "uno"), "se separaron por la mudanza a Madrid"])
        rel(abuela, par, "suegra", dirigido=True, intensidad=R.randint(1, 9))
        pm = (h, par) if h["genero"] == "m" else (par, h)
        ap = pm[0]["apellido"]
        nietos = hijos_de(pm[0], pm[1], R.choices([0, 1, 2, 3], [10, 30, 40, 20])[0], ap, min(h["edad"], par["edad"]))
        for n in nietos:
            for ab in (abuelo, abuela):
                rel(ab, n, "abuelo" if ab["genero"] == "m" else "abuela", dirigido=True)
        clan["ramas"].append(dict(hijo=h["id"], pareja=par["id"], nietos=[n["id"] for n in nietos]))
    # tíos y primos
    for r1 in clan["ramas"]:
        for r2 in clan["ramas"]:
            if r1 is r2:
                continue
            for n in r2["nietos"]:
                rel(PERSONAS[r1["hijo"] - 1], PERSONAS[n - 1], "tio", dirigido=True, intensidad=R.randint(2, 8))
            if id(r1) < id(r2):
                for n1 in r1["nietos"]:
                    for n2 in r2["nietos"]:
                        rel(PERSONAS[n1 - 1], PERSONAS[n2 - 1], "primos")
    CLANES.append(clan)

# --- familias de los famosos
tomas, lucia = FAM_BY_USER["tomasreyes.ok"], FAM_BY_USER["lubianchi.cocina"]
casar(tomas, lucia)
hijos_de(tomas, lucia, 0, "Reyes", 38)
padre_bruno = nueva_persona(genero="m", edad=56, apellido="Galli", ciudad_="Lanús", nombre="Osvaldo",
                            extra=dict())
padre_bruno["ocupacion"] = "taxista"
rel(padre_bruno, FAM_BY_USER["brunoplays"], "padre", "lo banca en todo aunque no entiende qué es un stream", dirigido=True, intensidad=10)
hermana_bruno = nueva_persona(genero="f", edad=19, apellido="Galli", ciudad_="Lanús")
rel(hermana_bruno, FAM_BY_USER["brunoplays"], "hermanos", "ella le edita los clips por 'un porcentaje'")
rel(padre_bruno, hermana_bruno, "padre", dirigido=True)
monte_esposa = nueva_persona(genero="f", edad=52, apellido="Lefebvre", ciudad_="Recoleta, CABA", nombre="Inés")
casar(FAM_BY_USER["rmontenegro"], monte_esposa)
monte_hijos = hijos_de(FAM_BY_USER["rmontenegro"], monte_esposa, 3, "Montenegro", 52)
for h in monte_hijos:
    h["historia"].insert(0, "hije de Ricardo Montenegro; carga con el apellido".replace("hije", {"m": "hijo", "f": "hija", "nb": "hije"}[h["genero"]]))
nietos_norma = []
norma = FAM_BY_USER["abuela.norma"]
hija_norma = nueva_persona(genero="f", edad=52, apellido="Fontana", ciudad_="Quilmes", nombre="Silvia")
rel(norma, hija_norma, "madre", dirigido=True, intensidad=10)
yerno = pareja_de(hija_norma)
casar(hija_norma, yerno)
rel(norma, yerno, "suegra", "lo quiere más que a su hija, dice", dirigido=True, intensidad=9)
for n in hijos_de(yerno, hija_norma, 3, yerno["apellido"], 52):
    rel(norma, n, "abuela", "aparecen en sus videos", dirigido=True, intensidad=10)
    n["historia"].insert(0, "nieto/a de la Abuela Norma; lo/la reconocen en la calle por los videos".replace("nieto/a", {"m": "nieto", "f": "nieta", "nb": "niete"}[n["genero"]]).replace("lo/la", {"m": "lo", "f": "la", "nb": "le"}[n["genero"]]))
abril = FAM_BY_USER["abrilrossi.moda"]
padre_abril = nueva_persona(genero="m", edad=54, apellido="Rossi", ciudad_="Recoleta, CABA", nombre="Claudio")
padre_abril["ocupacion"], padre_abril["historia"] = "ex futbolista y comentarista", ["fue goleador de Ribera en los 90", "comenta partidos en Señal Urbana"]
rel(padre_abril, abril, "padre", dirigido=True)
paloma = FAM_BY_USER["palomalombardi"]
marido_paloma = nueva_persona(genero="m", edad=36, apellido="Goldberg", ciudad_="Tigre", nombre="Andrés")
marido_paloma["ocupacion"] = "financista"
casar(paloma, marido_paloma)

# --- gente suelta (completa el universo)
for _ in range(150):
    nueva_persona()

# ---------------------------------------------------------------- empresas: empleados y jefes
EMP_BY_ID = {e["id"]: e for e in EMPRESAS}
SECTOR_EMP: dict[str, list] = {}
for e in EMPRESAS:
    SECTOR_EMP.setdefault(e["sector"], []).append(e)
    e["empleados"] = []
    e["ceo"] = None
    if e["fundador"]:
        dueño = FAM_BY_USER[e["fundador"]]
        e["ceo"] = dueño["id"]
        if dueño["empresa_id"] is None:
            dueño["empresa_id"] = e["id"]
            dueño["cargo"] = "fundador/a y CEO".replace("fundador/a", {"m": "fundador", "f": "fundadora", "nb": "fundadore"}[dueño["genero"]])
FAM_BY_USER["martinkowalski.dev"]["empresa_id"] = "pampapay"
FAM_BY_USER["martinkowalski.dev"]["cargo"] = "senior developer"
FAM_BY_USER["lichapaz10"]["empresa_id"] = "ribera"
FAM_BY_USER["lichapaz10"]["cargo"] = "jugador"
FAM_BY_USER["renatasosa"]["empresa_id"] = "noctambulo"
FAM_BY_USER["renatasosa"]["cargo"] = "artista"
FAM_BY_USER["abrilrossi.moda"]["empresa_id"] = "trama"
FAM_BY_USER["abrilrossi.moda"]["cargo"] = "embajadora"
FAM_BY_USER["valeferraro"]["empresa_id"] = "canal9"
FAM_BY_USER["valeferraro"]["cargo"] = "actriz protagónica"
FAM_BY_USER["tomasreyes.ok"]["empresa_id"] = "canal9"
FAM_BY_USER["tomasreyes.ok"]["cargo"] = "actor"
SECTOR_ALIAS = {"estudiante": None, "jubilado": None, "hogar": None, "ninguno": None, "estado": None, "construccion": "construccion"}
CARGOS = ["analista", "coordinador/a", "pasante", "asistente", "líder de equipo", "especialista", "operario/a", "vendedor/a"]
for p in PERSONAS:
    if p["empresa_id"] or p["famoso"]:
        continue
    base = next((o for o in OCUPACIONES if ocup_g(o, p["genero"]) == p["ocupacion"]), None)
    sector = OCUPACIONES.get(base or "", "ninguno")
    candidatas = SECTOR_EMP.get(sector, [])
    if candidatas and R.random() < 0.65:
        e = R.choice(candidatas)
        p["empresa_id"] = e["id"]
        p["cargo"] = ocup_g(R.choice(CARGOS), p["genero"])
for e in EMPRESAS:
    e["empleados"] = [p["id"] for p in PERSONAS if p["empresa_id"] == e["id"] and p["id"] != e["ceo"]]
    if not e["ceo"] and e["empleados"]:
        jefe = PERSONAS[max(e["empleados"], key=lambda i: PERSONAS[i - 1]["edad"]) - 1]
        e["ceo"] = jefe["id"]
        e["empleados"].remove(jefe["id"])
        jefe["cargo"] = "gerente general"
    if e["ceo"]:
        ceo = PERSONAS[e["ceo"] - 1]
        for i in e["empleados"]:
            emp = PERSONAS[i - 1]
            rel(emp, ceo, "jefe", R.choice(["lo admira", "lo detesta en silencio", "le debe el puesto", "está por renunciar",
                                            "le pidió aumento tres veces", "es su protegido", ""]), dirigido=True, intensidad=R.randint(1, 9))
    for i, a in enumerate(e["empleados"]):
        for b in e["empleados"][i + 1:]:
            if R.random() < 0.5:
                rel(PERSONAS[a - 1], PERSONAS[b - 1], "compañeros_trabajo", R.choice(["almuerzan juntos", "se cubren mutuamente",
                    "compiten por el mismo ascenso", "se mandan memes todo el día", "uno le robó una idea al otro", "nada en particular"]))
    e["empleados_ficticios_totales"] = e.pop("tamano")
    e["empleados_en_keepsy"] = len(e["empleados"]) + (1 if e["ceo"] else 0)

# ---------------------------------------------------------------- vínculos sociales
def candidates(p, rango=7, mismo_lugar=0.6):
    pool = [q for q in PERSONAS if q["id"] != p["id"] and abs(q["edad"] - p["edad"]) <= rango and not q["famoso"]]
    loc = [q for q in pool if q["ciudad"].split(",")[-1] == p["ciudad"].split(",")[-1]]
    return loc if loc and R.random() < mismo_lugar else pool

HIST_MEJORES = ["amigues desde el jardín", "se conocieron en el primer día de facultad", "compartieron habitación en un hostel en Cusco",
                "se hicieron amigues en la fila de un recital", "vecines desde chiques", "se salvaron mutuamente en la peor época",
                "compañeres de equipo de {interes}", "se conocieron en terapia grupal y se ríen de eso", "tienen un tatuaje igual"]
for p in PERSONAS:
    if p["edad"] > 75 and R.random() < 0.5:
        continue
    for _ in range(R.choices([0, 1, 2], [15, 60, 25])[0]):
        c = [q for q in candidates(p, 5) if not tiene_rel(p, q)]
        if c:
            q = R.choice(c)
            rel(p, q, "mejores_amigos", R.choice(HIST_MEJORES).format(interes=R.choice(p["intereses"])), intensidad=R.randint(8, 10))
    for _ in range(R.randint(2, 6)):
        c = [q for q in candidates(p, 8) if not tiene_rel(p, q)]
        if c:
            q = R.choice(c)
            comunes = set(p["intereses"]) & set(q["intereses"])
            rel(p, q, "amigos", f"comparten {', '.join(comunes)}" if comunes else R.choice(
                ["del barrio", "amigos de amigos", "del gimnasio", "del secundario", "de un viaje", "de la facu", "del club"]))

MOTIVOS_ODIO = ["{a} le arruinó el casamiento a {b} con un discurso borracho", "{b} le robó la novia a {a} en 2019",
                "pelea eterna por una deuda de $40.000 que {a} jura que pagó", "{a} filtró capturas de un grupo y {b} nunca lo perdonó",
                "{b} le ganó el puesto a {a} y {a} cree que fue por acomodo", "{a} y {b} se pelearon en un partido de fútbol 5 y terminó en comisaría",
                "{a} habló mal de {b} en un podcast", "{b} le dejó de seguir a {a} el día de su cumpleaños", "disputa por un perro tras una separación",
                "{a} denunció a {b} por ruidos molestos 14 veces", "{b} le copió el emprendimiento a {a} punto por punto",
                "{a} le contó un secreto de {b} a toda la familia", "rivalidad desde el secundario que nadie recuerda cómo empezó",
                "{a} cree que {b} le hizo trabajo de brujería", "{b} se quedó con la herencia del abuelo"]
pool_odio = [p for p in PERSONAS if p["edad"] >= 15]
for _ in range(80):
    a, b = R.sample(pool_odio, 2)
    if tiene_rel(a, b, {"casados", "padre", "madre"}):
        continue
    tipo = R.choice(["enemigos", "enemigos", "rivales", "se_odian"])
    rel(a, b, tipo, R.choice(MOTIVOS_ODIO).format(a=a["nombre"], b=b["nombre"]), intensidad=R.randint(5, 10))
# los hermanos que no se hablan también se odian un poco
for r in list(RELS):
    if r["tipo"] == "hermanos" and "herencia" in r["historia"]:
        rel(PERSONAS[r["a"] - 1], PERSONAS[r["b"] - 1], "se_odian", "la herencia de la abuela", intensidad=8)

for _ in range(45):  # ex parejas
    a = R.choice([p for p in PERSONAS if 17 <= p["edad"] <= 60])
    c = [q for q in candidates(a, 6) if not tiene_rel(a, q) and q["edad"] >= 17]
    if c:
        b = R.choice(c)
        rel(a, b, "ex_pareja", R.choice(["terminaron por mensaje de texto", "fueron novios 6 años y todavía se stalkean",
                                         "terminaron bien, dicen", "terminó cuando apareció el ex de " + a["nombre"],
                                         "se separaron y siguen compartiendo Netflix", "a " + b["nombre"] + " le rompieron el corazón"]))
for _ in range(50):  # noviazgos actuales
    a = R.choice([p for p in PERSONAS if 16 <= p["edad"] <= 45])
    if any(r["tipo"] in ("casados", "novios") and a["id"] in (r["a"], r["b"]) for r in RELS):
        continue
    c = [q for q in candidates(a, 5) if not tiene_rel(a, q) and q["edad"] >= 16
         and not any(r["tipo"] in ("casados", "novios") and q["id"] in (r["a"], r["b"]) for r in RELS)]
    if c:
        rel(a, R.choice(c), "novios", R.choice(["llevan 3 meses y ya son insoportables", "novios hace 4 años", "conviven desde la pandemia",
                                                "relación a distancia", "se conocieron en Keepsy 😳"]), intensidad=R.randint(6, 10))
for _ in range(45):  # crushes no correspondidos
    a = R.choice([p for p in PERSONAS if 14 <= p["edad"] <= 40])
    c = [q for q in candidates(a, 4) if not tiene_rel(a, q, {"padre", "madre", "hermanos", "primos", "tio"}) and q["edad"] >= 14]
    if c:
        rel(a, R.choice(c), "crush", R.choice(["le likea todas las historias", "nunca se animó a decirle nada", "le escribe y borra",
                                               "le mandó un DM a las 3 AM y se arrepintió", "le stalkea hasta el perfil de la madre"]), dirigido=True)
casados = [r for r in RELS if r["tipo"] == "casados"]
for r in R.sample(casados, 8):  # amantes
    infiel = PERSONAS[r[R.choice("ab")] - 1]
    c = [q for q in candidates(infiel, 10) if not tiene_rel(infiel, q) and q["edad"] >= 20]
    if c:
        am = R.choice(c)
        rel(infiel, am, "amantes", "relación secreta; nadie sabe... por ahora", intensidad=R.randint(6, 9))
        conyuge = PERSONAS[(r["b"] if infiel["id"] == r["a"] else r["a"]) - 1]
        if R.random() < 0.5:
            rel(conyuge, am, "sospecha", f"{conyuge['nombre']} sospecha de {am['nombre']}", dirigido=True)
for _ in range(30):
    a, b = R.sample([p for p in PERSONAS if p["edad"] > 25], 2)
    rel(a, b, "mentor", R.choice(["le enseñó todo lo que sabe del oficio", "fue su profe y le cambió la vida", "le consiguió su primer laburo"]), dirigido=True)
for _ in range(40):
    a = R.choice(PERSONAS)
    c = [q for q in PERSONAS if q["ciudad"] == a["ciudad"] and q["id"] != a["id"] and not tiene_rel(a, q)]
    if c:
        rel(a, R.choice(c), "vecinos", R.choice(["se saludan en el ascensor", "comparten wifi sin que el consorcio sepa",
                                                 "uno le riega las plantas al otro", "guerra por el lugar de la cochera", "se prestan la escalera"]))

# --- drama entre famosos (escrito a mano)
F = FAM_BY_USER
for a, b, t, h in [
    ("valeferraro", "tomasreyes.ok", "amantes", "las fotos de Punta del Este. Lo niegan en público."),
    ("lubianchi.cocina", "valeferraro", "se_odian", "Lucía sabe. Se cruzaron en los Martín Fierro y no se miraron."),
    ("brunoplays", "ambarkim", "enemigos", "el torneo amañado de 2024; se tiran indirectas en cada stream"),
    ("dante.ojeda", "abuela.norma", "enemigos", "Dante dijo que la abuela era 'un producto armado' y medio país lo odió"),
    ("dante.ojeda", "hernancastillo.periodista", "rivales", "se pelearon al aire en 2019 y siguen"),
    ("hernancastillo.periodista", "rmontenegro", "enemigos", "Hernán destapó lo de los edificios; Montenegro lo demandó"),
    ("abrilrossi.moda", "palomalombardi", "se_odian", "la pelea en la gala de Trama"),
    ("sasha.moreau", "abrilrossi.moda", "rivales", "Abril es la cara de la marca que le copió el diseño"),
    ("renatasosa", "ivan.ivanov.dj", "ex_pareja", "salieron dos años; el remix de 'Fernet y Lágrimas' fue la reconciliación pública"),
    ("lichapaz10", "renatasosa", "crush", "le comenta todas las fotos con fueguitos"),
    ("caminakamura", "martinkowalski.dev", "mentor", "lo contrató cuando nadie lo conocía"),
    ("caminakamura", "rmontenegro", "rivales", "Montenegro quiso comprar Pampa Pay y ella le cortó el teléfono"),
    ("ezeweber.fit", "lichapaz10", "mejores_amigos", "entrenan juntos en verano en Mar del Plata"),
    ("fedehaddad", "dante.ojeda", "enemigos", "Federico lo imita en su especial y Dante lo demandó"),
    ("fedehaddad", "brunoplays", "amigos", "Fede fue invitado estrella de 'La Isla de Bruno'"),
    ("gracemedina.oficial", "rmontenegro", "enemigos", "ella frenó una torre de Altura en La Plata"),
    ("abuela.norma", "lubianchi.cocina", "amigos", "Lucía la invitó a 'Fuego Lento' y se hicieron íntimas"),
    ("ambarkim", "sasha.moreau", "mejores_amigos", "Sasha le diseña los cosplays"),
    ("valeferraro", "abrilrossi.moda", "amigos", "salen juntas; se defienden en los chimentos"),
    ("renatasosa", "fedehaddad", "se_odian", "el chiste sobre los cordobeses"),
]:
    rel(F[a], F[b], t, h, dirigido=t in ("crush", "mentor"), intensidad=9)
# fans y haters de famosos
for p in PERSONAS:
    if p["famoso"]:
        continue
    for f in R.sample(list(F.values()), R.randint(0, 3)):
        if p["edad"] > 65 and f["username"] != "abuela.norma":
            continue
        if R.random() < 0.85:
            rel(p, f, "fan", R.choice(["no se pierde un vivo", "tiene un fan account", "lo/la sigue desde el principio", "le compró todo el merch", "lo/la defiende en los comentarios"]).replace("lo/la", {"m": "lo", "f": "la", "nb": "le"}[f["genero"]]), dirigido=True)
        else:
            rel(p, f, "hater", R.choice(["le deja comentarios ácidos", "dice que es un fraude", "lo/la sigue para odiarlo/a"]).replace("lo/la", "le").replace("odiarlo/a", "odiarle"), dirigido=True)

# ---------------------------------------------------------------- salida
OUT.mkdir(parents=True, exist_ok=True)
famosos = [dict(id=p["id"], username=p["username"], nombre=f"{p['nombre']} {p['apellido']}", **p["famoso"]) for p in PERSONAS if p["famoso"]]
for nombre, datos in [("personas", PERSONAS), ("relaciones", RELS), ("famosos", famosos), ("empresas", EMPRESAS), ("clanes", CLANES)]:
    (OUT / f"{nombre}.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
from collections import Counter
print(f"{len(PERSONAS)} personas · {len(RELS)} relaciones · {len(famosos)} famosos · {len(EMPRESAS)} empresas")
print(Counter(r["tipo"] for r in RELS).most_common())
