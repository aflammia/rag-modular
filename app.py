# app.py
from corpus import get_corpus
from retriever import BM25Retriever
from llm_service import generate_answer, API_PROVIDERS
import streamlit as st

# --- CONFIGURACIÓN ---
st.set_page_config(page_title="RAG Modular", layout="wide")

# --- CARGA DE RECURSOS (CACHED) ---
@st.cache_resource
def initialize_search_engine():
    data = get_corpus()
    retriever = BM25Retriever(data)
    return retriever

retriever_engine = initialize_search_engine()

# --- INTERFAZ ---
st.title("🧩 Sistema RAG Modular")
st.markdown("Arquitectura limpia: **Datos** -> **Retriever (BM25)** -> **Generator (API LLM)**")

with st.sidebar:
    st.header("Configuración")
    
    # Selector de proveedor
    provider = st.selectbox("Proveedor LLM", list(API_PROVIDERS.keys()))
    api_url = API_PROVIDERS[provider]["url"]
    
    # Selector de modelo según proveedor
    model_name = st.selectbox("Modelo", API_PROVIDERS[provider]["models"])
    
    # API Key (solo para servicios que lo requieren)
    api_key = None
    if provider in ["Groq", "OpenAI"]:
        api_key = st.text_input("API Key", type="password", 
                                help="Obtén tu key en https://console.groq.com o https://platform.openai.com")
    
    top_k = st.slider("Top K Docs", 1, 10, 3)
    
    st.divider()
    st.caption("💡 **Groq** ofrece tier gratuito generoso")

# --- FLUJO DE APLICACIÓN ---
query = st.text_input("Ingresa tu consulta:")

if st.button("Consultar"):
    if not query:
        st.warning("Por favor escribe una pregunta.")
    else:
        # 1. RETRIEVAL
        with st.spinner("Buscando información..."):
            relevant_docs = retriever_engine.search(query, top_k=top_k)
        
        # Mostrar Evidencia
        with st.expander(f"📚 Contexto Recuperado ({len(relevant_docs)} docs)", expanded=True):
            context_text = ""
            for doc_id, text in relevant_docs.items():
                st.markdown(f"**[{doc_id}]**: {text}")
                context_text += f"[{doc_id}]: {text}\n"

        # 2. PROMPT ENGINEERING
        system_prompt = f"""
        You are a generic assistant. Answer the user's question using ONLY the following context.
        If the answer is not in the context, state that you don't know.
        Cite the documents you use like this [docX].
        
        Context:
        {context_text}
        """

        # 3. GENERATION
        with st.spinner("Generando respuesta..."):
            answer = generate_answer(api_url, model_name, system_prompt, query, api_key)
        
        st.success("Respuesta:")
        st.write(answer)