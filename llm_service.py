# llm_service.py
import requests

# Configuración de proveedores de API
API_PROVIDERS = {
    "Groq": {
        "url": "https://api.groq.com/openai/v1/chat/completions",
        "models": ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "mixtral-8x7b-32768", "gemma2-9b-it"]
    },
    "OpenAI": {
        "url": "https://api.openai.com/v1/chat/completions",
        "models": ["gpt-4o-mini", "gpt-4o", "gpt-3.5-turbo"]
    },
    "Ollama (Local)": {
        "url": "http://localhost:11434/api/chat",
        "models": ["llama2", "mistral", "phi3"]
    }
}

def generate_answer(api_url, model_name, system_prompt, user_query, api_key=None):
    """
    Envía el contexto y la pregunta a la API del LLM.
    Soporta OpenAI, Groq y Ollama.
    """
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_query}
    ]

    payload = {
        "model": model_name,
        "messages": messages,
    }
    
    # Solo añadir stream si no es API estilo OpenAI
    if "ollama" in api_url.lower():
        payload["stream"] = False

    headers = {"Content-Type": "application/json"}
    
    # Añadir API key si está disponible
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    try:
        response = requests.post(
            api_url, 
            headers=headers,
            json=payload,
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            # Formato OpenAI/Groq
            if 'choices' in data and len(data['choices']) > 0:
                return data['choices'][0]['message']['content']
            # Formato Ollama
            elif 'message' in data and 'content' in data['message']:
                return data['message']['content']
            elif 'response' in data:
                return data['response']
            else:
                return str(data)
        else:
            return f"Error API: {response.status_code} - {response.text}"

    except requests.exceptions.ConnectionError:
        return "Error de Conexión: No se pudo contactar con la API. Verifica la URL."
    except Exception as e:
        return f"Error inesperado: {str(e)}"