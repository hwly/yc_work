var _, P, E, B, pe, A, C, S = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/", ge = "=";

function ye(e) {
    for (var t = "", r = 0; r < e; r++)
        t += Math.floor(10 * Math.random());
    return t
}

function le(e) {
    for (var t, r = "", n = 0; n + 3 <= e.length; n += 3)
        t = parseInt(e.substring(n, n + 3), 16),
            r += S.charAt(t >> 6) + S.charAt(63 & t);
    for (n + 1 == e.length ? (t = parseInt(e.substring(n, n + 1), 16),
        r += S.charAt(t << 2)) : n + 2 == e.length && (t = parseInt(e.substring(n, n + 2), 16),
        r += S.charAt(t >> 2) + S.charAt((3 & t) << 4)); 0 < (3 & r.length);)
        r += ge;
    return r
}

var str2Bytes = function (e) {
    var t = 0
        , r = e.length;
    if (r % 2 != 0)
        return null;
    for (var n = new Array; t < r; t += 2) {
        var o = parseInt(e.charAt(t), 16)
            , a = parseInt(e.charAt(t + 1), 16);
        n.push(o << 4 | a)
    }
    return n
}

Array.Copy = function (e, t, r, n, o) {
    for (var a = e.slice(t, t + o), f = 0; f < a.length; f++)
        r[n] = a[f],
            n++
}

var ECDSA = function (e) {
    var t = new se;
    this.type = "EC",
        this.getBigRandom = function (e) {
            return new m(e.bitLength(), t).mod(e.subtract(m.ONE)).add(m.ONE)
        }
        ,
        this.setNamedCurve = function (e) {
            this.ecparams = KJUR.crypto.ECParameterDB.getByName(e),
                this.prvKeyHex = null,
                this.pubKeyHex = null,
                this.curveName = e
        }
        ,
        this.setPrivateKeyHex = function (e) {
            this.isPrivate = !0,
                this.prvKeyHex = e
        }
        ,
        this.setPublicKeyHex = function (e) {
            this.isPublic = !0,
                this.pubKeyHex = e
        }
        ,
        this.generateKeyPairHex = function () {
            var e = this.ecparams.n
                , e = this.getBigRandom(e)
                , t = this.ecparams.G.multiply(e)
                , r = t.getX().toBigInteger()
                , t = t.getY().toBigInteger()
                , n = this.ecparams.keylen / 4
                , e = ("0000000000" + e.toString(16)).slice(-n)
                , r = "04" + ("0000000000" + r.toString(16)).slice(-n) + ("0000000000" + t.toString(16)).slice(-n);
            return this.setPrivateKeyHex(e),
                this.setPublicKeyHex(r),
                {
                    ecprvhex: e,
                    ecpubhex: r
                }
        }
        ,
        this.signWithMessageHash = function (e) {
            return this.signHex(e, this.prvKeyHex)
        }
        ,
        this.signHex = function (e, t) {
            var t = new m(t, 16)
                , r = this.ecparams.n
                , e = new m(e, 16);
            do {
                var n = this.getBigRandom(r)
                    , o = this.ecparams.G.multiply(n).getX().toBigInteger().mod(r)
            } while (o.compareTo(m.ZERO) <= 0);
            t = n.modInverse(r).multiply(e.add(t.multiply(o))).mod(r);
            return KJUR.crypto.ECDSA.biRSSigToASN1Sig(o, t)
        }
        ,
        this.sign = function (e, t) {
            var r = this.ecparams.n
                , e = m.fromByteArrayUnsigned(e);
            do {
                var n = this.getBigRandom(r)
                    , o = this.ecparams.G.multiply(n).getX().toBigInteger().mod(r)
            } while (o.compareTo(m.ZERO) <= 0);
            t = n.modInverse(r).multiply(e.add(t.multiply(o))).mod(r);
            return this.serializeSig(o, t)
        }
        ,
        this.verifyWithMessageHash = function (e, t) {
            return this.verifyHex(e, t, this.pubKeyHex)
        }
        ,
        this.verifyHex = function (e, t, r) {
            var t = KJUR.crypto.ECDSA.parseSigHex(t)
                , n = t.r
                , t = t.s
                , r = q.decodeFromHex(this.ecparams.curve, r)
                , e = new m(e, 16);
            return this.verifyRaw(e, n, t, r)
        }
        ,
        this.verify = function (e, t, r) {
            var n;
            if (Bitcoin.Util.isArray(t))
                var o = this.parseSig(t)
                    , a = o.r
                    , o = o.s;
            else {
                if ("object" !== N(t) || !t.r || !t.s)
                    throw "Invalid value for signature";
                a = t.r,
                    o = t.s
            }
            if (r instanceof q)
                n = r;
            else {
                if (!Bitcoin.Util.isArray(r))
                    throw "Invalid format for pubkey value, must be byte array or ECPointFp";
                n = q.decodeFrom(this.ecparams.curve, r)
            }
            t = m.fromByteArrayUnsigned(e);
            return this.verifyRaw(t, a, o, n)
        }
        ,
        this.verifyRaw = function (e, t, r, n) {
            var o = this.ecparams.n
                , a = this.ecparams.G;
            return !(t.compareTo(m.ONE) < 0 || 0 <= t.compareTo(o) || r.compareTo(m.ONE) < 0 || 0 <= r.compareTo(o)) && (r = r.modInverse(o),
                e = e.multiply(r).mod(o),
                r = t.multiply(r).mod(o),
                a.multiply(e).add(n.multiply(r)).getX().toBigInteger().mod(o).equals(t))
        }
        ,
        this.serializeSig = function (e, t) {
            var e = e.toByteArraySigned()
                , t = t.toByteArraySigned()
                , r = [];
            return r.push(2),
                r.push(e.length),
                (r = r.concat(e)).push(2),
                r.push(t.length),
                (r = r.concat(t)).unshift(r.length),
                r.unshift(48),
                r
        }
        ,
        this.parseSig = function (e) {
            var t;
            if (48 != e[0])
                throw new Error("Signature not a valid DERSequence");
            if ((t = 2) != e[2])
                throw new Error("First element in signature must be a DERInteger");
            var r = e.slice(4, 4 + e[3]);
            if (2 != e[t += 2 + e[3]])
                throw new Error("Second element in signature must be a DERInteger");
            var n = e.slice(t + 2, t + 2 + e[t + 1]);
            return e[t + 1],
                {
                    r: m.fromByteArrayUnsigned(r),
                    s: m.fromByteArrayUnsigned(n)
                }
        }
        ,
        this.parseSigCompact = function (e) {
            if (65 !== e.length)
                throw "Signature has the wrong length";
            var t = e[0] - 27;
            if (t < 0 || 7 < t)
                throw "Invalid signature type";
            var r = this.ecparams.n;
            return {
                r: m.fromByteArrayUnsigned(e.slice(1, 33)).mod(r),
                s: m.fromByteArrayUnsigned(e.slice(33, 65)).mod(r),
                i: t
            }
        }
        ,
    e !== undefined && e.curve !== undefined && (this.curveName = e.curve),
    this.curveName === undefined && (this.curveName = "secp256r1"),
        this.setNamedCurve(this.curveName),
    e !== undefined && (e.prv !== undefined && this.setPrivateKeyHex(e.prv),
    e.pub !== undefined) && this.setPublicKeyHex(e.pub)
}


