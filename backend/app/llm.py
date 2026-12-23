"""AI providers next to the DeepSeek API key (settings page): two on the user's own subscription, not an API key —
ChatGPT signed in the way the Codex CLI does it, and Gemini on a Google account signed in the way the Gemini CLI does
it (Code Assist quota, including Google AI Pro / Ultra) — and Qwen run by the user on a server of their own that
speaks the OpenAI API (vLLM, SGLang, Ollama, LM Studio, llama.cpp …).

research._chat sends every chat call to the provider chosen on the settings page; the calls here stream the answer
into a Trace call dict (reasoning, content, finish_reason, usage) the same way the DeepSeek one does.
A message may carry images ([(mime, base64)] under "images", the 图片分析 of media.py): each provider gets them its own way.
Tokens are kept in the settings table (ai_chatgpt / ai_gemini, outside DEFAULT_SETTINGS) and refreshed when they expire;
the Qwen server's address, its optional key and the key Qwen searches with in ai_qwen (apart from DeepSeek's own).
"""
import base64
import http.client
import hashlib
import json
import re
import secrets
import sqlite3
import threading
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from .database import connect, get_db, get_settings
from .i18n import get_lang

PROVIDERS = {"deepseek": "DeepSeek", "chatgpt": "ChatGPT", "gemini": "Gemini", "qwen": "Qwen"}
# providers that search with the DeepSeek Search API: a model run locally has no web search of its own (Qwen keeps a
# key for it in its own settings, not the DeepSeek provider's)
DEEPSEEK_SEARCH = ("deepseek", "qwen")
TIMEOUT = 300
LOGIN_TTL = 15 * 60  # a login page left open longer than this is not accepted any more

# ---------- ChatGPT (same OAuth client and backend as the Codex CLI) ----------
OPENAI_ISSUER = "https://auth.openai.com"
OPENAI_CLIENT_ID = "app_EMoamEEZ73f0CkXaXp7hrann"
OPENAI_SCOPE = "openid profile email offline_access"
CHATGPT_PORTS = (1455, 1457)  # the only ports the Codex client's redirect allow-list has: http://127.0.0.1:<port>/auth/callback
CHATGPT_API = "https://chatgpt.com/backend-api/codex"
# used when the model list cannot be fetched (Codex's bundled models.json, by priority)
CHATGPT_MODELS = ["gpt-6.2-sol", "gpt-6.2-astra", "gpt-6.1-terra", "gpt-6.1-sol", "gpt-6-astra", "gpt-5.6-terra", "gpt-5.5"]
CHATGPT_CLIENT_VERSION = "0.172.0"  # the models endpoint leaves out models that need a newer client
CHATGPT_SEARCH_FALLBACK_MODEL = "gpt-5.5"  # the newest model that still takes hosted tools (not Responses Lite)
CHATGPT_EFFORT = "low"  # reasoning effort: every listed model supports it, and research makes many calls on the plan's quota

# ---------- Gemini (same OAuth client and Code Assist backend as the Gemini CLI) ----------
GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO = "https://www.googleapis.com/oauth2/v2/userinfo"
# an installed-app client: the Gemini CLI ships its secret in its source, it is not treated as a secret
GEMINI_CLIENT_ID = "681255809395-oo8ft2oprdrnp9e3aqf6av3hmdib135j.apps.googleusercontent.com"
GEMINI_CLIENT_SECRET = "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"
GEMINI_SCOPE = " ".join([
    "https://www.googleapis.com/auth/cloud-platform",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
])
CODE_ASSIST = "https://cloudcode-pa.googleapis.com/v1internal"
CODE_ASSIST_META = {"ideType": "IDE_UNSPECIFIED", "platform": "PLATFORM_UNSPECIFIED", "pluginType": "GEMINI"}
GEMINI_MODELS = ["gemini-3-flash", "gemini-2.5-pro", "gemini-2.5-flash", "gemini-3-pro-preview"]  # Code Assist has no list

_refresh_lock = threading.Lock()  # research calls run in parallel: one refresh at a time, the others reuse its token
_pending: dict[str, dict] = {}  # OAuth state -> what the callback needs (provider, PKCE verifier, redirect)
_login_errors: dict[str, dict] = {}  # provider -> the last failed login, until the next one starts
_chatgpt_server: ThreadingHTTPServer | None = None


class LLMError(Exception):
    """code = a research.* code the frontend translates; params = its values (research._chat re-raises it as ResearchError)."""

    def __init__(self, code: str, **params):
        super().__init__(code)
        self.code = code
        self.params = params


# ---------- stored configuration ----------

def get_config(db: sqlite3.Connection, provider: str) -> dict:
    row = db.execute("SELECT value FROM settings WHERE key = ?", (f"ai_{provider}",)).fetchone()
    return json.loads(row["value"]) if row else {}


def save_config(db: sqlite3.Connection, provider: str, cfg: dict) -> None:
    if cfg:
        db.execute("INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                   (f"ai_{provider}", json.dumps(cfg, ensure_ascii=False)))
    else:
        db.execute("DELETE FROM settings WHERE key = ?", (f"ai_{provider}",))


def _load(provider: str) -> dict:
    db = connect()
    try:
        return get_config(db, provider)
    finally:
        db.close()


def _store(provider: str, cfg: dict) -> None:
    db = connect()
    try:
        save_config(db, provider, cfg)
        db.commit()
    finally:
        db.close()


def active_provider(db: sqlite3.Connection | None = None) -> str:
    if db is not None:
        return get_settings(db)["ai_provider"]
    db = connect()
    try:
        return get_settings(db)["ai_provider"]
    finally:
        db.close()


def current_model(db: sqlite3.Connection) -> str:
    s = get_settings(db)
    return s[f"{s['ai_provider']}_model"]


def ready(provider: str) -> bool:
    """A key or login is there (whether it still works shows on the first call)."""
    if provider == "deepseek":
        from .research import api_key  # research imports this module
        return api_key() is not None
    cfg = _load(provider)
    if provider == "qwen":
        return bool(cfg.get("base_url"))
    return bool(cfg.get("refresh_token") and (provider != "gemini" or cfg.get("project")))


def status(db: sqlite3.Connection) -> dict:
    """The account logins for the settings page. Gemini: needs_project = signed in, but Google wants a Cloud project
    of the user's own (Workspace / Standard accounts; GOOGLE_CLOUD_PROJECT in the Gemini CLI).
    Qwen: the server address and keys as typed (the settings page shows them)."""
    chatgpt, gemini, qwen = get_config(db, "chatgpt"), get_config(db, "gemini"), get_config(db, "qwen")
    return {
        "chatgpt": {"connected": bool(chatgpt.get("refresh_token")), "account": chatgpt.get("email", ""),
                    "plan": chatgpt.get("plan", ""), "error": _login_errors.get("chatgpt")},
        "gemini": {"connected": bool(gemini.get("refresh_token") and gemini.get("project")),
                   "needs_project": bool(gemini.get("refresh_token") and not gemini.get("project")),
                   "account": gemini.get("email", ""), "tier": gemini.get("tier_name", ""),
                   "user_project": gemini.get("user_project", ""), "project_reason": gemini.get("project_reason", ""),
                   "error": _login_errors.get("gemini")},
        "qwen": {"connected": bool(qwen.get("base_url")), "base_url": qwen.get("base_url", ""), "api_key": qwen.get("api_key", ""),
                 "search_key": qwen.get("search_key", "")},
    }


def set_gemini_project(project: str) -> None:
    """The Cloud project Google asked for (or '' to go back to the managed one): onboarding runs again with it."""
    cfg = _gemini_auth(need_project=False)
    cfg = {k: v for k, v in cfg.items() if k not in ("project", "tier", "tier_name", "user_project", "project_reason")}
    if project := project.strip():
        cfg["user_project"] = project
    try:
        cfg.update(_code_assist_setup(cfg["access_token"], project))
    except ProjectRequired as e:
        _store("gemini", {**cfg, "project_reason": str(e)})
        raise LLMError("research.gemini_project_required", detail=str(e)) from e
    except urllib.error.HTTPError as e:
        _store("gemini", cfg)
        raise _http_error("gemini", e) from e
    except ValueError as e:
        _store("gemini", cfg)
        raise LLMError("research.llm_login_failed", provider="Gemini", detail=str(e)) from e
    _store("gemini", cfg)
    _login_errors.pop("gemini", None)


# ---------- HTTP ----------

def _post(url: str, headers: dict | None = None, payload=None, form: dict | None = None, timeout: int = 60) -> dict:
    headers = dict(headers or {})
    if form is not None:
        body = urllib.parse.urlencode(form).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    else:
        body = json.dumps(payload or {}, ensure_ascii=False).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as res:
        data = res.read()
    return json.loads(data) if data else {}


def _get(url: str, headers: dict | None = None, timeout: int = 30) -> dict:
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers or {}), timeout=timeout) as res:
        return json.load(res)


