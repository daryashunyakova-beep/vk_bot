import vk_api
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
import random
import logging
import json

# ============= НАСТРОЙКИ =============
GROUP_ID = 237249026  # ЗАМЕНИТЕ НА ВАШ ID!
GROUP_TOKEN = "vk1.a.w3qNes48n-UK0vUGJ28XGIau_e1zCAtGhfe4mvHv2JO6I7dmVOxYA73TQTSfISGTnP5MdKK0wsaHCbUdp9PRjlAhVTNeoKqX-m6OPwrgPGAEQ99T9_S641m_k8D5_k_Rep7wvSZYutnxlYQ9J8gH7oe2WTr5DxCNZfiYnzf_rBMeD0owc3gISrmO5gWXnfBfPiaNBLgtaW6Wn0jb3RO-Rw"  # ВСТАВЬТЕ ВАШ ТОКЕН

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

user_modes = {}

# Советы
AI_ADVICE = [
    "📊 *Совет:* Разбей проблему на части. Составь план действий.",
    "🎯 *Совет:* Поставь конкретную цель и определи сроки.",
    "🧠 *Совет:* Запиши 3 позитивных аспекта ситуации.",
    "⚙️ *Совет:* Попробуй делегировать рутинные задачи.",
    "📚 *Совет:* Найди 2-3 ресурса по твоей теме и изучи их."
]

FRIEND_ADVICE = [
    "😔 Слышу тебя. Держись! Обнимаю 🫂",
    "💪 Ты справишься! Я в тебя верю.",
    "😊 Давай вместе посмотрим на это с другой стороны?",
    "🫂 Ты молодец, что говоришь об этом. Держись!",
    "🌟 Помни: ты не один. У тебя есть я (виртуально) и те, кто рядом."
]

def get_main_keyboard():
    """Создает клавиатуру с выбором режима"""
    keyboard = {
        "one_time": False,
        "buttons": [
            [
                {
                    "action": {
                        "type": "text",
                        "label": "🤖 ИИ-СОВЕТНИК",
                        "payload": json.dumps({"mode": "ai"})
                    },
                    "color": "primary"
                },
                {
                    "action": {
                        "type": "text",
                        "label": "👥 ДРУГ",
                        "payload": json.dumps({"mode": "friend"})
                    },
                    "color": "positive"
                }
            ]
        ]
    }
    return keyboard

def send_message(vk, user_id, text, keyboard=None):
    """Отправляет сообщение пользователю"""
    try:
        # Правильный способ отправки сообщения в VK API
        if keyboard:
            vk.messages.send(
                user_id=user_id,
                message=text,
                random_id=random.randint(1, 2**31),
                keyboard=json.dumps(keyboard, ensure_ascii=False)
            )
        else:
            vk.messages.send(
                user_id=user_id,
                message=text,
                random_id=random.randint(1, 2**31)
            )
        logger.info(f"Сообщение отправлено пользователю {user_id}")
    except Exception as e:
        logger.error(f"Ошибка при отправке сообщения: {e}")

def main():
    """Запуск VK бота"""
    try:
        # Авторизация
        vk_session = vk_api.VkApi(token=GROUP_TOKEN)
        vk = vk_session.get_api()
        
        # Подключаем Long Poll
        longpoll = VkBotLongPoll(vk_session, GROUP_ID)
        
        print(f"✅ Бот запущен! ID сообщества: {GROUP_ID}")
        print("Ожидание сообщений...\n")
        
        # Основной цикл обработки событий
        for event in longpoll.listen():
            if event.type == VkBotEventType.MESSAGE_NEW:
                try:
                    message = event.object.message
                    user_id = message["from_id"]
                    message_text = message.get("text", "").strip()
                    
                    # Игнорируем пустые сообщения
                    if not message_text:
                        continue
                    
                    print(f"Получено сообщение от {user_id}: {message_text}")
                    
                    # Проверяем наличие payload (кнопки)
                    payload = message.get("payload")
                    if payload:
                        payload_data = json.loads(payload)
                        if "mode" in payload_data:
                            mode = payload_data["mode"]
                            user_modes[user_id] = mode
                            mode_name = "ИИ-СОВЕТНИК" if mode == "ai" else "ДРУГ"
                            send_message(vk, user_id, f"✅ Режим {mode_name} активирован!\n\nПросто напиши мне свою проблему или настроение.")
                        continue
                    
                    # Обработка команды "привет"
                    if message_text.lower() in ["привет", "start", "/start", "начать"]:
                        send_message(vk, user_id, 
                            "👋 Привет! Я бот, который показывает разницу между ИИ и человеком.\n\nВыбери режим:",
                            get_main_keyboard())
                        continue
                    
                    # Получаем режим пользователя
                    mode = user_modes.get(user_id)
                    
                    if mode is None:
                        # Режим не выбран
                        send_message(vk, user_id, 
                            "Сначала выбери режим! Напиши 'Привет' или нажми /start",
                            get_main_keyboard())
                        continue
                    
                    # Генерируем ответ в зависимости от режима
                    if mode == "ai":
                        response = random.choice(AI_ADVICE)
                    else:  # mode == "friend"
                        response = random.choice(FRIEND_ADVICE)
                    
                    send_message(vk, user_id, response)
                    
                except Exception as e:
                    logger.error(f"Ошибка при обработке сообщения: {e}")
                    
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    main()
