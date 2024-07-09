from django.db import models

# Create your models here.
class PlaylistTracks(models.JSONField):
    name = 'tracks in playlist'
    empty_strings_allowed = False
    pass