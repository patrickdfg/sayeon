/* 올리기 화면에서 원고를 공개 열쇠로 잠근다. 짝은 tools/inbox_crypt.py (서버에서 푼다).
   잠근 파일 = 'SAB1' + 임시 공개 열쇠 65바이트 + iv 12바이트 + AES-GCM. 한쪽을 고치면 다른 쪽도 맞춘다. */
(function (root) {
  'use strict';
  var KEY_URL = '/sayeon/inbox-key.json';

  function fromB64(s) { return Uint8Array.from(atob(s), function (c) { return c.charCodeAt(0); }); }

  /* data(ArrayBuffer|Uint8Array)를 pub(b64)로 잠가 Uint8Array 로 돌려준다 */
  async function sealWith(data, pubB64) {
    var curve = { name: 'ECDH', namedCurve: 'P-256' }, subtle = crypto.subtle;
    var target = await subtle.importKey('raw', fromB64(pubB64), curve, false, []);
    var mine = await subtle.generateKey(curve, false, ['deriveBits']);
    var eph = new Uint8Array(await subtle.exportKey('raw', mine.publicKey));
    var shared = await subtle.deriveBits({ name: 'ECDH', public: target }, mine.privateKey, 256);
    var hk = await subtle.importKey('raw', shared, 'HKDF', false, ['deriveKey']);
    var aes = await subtle.deriveKey(
      { name: 'HKDF', hash: 'SHA-256', salt: eph, info: new TextEncoder().encode('sayeon-inbox-1') },
      hk, { name: 'AES-GCM', length: 256 }, false, ['encrypt']);
    var iv = crypto.getRandomValues(new Uint8Array(12));
    var ct = new Uint8Array(await subtle.encrypt({ name: 'AES-GCM', iv: iv }, aes, data));
    var out = new Uint8Array(4 + eph.length + 12 + ct.length);
    out.set([0x53, 0x41, 0x42, 0x31], 0);          // 'SAB1'
    out.set(eph, 4); out.set(iv, 4 + eph.length); out.set(ct, 16 + eph.length);
    return out;
  }

  /* 열쇠를 못 받으면 멈춘다. 평문으로 대신 올리는 길은 두지 않는다. */
  async function seal(data) {
    var r = null;
    try { r = await fetch(KEY_URL, { cache: 'no-store' }); } catch (e) {}
    if (!r || !r.ok) throw new Error('원고를 잠글 열쇠를 받지 못해 올리지 않았습니다. 인터넷을 확인하고 다시 해 주세요.');
    return sealWith(data, (await r.json()).pub);
  }

  root.SaSeal = { seal: seal, sealWith: sealWith };
})(typeof self !== 'undefined' ? self : globalThis);
