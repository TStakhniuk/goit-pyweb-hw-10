from django.urls import path

from . import views

app_name = "quotesapp"

urlpatterns = [
    path("", views.main, name="main"),
    path("page/<int:page>/", views.main, name="main_paginate"),
    path("tag/<str:tag>/page/<int:page>/", views.main, name="main_tag_paginate"),
    path('author/add/', views.add_author, name='add_author'),
    path('quote/add/', views.add_quote, name='add_quote'),
    path("author/<str:slug>/", views.author_detail, name="author_detail"),
    path('scrape/', views.scrape_quotes, name='scrape_quotes'),
]