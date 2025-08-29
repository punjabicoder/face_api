from django.db import models

class Person(models.Model):
    name = models.CharField(max_length=120, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self): return self.name

class FaceEmbedding(models.Model):
    person = models.ForeignKey(Person, on_delete=models.CASCADE, related_name="embeddings")
    embedding = models.JSONField()  # list[float] length 128
    image = models.ImageField(upload_to="faces/enrolled/", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
