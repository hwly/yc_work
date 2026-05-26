var r = 8

function h(e) {
    return c(a(u(e), e.length * 8))
}

function u(e) {
    for (var t = Array(), n = (1 << r) - 1, i = 0; i < e.length * r; i += r)
        t[i >> 5] |= (e.charCodeAt(i / r) & n) << 24 - i % 32;
    return t
}

function s(e, t) {
    var n = (65535 & e) + (65535 & t);
    return (e >> 16) + (t >> 16) + (n >> 16) << 16 | 65535 & n
}

function l(e, t) {
    return e << t | e >>> 32 - t
}

function a(e, t) {
    e[t >> 5] |= 128 << 24 - t % 32,
        e[15 + (t + 64 >> 9 << 4)] = t;
    for (var n, i, r, o = Array(80), a = 1732584193, u = -271733879, c = -1732584194, h = 271733878, d = -1009589776, f = 0; f < e.length; f += 16) {
        for (var p = a, m = u, g = c, C = h, A = d, v = 0; v < 80; v++) {
            o[v] = v < 16 ? e[f + v] : l(o[v - 3] ^ o[v - 8] ^ o[v - 14] ^ o[v - 16], 1);
            var B = s(s(l(a, 5), (B = u,
                i = c,
                r = h,
                (n = v) < 20 ? B & i | ~B & r : !(n < 40) && n < 60 ? B & i | B & r | i & r : B ^ i ^ r)), s(s(d, o[v]), (n = v) < 20 ? 1518500249 : n < 40 ? 1859775393 : n < 60 ? -1894007588 : -899497514));
            d = h,
                h = c,
                c = l(u, 30),
                u = a,
                a = B
        }
        a = s(a, p),
            u = s(u, m),
            c = s(c, g),
            h = s(h, C),
            d = s(d, A)
    }
    return Array(a, u, c, h, d)
}

function c(e) {
    for (var t = 0 ? "0123456789ABCDEF" : "0123456789abcdef", n = "", r = 0; r < 4 * e.length; r++)
        n += t.charAt(e[r >> 2] >> 8 * (3 - r % 4) + 4 & 15) + t.charAt(e[r >> 2] >> 8 * (3 - r % 4) & 15);
    return n
}

var get_sign_date = function () {
    date_time = (new Date).getTime()
    p = (h(date_time + '_/gpcms/rest/web/v2/info/selectInfoForIndex_bosssoft_platform_095285'))
    return date_time + '-' + p
}

console.log(get_sign_date())
