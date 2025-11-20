import sqlite3
from typing import Dict, List

import google.generativeai as genai
import streamlit as st

from config import GEMINI_API_KEY


# ---------------------------------------------------------------------------
# Configuración de modelos
# ---------------------------------------------------------------------------
genai.configure(api_key=GEMINI_API_KEY)

RECOMMENDATION_CONFIG = {
        "temperature": 0.7,
        "top_p": 0.95,
        "top_k": 40,
        "max_output_tokens": 1024,
    }
    
CHAT_CONFIG = {
    "temperature": 1,
    "top_p": 0.95,
    "top_k": 40,
    "max_output_tokens": 8192,
    "response_mime_type": "text/plain",
}

recommendation_model = genai.GenerativeModel(
    model_name="gemini-pro",
    generation_config=RECOMMENDATION_CONFIG,
)

chat_model = genai.GenerativeModel(
    model_name="gemini-pro",
    generation_config=CHAT_CONFIG,
)


# ---------------------------------------------------------------------------
# Datos base
# ---------------------------------------------------------------------------
UNIVERSIDADES: Dict[str, Dict[str, Dict[str, Dict[str, List[str]]]]] = {
        "Historia": {
            "Excelente": {
                "América Latina": {
                    "Universidad de Buenos Aires (Argentina)": ["Historia", "Ciencias Sociales"],
                    "Universidad de Chile": ["Historia", "Ciencias Políticas"],
                },
                "Europa": {
                    "Universidad de Oxford (Reino Unido)": ["Historia", "Arqueología"],
                    "Universidad de Cambridge (Reino Unido)": ["Historia", "Antropología"],
                },
                "Asia": {
                    "Universidad de Tokio (Japón)": ["Historia", "Ciencias Sociales"],
                },
            },
            "Bueno": {
                "América Latina": {
                    "Universidad Nacional de La Plata": ["Historia", "Filosofía"],
                },
                "Europa": {
                    "Universidad de Ámsterdam (Países Bajos)": ["Historia", "Ciencias Sociales"],
                },
                "Asia": {
                    "Universidad de Pekín (China)": ["Historia", "Ciencias Políticas"],
                },
            },
            "Promedio": {
                "América Latina": {
                    "Universidad de San Marcos (Perú)": ["Historia", "Ciencias Sociales"],
                },
                "Europa": {
                    "Universidad de Lisboa (Portugal)": ["Historia", "Ciencias Sociales"],
                },
                "Asia": {
                    "Universidad de Seúl (Corea del Sur)": ["Historia", "Ciencias Sociales"],
                },
            },
            "Necesita mejorar": {
                "América Latina": {
                    "Universidad de la Habana (Cuba)": ["Historia", "Ciencias Sociales"],
                },
                "Europa": {
                    "Universidad de Varsovia (Polonia)": ["Historia", "Ciencias Sociales"],
                },
                "Asia": {
                    "Universidad de Manila (Filipinas)": ["Historia", "Ciencias Sociales"],
                },
            },
        },
        "Ciencias Sociales": {
            "Excelente": {
                "América Latina": {
                    "Universidad Nacional Autónoma de México (UNAM)": ["Sociología", "Psicología"],
                },
                "Europa": {
                    "London School of Economics (Reino Unido)": ["Ciencias Sociales", "Economía"],
                },
                "Asia": {
                    "Universidad de Singapur": ["Ciencias Sociales", "Psicología"],
                },
            },
            "Bueno": {
                "América Latina": {
                    "Universidad de los Andes (Colombia)": ["Ciencias Políticas", "Psicología"],
                },
                "Europa": {
                    "Universidad de Ámsterdam (Países Bajos)": ["Ciencias Sociales", "Antropología"],
                },
                "Asia": {
                    "Universidad de Seúl (Corea del Sur)": ["Ciencias Sociales", "Sociología"],
                },
            },
            "Promedio": {
                "América Latina": {
                    "Universidad de Costa Rica": ["Ciencias Sociales", "Psicología"],
                },
                "Europa": {
                    "Universidad de Lisboa (Portugal)": ["Ciencias Sociales", "Antropología"],
                },
                "Asia": {
                    "Universidad de Tailandia": ["Ciencias Sociales", "Psicología"],
                },
            },
            "Necesita mejorar": {
                "América Latina": {
                    "Universidad de la Habana (Cuba)": ["Ciencias Sociales", "Psicología"],
                },
                "Europa": {
                    "Universidad de Varsovia (Polonia)": ["Ciencias Sociales", "Antropología"],
                },
                "Asia": {
                    "Universidad de Manila (Filipinas)": ["Ciencias Sociales", "Psicología"],
                },
            },
        },
}