def _http_error(provider: str, e: urllib.error.HTTPError) -> LLMError:
    detail = e.read().decode(errors="replace")[:300]
    if e.code == 401:
        return LLMError("research.llm_login_expired", provider=PROVIDERS[provider])
    return LLMError("research.llm_http_error", provider=PROVIDERS[provider], status=e.code, detail=detail)


def _sse(res):
    """The data: payloads of a server-sent event stream, parsed; events spread over several data: lines are joined."""
    lines: list[str] = []
    for raw in res:
        line = raw.decode("utf-8", "replace").rstrip("\r\n")
        if line.startswith("data:"):
            lines.append(line[5:].strip())
            continue
        if line or not lines:
            continue  # event: names, ': keep-alive' comments, separators with nothing pending
        data, lines = "\n".join(lines), []
        if data == "[DONE]":
            return
        try:
            yield json.loads(data)
        except json.JSONDecodeError:
            continue
    if lines:
        try:
            yield json.loads("\n".join(lines))
        except json.JSONDecodeError:
            pass


def _jwt_claims(token: str) -> dict:
    try:
        part = token.split(".")[1]
        return json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))
    except (IndexError, ValueError):
        return {}


def _pkce() -> tuple[str, str]:
    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    return verifier, challenge


def _remember(provider: str, verifier: str, redirect_uri: str) -> str:
    now = time.time()
    for k in [k for k, v in _pending.items() if v["at"] < now - LOGIN_TTL]:
        del _pending[k]
    state = secrets.token_urlsafe(24)
    _pending[state] = {"provider": provider, "verifier": verifier, "redirect_uri": redirect_uri, "at": now}
    _login_errors.pop(provider, None)
    return state


def _take(provider: str, state: str) -> dict | None:
    pending = _pending.get(state)
    if not pending or pending["provider"] != provider or pending["at"] < time.time() - LOGIN_TTL:
        return None
    return _pending.pop(state)


def _login_failed(provider: str, detail: str) -> None:
    _login_errors[provider] = {"code": "research.llm_login_failed", "params": {"provider": PROVIDERS[provider], "detail": detail[:300]}}


PAGE = """<!doctype html><meta charset="utf-8"><title>offerManager</title>
<body style="font:15px system-ui,sans-serif;display:grid;place-items:center;height:90vh;color:#333">
<div style="text-align:center">{body}</div>{script}</body>"""
CLOSE = "<script>setTimeout(() => window.close(), 3000)</script>"


def _page(ok: bool, name: str, detail: str = "") -> str:
    if ok:
        msg = (f"已登录 {name}，可以关闭此窗口 · Signed in to {name}, you can close this window"
               f" · {name} にログインしました。このウィンドウを閉じてください")
        return PAGE.format(body=f"<p>✓ {msg}</p>", script=CLOSE)
    msg = f"{name} 登录未完成 · Sign-in was not completed · ログインが完了しませんでした"
    detail = detail.replace("&", "&amp;").replace("<", "&lt;")
    return PAGE.format(body=f"<p>✗ {msg}</p><p><small>{detail}</small></p>", script="")


# ---------- ChatGPT login ----------

def chatgpt_login_url() -> str:
    """Starts the callback server on port 1455 (or 1457: the only redirects the Codex client allows) -> the login URL."""
    global _chatgpt_server
    if _chatgpt_server is None:
        for port in CHATGPT_PORTS:
            try:
                _chatgpt_server = ThreadingHTTPServer(("127.0.0.1", port), _ChatGPTCallback)
                break
            except OSError:
                continue
        else:
            raise LLMError("research.chatgpt_ports_busy", ports=" / ".join(map(str, CHATGPT_PORTS)))
        threading.Thread(target=_serve_chatgpt, args=(_chatgpt_server,), daemon=True).start()
    redirect_uri = f"http://127.0.0.1:{_chatgpt_server.server_address[1]}/auth/callback"
    verifier, challenge = _pkce()
    state = _remember("chatgpt", verifier, redirect_uri)
    query = {
        "response_type": "code", "client_id": OPENAI_CLIENT_ID, "redirect_uri": redirect_uri, "scope": OPENAI_SCOPE,
        "code_challenge": challenge, "code_challenge_method": "S256", "id_token_add_organizations": "true",
        "codex_cli_simplified_flow": "true", "state": state, "originator": "codex_cli_rs",
    }
    return f"{OPENAI_ISSUER}/oauth/authorize?{urllib.parse.urlencode(query)}"


def _serve_chatgpt(server: ThreadingHTTPServer) -> None:
    """Serves until a login finishes or the login window has been open too long; the port is freed afterwards."""
    global _chatgpt_server
    server.timeout = 1
    deadline = time.time() + LOGIN_TTL
    try:
        while time.time() < deadline and not getattr(server, "done", False):
            server.handle_request()
    finally:
        server.server_close()
        _chatgpt_server = None


