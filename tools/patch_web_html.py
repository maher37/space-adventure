"""Packs Godot's web export so the claude.ai artifact host can serve it.

The host serves only some file types (.js, .wasm, .png, ...) and caps each file at 32 MB, so:
- index.wasm (~39 MB) is gzipped, then stored as base64 text inside index.wasm.gz.js
- index.pck (game data, a type the host won't serve) is stored as base64 inside index.pck.js
A small script added to index.html loads those files when Godot asks for index.wasm / index.pck
and hands Godot the original bytes.
"""
import base64
import gzip
import os
import sys

out_dir = sys.argv[1]


def pack(name: str, data: bytes, js_name: str) -> None:
    b64 = base64.b64encode(data).decode("ascii")
    with open(os.path.join(out_dir, js_name), "w", encoding="ascii") as f:
        f.write("(window.__godotData = window.__godotData || {})[%r] = %r;\n" % (name, b64))
    print("packed", name, "->", js_name, len(b64), "bytes")


wasm_path = os.path.join(out_dir, "index.wasm")
pck_path = os.path.join(out_dir, "index.pck")
pack("index.wasm", gzip.compress(open(wasm_path, "rb").read(), 9), "index.wasm.gz.js")
pack("index.pck", open(pck_path, "rb").read(), "index.pck.js")
os.remove(wasm_path)
os.remove(pck_path)

SHIM = """<script>
// Godot asks for index.wasm and index.pck. They are stored as base64 in index.wasm.gz.js and
// index.pck.js (see tools/patch_web_html.py); load them and hand Godot the original bytes.
(() => {
  const FILES = {'index.wasm': ['index.wasm.gz.js', true, 'application/wasm'],
                 'index.pck': ['index.pck.js', false, 'application/octet-stream']};
  const loadScript = (src) => new Promise((ok, fail) => {
    const s = document.createElement('script');
    s.src = src; s.onload = ok; s.onerror = () => fail(new Error('Could not load ' + src));
    document.head.appendChild(s);
  });
  const realFetch = window.fetch.bind(window);
  window.fetch = async (input, init) => {
    const url = typeof input === 'string' ? input : (input && input.url) || '';
    const name = Object.keys(FILES).find((n) => new RegExp('(^|/)' + n.replace('.', '\\\\.') + '(\\\\?|$)').test(url));
    if (!name) return realFetch(input, init);
    const [script, gzipped, type] = FILES[name];
    await loadScript(script);
    const b64 = window.__godotData[name];
    delete window.__godotData[name];
    let bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
    if (gzipped) {
      const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
      bytes = new Uint8Array(await new Response(stream).arrayBuffer());
    }
    return new Response(bytes, {status: 200, headers: {'Content-Type': type, 'Content-Length': String(bytes.length)}});
  };
})();
</script>
"""

html_path = os.path.join(out_dir, "index.html")
html = open(html_path, encoding="utf-8").read()
if "__godotData" not in html:
    html = html.replace("<head>", "<head>\n" + SHIM, 1)
html = html.replace("<title>Space Adventure (working title)</title>", "<title>Space Adventure</title>")
open(html_path, "w", encoding="utf-8").write(html)
print("patched", html_path)