var CreatePoint = function (e) {
    var t = new KJUR.crypto.ECDSA({
        curve: "sm2"
    });
    t.ecparams.curve;
    return q.decodeFromHex(t.ecparams.curve, e)
}

var Encrypt = function (e, t) {
    for (var r = new Array(t.length), n = (Array.Copy(t, 0, r, 0, t.length),
        ""); "" == n;)
        n = this.InitEncipher(CreatePoint("04" + e));
    this.EncryptBlock(r);
    var t = new Array(32)
        , o = (this.Dofinal(t),
    this.bin2hex(n.getEncoded(!1)) + this.bin2hex(r) + this.bin2hex(t));
    return o = this.cipherMode == SM2CipherMode.C1C3C2 ? this.bin2hex(n.getEncoded(!1)) + this.bin2hex(t) + this.bin2hex(r) : o
}

function ze(e, t) {
    var r = new ke(1);
    return e = str2Bytes(e.toString()),
        Encrypt(t, e).toUpperCase()
}

function ke(e) {
    this.ct = 1,
        this.p2 = null,
        this.sm3keybase = null,
        this.sm3c3 = null,
        this.key = new Array(32),
        this.keyOff = 0,
        this.cipherMode = void 0 !== e ? e : '1'
}

function he(e, t) {
    e = e,
        (r = new O).BlockUpdate(ve(e), 0, ve(e).length),
        e = new Array(32),
        r.DoFinal(e, 0);
    for (var r, n = e, o = me(t), a = new Array(32), f = 0; f < 2; f++)
        for (var i = 0; i < 16; i++)
            a[16 * f + i] = n[16 * f + i] ^ o[i];
    return r = a,
        (e = new O).BlockUpdate(r, 0, r.length),
        r = new Array(32),
        e.DoFinal(r, 0),
        de(r).toUpperCase()
}

