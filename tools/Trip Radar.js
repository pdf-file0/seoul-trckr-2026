// Variables used by Scriptable.
// These must be at the very top of the file. Do not edit.
// icon-color: deep-blue; icon-glyph: location-arrow;
// Trip Radar: only a loader. The widget itself is widget.js on GitHub (pdf-file0/seoul-trckr-2026), so it updates by itself.
// It keeps the last good copy on the phone for when there is no signal.
const URL_ = "https://pdf-file0.github.io/seoul-trckr-2026/widget.js", fm = FileManager.local(), saved = fm.joinPath(fm.documentsDirectory(), "trip-radar-widget.js");
let code = fm.fileExists(saved) ? fm.readString(saved) : "";
try {
  const r = new Request(URL_ + "?t=" + Math.floor(Date.now() / 6e4)); r.timeoutInterval = code ? 6 : 20;
  const s = await r.loadString();
  if (r.response.statusCode === 200 && s.includes("function core(")) { code = s; fm.writeString(saved, s); }
} catch (e) { console.warn("Using the saved copy: " + e); }
if (code) await new (Object.getPrototypeOf(async function () {}).constructor)(code)();
else { const w = new ListWidget(); w.addText("Trip Radar needs a connection the first time."); Script.setWidget(w); }
Script.complete();
