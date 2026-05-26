// var a = function () {
//     var h = this._data
//         , m = [
//         1447126066,
//         1800304707,
//         829979184,
//         1297640039,
//         1114060119,
//         1780757333,
//         1633248817,
//         926233906,
//         875835442,
//         959658294
//     ]
//         , v = 320
//         , b = 320;
//     return m[b >>> 5] |= 128 << 24 - b % 32,
//         m[(b + 64 >>> 9 << 4) + 14] = r.floor(v / 4294967296),
//         m[(b + 64 >>> 9 << 4) + 15] = v,
//         h.sigBytes = m.length * 4,
//         this._process(),
//         this._hash
// }
//
// console.log(a())


// 自定义对象
const hashObject = {
    words: [
        -1772558123,
        -1449008408,
        139263508,
        985148889,
        1897869167,
        892507626,
        1897786144,
        -326328826
    ],
    sigBytes: 32,

    // 自定义 toString 方法
    toString() {
        // 将 words 数组转换为十六进制字符串
        return this.words.map(word => {
            // 处理负数的补码表示
            word = word >>> 0;
            return word.toString(16).padStart(8, '0')
        }).join('');
    }
};

// 测试
console.log(String(hashObject));
// 输出: '0d26db57c4e9f7703f8631a7d412f1b25a48b7b3957f956b226414fa23dfa969'
