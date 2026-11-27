import os
import time
import requests
import smtplib
import pytchat
from email.mime.text import MIMEText

GROQ_KEY = os.environ.get("GROQ_API_KEY")
GMAIL_USER = os.environ.get("GMAIL_USER")
GMAIL_PASS = os.environ.get("GMAIL_APP_PASSWORD")
DESTINATARIO = "yanixamalave6@gmail.com"

VIDEO_ID = "Dxi1CRQMQZo"

def leer_chat_en_vivo(video_id, segundos=30):
    if not video_id or "PEGA_AQUI" in video_id:
        print("Aún no has puesto el VIDEO_ID.")
        return ""
    try:
        chat = pytchat.create(video_id=video_id)
        mensajes = []
        inicio = time.time()
        while chat.is_alive() and (time.time() - inicio) < segundos:
            for c in chat.get().sync_items():
                mensajes.append(f"{c.author.name}: {c.message}")
            time.sleep(1)
        chat.terminate()
        return "\n".join(mensajes[-60:])
    except Exception as e:
        print("El directo no está activo o hubo un error:", e)
        return ""

def analizar_con_groq(texto_chat):
            url = "https://api." + "groq." + "com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {GROQ_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "llama-3.1-8b-instant",
        "messages": [
            {
                "role": "system",
                "content": (
                    "Eres el radar viral de La Casa de Alofoke 3. Analiza estos mensajes del chat en vivo. "
                    "Si detectas que la gente repite una letra/código/palabra de la frase del día, o reacciona a una "
                    "pelea, caída, beso o momento viral, responde empezando con la palabra ALERTA: seguida de un resumen breve. "
                    "Si es charla normal o saludos, responde únicamente: NADA"
                )
            },
            {"role": "user", "content": texto_chat}
        ]
    }
    try:
        res = requests.post(url, headers=headers, json=data)
        return res.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:
        print("Error con Groq:", e)
        return "NADA"

def enviar_correo(mensaje):
    msg = MIMEText(mensaje)
    msg["Subject"] = "🔥 ALERTA VIRAL / PREMIO EN LA CASA DE ALOFOKE 3"
    msg["From"] = GMAIL_USER
    msg["To"] = DESTINATARIO

        with smtplib.SMTP_SSL("smtp." + "gmail.com", 465) as server:
        server.login(GMAIL_USER, GMAIL_PASS)
        server.send_message(msg)

if __name__ == "__main__":
    print("Iniciando radar de La Casa de Alofoke 3...")
    mensajes = leer_chat_en_vivo(VIDEO_ID, segundos=30)
    if mensajes:
        resultado = analizar_con_groq(mensajes)
        print("Análisis Groq:", resultado)
        if "ALERTA" in resultado.upper():
            enviar_correo(resultado)
            print("¡Alerta enviada a", DESTINATARIO, "!")
    else:
        print("Sin mensajes nuevos para analizar.")
        
