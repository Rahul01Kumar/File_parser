import uuid
import os
from django.db import models
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import json

class File(models.Model):
    STATUS_CHOICES = [
        ('uploading', 'Uploading'),
        ('processing', 'Processing'),
        ('ready', 'Ready'),
        ('failed', 'Failed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    filename = models.CharField(max_length=255)
    original_file = models.FileField(upload_to='uploads/')
    file_size = models.BigIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='uploading')
    progress = models.IntegerField(default=0)  # 0-100 percentage
    parsed_content = models.JSONField(null=True, blank=True)
    error_message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.filename} ({self.status})"
    
    def get_file_extension(self):
        """Get file extension from filename"""
        return os.path.splitext(self.filename)[1].lower()
    
    def update_progress(self, progress):
        """Update progress percentage"""
        self.progress = min(100, max(0, progress))
        self.save(update_fields=['progress', 'updated_at'])
    
    def update_status(self, status, error_message=None):
        """Update status and optionally error message"""
        self.status = status
        if error_message:
            self.error_message = error_message
        if status == 'ready':
            self.progress = 100
        self.save(update_fields=['status', 'error_message', 'progress', 'updated_at'])
    
    def set_parsed_content(self, content):
        """Set parsed content as JSON"""
        self.parsed_content = content
        self.save(update_fields=['parsed_content', 'updated_at'])
    
    def delete_file(self):
        """Delete the actual file from storage"""
        if self.original_file and default_storage.exists(self.original_file.name):
            default_storage.delete(self.original_file.name)
    
    def save(self, *args, **kwargs):
        # Set file size on save
        if self.original_file and not self.file_size:
            try:
                self.file_size = self.original_file.size
            except:
                pass
        super().save(*args, **kwargs)
