const fs = require('fs');

// Polyfills for browser APIs
function makeEnv() {
    const cookies = {};
    return {
        window: global,
        top: global, self: global, parent: global,
        document: {
            _cookieStore: cookies,
            get cookie() {
                return Object.entries(this._cookieStore).map(([k,v]) => k+'='+v).join('; ');
            },
            set cookie(val) {
                const m = val.match(/^([^=]+)=([^;]+)/);
                if (m) this._cookieStore[m[1].trim()] = m[2].trim();
            },
            getElementById: () => null,
            createElement: () => {
                const el = {
                    children: [], style: {}, onclick: null,
                    appendChild: (c) => { el.children.push(c); return c; },
                    setAttribute: () => {},
                    getAttribute: () => null,
                    addEventListener: () => {},
                    removeEventListener: () => {},
                };
                Object.defineProperty(el, 'innerHTML', { set: (v) => {} });
                return el;
            },
            createTextNode: () => ({}),
            documentElement: { getAttribute: () => null, style: {} },
            addEventListener: () => {},
            querySelector: () => null,
            querySelectorAll: () => [],
            createEvent: () => ({}),
            body: { appendChild: () => {}, style: {} },
            head: { appendChild: () => {} },
        },
        location: { reload: () => {}, href: '', hostname: 'www.chdtp.com' },
        navigator: {
            userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/147.0.0.0 Safari/537.36',
            platform: 'Win32', language: 'zh-CN', cookieEnabled: true,
            plugins: [], mimeTypes: [],
            appVersion: '5.0 (Windows NT 10.0; Win64; x64)',
            hardwareConcurrency: 8,
        },
        screen: { width: 1920, height: 1080, colorDepth: 24, pixelDepth: 24 },
        history: { length: 1, back: () => {}, forward: () => {} },
        localStorage: (() => { const s={}; return { getItem:k=>s[k]||null, setItem:(k,v)=>s[k]=v, removeItem:k=>delete s[k] }; })(),
        sessionStorage: (() => { const s={}; return { getItem:k=>s[k]||null, setItem:(k,v)=>s[k]=v, removeItem:k=>delete s[k] }; })(),
        PerformanceObserver: function() {},
        MutationObserver: function() { this.observe = () => {}; this.disconnect = () => {}; },
        setTimeout: setTimeout,
        clearTimeout: clearTimeout,
        setInterval: setInterval,
        clearInterval: clearInterval,
        console: console,
        Math: Math,
        Date: Date,
        Array: Array,
        JSON: JSON,
        parseInt: parseInt,
        parseFloat: parseFloat,
        String: String,
        Number: Number,
        Boolean: Boolean,
        Object: Object,
        RegExp: RegExp,
        Error: Error,
        TypeError: TypeError,
        RangeError: RangeError,
        isNaN: isNaN,
        isFinite: isFinite,
        encodeURI: encodeURI,
        encodeURIComponent: encodeURIComponent,
        decodeURI: decodeURI,
        decodeURIComponent: decodeURIComponent,
        btoa: btoa,
        atob: atob,
    };
}

// Parse args
const p1c4m3 = process.argv[2] || '';
const p1cs3 = process.argv[3] || '';
const k13s = process.argv[4] || '';
const jsPath = process.argv[5] || '';

// Setup global env
const env = makeEnv();
for (const [k, v] of Object.entries(env)) {
    global[k] = v;
}

// Set challenge params
var _$luasec = {};
_$luasec._$p1c4m3 = p1c4m3;
_$luasec._$p1cs3 = p1cs3;
_$luasec._$k13s = k13s;
global._$luasec = _$luasec;

// Load challenge script
const code = fs.readFileSync(jsPath, 'utf-8');

// Use new Function for proper hoisting in global scope
try {
    const fn = new Function(code);
    fn();
} catch(e) {
    // Some Luasec scripts throw expected errors during init
    // Try alternate: vm.runInThisContext
    try {
        const vm = require('vm');
        const script = new vm.Script(code, { filename: 'challenge.js' });
        script.runInThisContext();
    } catch(e2) {}
}

// Trigger _$luasec._init if not already called
try {
    if (typeof _$luasec !== 'undefined' && _$luasec._init) {
        _$luasec._init();
    }
} catch(e) {}

// After challenge, the cookie T89MlEJgG337C6knS should be set
const finalCookie = global.document._cookie || global.document.cookie || '';
console.log('FINAL_COOKIE:' + finalCookie);

// Also output any cookie that looks like the challenge cookie
const allCookies = [];
if (finalCookie) allCookies.push(finalCookie);
console.log('ALL_COOKIES:' + allCookies.join('||'));
