from django.urls import path

from .views import (
    ApplicationListCreateView,
    ApplicationPermissionDeleteView,
    ApplicationPermissionView,
    ApplicationRotateSecretView,
    ApplicationSecretRetrieveView,
    ApplicationStatusView,
    PermissionSecretListView,
)

urlpatterns = [
    path('', ApplicationListCreateView.as_view(), name='application-list-create'),
    path(
        'permissions/',
        ApplicationPermissionView.as_view(),
        name='application-permissions',
    ),
    path(
        'permissions/secrets/',
        PermissionSecretListView.as_view(),
        name='permission-secret-list',
    ),
    path(
        'permissions/<int:pk>/',
        ApplicationPermissionDeleteView.as_view(),
        name='permission-delete',
    ),
    path(
        'secrets/<int:pk>/retrieve/',
        ApplicationSecretRetrieveView.as_view(),
        name='application-secret-retrieve',
    ),
    path(
        '<int:pk>/rotate-secret/',
        ApplicationRotateSecretView.as_view(),
        name='application-rotate-secret',
    ),
    path(
        '<int:pk>/status/', ApplicationStatusView.as_view(), name='application-status'
    ),
]
