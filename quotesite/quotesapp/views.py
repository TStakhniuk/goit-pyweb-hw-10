from django.shortcuts import render, redirect
from django.core.paginator import Paginator, EmptyPage
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import AuthorForm, QuoteForm
from .models import Quote, Author, Tag
from .templatetags.custom_filters import urlify
from django.db.models import Count
import requests
from bs4 import BeautifulSoup


# Create your views here.
def main(request, page=1, tag=None):
    quotes = Quote.objects.all().order_by('-created_at')

    if tag:
        quotes = quotes.filter(tags__name=tag)
        if not quotes.exists():
            return render(request, "quotesapp/404.html", status=404)

    per_page = 10
    paginator = Paginator(quotes, per_page)
    try:
        quotes_on_page = paginator.page(page)
    except EmptyPage:
        return render(request, "quotesapp/404.html", status=404)

    # Top Ten tags
    top_tags = get_top_tags()

    return render(request, "quotesapp/index.html", context = { "quotes": quotes_on_page, "tag": tag, "top_tags": top_tags })


# Helper function to get top tags with font sizes for display
def get_top_tags(n=10, min_size=6, max_size=28):
    top_tags_qs = Tag.objects.annotate(num_quotes=Count('quote')).order_by('-num_quotes')
    top_tags = list(top_tags_qs[:n])

    if top_tags:
        max_count = top_tags[0].num_quotes
        min_count = top_tags[-1].num_quotes if top_tags[-1].num_quotes else 1
        for tag_obj in top_tags:
            if max_count != min_count:
                size = min_size + (tag_obj.num_quotes - min_count) * (max_size - min_size) / (max_count - min_count)
            else:
                size = max_size
            tag_obj.font_size = round(size)
    return top_tags


def author_detail(request, slug):
    try:
        author = next(a for a in Author.objects.all() if urlify(a.fullname) == slug)
    except StopIteration:
        return render(request, "quotesapp/404.html", status=404)

    return render(request, "quotesapp/author_detail.html", {"author": author})


@login_required
def add_author(request):
    if request.method == 'POST':
        fullname = request.POST.get('fullname')
        if Author.objects.filter(fullname=fullname).exists(): # check if such an author already exists
            messages.error(request, f"Author '{fullname}' already exists!")
            return render(request, 'quotesapp/add_author.html', {'form': AuthorForm(request.POST)})

        form = AuthorForm(request.POST)
        if form.is_valid():
            author = form.save(commit=False)
            author.user = request.user
            author.save()
            messages.success(request, f"Author '{fullname}' created successfully!")
            return redirect('quotesapp:add_author')
    else:
        form = AuthorForm()
    return render(request, 'quotesapp/add_author.html', {'form': form})



@login_required
def add_quote(request):
    if request.method == 'POST':
        form = QuoteForm(request.POST)
        if form.is_valid():
            quote_text = form.cleaned_data['quote'].strip()
            if not (quote_text.startswith('“') and quote_text.endswith('”')):
                quote_text = quote_text.strip('“”"\'')
                quote_text = f'“{quote_text}”'
            author = form.cleaned_data['author']
            tags_list = form.cleaned_data['tags'].split(',') if form.cleaned_data['tags'] else []

            quote = Quote.objects.create(
                quote=quote_text,
                author=author,
                user=request.user
            )

            # add tags (create new ones if they don't exist)
            for tag_name in tags_list:
                tag_name = tag_name.strip()
                if tag_name:
                    tag, _ = Tag.objects.get_or_create(name=tag_name)
                    quote.tags.add(tag)

            messages.success(request, "Quote added successfully!")
            return redirect('quotesapp:add_quote')
    else:
        form = QuoteForm()
    return render(request, 'quotesapp/add_quote.html', {'form': form})


@login_required
def scrape_quotes(request):
    if request.method == "POST":
        base_url = "https://quotes.toscrape.com/"
        count_quotes = 0
        count_authors = 0

        try:
            next_page = base_url
            while next_page:
                response = requests.get(next_page)
                if response.status_code != 200:
                    messages.error(request, f"Failed to fetch {next_page}")
                    return redirect('quotesapp:scrape_quotes')

                soup = BeautifulSoup(response.text, "html.parser")
                quotes_divs = soup.select("div.quote")

                for q in quotes_divs:
                    text = q.select_one("span.text").get_text(strip=True)
                    author_name = q.select_one("small.author").get_text(strip=True)
                    tag_names = [t.get_text(strip=True) for t in q.select("div.tags a")]

                    author_obj, created = Author.objects.get_or_create(
                        fullname=author_name,
                        defaults={
                            "born_date": "",
                            "born_location": "",
                            "description": "",
                            "user": request.user
                        }
                    )
                    if created:
                        count_authors += 1

                        # Parse the author's page
                        author_link = q.select_one("span a")["href"]
                        author_page = requests.get(base_url + author_link)
                        author_soup = BeautifulSoup(author_page.text, "html.parser")

                        author_obj.born_date = author_soup.select_one(".author-born-date").get_text(strip=True)
                        author_obj.born_location = author_soup.select_one(".author-born-location").get_text(strip=True)
                        author_obj.description = author_soup.select_one(".author-description").get_text(strip=True)
                        author_obj.save()

                    quote_obj, created_q = Quote.objects.get_or_create(
                        quote=text,
                        author=author_obj,
                        defaults={"user": request.user}
                    )
                    if created_q:
                        count_quotes += 1
                        # Adding tags
                        for tag_name in tag_names:
                            tag_obj, _ = Tag.objects.get_or_create(name=tag_name)
                            quote_obj.tags.add(tag_obj)

                # Go to the next page
                next_link = soup.select_one("li.next a")
                next_page = base_url + next_link["href"] if next_link else None

            messages.success(request, f"Scraping completed! Added {count_quotes} quotes and {count_authors} authors.")
            return redirect('quotesapp:scrape_quotes')

        except Exception as e:
            messages.error(request, f"An error occurred: {str(e)}")
            return redirect('quotesapp:scrape_quotes')

    return render(request, "quotesapp/scrape.html")