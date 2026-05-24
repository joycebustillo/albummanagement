from django.urls import path
from . import views

urlpatterns = [
    path('', views.PhotoListView.as_view(), name='photo_list'),
    path('photos/add/', views.PhotoCreateView.as_view(), name='photo_add'),
    path('photos/<int:pk>/edit/', views.PhotoUpdateView.as_view(), name='photo_edit'),
    path('photos/<int:pk>/delete/', views.PhotoDeleteView.as_view(), name='photo_delete'),
    path('albums/', views.AlbumListView.as_view(), name='album_list'),
    path('albums/add/', views.AlbumCreateView.as_view(), name='album_add'),
    path('albums/<int:pk>/', views.AlbumDetailView.as_view(), name='album_detail'),
    path('accounts/signup/', views.signup, name='signup'),
]