PREGUNTAS_CULTURA = [
        {
            "pregunta": "¿Cuál es la capital de Francia?",
            "opciones": ["Berlín", "Madrid", "París", "Roma"],
        "respuesta_correcta": "París",
        },
        {
            "pregunta": "¿Cuánto es 15 dividido por 3?",
            "opciones": ["3", "4", "5", "6"],
        "respuesta_correcta": "5",
        },
        {
            "pregunta": "¿Qué órgano del cuerpo humano bombea sangre?",
            "opciones": ["Pulmones", "Hígado", "Corazón", "Riñones"],
        "respuesta_correcta": "Corazón",
        },
        {
            "pregunta": "¿Qué es el PIB?",
        "opciones": [
            "Producto Interno Bruto",
            "Producto Internacional Bruto",
            "Producto Interno Bursátil",
            "Producto Internacional Bursátil",
        ],
        "respuesta_correcta": "Producto Interno Bruto",
        },
        {
            "pregunta": "¿Cuál es la unidad básica de la vida?",
            "opciones": ["Tejido", "Órgano", "Célula", "Sistema"],
        "respuesta_correcta": "Célula",
        },
        {
            "pregunta": "¿En qué año comenzó la Segunda Guerra Mundial?",
            "opciones": ["1939", "1941", "1945", "1936"],
        "respuesta_correcta": "1939",
        },
        {
            "pregunta": "¿Cuál es el resultado de 7 + 8?",
            "opciones": ["14", "15", "16", "17"],
        "respuesta_correcta": "15",
        },
        {
            "pregunta": "¿Qué tipo de hueso es el fémur?",
            "opciones": ["Hueso largo", "Hueso corto", "Hueso plano", "Hueso irregular"],
        "respuesta_correcta": "Hueso largo",
        },
        {
            "pregunta": "¿Qué es la inflación?",
        "opciones": [
            "Aumento generalizado de precios",
            "Disminución de precios",
            "Estabilidad de precios",
            "Aumento de la producción",
        ],
        "respuesta_correcta": "Aumento generalizado de precios",
        },
        {
            "pregunta": "¿Cuál es el océano más grande del mundo?",
            "opciones": ["Atlántico", "Índico", "Ártico", "Pacífico"],
        "respuesta_correcta": "Pacífico",
        },
        {
            "pregunta": "¿Quién escribió 'Cien años de soledad'?",
        "opciones": [
            "Gabriel García Márquez",
            "Mario Vargas Llosa",
            "Jorge Luis Borges",
            "Pablo Neruda",
        ],
        "respuesta_correcta": "Gabriel García Márquez",
        },
        {
            "pregunta": "¿Qué es un número primo?",
        "opciones": [
            "Un número que solo es divisible por 1 y por sí mismo",
            "Un número que tiene más de dos divisores",
            "Un número que termina en 0",
            "Un número que es par",
        ],
        "respuesta_correcta": "Un número que solo es divisible por 1 y por sí mismo",
        },
        {
            "pregunta": "¿Cuál es la capital de Japón?",
            "opciones": ["Seúl", "Tokio", "Pekín", "Bangkok"],
        "respuesta_correcta": "Tokio",
        },
        {
            "pregunta": "¿Qué es un antiséptico?",
        "opciones": [
            "Un medicamento para aliviar el dolor",
            "Una sustancia que previene la infección",
            "Un tipo de anestesia",
            "Un tratamiento para enfermedades crónicas",
        ],
        "respuesta_correcta": "Una sustancia que previene la infección",
        },
        {
            "pregunta": "¿Cuál es la raíz cuadrada de 144?",
            "opciones": ["10", "11", "12", "13"],
        "respuesta_correcta": "12",
        },
        {
            "pregunta": "¿Quién fue el primer presidente de los Estados Unidos?",
            "opciones": ["Abraham Lincoln", "George Washington", "Thomas Jefferson", "John Adams"],
        "respuesta_correcta": "George Washington",
        },
        {
            "pregunta": "¿Qué es un mercado?",
        "opciones": [
            "Un lugar físico para comprar y vender",
            "Un sistema de intercambio de bienes y servicios",
            "Un tipo de inversión",
            "Una forma de ahorro",
        ],
        "respuesta_correcta": "Un sistema de intercambio de bienes y servicios",
        },
        {
            "pregunta": "¿Cuál es el continente más grande del mundo?",
            "opciones": ["África", "Asia", "América", "Europa"],
        "respuesta_correcta": "Asia",
        },
        {
            "pregunta": "¿Qué es la fotosíntesis?",
        "opciones": [
            "Proceso de respiración",
            "Proceso de producción de energía en plantas",
            "Proceso de digestión",
            "Proceso de reproducción",
        ],
        "respuesta_correcta": "Proceso de producción de energía en plantas",
        },
        {
            "pregunta": "¿Quién fue el líder de la Revolución Francesa?",
            "opciones": ["Napoleón Bonaparte", "Maximilien Robespierre", "Luis XVI", "Georges Danton"],
        "respuesta_correcta": "Maximilien Robespierre",
        },
        {
            "pregunta": "¿Cuál es el país más poblado del mundo?",
            "opciones": ["India", "Estados Unidos", "China", "Indonesia"],
        "respuesta_correcta": "China",
    },
]

