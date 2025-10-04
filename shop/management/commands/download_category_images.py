import os
import requests
from django.core.management.base import BaseCommand
from django.conf import settings

CATEGORY_IMAGES = {
    "electronics.jpg": "https://images.unsplash.com/photo-1518770660439-4636190af475?w=800",  # gadgets
    "fashion.jpg": "https://images.unsplash.com/photo-1521335629791-ce4aec67dd47?w=800",      # fashion
    "grocery.jpg": "https://images.unsplash.com/photo-1606788075761-7eab1e4c25e1?w=800",      # grocery
    "books.jpg": "https://images.unsplash.com/photo-1512820790803-83ca734da794?w=800"         # books
}

class Command(BaseCommand):
    help = "Download category images into media/categories"

    def handle(self, *args, **kwargs):
        folder = os.path.join(settings.MEDIA_ROOT, "categories")
        os.makedirs(folder, exist_ok=True)

        for filename, url in CATEGORY_IMAGES.items():
            path = os.path.join(folder, filename)
            if not os.path.exists(path):
                self.stdout.write(f"Downloading {filename}...")
                r = requests.get(url, stream=True)
                with open(path, "wb") as f:
                    for chunk in r.iter_content(1024):
                        f.write(chunk)
        self.stdout.write(self.style.SUCCESS("All category images downloaded."))
