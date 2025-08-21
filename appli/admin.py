from django.contrib import admin
from .models import File

@admin.register(File)
class FileAdmin(admin.ModelAdmin):
    list_display = ['id', 'filename', 'status', 'progress', 'file_size', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['filename']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('File Information', {
            'fields': ('id', 'filename', 'original_file', 'file_size')
        }),
        ('Status & Progress', {
            'fields': ('status', 'progress', 'error_message')
        }),
        ('Content', {
            'fields': ('parsed_content',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
