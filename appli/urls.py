from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import FileViewSet, get_file_content

router = DefaultRouter()
router.register(r'files', FileViewSet, basename='file')

urlpatterns = [
    # DRF router endpoints:
    #   - /files/ (list, create)
    #   - /files/{id}/ (retrieve, update, delete)
    #   - /files/{id}/progress/
    #   - /files/{id}/content/
    path('', include(router.urls)),
    # Optional alternative content endpoint without action suffix
    path('files/<uuid:file_id>/', get_file_content, name='get_file_content'),
]