class _ChatGPTCallback(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        if url.path != "/auth/callback":
            self.send_error(404)
            return
        q = {k: v[0] for k, v in urllib.parse.parse_qs(url.query).items()}
        ok, detail = _finish_chatgpt(q.get("state", ""), q.get("code", ""), q.get("error_description") or q.get("error", ""))
        if ok:
            self.server.done = True
        body = _page(ok, "ChatGPT", detail).encode()
        self.send_response(200 if ok else 400)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def _chatgpt_tokens(tok: dict, cfg: dict) -> dict:
    """Token response -> the fields to store; the account id and plan come from the id token's claims."""
    exp = _jwt_claims(tok["access_token"]).get("exp") or time.time() + int(tok.get("expires_in", 3600))
    cfg = {**cfg, "access_token": tok["access_token"], "expires_at": exp - 300}  # refreshed 5 minutes early, as Codex does
    if tok.get("refresh_token"):
        cfg["refresh_token"] = tok["refresh_token"]
    if tok.get("id_token"):
        claims = _jwt_claims(tok["id_token"])
        auth = claims.get("https://api.openai.com/auth") or {}
        cfg.update(email=claims.get("email", cfg.get("email", "")),
                   account_id=auth.get("chatgpt_account_id", cfg.get("account_id", "")),
                   plan=auth.get("chatgpt_plan_type", cfg.get("plan", "")))
    if not cfg.get("account_id"):
        auth = _jwt_claims(cfg["access_token"]).get("https://api.openai.com/auth") or {}
        cfg["account_id"] = auth.get("chatgpt_account_id", "")
    return cfg


def _finish_chatgpt(state: str, code: str, error: str) -> tuple[bool, str]:
    pending = _take("chatgpt", state)
    if error or not code or pending is None:
        detail = error or ("expired, please sign in again" if pending is None else "no code")
        _login_failed("chatgpt", detail)
        return False, detail
    try:
        tok = _post(f"{OPENAI_ISSUER}/oauth/token", form={
            "grant_type": "authorization_code", "code": code, "redirect_uri": pending["redirect_uri"],
            "client_id": OPENAI_CLIENT_ID, "code_verifier": pending["verifier"]})
        cfg = _chatgpt_tokens(tok, {})
        if not cfg.get("refresh_token") or not cfg.get("account_id"):
            raise ValueError("the token response has no refresh token / ChatGPT account")
    except urllib.error.HTTPError as e:
        detail = f"HTTP {e.code}: {e.read().decode(errors='replace')[:200]}"
        _login_failed("chatgpt", detail)
        return False, detail
    except Exception as e:  # noqa: BLE001
        traceback.print_exc()
        _login_failed("chatgpt", str(e))
        return False, str(e)
    _store("chatgpt", cfg)
    return True, ""


def _chatgpt_auth() -> dict:
    """The stored login with a valid access token (refreshed when it is about to expire)."""
    cfg = _load("chatgpt")
    if not cfg.get("refresh_token"):
        raise LLMError("research.llm_not_logged_in", provider="ChatGPT")
    if cfg.get("expires_at", 0) > time.time():
        return cfg
    with _refresh_lock:
        cfg = _load("chatgpt")
        if cfg.get("expires_at", 0) > time.time():
            return cfg
        if not cfg.get("refresh_token"):  # a call that waited for the lock finds the login already forgotten
            raise LLMError("research.llm_login_expired", provider="ChatGPT")
        used = cfg["refresh_token"]
        try:
            tok = _post(f"{OPENAI_ISSUER}/oauth/token", payload={
                "client_id": OPENAI_CLIENT_ID, "grant_type": "refresh_token",
                "refresh_token": used})  # JSON here; the code exchange is form-encoded
        except urllib.error.HTTPError as e:
            if e.code in (400, 401):
                # the refresh token is no good any more: the login is forgotten, so the settings page offers 登录 again
                # (unless the user signed in anew meanwhile: that login is kept)
                cur = _load("chatgpt")
                if cur.get("refresh_token") == used:
                    _store("chatgpt", {k: v for k, v in cur.items()
                                       if k not in ("refresh_token", "access_token", "expires_at")})
                raise LLMError("research.llm_login_expired", provider="ChatGPT") from e
            raise _http_error("chatgpt", e) from e
        except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException) as e:
            raise LLMError("research.llm_unreachable", provider="ChatGPT", reason=str(getattr(e, "reason", e))) from e
        cfg = _chatgpt_tokens(tok, cfg)
        _store("chatgpt", cfg)
        return cfg


def _chatgpt_headers(cfg: dict, model: str = "") -> dict:
    headers = {"Authorization": f"Bearer {cfg['access_token']}", "chatgpt-account-id": cfg["account_id"],
               "originator": "codex_cli_rs", "version": CHATGPT_CLIENT_VERSION,
               "User-Agent": f"codex_cli_rs/{CHATGPT_CLIENT_VERSION} (offerManager)"}
    if model and _responses_lite(cfg, model):
        headers["x-openai-internal-codex-responses-lite"] = "true"
    return headers


def _reasoning(cfg: dict, model: str) -> dict:
    """Responses Lite only accepts reasoning that carries over all turns (Codex sends the same)."""
    out = {"effort": CHATGPT_EFFORT, "summary": "auto"}
    if _responses_lite(cfg, model):
        out["context"] = "all_turns"
    return out


def _responses_lite(cfg: dict, model: str) -> bool:
    """Newer models run on "Responses Lite" (no hosted tools, a header of its own). The models endpoint says which;
    a model it has not listed counts as Lite from gpt-5.6 on, like Codex's bundled list."""
    if model in cfg.get("lite", {}):
        return cfg["lite"][model]
    m = re.match(r"gpt-(\d+)(?:\.(\d+))?", model)
    return bool(m) and (int(m.group(1)), int(m.group(2) or 0)) >= (5, 6)