PREGUNTAS_HABILIDADES = [
        "¿Cómo prefieres trabajar en un proyecto?",
        "Cuando enfrentas un problema, ¿cómo sueles abordarlo?",
        "¿Qué tipo de tareas disfrutas más?",
    "¿Cómo te sientes al hablar en público?",
        "Cuando trabajas en grupo, ¿qué rol sueles asumir?",
        "¿Cómo manejas el estrés o la presión?",
        "¿Qué tan importante es para ti ayudar a los demás?",
        "¿Cómo te sientes al aprender cosas nuevas?",
        "¿Qué tipo de feedback prefieres recibir?",
    "¿Qué habilidades crees que son más importantes para tu futuro?",
    ]
    
OPCIONES_HABILIDADES = [
        ["Solo", "En un equipo", "No tengo preferencia"],
        ["Analizo datos", "Consulto con otros", "Confío en mi intuición"],
        ["Tareas técnicas", "Tareas creativas", "Tareas interpersonales"],
        ["Muy cómodo", "Algo nervioso", "Muy incómodo"],
        ["Líder", "Mediador", "Ejecutor"],
        ["Me mantengo enfocado", "Hablo con alguien", "Me relajo"],
        ["Muy importante", "Algo importante", "No es prioridad"],
        ["Emocionado", "Nervioso", "Indiferente"],
        ["Crítico y directo", "Positivo y motivador", "Constructivo"],
    ["Habilidades técnicas", "Habilidades interpersonales", "Habilidades de gestión"],
]

