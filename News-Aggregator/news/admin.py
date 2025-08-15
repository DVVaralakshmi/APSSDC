from django.contrib import admin
from .models import Headline

@admin.register(Headline)
class HeadlineAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'published_at')
