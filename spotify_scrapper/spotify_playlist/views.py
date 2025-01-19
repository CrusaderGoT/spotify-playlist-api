from django.shortcuts import render, redirect, HttpResponse
import os
from uuid import uuid4
from urllib.parse import urlencode, urlparse, parse_qs
import base64
import requests
import time

# Create your views here.

client_id = os.getenv('CLIENT_ID')
client_secret = os.getenv('CLIENT_SECRET')
scopes = ['playlist-modify-public', 'user-read-email', 'playlist-read-private']
def encoded_credentials():
    credentials = f"{client_id}:{client_secret}"
    encoded_credentials = 'Basic ' + base64.b64encode(credentials.encode()).decode()
    return encoded_credentials
def an_error_occured(req):
    return HttpResponse(f"error occured: {req.status_code}\n{req.text}")

def authorize_spotify(request):
    """gets authorization for a list of spotify scopes"""
    scopes_string = " ".join([f"{scope}" for scope in scopes])
    scopes_string = scopes_string.strip()

    state = str(uuid4())
    params = dict(
        response_type='code',
        client_id=client_id,
        scope=scopes_string,
        redirect_uri='http://127.0.0.1:8000/spotify-callback',
        state=state
    )
    auth_url = 'https://accounts.spotify.com/authorize?'
    encoded_params = urlencode(params)
    # store state in session to use for confirmation on redirected page
    request.session['state_session'] = state
    # TODO: need to find a way to supply state in a session

    return redirect(auth_url + encoded_params)

def spotify_callback(request):
    """collects the code and state after redirected from authorize_spotify
    and returns an access token"""
    # get the return access token and state as a dict
    parse_url = urlparse(request.build_absolute_uri())
    query_dict = parse_qs(parse_url.query)
    if 'error' in parse_url:
        return HttpResponse(f'an error occured{parse_url}')
    else:
        # use requests lib to make a post request to get access token
        form = {
            'code': query_dict['code'],
            'redirect_uri': 'http://127.0.0.1:8000/spotify-callback',
            'grant_type': 'authorization_code',
            }
        headers = {
            'content-type': 'application/x-www-form-urlencoded',
            'Authorization': encoded_credentials(),
            }
        # make request to retrive accesstoken
        req = requests.post('https://accounts.spotify.com/api/token', headers=headers, data=form)
        if req.status_code == 200:
            req_dict = req.json()
            return redirect('add-tracks', access_token=req_dict['access_token'], expires_in=req_dict['expires_in'], refresh_token=req_dict['refresh_token'])
        else:
           print(f'Access token error')
           an_error_occured(req)

def is_token_expired(token_exp_time):
    """
    Check if the access token has expired.
    
    Args:
    - token_exp_time (int): Expiration time of the access token (in seconds, e.g 3600).
    
    Returns:
    - bool: True if the token has expired, False otherwise.
    """
    current_time = int(time.time())  # Current time in seconds since epoch
    expiration_time = current_time + int(token_exp_time)
    return expiration_time < current_time