PREGUNTAS_API = [
        {
            "pregunta": "¿Qué actividad disfrutas más en tu tiempo libre?",
            "opciones": ["Leer libros", "Hacer ejercicio", "Jugar videojuegos", "Cocinar"],
        "explicacion": "Esta pregunta nos ayuda a entender tus intereses y pasiones.",
        },
        {
        "pregunta": "¿Cuál de las siguientes habilidades consideras más importante para tu carrera?",
            "opciones": ["Comunicación", "Análisis de datos", "Creatividad", "Liderazgo"],
        "explicacion": "Identificar tus habilidades clave puede guiarte hacia una carrera alineada con tus fortalezas.",
        },
        {
            "pregunta": "Cuando enfrentas un problema, ¿cómo sueles resolverlo?",
            "opciones": ["Analizo la situación", "Pido ayuda a otros", "Confío en mi intuición", "Busco información"],
        "explicacion": "Revela tu estilo de pensamiento crítico.",
        },
        {
            "pregunta": "¿Qué tipo de trabajo prefieres?",
        "opciones": ["Trabajo en equipo", "Trabajo individual", "Entorno dinámico", "Trabajo estructurado"],
        "explicacion": "Ayuda a encontrar ambientes laborales compatibles.",
        },
        {
            "pregunta": "¿Qué te motiva más en tu vida cotidiana?",
            "opciones": ["Aprender cosas nuevas", "Ayudar a los demás", "Lograr mis metas personales", "Disfrutar de mis pasatiempos"],
        "explicacion": "Muestra tus motivadores internos.",
        },
        {
            "pregunta": "¿Cómo te sientes al trabajar bajo presión?",
            "opciones": ["Me gusta el desafío", "Me estresa un poco", "Prefiero un ambiente tranquilo", "No me importa"],
        "explicacion": "Permite medir tu tolerancia al estrés.",
        },
        {
            "pregunta": "¿Qué tipo de feedback prefieres recibir?",
            "opciones": ["Crítico y directo", "Positivo y motivador", "Constructivo y equilibrado", "No me gusta recibir feedback"],
        "explicacion": "Facilita la comunicación efectiva.",
        },
        {
            "pregunta": "¿Cuál es tu estilo de aprendizaje preferido?",
            "opciones": ["Visual", "Auditivo", "Kinestésico", "Lectura/escritura"],
        "explicacion": "Te ayuda a elegir métodos de estudio eficientes.",
        },
        {
            "pregunta": "¿Qué habilidades crees que son más importantes para tu futuro?",
            "opciones": ["Habilidades técnicas", "Habilidades interpersonales", "Habilidades de gestión", "Habilidades creativas"],
        "explicacion": "Orienta tu plan de desarrollo profesional.",
        },
        {
            "pregunta": "¿Cómo te sientes al aprender cosas nuevas?",
            "opciones": ["Emocionado", "Nervioso", "Indiferente", "Frustrado"],
        "explicacion": "Refleja tu apertura al cambio.",
        },
        {
            "pregunta": "¿Cuál ha sido tu mayor fracaso y qué aprendiste de él?",
            "opciones": ["No he tenido fracasos significativos", "Un proyecto que no salió como esperaba", "Una relación que no funcionó", "Un examen que no aprobé"],
        "explicacion": "Permite evaluar tu resiliencia.",
        },
        {
            "pregunta": "¿Qué te impide alcanzar tus metas?",
            "opciones": ["Falta de tiempo", "Miedo al fracaso", "Falta de apoyo", "No estoy seguro de mis metas"],
        "explicacion": "Ayuda a detectar bloqueos personales.",
        },
        {
            "pregunta": "¿Cómo manejas la crítica o el rechazo?",
            "opciones": ["Lo tomo de manera constructiva", "Me siento herido", "Lo ignoro", "Me motiva a mejorar"],
        "explicacion": "Mide tu capacidad de aprendizaje emocional.",
    },
]


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def init_db():
    conn = sqlite3.connect("chatbot.db")
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS student_advising (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT,
            user_input TEXT,
            bot_response TEXT
        )
        """
    )
    conn.commit()
    return conn


def save_conversation(student_name: str, user_input: str, bot_response: str) -> None:
    conn = init_db()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO student_advising (student_name, user_input, bot_response)
        VALUES (?, ?, ?)
        """,
        (student_name, user_input, bot_response),
    )
    conn.commit()
    conn.close()


def detectar_area(intereses: str) -> str:
    intereses_lower = intereses.lower()
    for area in UNIVERSIDADES.keys():
        if area.lower() in intereses_lower:
            return area
    return ""