def _chatgpt_chat(messages: list[dict], model: str, temperature: float, call: dict) -> None:
    """One Responses API call on the ChatGPT backend, sent the way Codex sends it: always streamed, nothing stored,
    the system prompt as the first developer message (no top-level instructions), no temperature / output limit
    (the backend rejects them for reasoning models; temperature is not used here)."""
    cfg = _chatgpt_auth()
    items = [{"type": "message", "role": "developer" if m["role"] == "system" else m["role"],
              "content": [{"type": "output_text" if m["role"] == "assistant" else "input_text", "text": m["content"]},
                          *({"type": "input_image", "image_url": f"data:{mime};base64,{data}"} for mime, data in m.get("images") or [])]}
             for m in messages]
    session = str(uuid.uuid4())
    body = {"model": model, "input": items, "stream": True, "store": False, "tool_choice": "auto",
            "parallel_tool_calls": False, "reasoning": _reasoning(cfg, model),
            "include": ["reasoning.encrypted_content"], "prompt_cache_key": session}
    headers = {**_chatgpt_headers(cfg, model), "Content-Type": "application/json", "Accept": "text/event-stream",
               "session-id": session}
    req = urllib.request.Request(f"{CHATGPT_API}/responses", data=json.dumps(body).encode(), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as res:
            for ev in _sse(res):
                kind = ev.get("type", "")
                if kind == "response.output_text.delta":
                    call["content"] += ev.get("delta", "")
                elif kind == "response.reasoning_summary_text.delta":
                    call["reasoning"] += ev.get("delta", "")
                elif kind == "response.reasoning_summary_part.done":
                    call["reasoning"] += "\n\n"
                elif kind in ("response.completed", "response.incomplete", "response.failed"):
                    resp = ev.get("response") or {}
                    usage = resp.get("usage") or {}
                    if usage:
                        call["usage"] = {"prompt_tokens": usage.get("input_tokens"), "completion_tokens": usage.get("output_tokens"),
                                         "total_tokens": usage.get("total_tokens")}
                    if kind == "response.failed":
                        err = resp.get("error") or {}
                        raise LLMError("research.llm_http_error", provider="ChatGPT", status=err.get("code", "failed"),
                                       detail=str(err.get("message", ""))[:300])
                    reason = (resp.get("incomplete_details") or {}).get("reason")
                    call["finish_reason"] = "length" if reason == "max_output_tokens" else (reason or "stop")
                elif kind == "error":
                    raise LLMError("research.llm_http_error", provider="ChatGPT", status=ev.get("code", "error"),
                                   detail=str(ev.get("message", ""))[:300])
    except urllib.error.HTTPError as e:
        raise _http_error("chatgpt", e) from e
    except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException) as e:
        raise LLMError("research.llm_unreachable", provider="ChatGPT", reason=str(getattr(e, "reason", e))) from e


def _chatgpt_models() -> list[str]:
    cfg = _chatgpt_auth()
    try:
        data = _get(f"{CHATGPT_API}/models?client_version={CHATGPT_CLIENT_VERSION}", _chatgpt_headers(cfg))
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        return CHATGPT_MODELS
    models = [m for m in data.get("models") or [] if isinstance(m, dict) and m.get("slug")]
    lite = {m["slug"]: bool(m.get("use_responses_lite")) for m in models}
    if lite and lite != cfg.get("lite"):
        _store("chatgpt", {**_load("chatgpt"), "lite": lite})
    listed = sorted((m for m in models if m.get("visibility") != "hide"), key=lambda m: m.get("priority", 999))
    return [m["slug"] for m in listed] or CHATGPT_MODELS


# ---------- Gemini login ----------

def gemini_login_url(redirect_uri: str) -> str:
    verifier, challenge = _pkce()
    state = _remember("gemini", verifier, redirect_uri)
    query = {"client_id": GEMINI_CLIENT_ID, "redirect_uri": redirect_uri, "response_type": "code", "scope": GEMINI_SCOPE,
             "access_type": "offline", "prompt": "consent", "state": state,
             "code_challenge": challenge, "code_challenge_method": "S256"}
    return f"{GOOGLE_AUTH_URL}?{urllib.parse.urlencode(query)}"


def _finish_gemini(state: str, code: str, error: str) -> tuple[bool, str]:
    pending = _take("gemini", state)
    if error or not code or pending is None:
        detail = error or ("expired, please sign in again" if pending is None else "no code")
        _login_failed("gemini", detail)
        return False, detail
    cfg = {k: v for k, v in _load("gemini").items() if k == "user_project"}  # a new login replaces the old one
    try:
        tok = _post(GOOGLE_TOKEN_URL, form={
            "client_id": GEMINI_CLIENT_ID, "client_secret": GEMINI_CLIENT_SECRET, "code": code,
            "code_verifier": pending["verifier"], "grant_type": "authorization_code", "redirect_uri": pending["redirect_uri"]})
        if not tok.get("refresh_token"):
            raise ValueError("Google returned no refresh token")
        cfg.update(refresh_token=tok["refresh_token"], access_token=tok["access_token"],
                   expires_at=time.time() + int(tok.get("expires_in", 3600)) - 120)
        cfg["email"] = _get(GOOGLE_USERINFO, {"Authorization": f"Bearer {cfg['access_token']}"}).get("email", "")
        cfg.update(_code_assist_setup(cfg["access_token"], cfg.get("user_project", "")))
    except ProjectRequired as e:
        _store("gemini", {**cfg, "project_reason": str(e)})  # signed in: the project is asked for on the settings page
        _login_errors["gemini"] = {"code": "research.gemini_project_required", "params": {"detail": str(e)}}
        return False, (f"{e} — 学校 / Workspace 账号：请回到设置页填写 Google Cloud 项目 ID"
                       " · School / Workspace account: enter a Google Cloud project ID on the settings page")
    except urllib.error.HTTPError as e:
        detail = f"HTTP {e.code}: {e.read().decode(errors='replace')[:200]}"
        _login_failed("gemini", detail)
        return False, detail
    except Exception as e:  # noqa: BLE001
        traceback.print_exc()
        _login_failed("gemini", str(e))
        return False, str(e)
    _store("gemini", cfg)
    return True, ""


class ProjectRequired(Exception):
    """Google gave no managed project: the account needs a Cloud project of its own (str = Google's reasons)."""


def _project_id(value) -> str:
    return (value.get("id") if isinstance(value, dict) else value) or ""


def _code_assist_setup(token: str, user_project: str = "") -> dict:
    """Code Assist onboarding exactly as the Gemini CLI does it (code_assist/setup.ts) -> {project, tier, tier_name}.
    Every tier is onboarded without a project unless the user gave one; Google answers with a managed project for
    personal accounts (free, Google AI Pro / Ultra). Only when none comes back is a project of the user's own needed."""
    headers = {"Authorization": f"Bearer {token}"}
    meta = {**CODE_ASSIST_META, **({"duetProject": user_project} if user_project else {})}
    body = {"metadata": meta, **({"cloudaicompanionProject": user_project} if user_project else {})}
    res = _post(f"{CODE_ASSIST}:loadCodeAssist", headers, body)
    current = res.get("currentTier")
    if not current:
        for t in res.get("ineligibleTiers") or []:
            if t.get("reasonCode") == "VALIDATION_REQUIRED" and t.get("validationUrl"):
                raise ValueError(f"Google asks to verify the account first: {t['validationUrl']}")
    if current:
        project = _project_id(res.get("cloudaicompanionProject")) or user_project
        if not project:
            _no_project(res)
        paid = res.get("paidTier") or {}
        return {"project": project, "tier": paid.get("id") or current.get("id") or "standard-tier",
                "tier_name": paid.get("name") or current.get("name", "")}
    tier = next((t for t in res.get("allowedTiers") or [] if t.get("isDefault")), {"id": "legacy-tier", "name": ""})
    tier_id = tier.get("id") or "standard-tier"
    if tier_id == "free-tier":  # a managed project: sending one here fails with Precondition Failed
        req = {"tierId": tier_id, "metadata": CODE_ASSIST_META}
    else:
        req = {"tierId": tier_id, "metadata": meta, **({"cloudaicompanionProject": user_project} if user_project else {})}
    op = _post(f"{CODE_ASSIST}:onboardUser", headers, req)
    deadline = time.time() + 120
    while not op.get("done") and op.get("name"):
        if time.time() > deadline:
            raise ValueError("Code Assist onboarding did not finish, please sign in again")
        time.sleep(5)
        op = _get(f"{CODE_ASSIST}/{op['name']}", headers)
    project = _project_id((op.get("response") or {}).get("cloudaicompanionProject")) or user_project
    if not project:
        _no_project(res)
    return {"project": project, "tier": tier_id, "tier_name": tier.get("name", "")}


