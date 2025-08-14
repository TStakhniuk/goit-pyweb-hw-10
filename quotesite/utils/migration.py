import os
import django
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "quotesite.settings")
django.setup()

from quotesapp.models import Author, Tag, Quote   # noqa

mongo_user = os.getenv("MONGO_USER")
mongo_pass = os.getenv("MONGO_PASSWORD")
mongo_db = os.getenv("MONGO_DB")
domain = os.getenv("DOMAIN")

uri = f"mongodb+srv://{mongo_user}:{mongo_pass}@{domain}/{mongo_db}?retryWrites=true&w=majority"
client = MongoClient(uri)
db = client[mongo_db]

authors = db.author.find()

for author in authors:
    Author.objects.get_or_create(
        fullname=author['fullname'],
        born_date=author['born_date'],
        born_location=author['born_location'],
        description=author['description']
    )

quotes = db.quote.find()

for quote in quotes:
    tags = []
    for tag in quote['tags']:
        t, *_ = Tag.objects.get_or_create(name=tag)
        tags.append(t)

    exist_quote = bool(len(Quote.objects.filter(quote=quote['quote'])))

    if not exist_quote:
        author = db.author.find_one({'_id': quote['author']})
        a = Author.objects.get(fullname=author['fullname'])
        q = Quote.objects.create(
            quote=quote['quote'],
            author=a
        )

        for tag in tags:
            q.tags.add(tag)