def generar_recomendacion(intereses: str, habilidades: str, rendimiento: str) -> str:
    prompt = f"""
    Basándote en la siguiente información de un estudiante:

    Intereses: {intereses}
    Habilidades: {habilidades}
    Rendimiento académico: {rendimiento}

    Sugiere posibles trayectorias educativas y profesionales. Proporciona al menos 3 opciones
    con una breve explicación de por qué podrían ser adecuadas.
    """

    respuesta = recommendation_model.generate_content(prompt)
    recomendaciones = respuesta.text

    area_especializacion = detectar_area(intereses)

    if area_especializacion and rendimiento in UNIVERSIDADES[area_especializacion]:
        universidades_recomendadas = UNIVERSIDADES[area_especializacion][rendimiento]
        recomendaciones += (
            f"\n\n**Universidades y carreras recomendadas para estudiar {area_especializacion}**\n"
        )
        for continente, lista in universidades_recomendadas.items():
            recomendaciones += f"- **{continente}:**\n"
            for universidad, carreras in lista.items():
                recomendaciones += f"  - {universidad}: {', '.join(carreras)}\n"
    else:
        recomendaciones += (
            "\n\nNo se identificó un área específica en tus intereses. Intenta mencionar una disciplina concreta."
        )

    return recomendaciones


# ---------------------------------------------------------------------------
# Componentes UI
# ---------------------------------------------------------------------------
def test_cultura_general() -> None:
    st.subheader("Prueba de Cultura General")
    st.write("Responde las siguientes preguntas:")

    respuestas_usuario = {}
    for i, pregunta in enumerate(PREGUNTAS_CULTURA):
        respuesta = st.radio(pregunta["pregunta"], pregunta["opciones"], key=f"pregunta_{i}")
        respuestas_usuario[i] = respuesta

    if st.button("Verificar respuestas", key="verificar_cultura_general"):
        puntuacion = 0
        for i, pregunta in enumerate(PREGUNTAS_CULTURA):
            st.write(f"**{pregunta['pregunta']}**")
            respuesta_usuario = respuestas_usuario[i]
            st.write(f"Tu respuesta: {respuesta_usuario}")

            if respuesta_usuario == pregunta["respuesta_correcta"]:
                st.markdown(
                    "<div style='background-color: #d4edda; padding: 5px;'>¡Correcto! ✅</div>",
                    unsafe_allow_html=True,
                )
                puntuacion += 1
            else:
                st.markdown(
                    f"<div style='background-color: #f8d7da; padding: 5px;'>Respuesta correcta: {pregunta['respuesta_correcta']} ❌</div>",
                    unsafe_allow_html=True,
                )

        st.success(f"Has obtenido {puntuacion} de {len(PREGUNTAS_CULTURA)} puntos.")

        if puntuacion == len(PREGUNTAS_CULTURA):
            st.balloons()
            st.write("¡Excelente! Tienes un amplio conocimiento de cultura general.")
            st.write("Habilidades sugeridas: Historia, Ciencias Sociales.")
        elif puntuacion >= len(PREGUNTAS_CULTURA) * 0.75:
            st.write("Buen trabajo. Tienes un nivel sólido, sigue reforzando temas específicos.")
        elif puntuacion >= len(PREGUNTAS_CULTURA) * 0.5:
            st.write("Hay espacio para mejorar. Refuerza matemáticas básicas e historia.")
        else:
            st.write("Te recomendamos repasar fundamentos de cultura general y establecer un plan de estudio.")


