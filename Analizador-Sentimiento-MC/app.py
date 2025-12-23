import streamlit as st
from textblob import TextBlob
from deep_translator import GoogleTranslator
from streamlit_mic_recorder import speech_to_text

# Configuración de la página
st.set_page_config(
    page_title="Analizador de Sentimientos",
    page_icon="💭",
    layout="centered"
)

# CSS minimalista y limpio
st.markdown("""
<style>
    /* Fuente limpia */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Poppins', sans-serif;
    }
    
    /* Ocultar elementos innecesarios */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Fondo suave */
    .stApp {
        background: linear-gradient(to bottom, #f0f4f8, #e2e8f0);
    }
    
    /* Título principal */
    .main-title {
        text-align: center;
        font-size: 2.5rem;
        font-weight: 700;
        color: #1e293b;
        margin-bottom: 0.5rem;
    }
    
    .subtitle {
        text-align: center;
        color: #64748b;
        font-size: 1rem;
        margin-bottom: 2rem;
        font-weight: 400;
    }
    
    /* Tabs minimalistas */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background: white;
        padding: 0.5rem;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        color: #64748b;
        border-radius: 8px;
        padding: 0.75rem 1.5rem;
        font-weight: 500;
    }
    
    .stTabs [aria-selected="true"] {
        background: #6366f1;
        color: white;
    }
    
    /* Text area limpia */
    .stTextArea textarea {
        border: 2px solid #e2e8f0;
        border-radius: 12px;
        padding: 1rem;
        font-size: 1rem;
        background: white;
    }
    
    .stTextArea textarea:focus {
        border-color: #6366f1;
        box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
    }
    
    /* Botón principal */
    .stButton > button {
        background: #6366f1;
        color: white;
        border: none;
        padding: 0.875rem 2rem;
        border-radius: 12px;
        font-weight: 600;
        font-size: 1rem;
        width: 100%;
        box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
        transition: all 0.2s;
    }
    
    .stButton > button:hover {
        background: #4f46e5;
        box-shadow: 0 6px 16px rgba(99, 102, 241, 0.4);
        transform: translateY(-2px);
    }
    
    /* Tarjetas de resultados */
    .result-box {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.08);
        margin: 1rem 0;
    }
    
    .result-title {
        font-size: 1rem;
        font-weight: 600;
        color: #64748b;
        margin-bottom: 0.75rem;
    }
    
    .result-content {
        font-size: 1.1rem;
        color: #1e293b;
        line-height: 1.6;
    }
    
    /* Métrica simple */
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        text-align: center;
        box-shadow: 0 2px 12px rgba(0,0,0,0.08);
    }
    
    .metric-emoji {
        font-size: 3rem;
        margin-bottom: 0.5rem;
    }
    
    .metric-value {
        font-size: 1.75rem;
        font-weight: 700;
        margin: 0.5rem 0;
    }
    
    .metric-label {
        color: #64748b;
        font-size: 0.875rem;
        font-weight: 500;
    }
    
    /* Alertas limpias */
    .stSuccess, .stInfo, .stWarning, .stError {
        background: white;
        border-left: 4px solid;
        border-radius: 8px;
        padding: 1rem;
    }
    
    /* Progress bar */
    .stProgress > div > div {
        background: linear-gradient(90deg, #ef4444, #f59e0b, #10b981, #3b82f6, #6366f1);
        height: 8px;
        border-radius: 10px;
    }
    
    /* Footer simple */
    .footer {
        text-align: center;
        padding: 2rem 1rem;
        margin-top: 3rem;
        color: #64748b;
    }
    
    .footer-name {
        font-weight: 600;
        color: #1e293b;
        font-size: 1.1rem;
    }
</style>
""", unsafe_allow_html=True)

# Función de análisis
def analizar_sentimiento(texto):
    try:
        traductor = GoogleTranslator(source="es", target="en")
        texto_en = traductor.translate(texto)
        blob = TextBlob(texto_en)
        return blob.sentiment.polarity, blob.sentiment.subjectivity, texto_en
    except Exception as e:
        st.error(f"Error: {e}")
        return None, None, None

def obtener_clasificacion(polaridad):
    if polaridad > 0.3:
        return "😊", "Muy Positivo", "#10b981"
    elif polaridad > 0.05:
        return "🙂", "Positivo", "#3b82f6"
    elif polaridad > -0.05:
        return "😐", "Neutral", "#6b7280"
    elif polaridad > -0.3:
        return "😔", "Negativo", "#f59e0b"
    else:
        return "😢", "Muy Negativo", "#ef4444"

# Inicializar estado
if 'resultados' not in st.session_state:
    st.session_state.resultados = None

# Encabezado
st.markdown('<h1 class="main-title">💭 Analizador de Sentimientos</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Descubre las emociones en tus palabras</p>', unsafe_allow_html=True)