def add_tracks(request, access_token, expires_in, refresh_token):
    authorization = f"Bearer {access_token}" # use later for refactorization
    if is_token_expired(expires_in) != True:
        # get current user id
        headers = {
            'Authorization': f"Bearer {access_token}",
        }
        user = requests.get('https://api.spotify.com/v1/me', headers=headers)
        if user.status_code == 200:
            user_dict = user.json()
            user_id = user_dict['id']
            # create or fetch playlist(search and if not found create, else get)
            params = {'limit': 50,}
            playlists = requests.get(f'https://api.spotify.com/v1/users/{user_id}/playlists', headers=headers, params=params)
            if playlists.status_code == 200:
                playlists_dict = playlists.json() # dict data to work with
                #get list of playlists
                print(playlists_dict["items"], playlists.status_code, 'hereeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee')
                list_of_playlists = [playlist['name'] for playlist in playlists_dict['items'] if playlist is not None]
                playlist_name = 'Spotify Lounge'
                if playlist_name not in list_of_playlists:
                    confirm = input(f"{playlist_name} playlist not found in your playlist\n"
                                    f"{playlists}.\n\tDo you want to create it now?(Y/N): ")
                    if str(confirm).lower() == 'n':
                        return HttpResponse(f"Adding tracks cancelled.")
                    elif str(confirm).lower() == 'y':
                        # create the playlist
                        headers = {
                            'Content-Type': 'application/json',
                            'Authorization': f"Bearer {access_token}",
                        }
                        data = {
                            'name': 'Spotify Lounge',
                            'description': 'All tracks posted on the Spotify Lounge group',
                            'public': True
                        }
                        create_playlist = requests.post(f"https://api.spotify.com/v1/users/{user_id}/playlists", json=data, headers=headers)
                        if create_playlist.status_code == 201:
                            print('created playlist succefully')
                            return redirect('add-tracks', access_token, expires_in, refresh_token)
                        else:
                            print(f'creating playlist {playlist_name} error')
                            return an_error_occured(create_playlist)   
                    
                    else:
                        print('Input N or Y\nAdding tracks cancelled.')
                        return HttpResponse(f"Input N or Y\nAdding tracks cancelled.")
                
                else: #playlist exists
                    # loop through the items list that contains dicts(each a playlist)
                    for playlist in playlists_dict['items']:
                        if playlist['name'] == playlist_name:
                            # get playlist spotify id
                            playlist_id = playlist['id']
                            # add tracks to playlist
                            with open('C:\\Users\\DELL\\Documents\\my progamming folder\\PY\\spotify scrap\\spotify_scrapper\\spotify_playlist\\data\\links.txt', 'r') as fl: 
                                tracks = fl.read()
                                tracks = tracks.split()
                                print(len(tracks))
                                # loop through the track list in steps of 99.
                                # in order to add 99 tracks per loop
                                count = 0
                                for i in range(0, len(tracks), 100):
                                    count += 1
                                    header = {
                                        'Content-Type': 'application/json',
                                        'Authorization': f"Bearer {access_token}",   
                                    }
                                    datas = {
                                        'position': 0, # to add tracks in oldest to latest
                                        'uris': tracks[i: i+100], #limit to 100 tracks per loop
                                    }
                                    # make request to add tracks
                                    update_tracks = requests.post(f'https://api.spotify.com/v1/playlists/{playlist_id}/tracks', json=datas, headers=header)
                                    if update_tracks.status_code >= 200 and update_tracks.status_code < 300:
                                        print(f'Track added succefully. Loop {count}.')
                                        time.sleep(3) # sleep for 3 secs to avoid overhead
                                    else:
                                        print(f'Error: Adding track failed during loop {count} for {len(tracks[i: i+100])} tracks')
                                        return an_error_occured(update_tracks)
                                # after loop runs
                                return HttpResponse(update_tracks.text)
                     
            else:
                print(f"fetching playlists error")
                return an_error_occured(playlists)

        else:
            print(f"fetching user_id error")
            an_error_occured(user)

    else:
        print('Token Expired!!')
        return redirect('refresh-token', refresh_token)

def refresh_token_view(request, refresh_token):
    body = {
        'grant_type': 'refresh_token',
        'refresh_token': refresh_token
        }
    headers = {
        'content-type': 'application/x-www-form-urlencoded',
        'Authorization': encoded_credentials(),
        }
    url = 'https://accounts.spotify.com/api/token'
    req = requests.post(url, data=body, headers=headers)
    if req.status_code == 200:
        req_dict = req.json()
        return redirect('add-tracks', access_token=req_dict['access_token'], expires_in=req_dict['expires_in'], refresh_token=req_dict['refresh_token'])
    else:
        return HttpResponse(f"refresh token error occured: {req.status_code}\n{req.text}")
        
