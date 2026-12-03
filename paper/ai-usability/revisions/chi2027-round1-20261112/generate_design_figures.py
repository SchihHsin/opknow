#!/usr/bin/env python3
"""Generate 3 cohesive CHI-ready Before/After vector PDF design illustrations (Figs. 6-8)
using headless Google Chrome for crisp vector text, rounded UI cards, and tight page boxes."""

import os
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
FIG_DIR = BASE_DIR / "working-source" / "figures"
PREV_DIR = BASE_DIR / "figures-3model"
TMP_DIR = BASE_DIR / "_design_fig_tmp"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

TMP_DIR.mkdir(exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)
PREV_DIR.mkdir(parents=True, exist_ok=True)

COMMON_CSS = """
@page { size: 960px 350px; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: 960px;
  height: 350px;
  overflow: hidden;
  background: #ffffff;
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
  color: #1f2430;
  -webkit-font-smoothing: antialiased;
}
.canvas {
  width: 960px;
  height: 350px;
  padding: 12px 14px;
  background: #f5f7fa;
  border: 1px solid #e2e6ee;
  border-radius: 14px;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
}
.panel {
  display: flex;
  flex-direction: column;
  min-width: 0;
}
.panel-head {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  padding-left: 2px;
}
.badge {
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.2px;
  padding: 2px 9px;
  border-radius: 999px;
  flex: none;
}
.badge.before { background: #fdeaea; color: #b42318; border: 1px solid #f5c2c2; }
.badge.after  { background: #e8f7ee; color: #16794c; border: 1px solid #b8e6cb; }
.panel-title {
  font-size: 13px;
  font-weight: 700;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.panel-title.before { color: #9f1d1d; }
.panel-title.after  { color: #146c43; }

.browser {
  flex: 1;
  background: #ffffff;
  border: 1px solid #d6dbe5;
  border-radius: 10px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
}
.bbar {
  display: flex;
  align-items: center;
  gap: 8px;
  background: #eff2f6;
  border-bottom: 1px solid #dde2eb;
  padding: 6px 10px;
  flex: none;
}
.dots { display: flex; gap: 4px; flex: none; }
.dots i { width: 8px; height: 8px; border-radius: 50%; background: #c5ccd8; display: block; }
.url {
  flex: 1;
  min-width: 0;
  background: #ffffff;
  border: 1px solid #d8dde6;
  border-radius: 5px;
  padding: 2px 8px;
  font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace;
  font-size: 10.5px;
  color: #4b5563;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.pill-mini {
  flex: none;
  font-size: 10px;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 5px;
  background: #e8f7ee;
  color: #16794c;
  border: 1px solid #b8e6cb;
  font-family: ui-monospace, "SF Mono", Menlo, monospace;
}
.bbody {
  flex: 1;
  padding: 12px 14px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  font-size: 12px;
  line-height: 1.45;
}
.code-block {
  background: #181c24;
  color: #e6edf3;
  font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace;
  font-size: 10.8px;
  line-height: 1.5;
  padding: 9px 11px;
  border-radius: 7px;
  white-space: pre;
  overflow: hidden;
}
.code-block .kw { color: #a7f3d0; font-weight: 600; }
.code-block .cm { color: #94a3b8; }
table.mini {
  width: 100%;
  border-collapse: collapse;
  font-size: 11px;
  margin-top: 8px;
}
table.mini th, table.mini td {
  border: 1px solid #e2e6ee;
  padding: 4px 8px;
  text-align: left;
}
table.mini th { background: #f6f8fb; font-weight: 700; color: #374151; }
table.mini code {
  font-family: ui-monospace, "SF Mono", Menlo, monospace;
  font-size: 10.5px;
  background: #f3f4f6;
  padding: 1px 4px;
  border-radius: 3px;
}
.muted-foot {
  font-size: 10.5px;
  color: #6b7280;
  border-top: 1px dashed #e2e6ee;
  padding-top: 6px;
  margin-top: 6px;
}
"""

