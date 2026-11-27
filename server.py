"""Local synthetic-data server. No third-party Python dependencies."""
import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import threading
import time
from collections import defaultdict, deque
from contextlib import contextmanager
from datetime import datetime, timezone
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from engine import ProviderError, ROOT, assistant, configured_provider, courtesy_reply, interpret
from jurisdiction import ACTIVITIES, OUTCOMES, fictional_examples, load_register

STATUSES = ['Received', 'In progress', 'Resolved']
OFFICERS = ['', 'Demo officer A', 'Demo officer B']
WARDS = ['Majidadi A','Majidadi B','Makama / Sarki Baki','Zungur / Liman Katagum','Mun / Munsal',
         'Dandango / Yamrat','Birshi / Miri','Kundum / Durum','Kangere / Tirwun',
         'Galambi / Gwaskwaram','Hardo / Dan Iya','Dawaki']


def load_env():
    file = ROOT / '.env'
    if file.exists():
        for line in file.read_text().splitlines():
            key, sep, value = line.partition('=')
            if sep and re.fullmatch(r'[A-Z][A-Z0-9_]+', key.strip()):
                os.environ.setdefault(key.strip(), value.strip())


def stamp():
    return datetime.now(timezone.utc).isoformat()


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def field(data, name, limit, required=True):
    value = data.get(name, '')
    if not isinstance(value, str) or len(value) > limit or (required and not value.strip()):
        raise ValueError('Invalid ' + name)
    return value.strip()


def enum(data, name, values):
    value = field(data, name, 100, required=False)
    if value not in values:
        raise ValueError('Invalid ' + name)
    return value


