from django.urls import path

from .views import (
    SecretDetailView,
    SecretListCreateView,
    SecretRetrieveView,
    SecretVersionListView,
    SecretVersionRetrieveView,
)

urlpatterns = [
    path('', SecretListCreateView.as_view(), name='secret-create'),
    path('<int:pk>/', SecretDetailView.as_view(), name='secret-detail'),
    path('<int:pk>/retrieve/', SecretRetrieveView.as_view(), name='secret-retrive'),
    path('<int:pk>/versions/', SecretVersionListView.as_view(), name='secret-versions'),
    path(
        '<int:pk>/versions/<int:version>/retrieve/',
        SecretVersionRetrieveView.as_view(),
        name='secret-version-retrieve',
    ),
]
