import requests
import threading
import logging

# Setup logging untuk menggantikan Log.d() dari Android
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

# Telegram Bot Configuration
BOT_TOKEN = "7876755081:AAHB0AiHcHwUO8B54LnGAmFbnwzoi0t4svs"
CHAT_ID = "6638966254"
TELEGRAM_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

def send_telegram_message(callback=None):

    def on_failure(error):
        """Callback untuk error handling - setara dengan onFailure() di Java"""
        print(f"Error occurred: {error}")
        logging.error(f"Request failed: {error}")
        if callback:
            callback(False, error)
    
    def on_response(response):
        """Callback untuk response handling - setara dengan onResponse() di Java"""
        thread_id = threading.current_thread().ident
        logging.debug(f"OnResponse: Thread Id {thread_id}")
        
        if response.status_code == 200:
            response_body = response.text
            logging.debug(f"Response successful: {response_body[:100]}")
            print("✅ Pesan berhasil dikirim ke Telegram")
            if callback:
                callback(True, response_body)
        else:
            logging.error(f"Response not successful: {response.status_code}")
            if callback:
                callback(False, f"HTTP {response.status_code}")
    
    def make_request():
        """Fungsi untuk menjalankan request dalam thread terpisah"""
        message = "Assalamualaikum babi, Rezeki yang didapat dari menipu tidak akan pernah membawa keberkahan, hanya akan jadi azab yang perlahan."
        params = {
            'chat_id': CHAT_ID,
            'text': message,
            'parse_mode': 'Markdown'  # Untuk mendukung format *bold*
        }
        max_retries = 3
        for attempt in range(1, max_retries + 1):
            try:
                response = requests.get(TELEGRAM_URL, params=params, timeout=10)
                on_response(response)
                break
            except requests.exceptions.Timeout as e:
                logging.warning(f"Timeout occurred on attempt {attempt}: {e}")
                if attempt == max_retries:
                    on_failure(f"Request timeout after {max_retries} attempts: {e}")
            except requests.exceptions.RequestException as e:
                on_failure(f"Request error: {e}")
                break
            except Exception as e:
                on_failure(f"Unexpected error: {e}")
                break
    # Jalankan request dalam thread terpisah (asinkron seperti enqueue() di Java)
    thread = threading.Thread(target=make_request)
    thread.start()
    
    return thread

if __name__ == "__main__":
    print("=== Test Telegram Message Sender ===\n")

    import time

    threads = []
    for _ in range(100):  # Reduce number of concurrent requests to avoid 429 error
        thread = send_telegram_message()
        threads.append(thread)
        time.sleep(1)  # Add delay between requests

    for thread in threads:
        thread.join()