def _no_project(res: dict):
    """No managed project: Google's reasons when it gave some (e.g. the individuals' tier is closed to this login
    client). A Workspace account (school, company) can still go on with a Cloud project of its own, as the Gemini CLI
    does with GOOGLE_CLOUD_PROJECT, so the login is kept and the project is asked for."""
    reasons = [t.get("reasonMessage") for t in res.get("ineligibleTiers") or [] if t.get("reasonMessage")]
    raise ProjectRequired("; ".join(reasons) or "this Google account needs a Google Cloud project of its own")


def _gemini_auth(need_project: bool = True) -> dict:
    cfg = _load("gemini")
    if not cfg.get("refresh_token"):
        raise LLMError("research.llm_not_logged_in", provider="Gemini")
    if need_project and not cfg.get("project"):
        raise LLMError("research.gemini_project_required", detail="")
    if cfg.get("expires_at", 0) > time.time():
        return cfg
    with _refresh_lock:
        cfg = _load("gemini")
        if cfg.get("expires_at", 0) > time.time():
            return cfg
        try:
            tok = _post(GOOGLE_TOKEN_URL, form={"client_id": GEMINI_CLIENT_ID, "client_secret": GEMINI_CLIENT_SECRET,
                                                "grant_type": "refresh_token", "refresh_token": cfg["refresh_token"]})
        except urllib.error.HTTPError as e:
            if e.code in (400, 401):
                raise LLMError("research.llm_login_expired", provider="Gemini") from e
            raise _http_error("gemini", e) from e
        except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException) as e:
            raise LLMError("research.llm_unreachable", provider="Gemini", reason=str(getattr(e, "reason", e))) from e
        cfg.update(access_token=tok["access_token"], expires_at=time.time() + int(tok.get("expires_in", 3600)) - 120)
        if tok.get("refresh_token"):
            cfg["refresh_token"] = tok["refresh_token"]
        _store("gemini", cfg)
        return cfg


def _gemini_chat(messages: list[dict], model: str, temperature: float, call: dict) -> None:
    """One Code Assist streamGenerateContent call; the answer is asked for as JSON, thoughts go to call['reasoning']."""
    cfg = _gemini_auth()
    system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
    contents = [{"role": "model" if m["role"] == "assistant" else "user",
                 "parts": [{"text": m["content"]}, *({"inlineData": {"mimeType": mime, "data": data}} for mime, data in m.get("images") or [])]}
                for m in messages if m["role"] != "system"]
    request = {"contents": contents,
               "generationConfig": {"temperature": temperature, "responseMimeType": "application/json",
                                    "thinkingConfig": {"includeThoughts": True}}}
    if system:
        request["systemInstruction"] = {"role": "user", "parts": [{"text": system}]}
    body = {"model": model, "project": cfg["project"], "user_prompt_id": str(uuid.uuid4()), "request": request}
    req = urllib.request.Request(f"{CODE_ASSIST}:streamGenerateContent?alt=sse", data=json.dumps(body).encode(),
                                 headers={"Authorization": f"Bearer {cfg['access_token']}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as res:
            for ev in _sse(res):
                resp = ev.get("response") or ev
                for cand in resp.get("candidates") or []:
                    for part in (cand.get("content") or {}).get("parts") or []:
                        if part.get("text"):
                            call["reasoning" if part.get("thought") else "content"] += part["text"]
                    if cand.get("finishReason"):
                        call["finish_reason"] = "length" if cand["finishReason"] == "MAX_TOKENS" else cand["finishReason"].lower()
                if usage := resp.get("usageMetadata"):
                    call["usage"] = {"prompt_tokens": usage.get("promptTokenCount"),
                                     "completion_tokens": (usage.get("candidatesTokenCount") or 0) + (usage.get("thoughtsTokenCount") or 0),
                                     "total_tokens": usage.get("totalTokenCount")}
    except urllib.error.HTTPError as e:
        raise _http_error("gemini", e) from e
    except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException) as e:
        raise LLMError("research.llm_unreachable", provider="Gemini", reason=str(getattr(e, "reason", e))) from e


def _gemini_models() -> list[str]:
    cfg = _gemini_auth()
    # no model list on Code Assist: the quota buckets name the models this account can call
    try:
        data = _post(f"{CODE_ASSIST}:retrieveUserQuota", {"Authorization": f"Bearer {cfg['access_token']}"},
                     {"project": cfg["project"]})
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        return GEMINI_MODELS
    ids = {b.get("modelId") for b in data.get("buckets") or [] if isinstance(b, dict)}
    return sorted(i for i in ids if i and i.startswith("gemini")) or GEMINI_MODELS


# ---------- Qwen (run by the user: any server with the OpenAI chat API) ----------

def qwen_base_url(url: str) -> str:
    """What was typed -> the API root the paths are added to: a bare host gets /v1 (Ollama, LM Studio, vLLM all serve
    it there), a pasted .../chat/completions loses that part."""
    url = url.strip().rstrip("/")
    if not url:
        return ""
    if not re.match(r"https?://", url, re.I):
        url = f"http://{url}"
    url = re.sub(r"/chat/completions$", "", url)
    return url if urllib.parse.urlsplit(url).path.strip("/") else f"{url}/v1"


def set_qwen(base_url: str, api_key: str, search_key: str) -> None:
    """Settings page: the server address ('' = Qwen not set up), its key ('' = the server wants none) and the
    DeepSeek Search API key Qwen searches the web with ('' = no web search). All empty forgets Qwen."""
    values = {"base_url": qwen_base_url(base_url), "api_key": api_key.strip(), "search_key": search_key.strip()}
    _store("qwen", {k: v for k, v in values.items() if v})


def qwen_search_key() -> str | None:
    return _load("qwen").get("search_key") or None


def _qwen_auth() -> tuple[str, dict]:
    cfg = _load("qwen")
    if not cfg.get("base_url"):
        raise LLMError("research.qwen_not_configured")
    return cfg["base_url"], {"Authorization": f"Bearer {cfg['api_key']}"} if cfg.get("api_key") else {}


def _qwen_unreachable(e: Exception) -> LLMError:
    return LLMError("research.llm_unreachable", provider="Qwen", reason=str(getattr(e, "reason", e)))


def _think_split(text: str) -> tuple[str, str]:
    """A server without a reasoning parser leaves Qwen's thinking in the content as <think>…</think> (the newer
    thinking models only write the closing tag: the chat template opens it) -> (thinking, answer)."""
    if "</think>" in text:
        thinking, answer = text.split("</think>", 1)
        return thinking.replace("<think>", "", 1).strip(), answer.lstrip()
    if text.lstrip().startswith("<think>"):
        return text.lstrip()[len("<think>"):].strip(), ""
    return "", text


def _openai_message(m: dict) -> dict:
    """A message with images ([(mime, base64)], 图片分析) -> OpenAI's text + image_url parts; a vision model (Qwen-VL,
    Qwen3.5 …) reads them, a text-only one answers with an HTTP error."""
    if not m.get("images"):
        return {"role": m["role"], "content": m["content"]}
    return {"role": m["role"], "content": [{"type": "text", "text": m["content"]},
                                           *({"type": "image_url", "image_url": {"url": f"data:{mime};base64,{data}"}}
                                             for mime, data in m["images"])]}


def _qwen_chat(messages: list[dict], model: str, temperature: float, call: dict) -> None:
    """One streamed /chat/completions call. No response_format: not every server takes json_object (LM Studio only a
    schema, and vLLM would bind the thinking to it too); _parse_json picks the object out of the answer. The thinking
    comes as reasoning_content (vLLM / SGLang), reasoning (Ollama, newer vLLM) or <think> in the content."""
    base, headers = _qwen_auth()
    if not model:
        raise LLMError("research.qwen_no_model")
    body = {"model": model, "messages": [_openai_message(m) for m in messages], "temperature": temperature, "stream": True,
            "stream_options": {"include_usage": True}}
    req = urllib.request.Request(f"{base}/chat/completions", data=json.dumps(body, ensure_ascii=False).encode(),
                                 headers={**headers, "Content-Type": "application/json", "Accept": "text/event-stream"})
    reasoning, content = "", ""
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as res:
            for ev in _sse(res):
                if ev.get("usage"):
                    call["usage"] = ev["usage"]
                for choice in ev.get("choices") or []:
                    delta = choice.get("delta") or {}
                    reasoning += delta.get("reasoning_content") or delta.get("reasoning") or ""
                    content += delta.get("content") or ""
                    thinking, call["content"] = _think_split(content)
                    call["reasoning"] = "\n\n".join(filter(None, [reasoning, thinking]))
                    if choice.get("finish_reason"):
                        call["finish_reason"] = choice["finish_reason"]
    except urllib.error.HTTPError as e:
        raise _http_error("qwen", e) from e
    except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException) as e:
        raise _qwen_unreachable(e) from e