function me(e) {
    var t = 0
        , r = e.length;
    if (r % 2 != 0)
        return null;
    r /= 2;
    for (var n = new Array, o = 0; o < r; o++) {
        var a = e.substr(t, 2)
            , a = parseInt(a, 16);
        n.push(a),
            t += 2
    }
    return n
}

sms4Crypt = function sms4Crypt(e, t, r) {
    var n, o;
    x = new Array(4),
        tmp = new Array(4);
    for (var a = 0; a < 4; a++)
        tmp[0] = 255 & e[0 + 4 * a],
            tmp[1] = 255 & e[1 + 4 * a],
            tmp[2] = 255 & e[2 + 4 * a],
            tmp[3] = 255 & e[3 + 4 * a],
            x[a] = tmp[0] << 24 | tmp[1] << 16 | tmp[2] << 8 | tmp[3];
    for (n = 0; n < 32; n += 4)
        o = x[1] ^ x[2] ^ x[3] ^ r[n + 0],
            o = byteSub(o),
            x[0] = x[0] ^ l1(o),
            o = x[2] ^ x[3] ^ x[0] ^ r[n + 1],
            o = byteSub(o),
            x[1] = x[1] ^ l1(o),
            o = x[3] ^ x[0] ^ x[1] ^ r[n + 2],
            o = byteSub(o),
            x[2] = x[2] ^ l1(o),
            o = x[0] ^ x[1] ^ x[2] ^ r[n + 3],
            o = byteSub(o),
            x[3] = x[3] ^ l1(o);
    for (var f = 0; f < 16; f += 4)
        t[f] = x[3 - f / 4] >>> 24 & 255,
            t[f + 1] = x[3 - f / 4] >>> 16 & 255,
            t[f + 2] = x[3 - f / 4] >>> 8 & 255,
            t[f + 3] = 255 & x[3 - f / 4]
},

    P = [214, 144, 233, 254, 204, 225, 61, 183, 22, 182, 20, 194, 40, 251, 44, 5, 43, 103, 154, 118, 42, 190, 4, 195, 170, 68, 19, 38, 73, 134, 6, 153, 156, 66, 80, 244, 145, 239, 152, 122, 51, 84, 11, 67, 237, 207, 172, 98, 228, 179, 28, 169, 201, 8, 232, 149, 128, 223, 148, 250, 117, 143, 63, 166, 71, 7, 167, 252, 243, 115, 23, 186, 131, 89, 60, 25, 230, 133, 79, 168, 104, 107, 129, 178, 113, 100, 218, 139, 248, 235, 15, 75, 112, 86, 157, 53, 30, 36, 14, 94, 99, 88, 209, 162, 37, 34, 124, 59, 1, 33, 120, 135, 212, 0, 70, 87, 159, 211, 39, 82, 76, 54, 2, 231, 160, 196, 200, 158, 234, 191, 138, 210, 64, 199, 56, 181, 163, 247, 242, 206, 249, 97, 21, 161, 224, 174, 93, 164, 155, 52, 26, 85, 173, 147, 50, 48, 245, 140, 177, 227, 29, 246, 226, 46, 130, 102, 202, 96, 192, 41, 35, 171, 13, 83, 78, 111, 213, 219, 55, 69, 222, 253, 142, 47, 3, 255, 106, 114, 109, 108, 91, 81, 141, 27, 175, 146, 187, 221, 188, 127, 17, 217, 92, 65, 31, block = 16, 90, 216, 10, 193, 49, 136, 165, 205, 123, 189, 45, 116, 208, 18, 184, 229, 180, 176, 137, 105, 151, 74, 12, 150, 119, 126, 101, 185, 241, 9, 197, 110, 198, 132, 24, 240, 125, 236, 58, 220, 77, 32, 121, 238, 95, 62, 215, 203, 57, 72],

    E = [462357, 472066609, 943670861, 1415275113, 1886879365, 2358483617, 2830087869, 3301692121, 3773296373, 4228057617, 404694573, 876298825, 1347903077, 1819507329, 2291111581, 2762715833, 3234320085, 3705924337, 4177462797, 337322537, 808926789, 1280531041, 1752135293, 2223739545, 2695343797, 3166948049, 3638552301, 4110090761, 269950501, 741554753, 1213159005, 1684763257],
    rotl = function rotl(e, t) {
        return e << t | e >>> 32 - t
    }
