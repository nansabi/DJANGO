from typing import Any
from blog.models import Category
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "This command inserts Category data"

    def handle(self, *args: Any, **options: Any):
        Category.objects.all().delete()
        
        categories = [
            'Sports',
            'Technology',
            'Science',
            'Art',
            'Food'
        ]

        for categorie_name in categories:
            Category.objects.create(name = categorie_name)#Category.objects.create() → Inserts a new row into the Category table with the given name.

        self.stdout.write(self.style.SUCCESS("✔ Completed inserting data!"))
