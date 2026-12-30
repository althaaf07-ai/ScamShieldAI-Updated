"""Presentation helpers for ScamShield AI.

This module contains UI only. URL/message detection remains in the existing
src/ modules. The Three.js scene receives only a fixed verdict token; scanned
URLs and other user-provided content are never interpolated into its HTML.
"""

from __future__ import annotations

import streamlit as st


_CSS = r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {
  color-scheme: dark;
  --ss-bg: #07142B;
  --ss-surface: #0F2142;
  --ss-surface-2: #13294F;
  --ss-cyan: #35D6ED;
  --ss-text: #EAF2FF;
  --ss-muted: #A9BBD7;
  --ss-safe: #3DDC97;
  --ss-warn: #FFB547;
  --ss-danger: #FF5A6E;
  --ss-border: rgba(151, 190, 232, .15);
}

html { scroll-behavior: smooth; }
.stApp {
  background:
    radial-gradient(ellipse at 13% 4%, rgba(53,214,237,.11), transparent 32%),
    radial-gradient(ellipse at 91% 18%, rgba(54,105,210,.13), transparent 30%),
    var(--ss-bg);
  color: var(--ss-text);
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}
[data-testid="stAppViewContainer"] > .main .block-container {
  max-width: 1420px;
  padding-top: 1.05rem;
  padding-bottom: 3rem;
}
[data-testid="stHeader"] { background: rgba(7,20,43,.82); }
h1, h2, h3, h4, .ss-heading {
  color: var(--ss-text) !important;
  font-family: "Space Grotesk", Inter, sans-serif !important;
  letter-spacing: -.035em;
}
p, label, [data-testid="stMarkdownContainer"] { color: #D3E0F4; }
[data-testid="stCaptionContainer"] { color: var(--ss-muted) !important; }

/* Compact branded navbar */
.ss-nav {
  display:flex; align-items:center; justify-content:space-between; gap:1rem;
  padding:.72rem 0 1rem; margin-bottom:.65rem;
  border-bottom:1px solid var(--ss-border);
}
.ss-brand { display:flex; align-items:center; gap:.68rem; color:var(--ss-text); text-decoration:none; }
.ss-brand-mark {
  display:grid; place-items:center; width:36px; height:36px; border-radius:12px;
  color:#06152C; background:linear-gradient(145deg,#72F0FA,#35D6ED 58%,#21AFCB);
  box-shadow:0 0 24px rgba(53,214,237,.22);
}
.ss-brand-name { font:700 1.05rem "Space Grotesk",sans-serif; letter-spacing:-.035em; }
.ss-brand-name span { color:var(--ss-cyan); }
.ss-nav-links { display:flex; gap:1.3rem; flex-wrap:wrap; justify-content:flex-end; }
.ss-nav-links a { color:#AFC2DE; text-decoration:none; font-size:.82rem; font-weight:600; transition:color .18s ease; }
.ss-nav-links a:hover { color:var(--ss-cyan); }

/* Hero */
.ss-kicker {
  color:var(--ss-cyan); font-size:.69rem; font-weight:800; letter-spacing:.19em;
  text-transform:uppercase; margin-bottom:.75rem;
}
.ss-title {
  color:var(--ss-text) !important; font:700 clamp(2.25rem,5vw,4.2rem)/1.02 "Space Grotesk",sans-serif !important;
  letter-spacing:-.065em !important; margin:0 0 .95rem 0;
}
.ss-title .accent { color:var(--ss-cyan); }
.ss-lede { color:#B6C7E0; font-size:1.02rem; line-height:1.72; max-width:570px; margin:0 0 1.25rem; }
.ss-eyebrow { color:#8FA6C7; font-size:.72rem; font-weight:700; letter-spacing:.12em; text-transform:uppercase; }
.ss-proofline { display:flex; flex-wrap:wrap; gap:.6rem; margin-top:1.1rem; }
.ss-pill {
  display:inline-flex; align-items:center; gap:.42rem; padding:.36rem .65rem;
  border-radius:999px; border:1px solid var(--ss-border); background:rgba(15,33,66,.58);
  color:#BDD0EA; font-size:.68rem; font-weight:700;
}
.ss-dot { width:7px; height:7px; border-radius:99px; display:inline-block; background:var(--ss-safe); box-shadow:0 0 10px rgba(61,220,151,.55); }

/* Scanner glass panel ONLY */
.ss-scanner-panel {
  padding:1.05rem 1.1rem 1.1rem; border-radius:18px;
  border:1px solid rgba(128,210,235,.24);
  background:linear-gradient(145deg,rgba(22,49,87,.70),rgba(10,30,60,.75));
  box-shadow:0 18px 48px rgba(0,0,0,.2), inset 0 1px rgba(255,255,255,.055);
  backdrop-filter:blur(16px); -webkit-backdrop-filter:blur(16px);
}
.ss-panel-label { color:#B9CCE6; font-size:.77rem; font-weight:700; letter-spacing:.08em; text-transform:uppercase; margin-bottom:.48rem; }

/* Workspace navigation */
div[role="radiogroup"] { gap:.42rem; }
div[role="radiogroup"] label {
  background:#0D2040; border:1px solid rgba(151,190,232,.16); border-radius:999px;
  padding:.42rem .9rem; color:#BBD0EB !important; font-weight:700 !important;
}
div[role="radiogroup"] label:has(input:checked) {
  background:rgba(53,214,237,.13); border-color:rgba(53,214,237,.62);
  box-shadow:0 0 18px rgba(53,214,237,.08);
}

/* Solid surfaces by default; glass is reserved for the scanner form. */
[data-testid="stVerticalBlockBorderWrapper"] {
  background:linear-gradient(145deg,#10264A,#0B1D3A 85%);
  border:1px solid var(--ss-border) !important;
  border-radius:16px !important;
}
[data-testid="stForm"] {
  background:linear-gradient(145deg,rgba(22,49,87,.72),rgba(10,30,60,.78));
  border:1px solid rgba(128,210,235,.24) !important;
  border-radius:18px !important;
  padding:1rem 1.05rem 1.05rem !important;
  box-shadow:0 18px 48px rgba(0,0,0,.2), inset 0 1px rgba(255,255,255,.055);
  backdrop-filter:blur(16px); -webkit-backdrop-filter:blur(16px);
}

/* Inputs */
.stTextInput input, .stTextArea textarea {
  background:#091A35 !important; color:var(--ss-text) !important;
  border:1px solid rgba(130,177,221,.27) !important; border-radius:11px !important;
  min-height:2.85rem; caret-color:var(--ss-cyan);
}
.stTextInput input:focus, .stTextArea textarea:focus {
  border-color:var(--ss-cyan) !important; box-shadow:0 0 0 1px rgba(53,214,237,.17) !important;
}
.stTextInput input::placeholder, .stTextArea textarea::placeholder { color:#7187A8 !important; }

/* Buttons */
.stButton > button, .stFormSubmitButton > button {
  border:1px solid #65E8F5 !important; border-radius:11px !important;
  background:linear-gradient(105deg,#26BFD8,#35D6ED 65%,#6CE8F2) !important;
  color:#05213A !important; font-weight:800 !important; min-height:2.8rem;
  box-shadow:0 8px 22px rgba(53,214,237,.13); transition:transform .18s ease,filter .18s ease,box-shadow .18s ease;
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
  color:#03182D !important; filter:brightness(1.06); transform:translateY(-1px);
  box-shadow:0 11px 28px rgba(53,214,237,.22);
}
.stDownloadButton > button {
  background:#10274B !important; color:var(--ss-cyan) !important;
  border:1px solid rgba(53,214,237,.38) !important; border-radius:10px !important; font-weight:700 !important;
}

/* Results and non-glass cards */
.ss-section-kicker { color:var(--ss-cyan); font-size:.68rem; font-weight:800; letter-spacing:.17em; text-transform:uppercase; }
.ss-section-title { color:var(--ss-text); font:700 clamp(1.5rem,3vw,2.15rem) "Space Grotesk",sans-serif; letter-spacing:-.045em; margin:.2rem 0 .55rem; }
.ss-section-copy { color:#AFC1DC; line-height:1.65; margin-bottom:1.05rem; }
.ss-card {
  height:100%; padding:1.1rem; border:1px solid var(--ss-border); border-radius:16px;
  background:linear-gradient(145deg,#10264A,#0B1D3A 85%);
}
.ss-card h3 { margin:.55rem 0 .4rem; font:700 1.02rem "Space Grotesk",sans-serif; color:var(--ss-text); }
.ss-card p { margin:0; color:#AFC1DC; font-size:.88rem; line-height:1.6; }
.ss-icon-box { display:grid; place-items:center; height:42px; width:42px; border-radius:13px; background:rgba(53,214,237,.10); border:1px solid rgba(53,214,237,.22); color:var(--ss-cyan); }
.ss-result {
  padding:1.15rem; border:1px solid var(--ss-border); border-radius:16px;
  background:linear-gradient(140deg,#10264A,#0B1D3A);
}
.ss-result-label { color:#9FB5D3; font-size:.7rem; font-weight:800; letter-spacing:.13em; text-transform:uppercase; }
.ss-result-title { color:var(--ss-text); font:700 1.35rem "Space Grotesk",sans-serif; margin:.18rem 0 .4rem; }
.ss-reason { padding:.58rem .7rem; border-left:2px solid rgba(53,214,237,.65); background:rgba(53,214,237,.055); border-radius:0 8px 8px 0; margin:.42rem 0; color:#D2E1F4; font-size:.88rem; }

/* Streamlit native metric cards */
div[data-testid="stMetric"] {
  background:linear-gradient(145deg,#10264A,#0B1D3A); border:1px solid var(--ss-border);
  border-radius:13px; padding:15px; box-shadow:0 7px 20px rgba(0,0,0,.12);
}
div[data-testid="stMetricLabel"] { color:#AFC1DC !important; }
div[data-testid="stMetricValue"] { color:var(--ss-cyan) !important; font-family:"Space Grotesk",sans-serif; font-weight:700; }

/* Alerts, tables, sidebar */
div[data-testid="stAlert"] { border-radius:12px; }
div[data-testid="stDataFrame"] { border:1px solid var(--ss-border); border-radius:12px; overflow:hidden; }
hr { border-color:rgba(151,190,232,.16) !important; }
section[data-testid="stSidebar"] { background:#081A35; border-right:1px solid var(--ss-border); }
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:#B6C7E0; }
footer, #MainMenu { visibility:hidden; }

.ss-footer { border-top:1px solid var(--ss-border); margin-top:2.5rem; padding:1.45rem .2rem .5rem; text-align:center; }
.ss-footer strong { font:700 1rem "Space Grotesk",sans-serif; color:var(--ss-text); }
.ss-footer p { color:#8198B9; font-size:.78rem; margin:.4rem 0 0; }

@media (max-width: 760px) {
  [data-testid="stAppViewContainer"] > .main .block-container { padding-left:1rem; padding-right:1rem; }
  .ss-nav { align-items:flex-start; flex-direction:column; }
  .ss-nav-links { justify-content:flex-start; gap:.9rem; }
  .ss-title { font-size:2.4rem !important; }
  .ss-scanner-panel { padding:.8rem; }
}
@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior:auto; }
  *, *::before, *::after { animation-duration:.01ms !important; animation-iteration-count:1 !important; transition-duration:.01ms !important; }
}
</style>
"""


def load_styles() -> None:
    """Inject the site theme and layout styles as a stylesheet."""
    # Streamlit 1.68 supports st.html for standalone CSS/HTML.
    # Using st.markdown here can cause the <style> block to appear as text
    # in some renderer paths, instead of applying the stylesheet.
    st.html(_CSS)


def render_top_nav() -> None:
    """Render the top navigation with in-page anchors."""
    st.markdown(
        """
        <nav class="ss-nav" aria-label="Main navigation">
          <a class="ss-brand" href="#top" aria-label="ScamShield AI home">
            <span class="ss-brand-mark" aria-hidden="true">
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M12 2.8 20 6v5.7c0 4.8-3.1 8.2-8 9.8-4.9-1.6-8-5-8-9.8V6l8-3.2Z" stroke="#062039" stroke-width="1.8" stroke-linejoin="round"/>
                <path d="m8.2 12.1 2.4 2.4 5.2-5.3" stroke="#062039" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </span>
            <span class="ss-brand-name">ScamShield <span>AI</span></span>
          </a>
          <div class="ss-nav-links">
            <a href="#scanner">Scanner</a>
            <a href="#how-it-works">How it works</a>
            <a href="#safety-tips">Safety tips</a>
          </div>
        </nav>
        <div id="top"></div>
        """,
        unsafe_allow_html=True,
    )


def render_globe_scene(verdict: str = "idle", scanning: bool = False, height: int = 430) -> None:
    """Render a Three.js globe/shield scene inside a sandboxed Streamlit iframe.

    `verdict` is restricted to a fixed set of tokens. No user URL or user text is
    interpolated into the iframe HTML. If Three.js/WebGL cannot load, a static
    inline SVG illustration remains visible as a fallback.
    """
    allowed = {"idle", "safe", "warning", "danger"}
    safe_verdict = verdict if verdict in allowed else "idle"
    scan_flag = "true" if scanning else "false"
    html = _globe_document(safe_verdict, scan_flag)
    st.iframe(
        html,
        width="stretch",
        height=height,
        tab_index=-1,
        alt="Wireframe globe with a shield and orbiting network nodes",
    )


def _globe_document(verdict: str, scanning_js: str) -> str:
    """Build trusted static HTML for the 3D scanner visual."""
    colors = {
        "idle": {"main": "#35D6ED", "glow": "#35D6ED", "label": "READY TO SCAN"},
        "safe": {"main": "#3DDC97", "glow": "#3DDC97", "label": "NO THREATS DETECTED"},
        "warning": {"main": "#FFB547", "glow": "#FFB547", "label": "REVIEW THIS LINK"},
        "danger": {"main": "#FF5A6E", "glow": "#FF5A6E", "label": "HIGH RISK SIGNALS"},
    }
    palette = colors[verdict]
    main = palette["main"]
    glow = palette["glow"]
    label = palette["label"]
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<style>
  *{{box-sizing:border-box}} html,body{{margin:0;width:100%;height:100%;overflow:hidden;background:transparent}}
  body{{font-family:Inter,ui-sans-serif,system-ui,sans-serif;color:#EAF2FF}}
  .stage{{position:relative;width:100%;height:100%;min-height:340px;display:grid;place-items:center;overflow:hidden;
    background:radial-gradient(ellipse at 50% 48%,rgba(24,72,112,.35),rgba(7,20,43,0) 66%)}}
  #scene{{position:absolute;inset:0;width:100%;height:100%;z-index:2}}
  #scene canvas{{display:block;width:100%;height:100%}}
  .fallback{{position:absolute;inset:0;display:grid;place-items:center;z-index:1}}
  .fallback svg{{width:min(94%,420px);height:auto;filter:drop-shadow(0 0 24px {glow}35)}}
  .orb-label{{position:absolute;bottom:14px;left:0;right:0;text-align:center;z-index:3;color:{main};
    font-size:10px;font-weight:800;letter-spacing:.2em;text-shadow:0 0 16px {glow}80}}
  .orb-label:before{{content:"";display:inline-block;width:6px;height:6px;border-radius:20px;background:{main};margin:0 8px 1px 0;box-shadow:0 0 10px {glow}}}
  @media(prefers-reduced-motion:reduce){{*{{animation:none!important;transition:none!important}}}}
</style>
</head>
<body>
<div class="stage" role="img" aria-label="Futuristic network globe protected by a shield">
  <div class="fallback" id="fallback">
    <svg viewBox="0 0 440 380" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <defs><radialGradient id="g" cx="0" cy="0" r="1" gradientTransform="matrix(0 164 -164 0 220 190)" gradientUnits="userSpaceOnUse"><stop stop-color="{main}" stop-opacity=".12"/><stop offset="1" stop-color="{main}" stop-opacity="0"/></radialGradient></defs>
      <circle cx="220" cy="182" r="155" fill="url(#g)"/>
      <circle cx="220" cy="182" r="133" stroke="{main}" stroke-opacity=".52" stroke-width="1.3"/>
      <ellipse cx="220" cy="182" rx="58" ry="133" stroke="{main}" stroke-opacity=".5"/>
      <ellipse cx="220" cy="182" rx="112" ry="133" stroke="{main}" stroke-opacity=".25"/>
      <path d="M89 182h262M108 120h224M108 244h224" stroke="{main}" stroke-opacity=".37"/>
      <ellipse cx="220" cy="182" rx="133" ry="48" stroke="{main}" stroke-opacity=".25"/>
      <path d="M220 49a133 133 0 0 1 0 266" stroke="{main}" stroke-opacity=".5" stroke-width="1.3"/>
      <circle cx="115" cy="93" r="5" fill="{main}"/><circle cx="341" cy="122" r="5" fill="{main}"/><circle cx="324" cy="274" r="5" fill="{main}"/><circle cx="78" cy="223" r="4" fill="{main}"/>
      <path d="m115 93 75 30 151-1M78 223l105 18 141 33" stroke="{main}" stroke-opacity=".55" stroke-dasharray="4 6"/>
      <path d="m220 111 42 17v34c0 38-17 63-42 78-25-15-42-40-42-78v-34l42-17Z" fill="#0C2A49" stroke="{main}" stroke-width="3"/>
      <path d="m200 161 14 14 28-31" stroke="{main}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="220" cy="182" r="164" stroke="{main}" stroke-opacity=".12" stroke-dasharray="2 8"/>
    </svg>
  </div>
  <div id="scene" aria-hidden="true"></div>
  <div class="orb-label">{label}</div>
</div>
<script type="module">
const VERDICT = "{verdict}";
const SCANNING = {scanning_js};
const COLOR = "{main}";
const CDN = "https://cdn.jsdelivr.net/npm/three@0.188.0/build/three.module.js";
const fallback = document.getElementById("fallback");
const host = document.getElementById("scene");
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

try {{
  const THREE = await import(CDN);
  const width = Math.max(host.clientWidth, 280);
  const height = Math.max(host.clientHeight, 320);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(34, width / height, 0.1, 100);
  camera.position.set(0, 0, 6.6);
  const renderer = new THREE.WebGLRenderer({{ alpha:true, antialias:true, powerPreference:"low-power" }});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
  renderer.setSize(width, height);
  host.appendChild(renderer.domElement);

  const root = new THREE.Group(); scene.add(root);
  const color = new THREE.Color(COLOR);
  const globeGeo = new THREE.SphereGeometry(1.43, 30, 22);
  const globe = new THREE.Mesh(globeGeo, new THREE.MeshBasicMaterial({{color, wireframe:true, transparent:true, opacity:.38}}));
  root.add(globe);
  const globeShell = new THREE.Mesh(new THREE.SphereGeometry(1.415, 28, 20), new THREE.MeshBasicMaterial({{color, transparent:true, opacity:.035, side:THREE.BackSide}}));
  root.add(globeShell);

  const orbitMat = new THREE.MeshBasicMaterial({{color, transparent:true, opacity:.35}});
  const orbitA = new THREE.Mesh(new THREE.TorusGeometry(1.8,.005,5,100), orbitMat);
  orbitA.rotation.set(.85,.25,.38); root.add(orbitA);
  const orbitB = new THREE.Mesh(new THREE.TorusGeometry(1.95,.004,5,100), orbitMat.clone());
  orbitB.material.opacity=.22; orbitB.rotation.set(1.18,-.48,.05); root.add(orbitB);

  // Central shield, placed in front of the globe.
  const shieldShape = new THREE.Shape();
  shieldShape.moveTo(0,1.02); shieldShape.quadraticCurveTo(.43,.86,.65,.73);
  shieldShape.lineTo(.58,.08); shieldShape.quadraticCurveTo(.44,-.62,0,-.91);
  shieldShape.quadraticCurveTo(-.44,-.62,-.58,.08); shieldShape.lineTo(-.65,.73);
  shieldShape.quadraticCurveTo(-.43,.86,0,1.02);
  const shieldGeo = new THREE.ExtrudeGeometry(shieldShape,{{depth:.055,bevelEnabled:false,curveSegments:10}});
  const shieldFill = new THREE.Mesh(shieldGeo,new THREE.MeshBasicMaterial({{color:0x0b2847,transparent:true,opacity:.9}}));
  shieldFill.position.set(0,-.03,1.12); root.add(shieldFill);
  const shieldEdges = new THREE.LineSegments(new THREE.EdgesGeometry(shieldGeo),new THREE.LineBasicMaterial({{color,transparent:true,opacity:.95}}));
  shieldEdges.position.copy(shieldFill.position); root.add(shieldEdges);
  const checkPoints = [new THREE.Vector3(-.3,.0,1.23),new THREE.Vector3(-.07,-.24,1.23),new THREE.Vector3(.34,.23,1.23)];
  const checkGeo = new THREE.BufferGeometry().setFromPoints(checkPoints);
  root.add(new THREE.Line(checkGeo,new THREE.LineBasicMaterial({{color,transparent:true,opacity:.95}})));

  // Orbiting network nodes connected by fine lines.
  const nodeGroup = new THREE.Group(); root.add(nodeGroup);
  const nodePositions = [[-1.45,.95,.15],[1.55,.75,.05],[1.45,-1.02,.15],[-1.5,-.7,-.05],[.15,1.66,-.15]];
  nodePositions.forEach((p,i)=>{{
    const node = new THREE.Mesh(new THREE.SphereGeometry(i===4?.055:.045,10,8),new THREE.MeshBasicMaterial({{color}}));
    node.position.set(...p); nodeGroup.add(node);
    const pts=[new THREE.Vector3(p[0],p[1],p[2]),new THREE.Vector3(p[0]*.58,p[1]*.58,p[2]*.58)];
    const line=new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts),new THREE.LineBasicMaterial({{color,transparent:true,opacity:.35}}));
    nodeGroup.add(line);
  }});

  // Sweeping scan ring. It glides across the globe while a scan is in progress.
  const sweep = new THREE.Mesh(new THREE.TorusGeometry(1.53,.022,6,100),new THREE.MeshBasicMaterial({{color,transparent:true,opacity:SCANNING?.9:.4}}));
  sweep.rotation.x=Math.PI/2; sweep.position.z=.18; root.add(sweep);

  const pointer={{x:0,y:0}};
  window.addEventListener("pointermove",(event)=>{{
    pointer.x=(event.clientX/window.innerWidth-.5)*.22;
    pointer.y=(event.clientY/window.innerHeight-.5)*.16;
  }},{{passive:true}});
  const start=performance.now();
  function render(now){{
    if (!reducedMotion){{
      const t=(now-start)*.00022;
      root.rotation.y += (pointer.x-root.rotation.y)*.025;
      root.rotation.x += (-pointer.y-root.rotation.x)*.025;
      globe.rotation.y=t*.55;
      nodeGroup.rotation.y=t*.45;
      orbitA.rotation.z=.38+Math.sin(t)*.08;
      orbitB.rotation.y=-.48+Math.cos(t*.7)*.08;
      const scanPulse=SCANNING && (now-start)<4200;
      sweep.rotation.z=scanPulse ? t*2.6 : t*.42;
      sweep.material.opacity=scanPulse ? .72+.22*Math.sin(t*5) : .25+.12*Math.sin(t*2);
    }}
    renderer.render(scene,camera);
    if (!reducedMotion) requestAnimationFrame(render);
  }}
  fallback.style.display="none";
  renderer.render(scene,camera);
  if (!reducedMotion) requestAnimationFrame(render);
  const resizeObserver=new ResizeObserver(()=>{{
    const w=Math.max(host.clientWidth,280), h=Math.max(host.clientHeight,320);
    camera.aspect=w/h; camera.updateProjectionMatrix(); renderer.setSize(w,h);
  }});
  resizeObserver.observe(host);
}} catch (error) {{
  // Leave the accessible SVG fallback visible if CDN/WebGL is unavailable.
  console.warn("Three.js unavailable; using static ScamShield illustration.", error);
  host.style.display="none";
  fallback.style.display="grid";
}}
</script>
</body>
</html>'''


def render_how_it_works() -> None:
    """Three concise stages reflecting the existing URL analyzer flow."""
    st.markdown('<div id="how-it-works"></div>', unsafe_allow_html=True)
    st.markdown('<div class="ss-section-kicker">THE PROCESS</div><div class="ss-section-title">How the scan works</div><div class="ss-section-copy">A quick, explainable check. The submitted link is analysed by the Python backend; it is not opened in your browser.</div>', unsafe_allow_html=True)
    cards = [
        ("01", "Parse the link", "The analyzer validates and reads the URL structure before evaluating its indicators."),
        ("02", "Check risk signals", "Rule-based checks review URL characteristics, domain status, suspicious terms and possible lookalike typos when available."),
        ("03", "Explain the result", "ScamShield returns a risk score, verdict and the indicators that contributed to the assessment."),
    ]
    cols = st.columns(3, gap="medium")
    for col, (num, title, body) in zip(cols, cards):
        with col:
            st.markdown(
                f'<div class="ss-card"><div class="ss-eyebrow">STEP {num}</div><h3>{title}</h3><p>{body}</p></div>',
                unsafe_allow_html=True,
            )


def render_scam_types() -> None:
    """Render static custom SVG cards for common scam patterns."""
    st.markdown('<div class="ss-section-kicker">PATTERNS TO NOTICE</div><div class="ss-section-title">Common link tricks</div><div class="ss-section-copy">These examples are educational patterns, not a claim that every link with these traits is malicious.</div>', unsafe_allow_html=True)
    items = [
        ("Lookalike domains", "A domain that swaps, adds or removes characters to resemble a familiar site.", '<path d="M4 8h10M4 12h7M4 16h10"/><circle cx="17" cy="15" r="4"/><path d="m20 18 2 2"/>'),
        ("Fake sign-in pages", "A message sends you to an unexpected page asking for a password or verification code.", '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3M12 14v3"/>'),
        ("Urgent-action messages", "A link claims an account, delivery or payment needs immediate attention.", '<path d="M12 3 2.8 20h18.4L12 3Z"/><path d="M12 9v5M12 17h.01"/>'),
        ("Unexpected rewards", "A surprise prize or refund is used to encourage a quick click.", '<path d="M4 10h16v11H4zM2.5 7h19v3h-19zM12 7v14"/><path d="M12 7H8.5a2 2 0 1 1 2-2c0 1.2 1.5 2 1.5 2Zm0 0h3.5a2 2 0 1 0-2-2c0 1.2-1.5 2-1.5 2Z"/>'),
    ]
    cols = st.columns(4, gap="medium")
    for col, (title, body, icon_path) in zip(cols, items):
        with col:
            st.markdown(
                f'''<div class="ss-card">
                  <div class="ss-icon-box"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#35D6ED" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{icon_path}</svg></div>
                  <h3>{title}</h3><p>{body}</p>
                </div>''',
                unsafe_allow_html=True,
            )


def render_safety_tips() -> None:
    """Render practical safety tips."""
    st.markdown('<div id="safety-tips"></div>', unsafe_allow_html=True)
    st.markdown('<div class="ss-section-kicker">STAY IN CONTROL</div><div class="ss-section-title">A few smart link habits</div>', unsafe_allow_html=True)
    tips = [
        "Check the domain spelling carefully before signing in.",
        "For account issues, open the official app or type the known website address yourself.",
        "Never share passwords, one-time codes or payment details through an unexpected link.",
    ]
    for tip in tips:
        st.markdown(f'<div class="ss-reason">✓ &nbsp;{tip}</div>', unsafe_allow_html=True)


def render_footer() -> None:
    st.markdown(
        '''<footer class="ss-footer"><strong>ScamShield <span style="color:#35D6ED">AI</span></strong>
        <p>Clearer signals. Safer decisions. Automated checks are an aid, not a guarantee.</p></footer>''',
        unsafe_allow_html=True,
    )