def _qwen_models() -> list[str]:
    """GET /models: whatever the server has loaded (usually the one model it was started with)."""
    base, headers = _qwen_auth()
    try:
        data = _get(f"{base}/models", headers)
    except urllib.error.HTTPError as e:
        raise _http_error("qwen", e) from e
    except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException) as e:
        raise _qwen_unreachable(e) from e
    except ValueError as e:  # a page that is not JSON: the address is not the API root
        raise LLMError("research.qwen_not_openai", url=base) from e
    return [m["id"] for m in data.get("data") or [] if isinstance(m, dict) and m.get("id")]


# ---------- web search (company research) ----------

SEARCH_PROMPT = """你是网络检索助手。用网络搜索查找用户给出的检索词（日本公司的就职信息），尽量多打开不同网站的相关网页（日语网页优先：公司官网、招聘网站、口碑网站、政府数据库等）。
然后逐个网页写出它与检索词相关的具体内容：保留原文数字、年份和关键日文用语，每个网页一段，并在该段引用这个网页。不要编造，没找到就不写。"""
SEARCH_RESULTS = 10  # per query, like the DeepSeek Search API's count
UNWRAP_WORKERS = 8


def _cited_text(text: str, cites: list[tuple[int, int, str, str]]) -> dict[str, tuple[str, str]]:
    """url -> (title, the answer text that cites it). cites: [(start, end, url, title)] in the answer text;
    a citation covers the text since the previous paragraph break or citation."""
    out: dict[str, tuple[str, str]] = {}
    prev = 0
    for start, end, url, title in sorted(cites):
        para = text.rfind("\n", 0, start) + 1
        seg = text[max(prev, para):start].strip() or text[para:start].strip()
        prev = max(prev, end)
        old_title, old_text = out.get(url, (title, ""))
        out[url] = (old_title or title, f"{old_text}\n{seg}".strip() if seg and seg not in old_text else old_text)
    return out


def _clean_url(url: str) -> str:
    """ChatGPT tags the links it cites (?utm_source=chatgpt.com)."""
    parts = urllib.parse.urlsplit(url)
    query = [(k, v) for k, v in urllib.parse.parse_qsl(parts.query, keep_blank_values=True) if k != "utm_source"]
    return urllib.parse.urlunsplit(parts._replace(query=urllib.parse.urlencode(query)))


def _chatgpt_search(query: str) -> list[tuple[str, str, str]]:
    """Codex's standalone web search (POST alpha/search): a plain search API that returns a result list.
    Where the backend refuses it, a model searches with the hosted web_search tool instead."""
    cfg = _chatgpt_auth()
    model = _setting("chatgpt_model")
    body = {"id": str(uuid.uuid4()), "model": model,
            "commands": {"search_query": [{"q": query}], "response_length": "long"},
            "settings": {"allowed_callers": ["direct"], "external_web_access": True}}
    try:
        data = _post(f"{CHATGPT_API}/alpha/search", _chatgpt_headers(cfg), body, timeout=TIMEOUT)
    except urllib.error.HTTPError as e:
        if e.code in (400, 404, 405, 422):
            return _chatgpt_tool_search(query, cfg, model)
        raise _http_error("chatgpt", e) from e
    except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException) as e:
        raise LLMError("research.llm_unreachable", provider="ChatGPT", reason=str(getattr(e, "reason", e))) from e
    out: dict[str, tuple[str, str]] = {}
    for r in data.get("results") or []:
        if isinstance(r, dict) and str(r.get("url", "")).startswith("http"):
            out.setdefault(_clean_url(r["url"]), (str(r.get("title") or ""), str(r.get("snippet") or r.get("text") or "")))
    if not out:  # an endpoint without the structured list: the links in its text output
        text = data.get("output") or ""
        for title, url in re.findall(r"\[([^\]]*)\]\((https?://[^)\s]+)\)", text):
            out.setdefault(_clean_url(url), (title, ""))
        for url in re.findall(r"https?://[^\s)\]>\"'<]+", text):
            out.setdefault(_clean_url(url.rstrip(".,;")), ("", ""))
    return [(url, title, text) for url, (title, text) in out.items()][:SEARCH_RESULTS]


