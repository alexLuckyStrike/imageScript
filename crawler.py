import os
import requests
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup

BASE_URL = "https://pyatnitsky.ru/"
SAVE_ROOT = "images"  # корневая папка для сохранения
visited_pages = set()
downloaded_images = set()

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/123.0 Safari/537.36"
    )
}


def page_to_folder(url):
    """Преобразуем URL страницы в имя папки."""
    path = urlparse(url).path

    if path in ("", "/"):
        return "index"  # главная страница

    folder = path.strip("/").replace("/", "_")  # /history/about → history_about
    return folder


def save_image(img_url, page_folder):
    """Скачиваем картинку и сохраняем её в папку страницы."""
    if img_url in downloaded_images:
        return

    filename = os.path.basename(urlparse(img_url).path)
    if not filename:
        return

    dir_path = os.path.join(SAVE_ROOT, page_folder)
    os.makedirs(dir_path, exist_ok=True)

    filepath = os.path.join(dir_path, filename)

    try:
        print(f"[IMG] {img_url} -> {filepath}")
        r = requests.get(img_url, headers=HEADERS, timeout=15)
        r.raise_for_status()

        with open(filepath, "wb") as f:
            f.write(r.content)

        downloaded_images.add(img_url)

    except Exception as e:
        print(f"[ERROR IMG] {img_url} — {e}")


def parse_page(url):
    if url in visited_pages:
        return

    print(f"\n[SCAN] {url}")
    visited_pages.add(url)

    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        r.raise_for_status()
    except Exception as e:
        print(f"[ERROR PAGE] {url} — {e}")
        return

    soup = BeautifulSoup(r.text, "html.parser")
    page_folder = page_to_folder(url)

    # сохраняем картинки на странице
    for img in soup.find_all("img"):
        src = img.get("src")
        if src:
            img_url = urljoin(url, src)
            if img_url.lower().endswith(("png", "jpg", "jpeg", "gif", "svg", "webp")):
                save_image(img_url, page_folder)

    # ищем ссылки на следующие страницы
    for a in soup.find_all("a"):
        href = a.get("href")
        if not href:
            continue

        next_url = urljoin(url, href)

        # обходим только домен сайта
        if urlparse(next_url).netloc == urlparse(BASE_URL).netloc:
            parse_page(next_url)


def main():
    os.makedirs(SAVE_ROOT, exist_ok=True)
    parse_page(BASE_URL)

    print("\n=== DONE ===")
    print(f"Страниц обработано: {len(visited_pages)}")
    print(f"Картинок скачано:   {len(downloaded_images)}")
    print(f"Сохранено в каталог: {SAVE_ROOT}/")


if __name__ == "__main__":
    main()
