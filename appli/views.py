import threading
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from .models import File
from .serializers import (
    FileSerializer, FileUploadSerializer, FileProgressSerializer, 
    FileContentSerializer
)
from .file_parser import parse_file_async

class FileViewSet(viewsets.ModelViewSet):
    """ViewSet for File model with all CRUD operations"""
    
    queryset = File.objects.all()
    serializer_class = FileSerializer
    parser_classes = (MultiPartParser, FormParser)
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action"""
        if self.action == 'create':
            return FileUploadSerializer
        elif self.action == 'progress':
            return FileProgressSerializer
        elif self.action == 'content':
            return FileContentSerializer
        return FileSerializer
    
    def create(self, request, *args, **kwargs):
        """Upload file endpoint - POST /files"""
        try:
            serializer = self.get_serializer(data=request.data)
            if serializer.is_valid():
                file_obj = serializer.save()
                
                # Start async parsing in background thread
                thread = threading.Thread(
                    target=parse_file_async, 
                    args=(str(file_obj.id),)
                )
                thread.daemon = True
                thread.start()
                
                return Response({
                    'file_id': file_obj.id,
                    'filename': file_obj.filename,
                    'status': file_obj.status,
                    'message': 'File uploaded successfully. Processing started.'
                }, status=status.HTTP_201_CREATED)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def list(self, request, *args, **kwargs):
        """List files endpoint - GET /files"""
        try:
            files = self.get_queryset()
            serializer = self.get_serializer(files, many=True)
            return Response({
                'files': serializer.data,
                'total_count': files.count()
            })
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def retrieve(self, request, *args, **kwargs):
        """Get file details endpoint - GET /files/{file_id}"""
        try:
            file_obj = self.get_object()
            serializer = self.get_serializer(file_obj)
            return Response(serializer.data)
        except File.DoesNotExist:
            return Response({
                'error': 'File not found'
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def destroy(self, request, *args, **kwargs):
        """Delete file endpoint - DELETE /files/{file_id}"""
        try:
            file_obj = self.get_object()
            
            # Delete the actual file from storage
            file_obj.delete_file()
            
            # Delete the database record
            file_obj.delete()
            
            return Response({
                'message': 'File deleted successfully'
            }, status=status.HTTP_204_NO_CONTENT)
        except File.DoesNotExist:
            return Response({
                'error': 'File not found'
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['get'])
    def progress(self, request, pk=None):
        """Get file progress endpoint - GET /files/{file_id}/progress"""
        try:
            file_obj = get_object_or_404(File, id=pk)
            serializer = FileProgressSerializer(file_obj)
            
            return Response({
                'file_id': str(file_obj.id),
                'status': file_obj.status,
                'progress': file_obj.progress
            })
        except File.DoesNotExist:
            return Response({
                'error': 'File not found'
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['get'])
    def content(self, request, pk=None):
        """Get file content endpoint - GET /files/{file_id}/content"""
        try:
            file_obj = get_object_or_404(File, id=pk)
            
            if file_obj.status == 'ready':
                serializer = FileContentSerializer(file_obj)
                return Response(serializer.data)
            elif file_obj.status == 'failed':
                return Response({
                    'file_id': str(file_obj.id),
                    'status': file_obj.status,
                    'error_message': file_obj.error_message
                }, status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({
                    'message': 'File upload or processing in progress. Please try again later.',
                    'file_id': str(file_obj.id),
                    'status': file_obj.status,
                    'progress': file_obj.progress
                }, status=status.HTTP_202_ACCEPTED)
        except File.DoesNotExist:
            return Response({
                'error': 'File not found'
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# Additional view for direct file content access
def get_file_content(request, file_id):
    """Alternative endpoint for getting file content - GET /files/{file_id}"""
    try:
        file_obj = get_object_or_404(File, id=file_id)
        
        if file_obj.status == 'ready':
            return JsonResponse({
                'file_id': str(file_obj.id),
                'filename': file_obj.filename,
                'parsed_content': file_obj.parsed_content
            })
        elif file_obj.status == 'failed':
            return JsonResponse({
                'file_id': str(file_obj.id),
                'status': file_obj.status,
                'error_message': file_obj.error_message
            }, status=400)
        else:
            return JsonResponse({
                'message': 'File upload or processing in progress. Please try again later.',
                'file_id': str(file_obj.id),
                'status': file_obj.status,
                'progress': file_obj.progress
            }, status=202)
    except File.DoesNotExist:
        return JsonResponse({
            'error': 'File not found'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'error': str(e)
        }, status=500)


# Create your views here.