def _chatgpt_tool_search(query: str, cfg: dict, model: str) -> list[tuple[str, str, str]]:
    """The model searches with the hosted web_search tool; the results are the pages it opened or cited,
    each with the part of the answer that cites it. Responses Lite models take no hosted tools."""
    if _responses_lite(cfg, model):
        model = CHATGPT_SEARCH_FALLBACK_MODEL
    session = str(uuid.uuid4())
    body = {"model": model, "input": [
                {"type": "message", "role": "developer", "content": [{"type": "input_text", "text": SEARCH_PROMPT}]},
                {"type": "message", "role": "user", "content": [{"type": "input_text", "text": query}]}],
            "stream": True, "store": False, "tools": [{"type": "web_search", "external_web_access": True}],
            "tool_choice": "auto", "parallel_tool_calls": False, "reasoning": _reasoning(cfg, model),
            "include": ["reasoning.encrypted_content"], "prompt_cache_key": session}
    headers = {**_chatgpt_headers(cfg, model), "Content-Type": "application/json", "Accept": "text/event-stream",
               "session-id": session}
    req = urllib.request.Request(f"{CHATGPT_API}/responses", data=json.dumps(body).encode(), headers=headers)
    sources: list[str] = []
    texts: list[tuple[str, list]] = []  # (output text, its url_citation annotations)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as res:
            for ev in _sse(res):
                kind = ev.get("type", "")
                if kind == "response.output_item.done":
                    item = ev.get("item") or {}
                    if item.get("type") == "web_search_call":
                        action = item.get("action") or {}
                        sources += [s.get("url") for s in action.get("sources") or [] if isinstance(s, dict) and s.get("url")]
                        if action.get("url"):  # open_page / find_in_page
                            sources.append(action["url"])
                    elif item.get("type") == "message":
                        for part in item.get("content") or []:
                            if part.get("type") == "output_text":
                                texts.append((part.get("text", ""), part.get("annotations") or []))
                elif kind == "response.failed":
                    err = (ev.get("response") or {}).get("error") or {}
                    raise LLMError("research.llm_http_error", provider="ChatGPT", status=err.get("code", "failed"),
                                   detail=str(err.get("message", ""))[:300])
                elif kind == "error":
                    raise LLMError("research.llm_http_error", provider="ChatGPT", status=ev.get("code", "error"),
                                   detail=str(ev.get("message", ""))[:300])
    except urllib.error.HTTPError as e:
        raise _http_error("chatgpt", e) from e
    except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException) as e:
        raise LLMError("research.llm_unreachable", provider="ChatGPT", reason=str(getattr(e, "reason", e))) from e
    cited: dict[str, tuple[str, str]] = {}
    for text, annotations in texts:
        cites = [(a.get("start_index", 0), a.get("end_index", 0), _clean_url(a["url"]), a.get("title") or "")
                 for a in annotations if a.get("type") == "url_citation" and a.get("url")]
        for url, (title, seg) in _cited_text(text, cites).items():
            old = cited.get(url, ("", ""))
            cited[url] = (old[0] or title, f"{old[1]}\n{seg}".strip())
    out = [(url, title, seg) for url, (title, seg) in cited.items()]
    out += [(url, "", "") for url in dict.fromkeys(map(_clean_url, sources)) if url not in cited]
    return out[:SEARCH_RESULTS]


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


_no_redirect = urllib.request.build_opener(_NoRedirect)


def _unwrap(url: str) -> str | None:
    """Gemini cites pages through vertexaisearch.cloud.google.com/grounding-api-redirect/... links: the real URL is
    their redirect target."""
    if "grounding-api-redirect" not in url:
        return url
    try:  # GET: a HEAD is not reliably answered with the redirect
        with _no_redirect.open(urllib.request.Request(url), timeout=15) as res:
            return res.headers.get("Location")
    except urllib.error.HTTPError as e:
        return e.headers.get("Location")
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        return None


def _gemini_search(query: str) -> list[tuple[str, str, str]]:
    """The model searches with Google Search grounding; the results are its grounding chunks (pages), each with the
    answer text they support. The chunk title is only the site's domain, so the page title is filled in later
    from the page itself (webresearch fetches every result)."""
    cfg = _gemini_auth()
    model = _setting("gemini_model")
    request = {"contents": [{"role": "user", "parts": [{"text": query}]}],
               "systemInstruction": {"role": "user", "parts": [{"text": SEARCH_PROMPT}]},
               "tools": [{"googleSearch": {}}], "generationConfig": {"temperature": 0.2}}
    payload = {"model": model, "project": cfg["project"], "user_prompt_id": str(uuid.uuid4()), "request": request}
    try:
        data = _post(f"{CODE_ASSIST}:generateContent", {"Authorization": f"Bearer {cfg['access_token']}"}, payload,
                     timeout=TIMEOUT)
    except urllib.error.HTTPError as e:
        raise _http_error("gemini", e) from e
    except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException) as e:
        raise LLMError("research.llm_unreachable", provider="Gemini", reason=str(getattr(e, "reason", e))) from e
    cand = ((data.get("response") or data).get("candidates") or [{}])[0]
    meta = cand.get("groundingMetadata") or {}
    chunks = [(c.get("web") or {}) for c in meta.get("groundingChunks") or []]
    if not chunks:  # a search made while thinking can leave the metadata out: the links in the answer itself
        answer = "".join(p.get("text", "") for p in (cand.get("content") or {}).get("parts") or [] if not p.get("thought"))
        chunks = [{"uri": u.rstrip(".,;")} for u in dict.fromkeys(re.findall(r"https?://[^\s)\]>\"'<]+", answer))]
    texts: dict[int, list[str]] = {}
    for sup in meta.get("groundingSupports") or []:
        seg = ((sup.get("segment") or {}).get("text") or "").strip()
        for i in sup.get("groundingChunkIndices") or []:
            if seg and seg not in texts.setdefault(i, []):
                texts[i].append(seg)
    with ThreadPoolExecutor(UNWRAP_WORKERS) as pool:
        urls = list(pool.map(lambda c: _unwrap(c.get("uri", "")) if c.get("uri") else None, chunks))
    out: dict[str, tuple[str, str]] = {}
    for i, url in enumerate(urls):
        if not url:
            continue
        old = out.get(url, ("", ""))
        out[url] = ("", "\n".join(filter(None, [old[1], *texts.get(i, [])])))
    return [(url, title, text) for url, (title, text) in out.items()][:SEARCH_RESULTS]


def web_search(provider: str, query: str) -> list[tuple[str, str, str]]:
    """One search with the provider's own web search -> [(url, title, text)] like the DeepSeek Search API
    (title may be '' and text only what the answer said about the page: webresearch fetches the pages itself)."""
    return _chatgpt_search(query) if provider == "chatgpt" else _gemini_search(query)


def _setting(key: str):
    db = connect()
    try:
        return get_settings(db)[key]
    finally:
        db.close()


# ---------- used by research._chat / the settings page ----------

def stream_chat(provider: str, messages: list[dict], model: str, temperature: float, call: dict) -> None:
    """ChatGPT / Gemini / Qwen: stream one answer into call (reasoning, content, finish_reason, usage)."""
    chat = {"chatgpt": _chatgpt_chat, "gemini": _gemini_chat, "qwen": _qwen_chat}[provider]
    return chat(messages, model, temperature, call)


def list_models(provider: str) -> list[str]:
    return {"chatgpt": _chatgpt_models, "gemini": _gemini_models, "qwen": _qwen_models}[provider]()