# Tabs
tab1, tab2 = st.tabs(["✍️ Escribir", "🎤 Hablar"])

with tab1:
    st.markdown("#### Escribe tu mensaje")
    texto = st.text_area(
        "",
        placeholder="Ejemplo: Hoy me siento muy feliz porque aprendí algo nuevo...",
        height=150,
        label_visibility="collapsed"
    )
    
    if st.button("Analizar", key="btn_texto"):
        if texto.strip():
            with st.spinner("Analizando..."):
                pol, sub, txt_en = analizar_sentimiento(texto)
                if pol is not None:
                    st.session_state.resultados = {
                        'texto': texto,
                        'polaridad': pol,
                        'subjetividad': sub,
                        'texto_en': txt_en
                    }
                    st.rerun()
        else:
            st.warning("⚠️ Escribe un texto para analizar")

with tab2:
    st.markdown("#### Graba tu voz")
    
    # Crear un contenedor con estilo para el micrófono
    st.markdown("""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                padding: 2rem; 
                border-radius: 16px; 
                text-align: center;
                margin: 1rem 0;">
        <p style="color: white; font-size: 1.1rem; margin-bottom: 1rem;">
            🎤 Presiona el botón y habla claramente
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    texto_voz = speech_to_text(language="es-ES", just_once=True, key="mic", start_prompt="🎙️ Iniciar Grabación", stop_prompt="⏹️ Detener", use_container_width=True)
    
    if texto_voz:
        st.markdown("""
        <div style="background: white; 
                    padding: 1.5rem; 
                    border-radius: 12px;
                    border-left: 4px solid #10b981;
                    margin: 1rem 0;">
            <p style="color: #10b981; font-weight: 600; margin-bottom: 0.5rem;">
                ✅ Texto reconocido correctamente
            </p>
            <p style="color: #1e293b; font-size: 1.1rem;">
                "{}"
            </p>
        </div>
        """.format(texto_voz), unsafe_allow_html=True)
        
        with st.spinner("Analizando..."):
            pol, sub, txt_en = analizar_sentimiento(texto_voz)
            if pol is not None:
                st.session_state.resultados = {
                    'texto': texto_voz,
                    'polaridad': pol,
                    'subjetividad': sub,
                    'texto_en': txt_en
                }
                st.rerun()

# Mostrar resultados
if st.session_state.resultados:
    data = st.session_state.resultados
    emoji, clasificacion, color = obtener_clasificacion(data['polaridad'])
    
    st.markdown("---")
    
    # Texto analizado
    st.markdown(f"""
    <div class="result-box">
        <div class="result-title">📝 Tu mensaje</div>
        <div class="result-content">{data['texto']}</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Métricas
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-emoji">{emoji}</div>
            <div class="metric-value" style="color:{color}">{clasificacion}</div>
            <div class="metric-label">Sentimiento</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{data['polaridad']:.2f}</div>
            <div class="metric-label">Polaridad</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{(data['subjetividad']*100):.0f}%</div>
            <div class="metric-label">Subjetividad</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Barra de polaridad
    st.markdown("#### Escala de Sentimiento")
    progreso = (data['polaridad'] + 1) / 2
    st.progress(progreso)
    
    col_izq, col_der = st.columns(2)
    with col_izq:
        st.caption("😢 Negativo")
    with col_der:
        st.caption("😊 Positivo", unsafe_allow_html=True)
    
    # Interpretación simple
    st.markdown("#### Interpretación")
    
    if data['polaridad'] > 0.3:
        st.success("🎉 Tu mensaje refleja emociones muy positivas y optimistas")
    elif data['polaridad'] > 0.05:
        st.success("😊 Tu mensaje tiene un tono positivo")
    elif data['polaridad'] > -0.05:
        st.info("😐 Tu mensaje es neutral, sin emociones marcadas")
    elif data['polaridad'] > -0.3:
        st.warning("😔 Tu mensaje refleja un tono negativo")
    else:
        st.error("😢 Tu mensaje expresa emociones muy negativas")
    
    # Detalles técnicos (colapsado)
    with st.expander("Ver más detalles"):
        st.markdown(f"""
        **Traducción:** {data['texto_en']}
        
        **Polaridad:** {data['polaridad']:.3f} (de -1 a +1)
        - Valores negativos indican sentimientos negativos
        - Valores positivos indican sentimientos positivos
        
        **Subjetividad:** {data['subjetividad']:.3f} (de 0 a 1)
        - 0 = Objetivo (hechos)
        - 1 = Subjetivo (opiniones)
        """)

# Footer
st.markdown("""
<div class="footer">
    <div class="footer-name">💜 Desarrollado por Maura Calle</div>
    <div style="font-size: 0.875rem; margin-top: 0.5rem;">
        Streamlit • TextBlob • Deep Translator
    </div>
</div>
""", unsafe_allow_html=True)