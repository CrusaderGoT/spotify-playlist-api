"""defines url patterns for the spotify playlist app"""
from django.urls import path
from . import views

app_label = 'spotify_playlist'

urlpatterns = [
    path('authorize-spotify', views.authorize_spotify, name='authorize-spotify'),
    path('spotify-callback', views.spotify_callback, name='spotify-callback'),
    path('add-tracks/<str:access_token>/<int:expires_in>/<str:refresh_token>', views.add_tracks, name='add-tracks'),
    path('refresh-token/<str:refresh_token>', views.refresh_token_view, name='refresh-token'),
]