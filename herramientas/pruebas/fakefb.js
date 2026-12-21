// Firebase de mentira para pruebas: clases como el SDK compat (para poder envolver sus métodos),
// registra cada consulta en vivo y cada escritura, y permite simular fallas.
// window.__FAIL = {n:1, code:'permission-denied'}  -> la siguiente escritura se rechaza
// window.__FAIL = {n:1, sync:true}                 -> la siguiente escritura truena al momento (dato no válido)
window.__Q = []; window.__W = [];
(function () {
  const snap = (docs, meta) => ({
    docs: docs.map(d => ({ id: d.id, data: () => JSON.parse(JSON.stringify(d)), metadata: { hasPendingWrites: !!d.__p } })),
    metadata: Object.assign({ fromCache: false }, meta || {}),
    docChanges: () => [], size: docs.length, empty: !docs.length
  });
  function fail(op) {
    const f = window.__FAIL;
    if (!f || !(f.n > 0)) return null;
    f.n--;
    if (f.sync) { const e = new Error(f.msg || 'Function DocumentReference.' + op + '() called with invalid data. Unsupported field value: undefined'); e.code = 'invalid-argument'; throw e; }
    const e = new Error(f.msg || 'Missing or insufficient permissions.'); e.code = f.code || 'permission-denied'; return Promise.reject(e);
  }
  class DocumentReference {
    constructor(n, id) { this._n = n; this.id = id; this.path = n + '/' + id; }
    _w(op, x) { __W.push([op, this._n, this.id, x]); return fail(op) || Promise.resolve(); }
    set(x, o) { return this._w('set', x); }
    update(x) { return this._w('update', x); }
    delete() { return this._w('delete'); }
    get() { return Promise.resolve({ exists: false, data: () => ({}) }); }
    onSnapshot(a, b, c) { return () => {}; }
  }
  class Query {
    constructor(n, w) { this._n = n; this._w = w || []; this.path = n; }
    where(f, op, v) { return new Query(this._n, [...this._w, [f, op, v]]); }
    limit() { return this; } orderBy() { return this; }
    get() { return Promise.resolve(snap([])); }
    onSnapshot(a, b, c) {
      const fa = typeof a == 'function';
      const cb = fa ? a : b, err = fa ? b : c;
      const q = { n: this._n, w: this._w, meta: fa ? null : a, cb, err };
      __Q.push(q); setTimeout(() => cb(snap([])), 0); return () => {};
    }
  }
  class CollectionReference extends Query {
    doc(id) { return new DocumentReference(this._n, id || Math.random().toString(36).slice(2)); }
    add(x) { const d = this.doc(); __W.push(['add', this._n, d.id, x]); return (fail('add') || Promise.resolve()).then(() => d); }
  }
  window.__snap = snap;
  const db = {
    enablePersistence: () => Promise.resolve(),
    collection: n => new CollectionReference(n),
    doc: p => { const a = String(p).split('/'); return new DocumentReference(a[0], a[1]); },
    batch: () => ({ set() {}, update() {}, delete() {}, commit: () => Promise.resolve() })
  };
  const fs = () => db;
  class FieldValueSentinel { constructor(k) { this.__fv = k; } }
  fs.FieldValue = { delete: () => new FieldValueSentinel('delete'), increment: n => Object.assign(new FieldValueSentinel('increment'), { n }), serverTimestamp: () => Date.now(), arrayUnion: (...a) => a };
  fs.DocumentReference = DocumentReference; fs.CollectionReference = CollectionReference; fs.Query = Query;
  const fb = {
    initializeApp() {},
    auth() { return { onAuthStateChanged(f) { setTimeout(() => f({ uid: 'x', email: 'prueba@x' }), 0); return () => {} }, signOut() { return Promise.resolve() } } },
    firestore: fs
  };
  Object.defineProperty(window, 'firebase', { configurable: true, get: () => fb, set: () => {} });
})();
