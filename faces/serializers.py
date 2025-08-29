from rest_framework import serializers
from .models import Person, FaceEmbedding

class FaceEmbeddingSerializer(serializers.ModelSerializer):
    class Meta:
        model = FaceEmbedding
        fields = ["id","embedding","image","created_at"]

class PersonSerializer(serializers.ModelSerializer):
    embeddings = FaceEmbeddingSerializer(many=True, read_only=True)
    class Meta:
        model = Person
        fields = ["id","name","created_at","embeddings"]
