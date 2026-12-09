// Offline shell only; remote tiles are never cached by the service worker.
if ('serviceWorker' in navigator && location.protocol === 'https:') {
  navigator.serviceWorker.register('sw.js').catch(error => console.warn('Offline shell unavailable:', error.message));
}
