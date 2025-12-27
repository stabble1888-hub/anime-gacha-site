from flask import Flask, render_template, jsonify, request
import requests
import random

app = Flask(__name__)

# --- НАСТРОЙКИ ИСТОЧНИКОВ ---
# Мы используем комбинацию 4-х самых надежных API:
# 1. Waifu.pics
# 2. Nekos.best
# 3. PurrBot (Отличный источник GIF для NSFW)
# 4. Waifu.im (Высокое качество, теги)

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/91.0.4472.124 Safari/537.36'
}

# --- КАТЕГОРИИ SFW (БЕЗОПАСНЫЕ) ---
# Ключ: Русское название -> Значение: (API_SOURCE, API_TAG)
SFW_CATALOG = {
    "Вайфу (Waifu)": [("waifu.pics", "waifu"), ("nekos.best", "waifu"), ("waifu.im", "waifu")],
    "Неко (Кошечки)": [("waifu.pics", "neko"), ("nekos.best", "neko")],
    "Кицунэ (Лисички)": [("nekos.best", "kitsune")],
    "Горничные (Maid)": [("waifu.im", "maid")],
    "В форме (Uniform)": [("waifu.im", "uniform")],
    "Шинобу": [("waifu.pics", "shinobu")],
    "Мегумин": [("waifu.pics", "megumin")],
    "Хулиганка": [("waifu.pics", "bully")],
    "Обнимашки": [("waifu.pics", "cuddle"), ("nekos.best", "cuddle")],
    "Плач": [("waifu.pics", "cry"), ("nekos.best", "cry")],
    "Поцелуй": [("waifu.pics", "kiss"), ("nekos.best", "kiss")],
    "Лизнуть": [("waifu.pics", "lick")],
    "Погладить": [("waifu.pics", "pat"), ("nekos.best", "pat")],
    "Довольная": [("waifu.pics", "smug"), ("nekos.best", "smug")],
    "Удар битой (Bonk)": [("waifu.pics", "bonk")],
    "Бросок": [("waifu.pics", "yeet")],
    "Смущение": [("waifu.pics", "blush"), ("nekos.best", "blush")],
    "Улыбка": [("waifu.pics", "smile"), ("nekos.best", "smile")],
    "Махать": [("waifu.pics", "wave"), ("nekos.best", "wave")],
    "Дать пять": [("waifu.pics", "highfive"), ("nekos.best", "highfive")],
    "Держаться за руки": [("waifu.pics", "handhold"), ("nekos.best", "handhold")],
    "Кусь (Nom)": [("waifu.pics", "nom"), ("nekos.best", "nom")],
    "Укус (Bite)": [("waifu.pics", "bite"), ("nekos.best", "bite")],
    "Напрыгнуть (Glomp)": [("waifu.pics", "glomp")],
    "Шлепок": [("waifu.pics", "slap"), ("nekos.best", "slap")],
    "Убить": [("waifu.pics", "kill")],
    "Пинок": [("waifu.pics", "kick"), ("nekos.best", "kick")],
    "Счастье": [("waifu.pics", "happy"), ("nekos.best", "happy")],
    "Подмигнуть": [("waifu.pics", "wink"), ("nekos.best", "wink")],
    "Тыкнуть": [("waifu.pics", "poke"), ("nekos.best", "poke")],
    "Танец": [("waifu.pics", "dance"), ("nekos.best", "dance")],
    "Кринж": [("waifu.pics", "cringe")],
    "Авуу (Вой)": [("waifu.pics", "awoo")],
    "Еда (Feed)": [("nekos.best", "feed")],
    "Сон (Sleep)": [("nekos.best", "sleep")],
    "Смех (Laugh)": [("nekos.best", "laugh")],
    "Стрелять (Shoot)": [("nekos.best", "shoot")],
    "Думать (Think)": [("nekos.best", "think")]
}

