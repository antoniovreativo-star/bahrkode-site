"""Fetch the BAHRKODE YouTube feed and merge new uploads into videos.json.
Runs hourly from GitHub Actions; keeps every video ever seen (the feed itself only lists the latest 15)."""
import json, urllib.request, xml.etree.ElementTree as ET, pathlib
CHANNEL = 'UClPXLAdWR4sHsWY3wmgcItg'
URL = f'https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL}'
NS = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015', 'media': 'http://search.yahoo.com/mrss/'}
path = pathlib.Path(__file__).resolve().parent.parent / 'videos.json'
old = {v['id']: v for v in json.loads(path.read_text() or '[]')} if path.exists() else {}
req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'})
root = ET.fromstring(urllib.request.urlopen(req, timeout=30).read())
for e in root.findall('a:entry', NS):
    vid = e.findtext('yt:videoId', namespaces=NS)
    g = e.find('media:group', NS)
    st = g.find('media:community/media:statistics', NS) if g is not None else None
    old[vid] = {**old.get(vid, {}), 'id': vid, 'title': e.findtext('a:title', namespaces=NS),
                'published': e.findtext('a:published', namespaces=NS),
                'description': (g.findtext('media:description', namespaces=NS) if g is not None else '') or '',
                'views': int(st.get('views')) if st is not None and st.get('views') else old.get(vid, {}).get('views')}
out = sorted(old.values(), key=lambda v: v['published'], reverse=True)
path.write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(len(out), 'videos')