def analizar_cuestionario_respuestas(respuestas: Dict[int, str]) -> str:
    fortalezas = []
    areas_mejora = []

    if respuestas[0] == "En un equipo":
        fortalezas.append("Te motivan los proyectos colaborativos.")
    elif respuestas[0] == "Solo":
        fortalezas.append("Tienes alta autonomía, pero busca equilibrar el trabajo en equipo.")
        areas_mejora.append("Explorar más espacios colaborativos.")

    if respuestas[1] == "Analizo datos":
        fortalezas.append("Te apoyas en el pensamiento lógico para resolver problemas.")
    elif respuestas[1] == "Confío en mi intuición":
        areas_mejora.append("Complementa tu intuición con métricas objetivas cuando sea posible.")

    if respuestas[2] == "Tareas interpersonales":
        fortalezas.append("Disfrutas interactuar y apoyar a otras personas.")
    elif respuestas[2] == "Tareas técnicas":
        fortalezas.append("Tienes inclinación técnica; considera roles STEM.")

    if respuestas[3] == "Muy incómodo":
        areas_mejora.append("Practica exposiciones cortas para ganar seguridad al hablar en público.")

    if respuestas[4] == "Líder":
        fortalezas.append("Asumes liderazgo natural en los equipos.")
    elif respuestas[4] == "Mediador":
        fortalezas.append("Tienes habilidades de negociación y resolución de conflictos.")

    if respuestas[6] == "No es prioridad":
        areas_mejora.append("La empatía es clave en la mayoría de las profesiones; intenta desarrollarla.")

    if respuestas[8] == "Crítico y directo":
        fortalezas.append("Valoras la retroalimentación honesta.")
    elif respuestas[8] == "Positivo y motivador":
        fortalezas.append("Fomentas ambientes de trabajo amables.")

    resumen = "### Análisis del cuestionario\n"
    if fortalezas:
        resumen += "#### Fortalezas\n- " + "\n- ".join(fortalezas) + "\n\n"
    else:
        resumen += "#### Fortalezas\n- Aún no se identifican fortalezas claras.\n\n"

    if areas_mejora:
        resumen += "#### Áreas de mejora\n- " + "\n- ".join(areas_mejora) + "\n\n"
    else:
        resumen += "#### Áreas de mejora\n- No se detectaron áreas urgentes.\n\n"

    resumen += "#### Recomendación\n"
    resumen += "Sigue observando tus preferencias y prueba actividades que refuercen tus habilidades blandas y técnicas."
    return resumen


def cuestionario_habilidades() -> None:
    st.subheader("Cuestionario de Habilidades Fuertes y Blandas")

    respuestas = {}
    for i, pregunta in enumerate(PREGUNTAS_HABILIDADES):
        respuesta = st.radio(pregunta, OPCIONES_HABILIDADES[i], key=f"pregunta_habilidad_{i}")
        respuestas[i] = respuesta

    if st.button("Enviar respuestas", key="enviar_habilidades"):
        st.write("Tus respuestas:")
        for i, respuesta in respuestas.items():
            st.write(f"{PREGUNTAS_HABILIDADES[i]}: {respuesta}")

        analisis = analizar_cuestionario_respuestas(respuestas)
        st.subheader("Análisis de Habilidades")
        st.markdown(analisis)


def analizar_api_respuestas(respuestas: Dict[int, str]) -> str:
    fortalezas = []
    areas_mejora = []

    actividad = respuestas[0]
    if actividad == "Leer libros":
        fortalezas.append("Disfrutas el aprendizaje autodidacta y la investigación.")
    elif actividad == "Hacer ejercicio":
        fortalezas.append("Tienes disciplina y enfoque en objetivos.")

    habilidad_clave = respuestas[1]
    fortalezas.append(f"Consideras {habilidad_clave.lower()} como eje de tu desarrollo profesional.")

    motivacion = respuestas[4]
    fortalezas.append(f"Tu motivación principal es {motivacion.lower()}, úsala para enfocar tus metas.")

    obstaculo = respuestas[11]
    areas_mejora.append(f"Principal obstáculo identificado: {obstaculo.lower()}. Elaborar un plan para afrontarlo.")

    if respuestas[12] in ["Me siento herido", "Lo ignoro"]:
        areas_mejora.append("Trabaja en transformar la crítica en aprendizaje.")

    resumen = "### Análisis del cuestionario extendido\n"
    resumen += "#### Fortalezas\n- " + "\n- ".join(fortalezas) + "\n\n"
    resumen += "#### Áreas de mejora\n- " + "\n- ".join(areas_mejora) + "\n\n"
    resumen += "Mantén un registro de tus aprendizajes y revisa periódicamente tus avances."
    return resumen


