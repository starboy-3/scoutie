"""Scoutie's localhost chat app. Run: python3 app/server.py

Uses only the Python standard library. Inference settings mirror the downloaded
Distil model_client.py; credentials stay on the server, outside source control.
"""
import argparse
import json
from pathlib import Path
import subprocess
import threading
import time
from http.client import HTTPConnection, HTTPSConnection, HTTPException
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
STATIC = Path(__file__).parent / 'static'
ASSETS = {'/': ('index.html', 'text/html'), '/app.js': ('app.js', 'text/javascript'),
          '/style.css': ('style.css', 'text/css')}
LOCK = threading.Lock()
HEALTH_LOCK = threading.Lock()
HEALTH_CACHE = {'at': 0, 'value': None}


class AppError(Exception):
    pass


class ProviderError(Exception):
    def __init__(self, code):
        self.code = code
        super().__init__("Model provider request failed")


def inference_connection(cfg, timeout):
    """Only connect to the known provider or the explicit local inference port.

    HTTPConnection never follows redirects, so neither response redirects nor a
    modified URL can send the inference key to another host or a metadata service.
    """
    base_url = cfg.get('base_url', '').rstrip('/')
    if cfg.get('deployment_id') and base_url == 'https://inference.distillabs.ai/v1':
        return HTTPSConnection('inference.distillabs.ai', timeout=timeout)
    if not cfg.get('deployment_id') and base_url == 'http://127.0.0.1:8000/v1':
        return HTTPConnection('127.0.0.1', 8000, timeout=timeout)
    raise AppError('Unsupported model address. Use the configured Distil provider or local model port.')


