import requests
from bs4 import BeautifulSoup
import schedule
import time
import hashlib
from datetime import datetime
import telegram
import asyncio

# ==================== CONFIGURACIÓN ====================
BOT_TOKEN = "8188908465:AAEvVbl0YBouN4OgYDv5z30RYzh5H8zEYh4"  # Pon aquí el token de BotFather
CHAT_ID = "1263264389"  # Pon aquí tu chat ID

URLS_TO_MONITOR = [
    "https://industrialcopera.net/",
    "https://domorec.com/",
    "https://salaeltren.com/"
]

previous_hashes = {}

def calcular_hash_contenido(html_content):
    return hashlib.md5(html_content.encode('utf-8')).hexdigest()

def obtener_contenido_web(url):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        for script in soup(["script", "style"]):
            script.decompose()
        texto = soup.get_text()
        lineas = (line.strip() for line in texto.splitlines())
        texto_limpio = '\n'.join(line for line in lineas if line)
        return texto_limpio, None
    except requests.exceptions.RequestException as e:
        return None, f"Error al acceder a {url}: {str(e)}"

async def enviar_mensaje_telegram(mensaje):
    try:
        bot = telegram.Bot(token=BOT_TOKEN)
        await bot.send_message(chat_id=CHAT_ID, text=mensaje, parse_mode='Markdown')
        print(f"Mensaje enviado: {mensaje[:50]}...")
    except Exception as e:
        print(f"Error al enviar mensaje: {e}")

def verificar_cambios_url(url):
    print(f"Verificando: {url}")
    contenido, error = obtener_contenido_web(url)
    if error:
        print(error)
        asyncio.run(enviar_mensaje_telegram(f"⚠️ *Error de acceso*\n{error}"))
        return
    hash_actual = calcular_hash_contenido(contenido)
    if url not in previous_hashes:
        previous_hashes[url] = hash_actual
        mensaje = f"🔔 *Iniciando monitoreo*\nURL: {url}\nFecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        asyncio.run(enviar_mensaje_telegram(mensaje))
        return
    if hash_actual != previous_hashes[url]:
        previous_hashes[url] = hash_actual
        mensaje = f"🚨 *¡CAMBIO DETECTADO!*\nURL: {url}\nFecha y hora: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\nEl contenido ha cambiado."
        asyncio.run(enviar_mensaje_telegram(mensaje))
    else:
        print(f"Sin cambios en {url}")

def verificar_todas_las_urls():
    print(f"\n{'='*40}")
    print(f"Verificación - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*40}")
    for url in URLS_TO_MONITOR:
        verificar_cambios_url(url)
        time.sleep(2)
    print(f"{'='*40}\n")

def iniciar_monitor():
    mensaje_inicio = f"🤖 *Monitor iniciado*\nURLs: {len(URLS_TO_MONITOR)}\nFrecuencia: 30 segundos"
    asyncio.run(enviar_mensaje_telegram(mensaje_inicio))
    verificar_todas_las_urls()
    schedule.every(30).seconds.do(verificar_todas_las_urls)
    print("Bot iniciado, presiona Ctrl+C para detenerlo.")
    while True:
        schedule.run_pending()
        time.sleep(1)

if __name__ == "__main__":
    try:
        iniciar_monitor()
    except KeyboardInterrupt:
        print("Bot detenido por el usuario.")
        asyncio.run(enviar_mensaje_telegram("⏹️ Monitor detenido."))
    except Exception as e:
        print(f"Error crítico: {e}")
        asyncio.run(enviar_mensaje_telegram(f"❌ Error crítico: {e}"))