byteSub = function byteSub(e) {
    return (255 & P[e >>> 24 & 255]) << 24 | (255 & P[e >>> 16 & 255]) << 16 | (255 & P[e >>> 8 & 255]) << 8 | 255 & P[255 & e]
}
l1 = function l1(e) {
    return e ^ rotl(e, 2) ^ rotl(e, 10) ^ rotl(e, 18) ^ rotl(e, 24)
}
    ,
    l2 = function l2(e) {
        return e ^ rotl(e, 13) ^ rotl(e, 23)
    }

sms4KeyExt = function (e, t, r) {
    for (var n, o, a = new Array, f = new Array(4), i = 0; i < 4; i++)
        f[0] = 255 & e[0 + 4 * i],
            f[1] = 255 & e[1 + 4 * i],
            f[2] = 255 & e[2 + 4 * i],
            f[3] = 255 & e[3 + 4 * i],
            a[i] = f[0] << 24 | f[1] << 16 | f[2] << 8 | f[3];
    for (a[0] ^= 2746333894,
             a[1] ^= 1453994832,
             a[2] ^= 1736282519,
             a[3] ^= 2993693404,
             n = 0; n < 32; n += 4)
        o = a[1] ^ a[2] ^ a[3] ^ E[n + 0],
            o = byteSub(o),
            t[n + 0] = a[0] ^= l2(o),
            o = a[2] ^ a[3] ^ a[0] ^ E[n + 1],
            o = byteSub(o),
            t[n + 1] = a[1] ^= l2(o),
            o = a[3] ^ a[0] ^ a[1] ^ E[n + 2],
            o = byteSub(o),
            t[n + 2] = a[2] ^= l2(o),
            o = a[0] ^ a[1] ^ a[2] ^ E[n + 3],
            o = byteSub(o),
            t[n + 3] = a[3] ^= l2(o);
    if (r === 0)
        for (n = 0; n < 16; n++)
            o = t[n],
                t[n] = t[31 - n],
                t[31 - n] = o
}


var _gencode = function _gencode(e, t) {
    point = 0,
        inLen = 16;
    for (var r, n = new Array(32), o = (sms4KeyExt(e.key, n, t),
        new Array(16),
        new Array(16)), a = []; inLen >= block;)
        r = e.source.slice(point, point + 16),
            sms4Crypt(r, o, n),
            a = a.concat(o),
            inLen -= block,
            point += block;
    return a
}

function de(e) {
    var t = "0123456789abcdef"
        , r = "";
    for (i = 0; i < e.length; i++)
         var n = 255 & e[i]
             , r = (r += t.charAt(n >>> 4)) + t.charAt(15 & n);
    return r
}

var encode = function (e) {
    for (var t = function (e) {
        for (var t = 16, r = (e.length % 16 != 0 && (t = 16 - e.length % 16),
            new Array(e.length + t)), n = 0; n < r.length; n++)
            n < e.length ? r[n] = e[n] : r[n] = t;
        return r
    }(function (e) {
        for (var t, r = new Array, n = e.length, o = 0; o < n; o++)
            65536 <= (t = e.charCodeAt(o)) && t <= 1114111 ? (r.push(t >> 18 & 7 | 240),
                r.push(t >> 12 & 63 | 128),
                r.push(t >> 6 & 63 | 128),
                r.push(63 & t | 128)) : 2048 <= t && t <= 65535 ? (r.push(t >> 12 & 15 | 224),
                r.push(t >> 6 & 63 | 128),
                r.push(63 & t | 128)) : 128 <= t && t <= 2047 ? (r.push(t >> 6 & 31 | 192),
                r.push(63 & t | 128)) : r.push(255 & t);
        return r
    }(e.input)), r = me(e.key), n = [], o = 0; o < t.length; o += 16)
        n = n.concat(_gencode({
            source: t.slice(o, o + 16),
            key: r
        }, 1));
    return de(n).toUpperCase()
}

var Fe = "B093C3E6A52BE10B1F5AB67933B67DE13CCC5AB1FB9FDEB0BDA573EF9704AE8EE92B7AEB503D830299F894B57F8C6E32823C2FAC824FC1734F16F1F0E2BD757A";
var D = ''
var T = ''

function en(e, t) {
    if (t = t || Fe,
    "" == e)
        return "";
    "" == D && (D = ye(32)),
    "" == T && (T = ye(32));
    var r = le(encode({
        input: e,
        key: D
    }));
    return le(ze(D + T, t)) + "|" + r + "|" + le(he(e, T))
}

console.log(en('{"pageNo":2,"pageSize":15,"categoryCode":"139-534104","_t":1764042021000}', 'B093C3E6A52BE10B1F5AB67933B67DE13CCC5AB1FB9FDEB0BDA573EF9704AE8EE92B7AEB503D830299F894B57F8C6E32823C2FAC824FC1734F16F1F0E2BD757A'))