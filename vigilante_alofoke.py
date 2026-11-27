import os
import time
import requests
import smtplib
import pytchat
from email.mime.text import MIMEText

GROQ_KEY = os.environ.get("GROQ_API_KEY", "")
GMAIL_USER = os.environ.get("GMAIL_USER", "yanixamalave6@gmail.com")
GMAIL_PASS = os.environ.get("GMAIL_APP_PASSWORD", "")
DESTINATARIO = "yanixamalave6@gmail.com"

# IMPORTANTE: Cuando empiece el directo, pega aquí las 11 letras/números del enlace de YouTube (después de v= o live/)
VIDEO_ID = "PEGA_AQUI_EL_ID_DEL_ENVIVO"

def leer_chat_en_vivo(video_id, segundos=25):
    if not video_id or "PEGA_AQUI" in video_id:
        print("Aún no has puesto el VIDEO_ID del en vivo.")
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
    url = "https://groq.com"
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
                    "Si detectas una letra/código de premio en pantalla o que el chat explota por una pelea, "
                    "caída, beso o momento viral, responde SOLO con: ALERTA: [resumen corto y directo]. "
                    "Si es charla normal o saludos, responde SOLO: NADA."
                )
            },
            {"role": "user", "content": texto_chat}
        ]
    }
    res = requests.post(url, headers=headers, json=data).json()
    return res["choices"]["message"]["content"].strip()

def enviar_correo(mensaje):
    msg = MIMEText(mensaje)
    msg["Subject"] = "🔥 ALERTA VIRAL / PREMIO EN LA CASA DE ALOFOKE 3"
    msg["From"] = GMAIL_USER
    msg["To"] = DESTINATARIO

    with smtplib.SMTP_SSL("://gmail.com", 465) as server:
        server.login(GMAIL_USER, GMAIL_PASS)
        server.send_message(msg)

if __name__ == "__main__":
    print("Iniciando radar de La Casa de Alofoke 3...")
    mensajes = leer_chat_en_vivo(VIDEO_ID, segundos=25)
    if mensajes:
        resultado = analizar_con_groq(mensajes)
        print("Análisis Groq:", resultado)
        if "ALERTA" in resultado.upper():
            enviar_correo(resultado)
            print("¡Alerta enviada a", DESTINATARIO, "!")
    else:
        print("Sin mensajes nuevos para analizar.")
  
