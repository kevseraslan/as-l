/* Add the page's session-bound CSRF token to same-origin unsafe fetch calls. */
(() => {
    const nativeFetch = window.fetch.bind(window);
    const safeMethods = new Set(['GET', 'HEAD', 'OPTIONS', 'TRACE']);

    window.fetch = (resource, options = {}) => {
        const requestUrl = resource instanceof Request ? resource.url : resource;
        const url = new URL(requestUrl, window.location.href);
        const method = String(options.method || (resource instanceof Request ? resource.method : 'GET')).toUpperCase();

        if (url.origin === window.location.origin && !safeMethods.has(method)) {
            const csrfToken = document.querySelector('meta[name="csrf-token"]')?.content;
            if (csrfToken) {
                const headers = resource instanceof Request ? new Headers(resource.headers) : new Headers();
                new Headers(options.headers || {}).forEach((value, key) => headers.set(key, value));
                if (!headers.has('X-CSRFToken') && !headers.has('X-CSRF-Token')) {
                    headers.set('X-CSRFToken', csrfToken);
                }
                options = { ...options, headers };
            }
        }

        return nativeFetch(resource, options);
    };
})();
