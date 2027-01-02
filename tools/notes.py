"""Copy new Substack Notes onto the website. Usage: python3 -I tools/notes.py feed.json  (feed saved from a browser; Substack refuses GitHub servers)."""
import html, json, sys, urllib.request
from datetime import datetime, timedelta, timezone

USER = 264200642
FEED = f'https://mahapriya.substack.com/api/v1/reader/feed/profile/{USER}'
PAGE, LAST = 'index.html', 'tools/notes-last.txt'
IST = timezone(timedelta(hours=5, minutes=30))

def when(s):
    return datetime.fromisoformat(s.replace('Z', '+00:00'))

def main():
    if len(sys.argv) > 1:
        feed = json.load(open(sys.argv[1], encoding='utf-8'))
    else:
        req = urllib.request.Request(FEED, headers={'User-Agent': 'Mozilla/5.0 (mahanteshswami.com notes)'})
        feed = json.load(urllib.request.urlopen(req, timeout=30))
    last = when(open(LAST).read().strip())
    new = []
    for item in feed['items']:
        c = item.get('comment') or {}
        # only his own Notes, not replies or restacks
        if item.get('type') != 'comment' or c.get('user_id') != USER or c.get('ancestor_path') or c.get('post_id'):
            continue
        text = (c.get('body') or '').strip()
        if text and when(c['date']) > last:
            new.append((when(c['date']), text))
    if not new:
        print('No new notes.')
        return
    new.sort(reverse=True)
    page = open(PAGE, encoding='utf-8').read()
    marker = '<ul class="nwall">\n'
    assert marker in page, 'notes list not found'
    rows = ''
    for date, text in new:
        if html.escape(text, quote=False) in page:
            continue
        d = date.astimezone(IST)
        rows += f'<li><time datetime="{d:%Y-%m-%d}">{d.day} {d:%b %Y}</time><p>{html.escape(text, quote=False)}</p></li>\n'
    open(PAGE, 'w', encoding='utf-8').write(page.replace(marker, marker + rows, 1))
    open(LAST, 'w').write(new[0][0].isoformat() + '\n')
    print(f'Added {rows.count("<li>")} note(s).')

main()
