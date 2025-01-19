"""for scraping music linked in whatsapp group into a spotify playlist"""


# was used to get all the links from the group chat
fp = "spotify_scrapper\\spotify_playlist\\data\\WhatsApp Chat with SPOTIFY LOUNGE.txt"
with open(fp, 'r', encoding='utf-8-sig', errors='ignore') as fl:
    # read in the chat
    file = fl.read()
    # whatsapp chat is encode in bytes and utf-8-sig
    file = bytes(file, encoding='utf-8-sig')
    # covert into a list of string, split at newlines(\n)
    file = file.splitlines()
    nl = set() # create set for adding links
    nl2 = set() # set for processed links
    for s in file:
        if b'http' in s and b'spotify' in s and b'track' in s:
            nl.add(str(s))

    for i in nl: #process links
        i = i.split('https://open.')[-1] # collect from 'spotify.com'
        l = i.replace('.com/', ':').replace('/', ':').replace("'", "").strip() # replace the '.com/' and '/ with ':'
        l = l.split('?')
        l = l[0]
        nl2.add(l)
    with open('newest_links.txt', 'w') as w:
        for l in nl2:
            w.write(f"{l}\n")

# fecth the links.txt into a list and update the list with new songs
with open('spotify_scrapper\\spotify_playlist\\data\\links.txt', 'r+') as fl:
    tracks = fl.read()
    set_tracks = set(tracks.split()) # make it a set to add new unique links
    with open('newest_links.txt', 'r') as w: # open new list
        new_tracks = w.read()
        set_new_tracks = set(new_tracks.split())

        set_new_tracks = set_new_tracks.difference(set_tracks) # get new unique tracks
        
        # Write new tracks
        for new_track in set_new_tracks:
            fl.write(f"{new_track}\n")