FIG6_HTML = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{COMMON_CSS}
.spa-meta {{
  font-family: ui-monospace, "SF Mono", Menlo, monospace;
  font-size: 11px;
  color: #6b7280;
  line-height: 1.55;
}}
.spa-empty {{
  flex: 1;
  margin: 10px 0 4px;
  border: 1.5px dashed #e5b8b8;
  background: #fff8f8;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 14px 16px;
}}
.spa-empty .big {{
  font-size: 14px;
  font-weight: 800;
  color: #b42318;
  margin-bottom: 5px;
}}
.spa-empty .sub {{
  font-size: 11px;
  color: #7f4b4b;
  max-width: 340px;
}}
.doc-head {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}}
.doc-head h4 {{ font-size: 13px; font-weight: 800; color: #111827; }}
.ver-tag {{
  font-size: 10px;
  font-weight: 700;
  background: #eef6ff;
  color: #1d4ed8;
  border: 1px solid #bfdbfe;
  padding: 2px 7px;
  border-radius: 999px;
}}
</style></head>
<body>
<div class="canvas">
  <div class="panel">
    <div class="panel-head">
      <span class="badge before">Before</span>
      <span class="panel-title before">SPA Shell: Agent fetches chrome without body</span>
    </div>
    <div class="browser">
      <div class="bbar">
        <span class="dots"><i></i><i></i><i></i></span>
        <span class="url">docs.example-sdk.org/.../v8.2/opdev/custom_op_guide.html</span>
      </div>
      <div class="bbody">
        <div class="spa-meta">
          &lt;title&gt;Operator Development &ndash; Accelerator SDK Docs&lt;/title&gt;<br>
          Nav: Home / Developers / Docs / Community / Download ...<br>
          meta: &ldquo;Compile &rarr; custom_op_*.run &rarr; deploy to runtime...&rdquo;
        </div>
        <div class="spa-empty">
          <div class="big">&mdash; 0 characters of technical body &mdash;</div>
          <div class="sub">CLI commands, JSON templates, and parameter tables render only after client-side JS; fetch tools hit a title-only shell (M2 = 2) and exhaust retry budgets (M8 = 1).</div>
        </div>
      </div>
    </div>
  </div>

  <div class="panel">
    <div class="panel-head">
      <span class="badge after">After</span>
      <span class="panel-title after">SSR / Plain-Markdown Parity + /llms.txt Index</span>
    </div>
    <div class="browser">
      <div class="bbar">
        <span class="dots"><i></i><i></i><i></i></span>
        <span class="url">docs.example-sdk.org/guides/model-conversion</span>
        <span class="pill-mini">.md</span>
        <span class="pill-mini">/llms.txt</span>
      </div>
      <div class="bbody">
        <div>
          <div class="doc-head">
            <h4>Convert ONNX Model for Accelerator</h4>
            <span class="ver-tag">SSR HTML &amp; Synced .md &middot; SDK v8.x</span>
          </div>
          <div class="code-block"><span class="kw">sdk-convert</span> --model=resnet50.onnx --framework=onnx
    --input_shape="input_0:1,3,224,224"
    --target=&lt;device_arch&gt; --output=resnet50.bin</div>
          <table class="mini">
            <tr><th style="width:32%">Parameter</th><th>Specification (directly in initial HTML / .md)</th></tr>
            <tr><td><code>--framework</code></td><td><code>onnx</code> (complete parameter table fetchable)</td></tr>
            <tr><td><code>--target</code></td><td>Queried via <code>sdk-smi info</code> (verbatim steps)</td></tr>
          </table>
        </div>
        <div class="muted-foot">Pre-release check: no-JS fetch verifies commands, parameter tables, and version header remain intact.</div>
      </div>
    </div>
  </div>
</div>
</body></html>
"""

FIG7_HTML = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{COMMON_CSS}
.frag-wrap {{
  position: relative;
  flex: 1;
  background: #fafbfd;
  border-radius: 8px;
  border: 1px solid #e6eaf2;
  overflow: hidden;
}}
.recipe-shell {{
  flex: 1;
  display: grid;
  grid-template-columns: 112px 1fr;
  min-height: 0;
}}
.recipe-nav {{
  background: #1b2230;
  color: #cbd5e1;
  padding: 11px 10px;
  display: flex;
  flex-direction: column;
  gap: 7px;
  font-size: 10.5px;
}}
.recipe-nav .nav-title {{
  color: #ffffff;
  font-weight: 800;
  font-size: 11px;
  padding-bottom: 5px;
  border-bottom: 1px solid #334155;
  margin-bottom: 2px;
}}
.recipe-nav .step-item {{
  display: flex;
  align-items: center;
  gap: 6px;
  color: #cbd5e1;
}}
.recipe-nav .step-item.active {{ color: #ffffff; font-weight: 700; }}
.recipe-nav .num {{
  width: 15px; height: 15px; border-radius: 50%;
  background: #4f46e5; color: #fff;
  font-size: 9.5px; font-weight: 800;
  display: inline-flex; align-items: center; justify-content: center;
  flex: none;
}}
.recipe-main {{
  padding: 11px 13px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  background: #ffffff;
}}
.recipe-top {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}}
.recipe-top h4 {{ font-size: 12.5px; font-weight: 800; color: #111827; }}
.stepper {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: 4px 0 10px;
  position: relative;
  padding: 0 8px;
}}
.stepper::before {{
  content: "";
  position: absolute;
  top: 7px; left: 22px; right: 22px;
  height: 2px;
  background: #c7d2fe;
  z-index: 0;
}}
.st-node {{
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 3px;
  font-size: 10px;
  font-weight: 700;
  color: #4b5563;
}}
.st-dot {{
  width: 14px; height: 14px; border-radius: 50%;
  background: #4f46e5; border: 2.5px solid #e0e7ff;
}}
.recipe-bottom {{
  display: grid;
  grid-template-columns: 1.15fr 0.85fr;
  gap: 9px;
  align-items: stretch;
}}
.check-card {{
  background: #f1fbf4;
  border: 1px solid #c3e8cf;
  border-radius: 7px;
  padding: 8px 10px;
  font-size: 10.5px;
  color: #166534;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 5px;
  font-weight: 600;
}}
</style></head>
<body>
<div class="canvas">
  <div class="panel">
    <div class="panel-head">
      <span class="badge before">Before</span>
      <span class="panel-title before">Fragmented Pages: Scattered specs &amp; verification gaps</span>
    </div>
    <div class="browser">
      <div class="bbar">
        <span class="dots"><i></i><i></i><i></i></span>
        <span class="url">Disconnected pages across API, concept &amp; deploy trees</span>
      </div>
      <div class="bbody" style="padding:10px;">
        <div class="frag-wrap">
          <svg width="100%" height="100%" viewBox="0 0 436 254" xmlns="http://www.w3.org/2000/svg">
            <defs>
              <marker id="arrG" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
                <path d="M 0 1 L 10 5 L 0 9 z" fill="#94a3b8"/>
              </marker>
              <marker id="arrR" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
                <path d="M 0 1 L 10 5 L 0 9 z" fill="#dc2626"/>
              </marker>
            </defs>
            <!-- Dashed paths -->
            <path d="M 118 122 C 148 102, 162 56, 186 44" fill="none" stroke="#94a3b8" stroke-width="1.6" stroke-dasharray="5,4" marker-end="url(#arrG)"/>
            <path d="M 118 128 C 165 124, 215 112, 260 110" fill="none" stroke="#94a3b8" stroke-width="1.6" stroke-dasharray="5,4" marker-end="url(#arrG)"/>
            <path d="M 118 142 C 144 162, 156 174, 168 186" fill="none" stroke="#94a3b8" stroke-width="1.6" stroke-dasharray="5,4" marker-end="url(#arrG)"/>
            <path d="M 118 134 C 175 152, 224 186, 264 198" fill="none" stroke="#dc2626" stroke-width="1.8" stroke-dasharray="5,4" marker-end="url(#arrR)"/>

            <!-- Root goal box -->
            <rect x="14" y="96" width="104" height="62" rx="9" fill="#181c24"/>
            <text x="66" y="121" text-anchor="middle" fill="#ffffff" font-size="11.5" font-weight="800">Complex Task</text>
            <text x="66" y="138" text-anchor="middle" fill="#cbd5e1" font-size="9.5">(e.g., Custom Op /</text>
            <text x="66" y="150" text-anchor="middle" fill="#cbd5e1" font-size="9.5">Dynamic Serving)</text>

            <!-- Scattered Node 1 -->
            <rect x="190" y="16" width="146" height="48" rx="8" fill="#ffffff" stroke="#d6dbe5"/>
            <text x="202" y="36" fill="#1f2430" font-size="11" font-weight="700">API Signature Page</text>
            <text x="202" y="52" fill="#6b7280" font-size="9.5">Prototypes only; no CLI flow</text>

            <!-- Scattered Node 2 -->
            <rect x="266" y="84" width="156" height="50" rx="8" fill="#ffffff" stroke="#d6dbe5"/>
            <text x="278" y="105" fill="#1f2430" font-size="11" font-weight="700">Build &amp; Deploy Page</text>
            <text x="278" y="121" fill="#6b7280" font-size="9.5">Version constraints elsewhere</text>

            <!-- Scattered Node 3 -->
            <rect x="128" y="190" width="122" height="48" rx="8" fill="#ffffff" stroke="#d6dbe5"/>
            <text x="140" y="210" fill="#1f2430" font-size="11" font-weight="700">Concept / Tiling</text>
            <text x="140" y="226" fill="#6b7280" font-size="9.5">No runnable example</text>

            <!-- Red Breakpoint Node -->
            <rect x="268" y="176" width="154" height="56" rx="8" fill="#fff1f2" stroke="#fca5a5" stroke-width="1.3"/>
            <text x="280" y="197" fill="#b42318" font-size="11" font-weight="800">Verification Breakpoint</text>
            <text x="280" y="213" fill="#881337" font-size="9.5">No expected logs, baseline,</text>
            <text x="280" y="225" fill="#881337" font-size="9.5">or failure-recovery guide</text>
          </svg>
        </div>
      </div>
    </div>
  </div>

  <div class="panel">
    <div class="panel-head">
      <span class="badge after">After</span>
      <span class="panel-title after">Self-Contained End-to-End Task Recipe (Single Page)</span>
    </div>
    <div class="browser">
      <div class="bbar">
        <span class="dots"><i></i><i></i><i></i></span>
        <span class="url">docs.example-sdk.org/recipes/custom-op-end-to-end</span>
      </div>
      <div class="recipe-shell">
        <div class="recipe-nav">
          <div class="nav-title">Task Recipe</div>
          <div class="step-item active"><span class="num">1</span>Prereqs</div>
          <div class="step-item"><span class="num">2</span>Implement</div>
          <div class="step-item"><span class="num">3</span>Build &amp; Run</div>
          <div class="step-item"><span class="num">4</span>Verify</div>
        </div>
        <div class="recipe-main">
          <div>
            <div class="recipe-top">
              <h4>Setup to Verified Output</h4>
              <span class="pill-mini">Pinned Scope &middot; Reproducible</span>
            </div>
            <div class="stepper">
              <div class="st-node"><div class="st-dot"></div>Prereqs</div>
              <div class="st-node"><div class="st-dot"></div>Implement</div>
              <div class="st-node"><div class="st-dot"></div>Deploy</div>
              <div class="st-node"><div class="st-dot"></div>Verify</div>
            </div>
            <div class="recipe-bottom">
              <div class="code-block" style="font-size:9.8px; padding:8px 9px;"><span class="kw">bash</span> build.sh --arch=&lt;dev&gt;
./install_pkg.sh
<span class="kw">python3</span> verify_op.py</div>
              <div class="check-card">
                <div>&#10003; Expected logs</div>
                <div>&#10003; Output baseline</div>
                <div>&#10003; Common errors</div>
              </div>
            </div>
          </div>
          <div class="muted-foot">All CLI flags, required config fields, constraints &amp; checks on one fetchable page (targeting M3 &amp; M10).</div>
        </div>
      </div>
    </div>
  </div>
</div>
</body></html>
"""

FIG8_HTML = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{COMMON_CSS}
.serp-item {{
  padding: 6px 0;
  border-bottom: 1px dashed #e5e7eb;
}}
.serp-item:last-of-type {{ border-bottom: none; }}
.serp-title {{
  font-size: 11.8px;
  font-weight: 700;
  color: #1d4ed8;
}}
.serp-title .vbad {{ color: #b42318; font-weight: 800; }}
.serp-url {{
  font-family: ui-monospace, "SF Mono", Menlo, monospace;
  font-size: 9.8px;
  color: #6b7280;
  margin-top: 2px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}}
.picker-row {{
  display: flex;
  gap: 10px;
  margin-bottom: 8px;
}}
.picker-field {{ flex: 1; }}
.picker-field label {{
  display: block;
  font-size: 10px;
  font-weight: 700;
  color: #4b5563;
  margin-bottom: 3px;
}}
.select-mock {{
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  padding: 4px 8px;
  font-size: 11.5px;
  font-weight: 700;
  color: #111827;
  background: #ffffff;
  display: flex;
  justify-content: space-between;
  align-items: center;
}}
.compat-box {{
  background: #f2fbf5;
  border: 1px solid #c3e8cf;
  border-radius: 8px;
  padding: 8px 10px;
}}
.compat-head {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 6px;
}}
.compat-head b {{ font-size: 11.5px; color: #14532d; }}
.compat-box table.mini {{ margin-top: 0; background: #ffffff; }}
.compat-box table.mini th, .compat-box table.mini td {{ padding: 3px 7px; font-size: 10.5px; }}
</style></head>
<body>
<div class="canvas">
  <div class="panel">
    <div class="panel-head">
      <span class="badge before">Before</span>
      <span class="panel-title before">Competing Version Trees &amp; Scattered Matrices</span>
    </div>
    <div class="browser">
      <div class="bbar">
        <span class="dots"><i></i><i></i><i></i></span>
        <span class="url">Search: accelerator sdk model conversion (observed pattern)</span>
      </div>
      <div class="bbody">
        <div>
          <div class="serp-item">
            <div class="serp-title">Convert ONNX Model &ndash; <span class="vbad">SDK Commercial v8.0-RC2</span></div>
            <div class="serp-url">docs.example-sdk.org/commercial/v8.0-rc2/quickstart/model_convert.html</div>
          </div>
          <div class="serp-item">
            <div class="serp-title">Convert ONNX Model &ndash; <span class="vbad">SDK Commercial v8.0-RC3</span></div>
            <div class="serp-url">docs.example-sdk.org/commercial/v8.0-rc3/quickstart/model_convert.html</div>
          </div>
          <div class="serp-item">
            <div class="serp-title">Convert ONNX Model &ndash; <span class="vbad">SDK Community v8.0-alpha</span></div>
            <div class="serp-url">docs.example-sdk.org/community/v8.0-alpha/quickstart/model_convert.html</div>
          </div>
        </div>
        <div class="muted-foot">Parallel version trees lack canonical pointers; driver/toolkit/framework compatibility must be stitched across sites manually.</div>
      </div>
    </div>
  </div>

  <div class="panel">
    <div class="panel-head">
      <span class="badge after">After</span>
      <span class="panel-title after">Canonical Header &amp; Queryable Compatibility Lookup</span>
    </div>
    <div class="browser">
      <div class="bbar">
        <span class="dots"><i></i><i></i><i></i></span>
        <span class="url">docs.example-sdk.org/compat-lookup (illustrative URL)</span>
      </div>
      <div class="bbody">
        <div>
          <div class="picker-row">
            <div class="picker-field">
              <label>Target Device</label>
              <div class="select-mock"><span>Accelerator-A2</span><span style="color:#64748b;">&#9662;</span></div>
            </div>
            <div class="picker-field">
              <label>Framework Version</label>
              <div class="select-mock"><span>PyTorch 2.1.0</span><span style="color:#64748b;">&#9662;</span></div>
            </div>
          </div>
          <div class="compat-box">
            <div class="compat-head">
              <b>Provenance-Tracked Match</b>
              <span class="pill-mini">Verified 2026-06 (placeholder)</span>
            </div>
            <table class="mini">
              <tr><th style="width:42%">Component</th><th>Supported Version (placeholder)</th></tr>
              <tr><td>SDK Toolkit</td><td><code>8.0.x</code> (canonical link)</td></tr>
              <tr><td>Driver / Firmware</td><td><code>24.1.x</code> (unlisted combos flagged)</td></tr>
              <tr><td>Integration Pkg</td><td><code>sdk-torch 2.1.0.postN</code></td></tr>
            </table>
            <div class="code-block" style="margin-top:6px; padding:5px 8px; font-size:10px;"><span class="kw">pip3 install</span> torch==2.1.0 sdk-torch==2.1.0.postN <span class="cm"># placeholder</span></div>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>
</body></html>
"""

FIG8_AGENT_HTML = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{COMMON_CSS}
.q-bubble {{
  background: #f3f4f6;
  border: 1px solid #e5e7eb;
  border-radius: 7px;
  padding: 5px 9px;
  font-size: 10.5px;
  font-weight: 700;
  color: #1f2937;
  margin-bottom: 7px;
}}
.wait-bar {{
  display: flex;
  align-items: center;
  gap: 7px;
  background: #f9fafb;
  border: 1px dashed #d1d5db;
  border-radius: 6px;
  padding: 5px 9px;
  font-size: 10px;
  color: #6b7280;
  margin-bottom: 7px;
}}
.spinner-dots {{ letter-spacing: 2px; color: #9ca3af; font-weight: 900; }}
.plain-ans {{
  font-size: 10.4px;
  line-height: 1.48;
  color: #374151;
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 7px;
  padding: 8px 10px;
}}
.plain-ans code {{
  font-family: ui-monospace, "SF Mono", Menlo, monospace;
  font-size: 9.5px;
  background: #f3f4f6;
  padding: 1px 4px;
  border-radius: 3px;
}}
.env-strip {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #eef2ff;
  border: 1px solid #c7d2fe;
  border-radius: 6px;
  padding: 4px 8px;
  font-size: 9.6px;
  color: #3730a3;
  font-weight: 700;
  margin-bottom: 6px;
}}
.env-strip .env-edit {{
  font-size: 9px;
  color: #4f46e5;
  background: #ffffff;
  border: 1px solid #c7d2fe;
  border-radius: 4px;
  padding: 1px 5px;
}}
.trace-bar {{
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 9.4px;
  font-weight: 700;
  color: #475569;
  margin-bottom: 5px;
  flex-wrap: nowrap;
}}
.tr-ok {{ color: #166534; background: #ecfdf3; border: 1px solid #bbf7d0; padding: 1px 5px; border-radius: 4px; }}
.tr-warn {{ color: #9a3412; background: #fff7ed; border: 1px solid #fed7aa; padding: 1px 5px; border-radius: 4px; }}
.tr-alt {{ color: #1d4ed8; background: #eff6ff; border: 1px solid #bfdbfe; padding: 1px 5px; border-radius: 4px; }}
.handoff-box {{
  background: #fffbeb;
  border: 1px solid #fde68a;
  border-radius: 6px;
  padding: 5px 8px;
  font-size: 9.4px;
  color: #92400e;
  margin-bottom: 6px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
}}
.handoff-btn {{
  flex: none;
  background: #ffffff;
  border: 1px solid #f59e0b;
  color: #92400e;
  font-weight: 800;
  font-size: 9px;
  padding: 2px 6px;
  border-radius: 4px;
}}
.grounded-list {{
  display: flex;
  flex-direction: column;
  gap: 5px;
  font-size: 9.8px;
  color: #1f2937;
}}
.g-row {{
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 6px;
  padding: 4px 7px;
  border-radius: 5px;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  line-height: 1.35;
}}
.g-row.extrap {{ background: #fff7ed; border-color: #fed7aa; }}
.g-row.abstain {{ background: #f3f4f6; border-color: #d1d5db; color: #4b5563; }}
.chip {{
  flex: none;
  font-size: 8.6px;
  font-weight: 800;
  padding: 1.5px 5px;
  border-radius: 4px;
  white-space: nowrap;
}}
.chip.off {{ background: #dcfce7; color: #166534; }}
.chip.m7 {{ background: #ffedd5; color: #9a3412; }}
.chip.gap {{ background: #e5e7eb; color: #374151; }}
.foot-action {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 9.2px;
  color: #475569;
  padding-top: 5px;
  border-top: 1px solid #eef0f4;
  margin-top: 5px;
}}
.foot-action .act-link {{ color: #4f46e5; font-weight: 700; }}
.diag-box {{
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: 6px;
  padding: 6px 8px;
  font-size: 9.5px;
  color: #991b1b;
  line-height: 1.38;
}}
.diag-box code {{
  font-family: ui-monospace, "SF Mono", Menlo, monospace;
  font-size: 9px;
  background: #fee2e2;
  padding: 0 3px;
  border-radius: 3px;
}}
</style></head>
<body>
<div class="canvas">
  <div class="panel">
    <div class="panel-head">
      <span class="badge before">Before</span>
      <span class="panel-title before">Opaque Wait &amp; Unmarked Extrapolation</span>
    </div>
    <div class="browser">
      <div class="bbar">
        <span class="dots"><i></i><i></i><i></i></span>
        <span class="url">Coding Agent &mdash; Default Chat UI</span>
      </div>
      <div class="bbody">
        <div>
          <div class="q-bubble">Q: How do I build &amp; deploy a custom operator for Accelerator-A2?</div>
          <div class="wait-bar"><span class="spinner-dots">&bull; &bull; &bull;</span> Thinking&hellip; (42s, multi-round retries hidden)</div>
          <div class="plain-ans">
            1. Generate the project via <code>opgen --def=add.json</code>.<br>
            2. Implement kernel tiling and run <code>bash build.sh --arch=A2</code>.<br>
            3. Add <code>--enable-fusion=auto</code> and register via <code>sdk-deploy</code>.<br>
            <span style="color:#6b7280; font-size:9.4px; display:block; margin-top:4px;">(Source: official docs &mdash; no version, URL, or uncertainty shown)</span>
          </div>
        </div>
        <div class="diag-box">
          <strong>Diagnosis (M2/M8 &rarr; M7/M9):</strong> Blocked official SPA page is hidden; unverified prior extrapolation (<code>--enable-fusion</code>) blends seamlessly with official steps.
        </div>
      </div>
    </div>
  </div>

  <div class="panel">
    <div class="panel-head">
      <span class="badge after">After</span>
      <span class="panel-title after">Transparent Handoff, Env Card &amp; Provenance</span>
    </div>
    <div class="browser">
      <div class="bbar">
        <span class="dots"><i></i><i></i><i></i></span>
        <span class="url">Coding Agent &mdash; Evidence-Aware UI (Illustrative)</span>
      </div>
      <div class="bbody">
        <div>
          <div class="env-strip">
            <span>Env: Accelerator-A2 &middot; SDK 8.0 &middot; Framework 2.x</span>
            <span class="env-edit">Session Card</span>
          </div>
          <div class="trace-bar">
            <span class="tr-ok">&#10003; Official hit</span>&rarr;
            <span class="tr-warn">&#9888; SPA blocked</span>&rarr;
            <span class="tr-alt">&#8635; Repo fallback</span>
            <span style="margin-left:auto; font-size:8.8px; color:#64748b;">Replay &#9662;</span>
          </div>
          <div class="handoff-box">
            <span><strong>Portal blocked (no-JS):</strong> <code>docs.example-sdk.org/op-dev</code></span>
            <span class="handoff-btn">Open / Paste &#8599;</span>
          </div>
          <div class="grounded-list">
            <div class="g-row">
              <span>1. Scaffold &amp; build via <code>opgen</code> + <code>build.sh</code></span>
              <span class="chip off">Official Repo &middot; v8.0 &#9662;</span>
            </div>
            <div class="g-row extrap">
              <span>2. Tuning flag <code>--enable-fusion</code> (cross-ecosystem guess)</span>
              <span class="chip m7">&#9888; Prior (M7) &middot; Verify</span>
            </div>
            <div class="g-row abstain">
              <span>3. Exact SoC arch flag not found in fetched pages</span>
              <span class="chip gap">Unverified &middot; Run smi</span>
            </div>
          </div>
        </div>
        <div class="foot-action">
          <span>Click any chip &rarr; verbatim excerpt &rarr; source URL</span>
          <span class="act-link">Attach local error log &rarr;</span>
        </div>
      </div>
    </div>
  </div>
</div>
</body></html>
"""

SPECS = [
    ("fig6_spa_parity_design", FIG6_HTML),
    ("fig7_workflow_recipe_design", FIG7_HTML),
    ("fig8_agent_interaction_design", FIG8_AGENT_HTML),
]

for name, html in SPECS:
    html_path = TMP_DIR / f"{name}.html"
    pdf_path = FIG_DIR / f"{name}.pdf"
    png_path = PREV_DIR / f"{name}.png"
    html_path.write_text(html, encoding="utf-8")

    # Render tight vector PDF
    subprocess.run([
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        f"file://{html_path}",
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Render crisp 2x PNG preview for visual QA & CN HTML
    subprocess.run([
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--hide-scrollbars",
        "--force-device-scale-factor=2",
        "--window-size=960,350",
        f"--screenshot={png_path}",
        f"file://{html_path}",
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print(f"Generated {pdf_path.name} ({pdf_path.stat().st_size} bytes) & {png_path.name} ({png_path.stat().st_size} bytes)")
