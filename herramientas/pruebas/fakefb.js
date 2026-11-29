// Firebase de mentira para pruebas: registra cada consulta en vivo y permite simular datos.
window.__Q = []; window.__W = [];
(function () {
  const snap = (docs, meta) => ({
    docs: docs.map(d => ({ id: d.id, data: () => JSON.parse(JSON.stringify(d)), metadata: { hasPendingWrites: !!d.__p } })),
    metadata: Object.assign({ fromCache: false }, meta || {}),
    docChanges: () => [], size: docs.length, empty: !docs.length
  });
  function Coll(name, w) {
    return {
      _n: name, _w: w || [],
      where(f, op, v) { return Coll(name, [...this._w, [f, op, v]]) },
      limit() { return this }, orderBy() { return this },
      doc(id) { return {
        set: (x) => { __W.push(['set', name, id, x]); return Promise.resolve() },
        update: (x) => { __W.push(['update', name, id, x]); return Promise.resolve() },
        delete: () => { __W.push(['delete', name, id]); return Promise.resolve() },
        get: () => Promise.resolve({ exists: false, data: () => ({}) })
      } },
      get() { return Promise.resolve(snap([])) },
      add() { return Promise.resolve() },
      onSnapshot(a, b) {
        const cb = typeof a == 'function' ? a : b;
        const q = { n: name, w: this._w, meta: typeof a == 'object' ? a : null, cb };
        __Q.push(q); setTimeout(() => cb(snap([])), 0); return () => {};
      }
    };
  }
  window.__snap = snap;
  const db = { enablePersistence: () => Promise.resolve(), collection: n => Coll(n),
    batch: () => ({ set() {}, update() {}, delete() {}, commit: () => Promise.resolve() }) };
  const fs = () => db;
  fs.FieldValue = { delete: () => '__borrar__', increment: n => n, serverTimestamp: () => Date.now(), arrayUnion: (...a) => a };
  const lock = { value: window.firebase };
  Object.defineProperty(window, 'firebase', { configurable: true, get: () => ({
    initializeApp() {},
    auth() { return { onAuthStateChanged(f) { setTimeout(() => f({ uid: 'x', email: 'prueba@x' }), 0); return () => {} }, signOut() { return Promise.resolve() } } },
    firestore: fs
  }), set: () => {} });
})();