# --- КАТЕГОРИИ NSFW (18+) ---
# Используем PurrBot и Waifu.im для расширения списка
NSFW_CATALOG = {
    "Вайфу 18+": [("waifu.pics", "waifu"), ("nekos.best", "waifu"), ("waifu.im", "waifu")],
    "Неко 18+": [("waifu.pics", "neko"), ("nekos.best", "neko"), ("purrbot", "neko")],
    "Хентай (Hentai)": [("waifu.im", "hentai"), ("purrbot", "fuck")], 
    "Трап (Trap)": [("waifu.pics", "trap")],
    "Блоуджоб (Mouth)": [("waifu.pics", "blowjob"), ("purrbot", "blowjob")],
    "Анал": [("purrbot", "anal")],
    "Секс (Fuck)": [("purrbot", "fuck")],
    "Сперма (Cum)": [("purrbot", "cum")],
    "Куннилингус": [("purrbot", "pussylick")],
    "Соло": [("purrbot", "solo")],
    "Юри (Лесби)": [("purrbot", "yuri")],
    "Групповуха": [("purrbot", "threesome_m"), ("purrbot", "threesome_f")],
    "Кицунэ 18+": [("nekos.best", "kitsune")],
    "Грудь (Boobs)": [("hmtai", "boobs"), ("waifu.im", "ero")], 
    "Эротика (Ecchi)": [("waifu.im", "ecchi"), ("waifu.im", "ero")],
    "Ахэгао": [("hmtai", "ahegao")],
    "В трусиках": [("hmtai", "panties")],
    "Попка (Ass)": [("hmtai", "ass"), ("waifu.im", "ass")],
    "Горничные 18+": [("waifu.im", "maid")],
    "БДСМ": [("hmtai", "bdsm")],
    "В очках": [("hmtai", "glasses")],
    "Тентакли": [("hmtai", "tentacles")],
    "Чулки": [("hmtai", "thighs")], 
    "Униформа 18+": [("waifu.im", "uniform")],
    "Паузури": [("waifu.im", "paizuri")],
    "Милует (Milf)": [("waifu.im", "milf")]
}

@app.route('/')
def index():
    return render_template('index.html', 
                           sfw_cats=list(SFW_CATALOG.keys()), 
                           nsfw_cats=list(NSFW_CATALOG.keys()))

# --- ФУНКЦИИ ЗАГРУЗКИ (Драйверы API) ---

def fetch_waifu_pics(tag, mode):
    # mode: 'sfw' or 'nsfw'
    try:
        url = f"https://api.waifu.pics/{mode}/{tag}"
        r = requests.get(url, headers=HEADERS, timeout=3)
        return r.json().get('url') if r.status_code == 200 else None
    except: return None

def fetch_nekos_best(tag):
    try:
        url = f"https://nekos.best/api/v2/{tag}"
        r = requests.get(url, headers=HEADERS, timeout=3)
        if r.status_code == 200:
            return r.json()['results'][0]['url']
    except: return None

def fetch_purrbot(tag):
    try:
        # PurrBot API
        url = f"https://purrbot.site/api/img/nsfw/{tag}/gif"
        r = requests.get(url, headers=HEADERS, timeout=4)
        if r.status_code == 200:
            data = r.json()
            if not data.get('error'):
                return data.get('link')
    except: return None

def fetch_waifu_im(tag, is_nsfw):
    try:
        nsfw_str = "true" if is_nsfw else "false"
        url = f"https://api.waifu.im/search?included_tags={tag}&is_nsfw={nsfw_str}"
        r = requests.get(url, headers=HEADERS, timeout=4)
        if r.status_code == 200:
            data = r.json()
            if 'images' in data and len(data['images']) > 0:
                return data['images'][0]['url']
    except: return None

def fetch_hmtai(tag):
    try:
        # HMtai API v2
        url = f"https://hmtai.hatsunia.cfd/v2/{tag}"
        r = requests.get(url, headers=HEADERS, timeout=4)
        if r.status_code == 200:
            return r.json().get('url')
    except: return None

@app.route('/get_anime', methods=['POST'])
def get_anime():
    data = request.json
    mode = data.get('mode') # 'sfw' or 'nsfw'
    category = data.get('category')
    
    # Получаем список источников для выбранной категории
    if mode == 'sfw':
        sources = SFW_CATALOG.get(category)
    else:
        sources = NSFW_CATALOG.get(category)

    if not sources:
        return jsonify({'error': 'Категория не найдена'}), 404

    # Перемешиваем источники для разнообразия
    random.shuffle(sources)
    
    image_url = None

    # Пробуем каждый источник в списке, пока не получим картинку
    for api_name, tag in sources:
        if api_name == "waifu.pics":
            image_url = fetch_waifu_pics(tag, mode)
        elif api_name == "nekos.best":
            image_url = fetch_nekos_best(tag)
        elif api_name == "purrbot":
            image_url = fetch_purrbot(tag)
        elif api_name == "waifu.im":
            image_url = fetch_waifu_im(tag, is_nsfw=(mode == 'nsfw'))
        elif api_name == "hmtai":
            image_url = fetch_hmtai(tag)
        
        if image_url:
            break
    
    # FALLBACK (Если вдруг все источники упали, даем запасную вайфу)
    if not image_url:
        print(f"FAILED to fetch {category}, using fallback.")
        if mode == 'sfw':
             image_url = fetch_waifu_pics('waifu', 'sfw')
        else:
             image_url = fetch_waifu_pics('waifu', 'nsfw')

    if image_url:
        return jsonify({'url': image_url})
    else:
        return jsonify({'error': 'Сервис временно недоступен'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)