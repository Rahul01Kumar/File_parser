from rest_framework import serializers
from .models import File

class FileSerializer(serializers.ModelSerializer):
    """Serializer for File model"""
    
    class Meta:
        model = File
        fields = [
            'id', 'filename', 'file_size', 'status', 'progress', 
            'created_at', 'updated_at', 'error_message'
        ]
        read_only_fields = [
            'id', 'file_size', 'status', 'progress', 
            'created_at', 'updated_at', 'error_message'
        ]

class FileUploadSerializer(serializers.ModelSerializer):
    """Serializer for file upload"""
    
    class Meta:
        model = File
        fields = ['original_file']
    
    def create(self, validated_data):
        # Get the uploaded file
        uploaded_file = validated_data['original_file']
        
        # Create file object
        file_obj = File.objects.create(
            filename=uploaded_file.name,
            original_file=uploaded_file,
            status='uploading'
        )
        
        # Update progress to indicate upload complete
        file_obj.update_progress(50)
        file_obj.update_status('processing')
        
        return file_obj

class FileProgressSerializer(serializers.ModelSerializer):
    """Serializer for file progress response"""
    
    class Meta:
        model = File
        fields = ['id', 'status', 'progress']

class FileContentSerializer(serializers.ModelSerializer):
    """Serializer for file content response"""
    
    class Meta:
        model = File
        fields = ['id', 'filename', 'status', 'parsed_content', 'error_message']

