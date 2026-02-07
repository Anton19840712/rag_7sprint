"""
Задание 2: Парсинг Marvel Fandom Wiki.

Скрипт скачивает 30+ статей с marvel.fandom.com,
очищает от HTML-разметки и сохраняет как текстовые файлы.
"""

import io
import os
import re
import sys
import time

# Принудительный UTF-8 для Windows-консоли
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import requests
from bs4 import BeautifulSoup

# Список страниц для скачивания
PAGES = {
    # Персонажи
    "Iron_Man": "iron_man.txt",
    "Spider-Man": "spider_man.txt",
    "Thor_(Marvel_Comics)": "thor.txt",
    "Hulk": "hulk.txt",
    "Captain_America": "captain_america.txt",
    "Black_Widow_(Natasha_Romanova)": "black_widow.txt",
    "Hawkeye_(Clint_Barton)": "hawkeye.txt",
    "Black_Panther": "black_panther.txt",
    "Doctor_Strange": "doctor_strange.txt",
    "Scarlet_Witch": "scarlet_witch.txt",
    "Vision_(Earth-616)": "vision.txt",
    "Captain_Marvel_(Carol_Danvers)": "captain_marvel.txt",
    "Ant-Man_(Scott_Lang)": "ant_man.txt",
    "Thanos": "thanos.txt",
    "Loki_Laufeyson_(Earth-616)": "loki.txt",
    "Nick_Fury": "nick_fury.txt",
    "War_Machine": "war_machine.txt",
    "Falcon_(Sam_Wilson)": "falcon.txt",
    "Winter_Soldier": "winter_soldier.txt",
    "Groot": "groot.txt",
    "Rocket_Raccoon": "rocket_raccoon.txt",
    "Drax_the_Destroyer": "drax.txt",
    "Gamora": "gamora.txt",
    "Nebula": "nebula.txt",
    # Локации
    "Asgard": "asgard.txt",
    "Wakanda": "wakanda.txt",
    "Titan_(Moon)": "titan.txt",
    "Knowhere": "knowhere.txt",
    "Vormir": "vormir.txt",
    # Технологии и артефакты
    "Infinity_Stones": "infinity_stones.txt",
    "Vibranium": "vibranium.txt",
    "Arc_Reactor": "arc_reactor.txt",
    "Mjolnir": "mjolnir.txt",
    # События
    "Battle_of_New_York": "battle_of_new_york.txt",
    "Infinity_War": "infinity_war.txt",
}

BASE_URL = "https://marvel.fandom.com/wiki/"
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "knowledge_base")


def clean_text(soup: BeautifulSoup) -> str:
    """Извлечь и очистить текст статьи."""
    # Удаляем ненужные элементы
    for tag in soup.find_all(["script", "style", "nav", "footer", "header",
                               "aside", "table", "sup", "figure"]):
        tag.decompose()

    # Находим основной контент
    content = soup.find("div", {"class": "mw-parser-output"})
    if not content:
        content = soup.find("div", {"id": "content"})
    if not content:
        return ""

    # Извлекаем текст
    text = content.get_text(separator="\n")

    # Очистка
    lines = []
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        # Пропускаем навигационные элементы
        if line in ("[]", "Edit", "Edit source", "Contents"):
            continue
        if line.startswith("Categories"):
            break
        lines.append(line)

    text = "\n".join(lines)
    # Убираем множественные переносы строк
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text


def scrape_page(page_name: str) -> str:
    """Скачать и очистить одну страницу."""
    url = BASE_URL + page_name
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) "
                       "Chrome/120.0.0.0 Safari/537.36"
    }
    response = requests.get(url, headers=headers, timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    return clean_text(soup)


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    total = len(PAGES)

    for i, (page_name, filename) in enumerate(PAGES.items(), 1):
        filepath = os.path.join(OUTPUT_DIR, filename)
        if os.path.exists(filepath):
            print(f"[{i}/{total}] Пропуск {filename} (уже существует)")
            continue

        print(f"[{i}/{total}] Скачивание {page_name}...")
        try:
            text = scrape_page(page_name)
            if text:
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(text)
                print(f"  -> Сохранено: {filename} ({len(text)} символов)")
            else:
                print(f"  -> Предупреждение: пустой текст для {page_name}")
        except Exception as e:
            print(f"  -> Ошибка: {e}")

        # Пауза между запросами
        time.sleep(1.5)

    print(f"\nГотово! Документы сохранены в {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
