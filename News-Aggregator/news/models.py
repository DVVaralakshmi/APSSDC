from django.db import models

class Headline(models.Model):
    title = models.CharField(max_length=200)
    image = models.URLField(default="https://via.placeholder.com/150")
    url = models.TextField()
    category = models.CharField(max_length=50, default='general')
    description = models.TextField(blank=True, null=True)  # NEW
    published_at = models.DateTimeField(blank=True, null=True)  # NEW

    def __str__(self):
        return self.title 