# ---------- routes ----------

router = APIRouter(prefix="/api/ai")


def _check(provider: str) -> None:
    if provider not in ("chatgpt", "gemini"):
        raise HTTPException(404, detail={"code": "errors.ai_unknown_provider"})


@router.get("")
def ai_status(db: sqlite3.Connection = Depends(get_db)):
    return status(db)


@router.get("/models")
def ai_models(db: sqlite3.Connection = Depends(get_db)):
    """Models of the provider chosen on the settings page."""
    from .research import ResearchError, list_models as deepseek_models  # research imports this module

    provider = active_provider(db)
    try:
        return {"models": deepseek_models() if provider == "deepseek" else list_models(provider)}
    except (ResearchError, LLMError) as e:
        raise HTTPException(400, detail={"code": e.code, "params": e.params}) from e


CHAT_PROVIDERS = ("deepseek", "chatgpt", "qwen")  # the ones the settings page offers (Gemini was dropped)


def unready_error(provider: str) -> tuple[str, dict]:
    """The research.* code (and params) of a provider without its key or login."""
    if provider == "deepseek":
        return "research.no_api_key", {}
    if provider == "qwen":
        return "research.qwen_not_configured", {}
    return "research.llm_not_logged_in", {"provider": PROVIDERS[provider]}


@router.get("/choices")
def ai_choices(db: sqlite3.Connection = Depends(get_db)):
    """What 询问 AI can be asked with: {current: {provider, model} of the settings page, providers: [{provider, name,
    models, error}]}, only the providers with a key or login. A model list that cannot be fetched shows the model
    picked on the settings page alone, with the error."""
    from .research import ResearchError, list_models as deepseek_models  # research imports this module

    settings = get_settings(db)

    def one(provider: str) -> dict:
        picked = settings[f"{provider}_model"]
        out = {"provider": provider, "name": PROVIDERS[provider], "models": [], "error": None}
        try:
            out["models"] = deepseek_models() if provider == "deepseek" else list_models(provider)
        except (ResearchError, LLMError) as e:
            out["error"] = {"code": e.code, "params": e.params}
        if picked and picked not in out["models"]:
            out["models"].insert(0, picked)
        return out

    ready_ones = [p for p in CHAT_PROVIDERS if ready(p)]
    with ThreadPoolExecutor(max_workers=len(ready_ones) or 1) as pool:
        providers = list(pool.map(one, ready_ones))
    provider = settings["ai_provider"]
    return {"current": {"provider": provider, "model": settings[f"{provider}_model"]}, "providers": providers}


@router.post("/{provider}/login")
def ai_login(provider: str, request: Request):
    """-> {url}: the sign-in page. ChatGPT comes back to port 1455, Gemini to /api/ai/gemini/callback on this host."""
    _check(provider)
    try:
        if provider == "chatgpt":
            return {"url": chatgpt_login_url()}
    except LLMError as e:
        raise HTTPException(400, detail={"code": e.code, "params": e.params}) from e
    host = request.headers.get("host") or f"{request.url.hostname}:{request.url.port}"
    return {"url": gemini_login_url(f"http://{host}/api/ai/gemini/callback")}


TEST_QUERY = "トヨタ自動車 新卒 初任給"


@router.post("/test")
def ai_test(db: sqlite3.Connection = Depends(get_db), lang: str = Depends(get_lang)):
    """Settings page: one chat call and one web search with the chosen AI and model, run side by side.
    -> {provider, model, chat: {ok, seconds, reply | error}, search: {ok, seconds, count, sample | error}}"""
    from .research import ResearchError, _chat  # research imports this module
    from .webresearch import SearchUnavailable, _search

    provider, model = active_provider(db), current_model(db)
    reply_in = {"zh": "用一句中文", "en": "用一句英文（English）", "ja": "用一句日语（日本語）"}[lang]

    def chat():
        messages = [{"role": "system", "content": f'只输出 JSON：{{"reply": "{reply_in}说明你已正常工作，并写出你的模型名"}}'},
                    {"role": "user", "content": "连接测试"}]
        out = _chat(messages, model, temperature=0)
        return {"reply": str(out.get("reply") or json.dumps(out, ensure_ascii=False))[:300]}

    def search():
        results = _search(TEST_QUERY, provider)  # not cached: the search itself is what is tested
        if results is None:
            own = provider not in DEEPSEEK_SEARCH
            raise SearchUnavailable("research.llm_search_unavailable" if own else "research.search_unavailable",
                                    **({"provider": PROVIDERS[provider]} if own else {}))
        return {"count": len(results), "sample": [{"url": u, "title": t} for u, t, _ in results[:3]]}

    def run(fn):
        started = time.time()
        try:
            out = {"ok": True, **fn()}
        except (ResearchError, SearchUnavailable, LLMError) as e:
            out = {"ok": False, "error": {"code": e.code, "params": e.params}}
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            out = {"ok": False, "error": {"code": "research.failed", "params": {"detail": str(e)[:300]}}}
        return {**out, "seconds": round(time.time() - started, 1)}

    with ThreadPoolExecutor(2) as pool:
        chat_res, search_res = pool.map(run, [chat, search])
    return {"provider": provider, "provider_name": PROVIDERS[provider], "model": model, "query": TEST_QUERY,
            "chat": chat_res, "search": search_res}


class QwenIn(BaseModel):
    base_url: str = Field("", max_length=300)  # '' forgets Qwen
    api_key: str = Field("", max_length=300)  # '' = the server wants none
    search_key: str = Field("", max_length=300)  # DeepSeek Search API key for research; '' = no web search


@router.put("/qwen")
def qwen_server(payload: QwenIn, db: sqlite3.Connection = Depends(get_db)):
    """The address (and key, if it wants one) of the server the user runs Qwen on, and the key it searches with."""
    set_qwen(payload.base_url, payload.api_key, payload.search_key)
    return status(db)


class ProjectIn(BaseModel):
    project: str = Field("", max_length=100, pattern=r"^[a-z0-9-]*$")  # a project id, not the numeric project number


@router.put("/gemini/project")
def gemini_project(payload: ProjectIn, db: sqlite3.Connection = Depends(get_db)):
    """The Google Cloud project for an account that has no managed one; onboarding runs again with it."""
    try:
        set_gemini_project(payload.project)
    except LLMError as e:
        raise HTTPException(400, detail={"code": e.code, "params": e.params}) from e
    return status(db)


@router.get("/gemini/callback", response_class=HTMLResponse, include_in_schema=False)
def gemini_callback(state: str = "", code: str = "", error: str = ""):
    ok, detail = _finish_gemini(state, code, error)
    return HTMLResponse(_page(ok, "Gemini", detail), status_code=200 if ok else 400)


@router.delete("/{provider}")
def ai_logout(provider: str, db: sqlite3.Connection = Depends(get_db)):
    """Forgets the login."""
    _check(provider)
    save_config(db, provider, {})
    db.commit()
    _login_errors.pop(provider, None)
    return status(db)