def preguntas_api() -> None:
    st.subheader("Descubre tus Habilidades")
    st.write(
        "Responde las siguientes preguntas para conocer mejor tus motivaciones y estilos de aprendizaje."
    )
    
    respuestas_usuario = {}
    for i, pregunta in enumerate(PREGUNTAS_API):
        st.write(f"**{pregunta['pregunta']}**")
        st.write(f"*{pregunta['explicacion']}*")
        respuesta = st.radio(
            "Selecciona una opción:",
            pregunta["opciones"],
            key=f"pregunta_api_{i}",
        )
        respuestas_usuario[i] = respuesta
    
    if st.button("Enviar respuestas", key="enviar_api"):
        analisis = analizar_api_respuestas(respuestas_usuario)
        st.subheader("Análisis de Habilidades")
        st.markdown(analisis)


def render_sidebar_chatbot() -> None:
    st.sidebar.markdown('<div class="sidebar-content">', unsafe_allow_html=True)
    st.sidebar.image("logui.jpg", width=200)
    st.sidebar.title("Asimov - Asistente Vocacional")

    student_name = st.sidebar.text_input(
        "¡Hola! Ingresa tu nombre para comenzar tu viaje hacia la carrera ideal:"
    )
    user_input = st.sidebar.text_input(
        "¿Qué te preocupa sobre tu futuro académico? Cuéntamelo para poder ayudarte."
    )

    if user_input:
        chat_session = chat_model.start_chat(history=[])
        response = chat_session.send_message(user_input)
        st.sidebar.markdown(f"🦊 **Respuesta del asistente:** {response.text}")
        st.sidebar.write(
            "Explora las secciones de MentorIA para profundizar en tus opciones educativas."
        )
        save_conversation(student_name, user_input, response.text)

    if st.sidebar.button("Mostrar alerta"):
        st.sidebar.write("¡Hola soy Asimov!")

    st.sidebar.markdown("</div>", unsafe_allow_html=True)


def apply_custom_styles() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #0A192F;
            color: #FFFFFF;
        }
        .stButton > button {
            background-color: #FF6347;
            color: white;
        }
        .stTextInput > div > div > input,
        .stTextArea > div > div > textarea,
        .stSelectbox > div > div > select {
            background-color: #1E2D3D;
            color: white;
        }
        h1, h2, h3, h4, h5, h6, p, li, span {
            color: #FFFFFF;
        }
        [data-testid="stSidebar"] {
            background-color: #D3D3D3;
        }
        [data-testid="stSidebar"] * {
            color: #000000 !important;
        }
        [data-testid="stSidebar"] .stTextInput > div > div > input,
        [data-testid="stSidebar"] .stTextArea > div > div > textarea {
            background-color: white;
            color: black;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Aplicación principal
# ---------------------------------------------------------------------------
def main() -> None:
    apply_custom_styles()
    render_sidebar_chatbot()

    col1, col2 = st.columns([4, 1])
    with col1:
        st.title("Recomendador de Trayectorias Educativas y Profesionales")
    with col2:
        st.image("descarga.jpeg", width=100)

    tab1, tab2, tab3, tab4 = st.tabs(
        ["Prueba de Cultura General", "Recomendación", "Habilidades", "Preguntas API"]
    )

    with tab1:
        test_cultura_general()

    with tab2:
        intereses = st.text_area("Ingresa tus intereses (separados por comas):")
        habilidades = st.text_area("Ingresa tus habilidades (separadas por comas):")
        rendimiento = st.selectbox(
            "Selecciona tu rendimiento académico:",
            ["Excelente", "Bueno", "Promedio", "Necesita mejorar"],
        )

        if st.button("Generar recomendación", key="generar_recomendacion"):
            if intereses and habilidades:
                with st.spinner("Generando recomendaciones..."):
                    recomendacion = generar_recomendacion(intereses, habilidades, rendimiento)
                st.subheader("Recomendaciones:")
                st.write(recomendacion)
            else:
                st.warning("Por favor, ingresa tus intereses y habilidades.")

    with tab3:
        cuestionario_habilidades()

    with tab4:
        preguntas_api()


if __name__ == "__main__":
    main()

