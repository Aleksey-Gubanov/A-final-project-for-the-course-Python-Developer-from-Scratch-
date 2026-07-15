"""Проверка конфигурации проекта"""

from config import check_config, VK_USER_TOKEN, VK_GROUP_TOKEN, VK_GROUP_ID

print("="*60)
print("🔍 Проверка конфигурации Digital_flirt")
print("="*60)

# Проверяем наличие всех переменных
if check_config():
    print("\n✅ Конфигурация корректна!")
    print(f"\n📋 Информация:")
    print(f"   - VK_USER_TOKEN: {VK_USER_TOKEN[:20]}... (длина: {len(VK_USER_TOKEN)})")
    print(f"   - VK_GROUP_TOKEN: {VK_GROUP_TOKEN[:20]}... (длина: {len(VK_GROUP_TOKEN)})")
    print(f"   - VK_GROUP_ID: {VK_GROUP_ID}")
else:
    print("\n❌ Ошибки в конфигурации! Проверь файл .env")