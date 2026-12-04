import { createHash } from 'node:crypto'
import type { Plugin } from 'vite'

export function applicationShell(): Plugin {
  return {
    name: 'namib-application-shell',
    apply: 'build',
    generateBundle(_, bundle) {
      const files = ['/index.html', '/manifest.webmanifest', '/namib-icon.svg', ...Object.keys(bundle).map(file => '/' + file)]
      const version = createHash('sha256').update(files.join('|')).digest('hex').slice(0, 12)
      this.emitFile({
        type: 'asset',
        fileName: 'service-worker.js',
        source: `const files = ${JSON.stringify(files)};
const name = 'namib-shell-${version}';
self.addEventListener('install', event => {
  event.waitUntil(caches.open(name).then(cache => cache.addAll(files)));
});
self.addEventListener('activate', event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(keys
    .filter(key => key.startsWith('namib-shell-') && key !== name)
    .map(key => caches.delete(key)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', event => {
  const url = new URL(event.request.url);
  if (url.origin !== self.location.origin || event.request.method !== 'GET') return;
  if (url.pathname.startsWith('/api/') || url.pathname.startsWith('/ws/')) return;
  if (event.request.mode === 'navigate') {
    event.respondWith(fetch(event.request).catch(() => caches.open(name).then(cache => cache.match('/index.html'))));
  } else if (files.includes(url.pathname)) {
    event.respondWith(caches.open(name).then(cache => cache.match(url.pathname)).then(hit => hit || fetch(event.request)));
  }
});`,
      })
    },
  }
}