class Workspace:
    duplicate_error = sqlite3.IntegrityError

    def __init__(self, db, password, provider=None, budget=30, secure=False, register=None):
        self.db, self.password, self.provider = db, password, provider
        self.register = register or load_register()
        self.budget, self.secure = budget, secure
        self.lock = threading.Lock()
        self.windows = defaultdict(deque)
        self.signing_key = secrets.token_bytes(32)
        self.init_schema()

    def init_schema(self):
        with self.connect() as connection:
            connection.executescript('''
                CREATE TABLE IF NOT EXISTS cases (
                    id TEXT PRIMARY KEY, token_hash TEXT UNIQUE NOT NULL, record TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS used_reviews (fingerprint TEXT PRIMARY KEY);
                CREATE TABLE IF NOT EXISTS events (
                    seq INTEGER PRIMARY KEY, case_id TEXT NOT NULL, occurred TEXT NOT NULL,
                    actor TEXT NOT NULL, event TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS sessions (token_hash TEXT PRIMARY KEY, expires INTEGER);
                CREATE TABLE IF NOT EXISTS usage (day TEXT PRIMARY KEY, calls INTEGER NOT NULL);
            ''')

    @contextmanager
    def connect(self):
        connection = sqlite3.connect(self.db, timeout=5)
        connection.row_factory = sqlite3.Row
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def allowed(self, identity, maximum):
        now = time.monotonic()
        with self.lock:
            queue = self.windows[identity]
            while queue and now-queue[0] > 60:
                queue.popleft()
            if len(queue) >= maximum:
                return False
            queue.append(now)
            return True

    def model_slot(self):
        if not self.provider:
            return None
        today = stamp()[:10]
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT calls FROM usage WHERE day=?', (today,)).fetchone()
            if row and row['calls'] >= self.budget:
                return None
            db.execute('INSERT INTO usage VALUES (?,1) ON CONFLICT(day) DO UPDATE SET calls=calls+1', (today,))
        return self.provider

    def ticket(self, description, has_location, result, ward='', location=''):
        payload = json.dumps({'expires':int(time.time())+900, 'nonce':secrets.token_hex(8), 'description':digest(description),
                              'has_location':has_location, 'place':digest(ward+'\0'+location), 'result':result}, separators=(',', ':')).encode()
        code = base64.urlsafe_b64encode(payload).decode()
        return code+'.'+hmac.new(self.signing_key, code.encode(), hashlib.sha256).hexdigest()

    def verify(self, ticket, description, ward, location):
        code, _, signature = ticket.partition('.')
        expected = hmac.new(self.signing_key, code.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature, expected):
            raise ValueError('Review expired or invalid. Review the current report again.')
        value = json.loads(base64.urlsafe_b64decode(code))
        if value['expires'] < time.time() or value['description'] != digest(description) or not value['has_location'] or value['place'] != digest(ward+'\0'+location):
            raise ValueError('Review expired or report changed. Review the current report again.')
        return value['result']

    def public(self, record):
        public = {key: record[key] for key in ('id','description','ward','location','category','status','history','createdAt')}
        public['category'] = self.register.category(public['category'])
        return public

    def decision(self, record, category, confirmed=False, activity='uncertain'):
        model = (record.get('interpretation') or {}).get('interpretation') or {}
        original_activity = model.get('requested_activity','uncertain')
        # Original model and human exclusion flags survive later category changes.
        stored = record.get('activity','uncertain')
        signals = (original_activity,stored,activity)
        activity = next((v for v in signals if v in ACTIVITIES[1:-1]),activity)
        return self.register.resolve(category,record['description'],activity,record['ward'],record['location'],confirmed)

    def create(self, data):
        description = field(data, 'description', 500)
        ward = enum(data, 'ward', WARDS)
        location = field(data, 'location', 120)
        category = enum(data, 'category', self.register.intake_ids)
        if data.get('urgent') != 'no' or data.get('synthetic') is not True:
            raise ValueError('Only routine, fictional reports may be submitted')
        ticket = field(data, 'ticket', 16000)
        result = self.verify(ticket, description, ward, location)
        interpretation = result['interpretation']
        if interpretation and interpretation['urgency'] == 'potential_emergency':
            raise ValueError('Possible immediate danger. Call 112 if anyone is at risk.')
        photo = field(data, 'photo', 1_000_000, required=False)
        if not self.register.services[category]['photo_allowed']:
            photo = ''
        if photo:
            match = re.fullmatch(r'data:image/jpeg;base64,([A-Za-z0-9+/=]+)', photo)
            if not match or not base64.b64decode(match[1], validate=True).startswith(b'\xff\xd8\xff'):
                raise ValueError('Invalid JPEG attachment')
        token = 'BC-'+secrets.token_hex(16).upper()
        case_id = 'DEMO-'+secrets.token_hex(8).upper()
        record = {'id':case_id,'description':description,'ward':ward,'location':location,'category':category,
                  'resident_category':category,'photo':photo,'status':'Received','officer':'','activity':result.get('resident_activity','uncertain'),
                  'interpretation':result,'createdAt':stamp(),'history':['Demo report received.']}
        record['decision'] = self.decision(record,category)
        if record['decision']['outcome']=='excluded':
            record['history'].append('Outside the funded intervention. No administrative action was taken.')
        record['routing'] = record['decision']['outcome']
        with self.connect() as db:
            try:
                db.execute('INSERT INTO used_reviews VALUES (?)', (digest(ticket),))
            except self.duplicate_error as exc:
                raise ValueError('This review has already been submitted. Check My reports.') from exc
            db.execute('INSERT INTO cases(id,token_hash,record) VALUES (?,?,?)', (case_id, digest(token), json.dumps(record)))
            self.event(db, case_id, 'Demo resident', {'category':category, 'action':'created', 'decision':record['decision']})
        return {'reference':token, 'case':self.public(record)}

    @staticmethod
    def event(db, case_id, actor, event):
        db.execute('INSERT INTO events(case_id,occurred,actor,event) VALUES (?,?,?,?)',
                   (case_id,stamp(),actor,json.dumps(event)))

    def track(self, token):
        with self.connect() as db:
            row = db.execute('SELECT record FROM cases WHERE token_hash=?', (digest(token.upper()),)).fetchone()
        return self.public(json.loads(row['record'])) if row else None

    def list_cases(self):
        with self.connect() as db:
            records = [json.loads(row['record']) for row in db.execute('SELECT record FROM cases ORDER BY rowid DESC')]
        for record in records:
            original = record['category']
            record['category'] = self.register.category(original)
            if original == 'Roads':
                record['activity'] = 'transportation'
            record['decision'] = self.decision(record,record['category'],confirmed=record.get('human_reviewed',False))
        return records

    def case_for_update(self, db, case_id):
        db.execute('BEGIN IMMEDIATE')
        return db.execute('SELECT record FROM cases WHERE id=?', (case_id,)).fetchone()

    def update(self, data):
        case_id = field(data, 'id', 50)
        category = enum(data, 'category', self.register.intake_ids)
        status = enum(data, 'status', STATUSES)
        officer = enum(data, 'officer', OFFICERS)
        activity = enum({'activity':data.get('activity','uncertain')}, 'activity', ACTIVITIES)
        if 'routing' in data:
            raise ValueError('Routing is derived from the approved service register')
        note = field(data, 'note', 500, required=False)
        internal = field(data, 'internal', 500, required=False)
        with self.connect() as db:
            row = self.case_for_update(db, case_id)
            if not row:
                raise ValueError('Demo case not found')
            record = json.loads(row['record'])
            if record['category'] == 'Roads':
                record['activity'] = 'transportation'
            decision = self.decision(record,category,confirmed=True,activity=activity)
            routing = decision['outcome']
            if routing == 'excluded' and (officer or status != 'Received' or note):
                raise ValueError('Excluded cases cannot be assigned or actioned. Save only the classification and internal note.')
            before = {key: record[key] for key in ('status','category','officer','routing')}
            if status != record['status']:
                record['history'].append('Status updated to '+status+'.')
            if note:
                record['history'].append(note)
            record.update(status=status,category=category,officer=officer,routing=routing,decision=decision,human_reviewed=True)
            if activity in ACTIVITIES[1:-1]:
                record['activity'] = activity
            if routing=='excluded' and before['routing']!='excluded':
                record['history'].append('Outside the funded intervention. No administrative action was taken.')
            after = {key: record[key] for key in before}
            self.event(db, case_id, 'Demo officer login', {'action':'reviewed','before':before,'after':after,'decision':decision,'internal':internal})
            db.execute('UPDATE cases SET record=? WHERE id=?', (json.dumps(record),case_id))
        return record

    def login(self, password):
        if len(self.password) < 12 or not hmac.compare_digest(digest(password),digest(self.password)):
            return None
        token = secrets.token_urlsafe(32)
        with self.connect() as db:
            db.execute('DELETE FROM sessions WHERE expires<?', (int(time.time()),))
            db.execute('INSERT INTO sessions VALUES (?,?)', (digest(token),int(time.time())+3600))
        return token

    def auth(self, token):
        with self.connect() as db:
            return bool(db.execute('SELECT 1 FROM sessions WHERE token_hash=? AND expires>?',
                                   (digest(token),int(time.time()))).fetchone())