def inference_json(cfg, *, payload=None, key=None, timeout):
    connection = inference_connection(cfg, timeout)
    try:
        if payload is None:
            connection.request('GET', '/v1/models')
        else:
            connection.request('POST', '/v1/chat/completions', body=json.dumps(payload).encode(),
                               headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'})
        response = connection.getresponse()
        if response.status != 200:
            # Redirects are errors. Never follow them with the API credential.
            raise ProviderError(response.status)
        return json.load(response)
    finally:
        connection.close()


def configuration():
    if not SETTINGS.exists():
        raise AppError('Scoutie is being connected to its trained model. Try again shortly.')
    return json.loads(SETTINGS.read_text())


def model_health(force=False):
    with HEALTH_LOCK:
        if not force and time.monotonic() - HEALTH_CACHE['at'] < 15:
            return HEALTH_CACHE['value']
        info = {'ready': False, 'name': 'Scoutie', 'model': 'Qwen3.5-4B',
                'mode': 'Distil cloud', 'message': 'Connecting to Scoutie…'}
        try:
            cfg = configuration()
            info.update(model=cfg['student_model'], model_id=cfg['slm_id'],
                        base_score=cfg['base_score'], tuned_score=cfg['tuned_score'],
                        lift=cfg['lift'], dashboard=cfg['dashboard'])
            if cfg.get('deployment_id'):
                result = subprocess.run(['distil', 'deployment', 'status', '--output', 'json',
                                         cfg['deployment_id']], capture_output=True, text=True, timeout=25)
                if result.returncode:
                    raise AppError('Cannot check the model connection. Please try again.')
                status = json.loads(result.stdout)
                info['deployment_status'] = status
                if status['deployment_status'] != 'JOB_SUCCESS':
                    raise AppError('The trained model is still starting. Please try again shortly.')
                if status.get('endpoint_status') in ('stopped', 'failed', 'error', 'STOPPED', 'FAILED'):
                    raise AppError('This cloud session has ended. Reconnect Scoutie to a new deployment.')
            else:
                info['mode'] = 'On this laptop'
                inference_json(cfg, timeout=3)
            if not (ROOT / cfg['api_key_file']).exists():
                raise AppError('The model connection is not configured yet.')
            info.update(ready=True, message='Ready when you are')
        except (AppError, OSError, ValueError, KeyError, HTTPException, ProviderError, subprocess.SubprocessError) as exc:
            info['message'] = str(exc) if isinstance(exc, AppError) else 'Model connection unavailable. Try again shortly.'
        HEALTH_CACHE.update(at=time.monotonic(), value=info)
        return info


def validate_messages(value):
    if not isinstance(value, list) or not 1 <= len(value) <= 31 or len(value) % 2 != 1:
        raise AppError('Start a new chat, or send a shorter conversation.')
    messages = []
    for i, item in enumerate(value):
        role = 'user' if i % 2 == 0 else 'assistant'
        if not isinstance(item, dict) or item.get('role') != role:
            raise AppError('This conversation is incomplete. Start a new chat.')
        content = item.get('content')
        if not isinstance(content, str) or not content.strip() or len(content) > 12000:
            raise AppError('Each message must contain between 1 and 12,000 characters.')
        messages.append({'role': role, 'content': content})
    if sum(len(m['content']) for m in messages) > 60000:
        raise AppError('This chat is getting long. Start a new chat to continue.')
    return messages


def chat(messages):
    health = model_health()
    if not health['ready']:
        raise AppError(health['message'])
    cfg = configuration()
    key = json.loads((ROOT / cfg['api_key_file']).read_text())['secret']
    task = json.loads((ROOT / cfg['job_description_file']).read_text())['task_description']
    # Keep the trained task; append the app-only voice instruction. Evaluation data stays frozen.
    task += "\n\nConversation style for this app:\n" + (Path(__file__).parent / "style-prompt.txt").read_text()
    payload = {'model': cfg['endpoint_name'], 'messages': [{'role': 'system', 'content': task}] + messages,
               'temperature': 0.7, 'top_p': 0.8, 'top_k': 20,
               'chat_template_kwargs': {'enable_thinking': False}, 'max_tokens': 2048}
    try:
        answer = inference_json(cfg, payload=payload, key=key, timeout=150)
    except ProviderError as exc:
        # Do not expose upstream bodies, credentials or internal configuration in the browser.
        if exc.code in (401, 403):
            raise AppError('The model connection needs refreshing. Please try again shortly.') from None
        if exc.code == 429:
            raise AppError('Scoutie is busy right now. Try again in a moment.') from None
        raise AppError('The trained model could not answer. Please retry; no other model was substituted.') from None
    except (TimeoutError, OSError, HTTPException):
        raise AppError('The model connection timed out. Your message is still here—try again.') from None
    try:
        message = answer['choices'][0]['message']['content']
        if not isinstance(message, str) or not message.strip():
            raise ValueError('Empty answer')
        if '<think>' in message or '</think>' in message:
            raise AppError('The model returned an unexpected format. Please retry.')
    except (KeyError, IndexError, TypeError, ValueError):
        raise AppError('The model returned an empty answer. Please retry.') from None
    return {'content': message, 'model_id': cfg['slm_id'], 'response_id': answer.get('id'),
            'finish_reason': answer['choices'][0].get('finish_reason'), 'mode': health['mode']}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        # Paths/status only, never conversation bodies or credentials.
        print('%s %s' % (self.log_date_time_string(), fmt % args))

    def local_host(self):
        return self.headers.get('Host') in (f'127.0.0.1:{PORT}', f'localhost:{PORT}')

    def respond(self, code, data, content_type='application/json'):
        body = json.dumps(data).encode() if content_type == 'application/json' else data
        self.send_response(code)
        self.send_header('Content-Type', content_type + '; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_GET(self):
        if not self.local_host():
            return self.respond(403, {'error': 'Local access only.'})
        path = urlsplit(self.path).path
        if path == '/api/status':
            return self.respond(200, model_health())
        if path in ASSETS:
            filename, content_type = ASSETS[path]
            return self.respond(200, (STATIC / filename).read_bytes(), content_type)
        self.respond(404, {'error': 'Not found.'})

    def do_POST(self):
        if not self.local_host() or self.headers.get('Origin') not in (f'http://127.0.0.1:{PORT}', f'http://localhost:{PORT}'):
            return self.respond(403, {'error': 'Open Scoutie in its local browser tab.'})
        if self.path != '/api/chat':
            return self.respond(404, {'error': 'Not found.'})
        if self.headers.get_content_type() != 'application/json':
            return self.respond(415, {'error': 'Expected JSON.'})
        try:
            length = int(self.headers.get('Content-Length', 0))
            if not 0 < length <= 120000:
                return self.respond(413, {'error': 'Message is too large.'})
            body = json.loads(self.rfile.read(length))
            messages = validate_messages(body.get('messages') if isinstance(body, dict) else None)
        except (ValueError, AppError):
            return self.respond(400, {'error': 'Check your message or start a new chat.'})
        if not LOCK.acquire(blocking=False):
            return self.respond(429, {'error': 'Scoutie is answering another message. Try again shortly.'})
        try:
            self.respond(200, chat(messages))
        except AppError as exc:
            self.respond(503, {'error': str(exc)})
        except Exception:
            self.respond(500, {'error': 'Something interrupted this reply. Please retry.'})
        finally:
            LOCK.release()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--config', type=Path, default=ROOT / 'deployment/scout-best/app.json')
    args = parser.parse_args()
    PORT, SETTINGS = args.port, args.config.resolve()
    print(f'Scoutie → http://127.0.0.1:{PORT}', flush=True)
    ThreadingHTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
