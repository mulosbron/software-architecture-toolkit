# Reverse Proxy Hardening

Use when nginx, or something similar, sits in front of an application you operate. On a managed platform most of this is already handled; check before adding a proxy.

## Baseline

```nginx
# http context
limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
limit_req_status 429;
server_tokens off;
map $http_upgrade $connection_upgrade { default upgrade; '' close; }

server {
    listen 443 ssl;
    http2 on;                      # nginx 1.25.1 or newer; older versions use "listen ... ssl http2"
    server_name example.com;
    # ssl_certificate and ssl_certificate_key go here

    client_max_body_size 5m;
    gzip on;
    gzip_types text/css application/javascript application/json image/svg+xml;

    add_header Strict-Transport-Security "max-age=86400" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Content-Security-Policy "default-src 'self'; frame-ancestors 'none'" always;

    location ^~ /.well-known/ { root /var/www/acme; }
    location ~ /\. { deny all; }

    location /api/ {
        limit_req zone=api burst=20 nodelay;
        proxy_pass http://app:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /ws/ {
        proxy_pass http://app:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection $connection_upgrade;
        proxy_read_timeout 1h;
    }
}
```

The rates and the CSP are starting points. Derive rates from real traffic (`limit_req_dry_run on;` logs without rejecting), give login a much stricter zone of its own, and roll a CSP out in report-only mode first.

## Common mistakes

| Mistake | Consequence | Fix |
|---|---|---|
| One `add_header` inside a `location` | All headers inherited from the `server` block disappear there | Repeat them through an include, or use `add_header_inherit merge` (1.29.3 or newer) |
| Appending to a client-sent `X-Forwarded-For` at the edge | Clients forge their address | The outermost proxy overwrites it; inner ones trust only known proxies (`set_real_ip_from`) |
| Rate limiting by IP behind a CDN | Every user shares a few addresses | Restore the real client address first |
| Raising every timeout for one slow route | Slow clients hold connections everywhere | Raise it in that `location`, or move the work to a job queue |
| Blocking all dotfiles | Certificate renewal breaks | Allow `/.well-known/` first |
| Buffering streamed answers | Server-sent events arrive in one block | `proxy_buffering off` on that route |
| A long HSTS `max-age` or `preload` on day one | A mistake locks visitors out for months | Start short, then raise it |
| Compressing secrets next to reflected input | Compression side channels such as BREACH | Do not compress those responses |

Proxy rate limits protect capacity. Per-user quotas belong in the application, which knows the user ([API styles and protection](api-styles-and-protection.md)).

## Observability

- Log request time, upstream time, status and a request ID. Keep tokens and query-string credentials out.
- Keep status pages, metrics exporters and dashboards on a private network or behind an allowlist.
- Alert on the 5xx rate, upstream latency, certificate expiry and a jump in `429`.

## Boundaries

- A proxy does not fix missing authorization, injection or unpatched dependencies behind it.
- Test with `nginx -t` and then reload. A restart drops connections.

## Done when

`nginx -t` passes; the headers are present on a normal page, an error page and a proxied route; a forged `X-Forwarded-For` does not reach the application; hidden files such as `/.git/config` are refused while `/.well-known/` works; WebSocket and streaming routes stay open; the limiter returns `429` under a test burst.
