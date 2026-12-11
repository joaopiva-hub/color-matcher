import json, sqlite3, os
PATH = os.environ.get('SNAP_DB', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'index.sqlite'))

def conn():
    c = sqlite3.connect(PATH)
    c.execute('CREATE TABLE IF NOT EXISTS models(id INTEGER PRIMARY KEY, url TEXT, title TEXT, profiles TEXT, fetched_at REAL, status TEXT)')
    return c

def save(c, mid, url, title, profiles, ts, status='ok'):
    c.execute('REPLACE INTO models VALUES(?,?,?,?,?,?)', (mid, url, title, json.dumps(profiles), ts, status))
    c.commit()

def done_ids(c):
    return {r[0] for r in c.execute("SELECT id FROM models WHERE status IN ('ok','nocolor')")}

def all_models(c):
    for mid, url, title, prof in c.execute("SELECT id,url,title,profiles FROM models WHERE status='ok'"):
        yield mid, url, title, json.loads(prof)
