from rest_framework import serializers
from .models import User

class UserSerializer(serializers.ModelSerializer):
    email = serializers.EmailField()
    age = serializers.IntegerField(min_value=0, max_value=120)
    name = serializers.CharField()
    
    class Meta:
        model = User
        fields = ['id', 'name', 'email', 'age']
        
    def validate_age(self, value):
        if value < 1 or value > 120:
            raise serializers.ValidationError("Age must be a positive integer and less than 120.")
        return value
        
    def validate_name(self, value):
        if not value.strip():
            raise serializers.ValidationError("Name cannot be empty.")
        return value