class Handler(BaseHTTPRequestHandler):
    server_version = 'BauchiDemo'
    def log_message(self, _format, *_args):
        pass

    @property
    def workspace(self):
        return self.server.workspace

    def send(self, status, value, cookie=None):
        raw = value if isinstance(value, bytes) else json.dumps(value, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'text/html; charset=utf-8' if isinstance(value,bytes) else 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Content-Security-Policy', "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data: blob:; font-src data:; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'")
        if cookie:
            self.send_header('Set-Cookie', cookie)
        self.end_headers()
        self.wfile.write(raw)

    def session(self):
        cookie = SimpleCookie()
        cookie.load(self.headers.get('Cookie', ''))
        return cookie['bauchi_officer'].value if 'bauchi_officer' in cookie else ''

    def do_GET(self):
        ws = self.workspace
        if self.path == '/':
            return self.send(200,(ROOT/'static/index.html').read_bytes())
        if self.path == '/api/health':
            return self.send(200, {'model_configured':bool(ws.provider),'officer_configured':len(ws.password)>=12})
        if self.path == '/api/service-register':
            return self.send(200, {'revision':ws.register.revision,'sources':ws.register.sources,
                                   'services':[{key:row[key] for key in ('id','labels','description','statutory_authority',
                                               'verification_status','lifecycle','photo_allowed')}
                                               for key,row in ws.register.services.items() if key in ws.register.intake_ids],
                                   'activities':('municipal_service','uncertain'),
                                   'outcomes':[value for value in OUTCOMES if value != 'excluded'],
                                   'examples':[item for item in fictional_examples() if item['decision']['outcome'] != 'excluded']})
        if self.path == '/api/aggregates':
            return self.send(200, {'records':[{k: c[k] for k in ('category','ward','createdAt','status')}
                                             for c in ws.list_cases()]})
        if self.path == '/api/officer/cases':
            if not ws.auth(self.session()):
                return self.send(401, {'error':'Officer sign-in required'})
            return self.send(200, {'records':ws.list_cases()})
        self.send(404, {'error':'Not found'})

    def do_POST(self):
        ws, path = self.workspace, self.path
        origin = self.headers.get('Origin')
        host = self.headers.get('Host')
        if self.headers.get('Sec-Fetch-Site') == 'cross-site' or (origin and origin not in ('http://'+host,'https://'+host)):
            return self.send(403, {'error':'Same-origin requests only'})
        maximum = 6 if path.endswith('login') else 24
        if not ws.allowed((self.client_address[0],path), maximum):
            return self.send(429, {'error':'Too many requests. Try again in one minute.'})
        try:
            length = int(self.headers.get('Content-Length','0'))
            if not 0 < length <= 1_100_000 or self.headers.get_content_type() != 'application/json':
                raise ValueError('Invalid JSON request')
            self.connection.settimeout(10)
            data = json.loads(self.rfile.read(length))
            if not isinstance(data,dict):
                raise ValueError('Expected JSON object')
            if path == '/api/officer/login':
                token = ws.login(field(data,'password',200))
                if not token:
                    return self.send(401, {'error':'Check the demo officer password and server configuration.'})
                cookie = 'bauchi_officer='+token+'; Path=/; HttpOnly; SameSite=Strict; Max-Age=3600'
                return self.send(200, {'signed_in':True}, cookie+('; Secure' if ws.secure else ''))
            if path == '/api/officer/update':
                if not ws.auth(self.session()):
                    return self.send(401, {'error':'Officer sign-in required'})
                return self.send(200, {'case':ws.update(data)})
            if path == '/api/track':
                token = field(data,'reference',40)
                record = ws.track(token)
                return self.send(200, {'case':record}) if record else self.send(404, {'error':'No matching request'})
            if path == '/api/cases':
                return self.send(201, ws.create(data))
            if path in ('/api/interpret','/api/chat'):
                return self.ai(path,data)
        except (ValueError, KeyError, TypeError, TimeoutError) as exc:
            return self.send(400, {'error': str(exc)[:180]})
        self.send(404, {'error':'Not found'})

    def ai(self, path, data):
        language = enum(data,'language',['en','ha'])
        if data.get('synthetic') is not True:
            raise ValueError('Confirm this is fictional demonstration text')
        ws = self.workspace
        if path == '/api/interpret':
            description = field(data,'description',500)
            has_location = data.get('has_location') is True
            ward = field(data,'ward',120,required=False)
            location = field(data,'location',120,required=False)
            category = field(data,'category',100,required=False)
            activity = enum({'activity':data.get('activity','uncertain')}, 'activity', ACTIVITIES)
            try:
                result = interpret(ws.model_slot(),description,language,has_location,ws.register)
            except ProviderError:
                result = {'mode':'unavailable','interpretation':None}
            result['resident_activity'] = activity
            model = result['interpretation'] or {}
            flagged = next((item for item in (activity,model.get('requested_activity')) if item in ACTIVITIES[1:-1]),'uncertain')
            result['decision_preview'] = ws.register.resolve(
                model.get('suggested_category',category) or 'other_uncertain',description,
                flagged,ward,location)
            result_copy = dict(result)
            result['ticket'] = ws.ticket(description,has_location,result_copy,ward,location)
        else:
            question = field(data,'question',350)
            try:
                provider = None if courtesy_reply(question, language) else ws.model_slot()
                result = assistant(provider,question,language)
            except ProviderError:
                result = assistant(None,question,language)
                result['mode'] = 'unavailable'
        self.send(200,result)


def make_server(host, port, workspace):
    server = ThreadingHTTPServer((host, port), Handler)
    server.workspace = workspace
    return server


if __name__ == '__main__':
    load_env()
    host, port = os.getenv('HOST','127.0.0.1'), int(os.getenv('PORT','8093'))
    workspace = Workspace(Path(os.getenv('DATABASE',ROOT/'demo.sqlite')), os.getenv('DEMO_OFFICER_PASSWORD',''),
                          configured_provider(), max(0,int(os.getenv('MODEL_CALL_BUDGET','30'))),
                          os.getenv('COOKIE_SECURE')=='1')
    with make_server(host,port,workspace) as server:
        print(f'Bauchi Connect V3 at http://{host}:{port} (synthetic demo only)', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
