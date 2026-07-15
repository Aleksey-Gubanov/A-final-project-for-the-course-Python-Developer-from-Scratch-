import vk_api
from config import VK_GROUP_TOKEN

vk = vk_api.VkApi(token=VK_GROUP_TOKEN).get_api()

# Простейшая клавиатура ОДНОЙ кнопкой
keyboard = {
    "one_time": False,
    "buttons": [
        [{
            "action": {
                "type": "text",
                "label": "ТЕСТОВАЯ КНОПКА"
            },
            "color": "positive"
        }]
    ]
}

import json
vk.messages.send(
    user_id=397812957,
    message="Тест клавиатуры",
    keyboard=json.dumps(keyboard),
    random_id=vk_api.utils.get_random_id()
)
print("Отправлено!")