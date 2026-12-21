"""Check static social metadata over HTTP, without executing JavaScript.

Run node serve.js, then python tools/test_social_metadata.py.
Set SOCIAL_TEST_BASE_URL to check a deployed preview or production after release.
"""
from collections import defaultdict
from html.parser import HTMLParser
from io import BytesIO
import os
from pathlib import Path
import struct
from urllib.request import Request, urlopen
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = os.environ.get('SOCIAL_TEST_BASE_URL', 'http://localhost:3000').rstrip('/')
ORIGIN = 'https://dutrayyorkies.com'
AGENTS = ('Twitterbot/1.0', 'facebookexternalhit/1.1', 'LinkedInBot/1.0')

class Head(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.meta = defaultdict(list)
        self.canonical = []
        self.title = ''
        self.in_title = False
        self.feed(text.split('</head>')[0])

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'meta':
            self.meta[a.get('property', a.get('name'))].append(a.get('content'))
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canonical.append(a['href'])
        if tag == 'title':
            self.in_title = True

    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data

    def one(self, key):
        values = self.meta[key]
        assert len(values) == 1 and values[0], (key, values)
        return values[0]

def get(path, agent, mime):
    with urlopen(Request(BASE + path, headers={'User-Agent': agent}), timeout=20) as res:
        assert res.status == 200
        assert res.headers.get_content_type() == mime, res.headers
        assert 'noindex' not in res.headers.get('X-Robots-Tag', '').lower()
        return res.read()

def jpeg_size(data):
    stream = BytesIO(data)
    assert stream.read(2) == b'\xff\xd8'
    while True:
        assert stream.read(1) == b'\xff'
        marker = stream.read(1)
        while marker == b'\xff':
            marker = stream.read(1)
        length = struct.unpack('>H', stream.read(2))[0]
        if marker in (b'\xc0', b'\xc1', b'\xc2'):
            _, height, width = struct.unpack('>BHH', stream.read(5))
            return width, height
        stream.seek(length - 2, 1)

urls = [n.text for n in ET.parse(ROOT / 'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
paths = [urlparse(url).path for url in urls]
assert set(paths) == {'/' if p.name == 'index.html' else '/' + p.name for p in ROOT.glob('*.html')}
for agent in AGENTS:
    robots = RobotFileParser()
    robots.parse(get('/robots.txt', agent, 'text/plain').decode().splitlines())
    titles, descriptions = set(), set()
    for path, url in zip(paths, urls):
        assert robots.can_fetch(agent, ORIGIN + path)
        head = Head(get(path, agent, 'text/html').decode())
        assert head.canonical == [url]
        assert head.one('og:url') == url
        assert head.one('og:type') == 'website'
        assert head.one('og:site_name') == 'Dutray Yorkies'
        assert head.one('og:title') == head.one('twitter:title') == head.title
        assert head.one('og:description') == head.one('twitter:description') == head.one('description')
        assert head.one('twitter:card') == 'summary_large_image'
        assert head.one('og:image:width') == '1200'
        assert head.one('og:image:height') == '630'
        assert head.one('og:image:type') == 'image/jpeg'
        assert head.one('og:image:alt') == head.one('twitter:image:alt')
        image = head.one('og:image')
        assert image == head.one('twitter:image') == head.one('og:image:secure_url')
        assert image.startswith(ORIGIN + '/images/')
        assert robots.can_fetch(agent, image)
        data = get(urlparse(image).path, agent, 'image/jpeg')
        assert jpeg_size(data) == (1200, 630)
        assert len(data) < 1_000_000
        assert head.title not in titles
        assert head.one('description') not in descriptions
        titles.add(head.title)
        descriptions.add(head.one('description'))
    print(f'PASS: {agent}: {len(paths)} pages, canonical URLs, unique metadata, robots access, JPEG MIME/size/dimensions')
print('All social metadata checks passed; no JavaScript executed.')
