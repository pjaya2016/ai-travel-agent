from starlette.requests import Request
from starlette.responses import HTMLResponse


async def overview(request: Request) -> HTMLResponse:
    return HTMLResponse("""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Travel MCP Server</title>
  <style>
    :root {
      --bg-gradient: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%);
      --card-bg: rgba(30, 41, 59, 0.75);
      --border-color: rgba(148, 163, 184, 0.15);
      --text-main: #f8fafc;
      --text-muted: #94a3b8;
      --accent: #38bdf8;
      --accent-glow: rgba(56, 189, 248, 0.25);
      --warning-bg: rgba(245, 158, 11, 0.12);
      --warning-border: rgba(245, 158, 11, 0.35);
      --warning-text: #fbbf24;
      --code-bg: rgba(15, 23, 42, 0.8);
      --bg: #0b1120;
      --surface-alt: #1a2642;
      --border: var(--border-color);
      --text: var(--text-main);
      --muted: var(--text-muted);
      --ok: #34d399;
      --deny: #fb7185;
      --lock-text: #fcd34d;
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      background: var(--bg-gradient);
      color: var(--text-main);
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 2rem 1rem;
      line-height: 1.6;
    }

    .container {
      max-width: 1080px;
      width: 100%;
      background: var(--card-bg);
      backdrop-filter: blur(12px);
      -webkit-backdrop-filter: blur(12px);
      border: 1px solid var(--border-color);
      border-radius: 16px;
      padding: 2.5rem;
      box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
    }

    .header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 1rem;
      margin-bottom: 1rem;
    }

    h1 {
      font-size: 1.85rem;
      font-weight: 700;
      letter-spacing: -0.02em;
      background: linear-gradient(90deg, #ffffff, #38bdf8);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }

    .status-badge {
      display: inline-flex;
      align-items: center;
      gap: 0.45rem;
      font-size: 0.78rem;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      padding: 0.35rem 0.75rem;
      border-radius: 9999px;
      background: var(--warning-bg);
      border: 1px solid var(--warning-border);
      color: var(--warning-text);
    }

    .subtitle {
      color: var(--text-muted);
      font-size: 1.05rem;
      margin-bottom: 1.75rem;
    }

    .auth-banner {
      display: flex;
      align-items: flex-start;
      gap: 0.85rem;
      background: rgba(15, 23, 42, 0.6);
      border-left: 4px solid var(--warning-text);
      border-top: 1px solid var(--border-color);
      border-right: 1px solid var(--border-color);
      border-bottom: 1px solid var(--border-color);
      border-radius: 8px;
      padding: 1rem 1.25rem;
      margin-bottom: 2rem;
    }

    .auth-banner svg {
      flex-shrink: 0;
      color: var(--warning-text);
      margin-top: 0.15rem;
    }

    .auth-banner p {
      font-size: 0.92rem;
      color: #e2e8f0;
    }

    .auth-banner strong {
      color: #ffffff;
    }

    .section-title {
      font-size: 0.85rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--text-muted);
      font-weight: 600;
      margin-bottom: 0.85rem;
    }

    .tools-grid {
      display: grid;
      gap: 0.85rem;
      margin-bottom: 2rem;
    }

    .tool-card {
      background: rgba(15, 23, 42, 0.45);
      border: 1px solid var(--border-color);
      border-radius: 10px;
      padding: 1rem 1.25rem;
      transition: transform 0.2s ease, border-color 0.2s ease;
    }

    .tool-card:hover {
      transform: translateY(-2px);
      border-color: rgba(56, 189, 248, 0.4);
    }

    .tool-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 0.35rem;
    }

    code {
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 0.9rem;
      background: var(--code-bg);
      color: var(--accent);
      padding: 0.2rem 0.5rem;
      border-radius: 6px;
      border: 1px solid rgba(56, 189, 248, 0.2);
    }

    .tag {
      font-size: 0.72rem;
      color: var(--text-muted);
      background: rgba(255, 255, 255, 0.05);
      padding: 0.15rem 0.5rem;
      border-radius: 4px;
    }

    .tool-desc {
      font-size: 0.92rem;
      color: var(--text-muted);
    }

    .endpoint-box {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 0.75rem;
      background: rgba(56, 189, 248, 0.08);
      border: 1px solid var(--accent-glow);
      border-radius: 10px;
      padding: 1rem 1.25rem;
      margin-bottom: 1.75rem;
    }

    .endpoint-box span {
      font-size: 0.95rem;
      font-weight: 500;
    }

    .disclaimer {
      font-size: 0.82rem;
      color: var(--text-muted);
      border-top: 1px solid var(--border-color);
      padding-top: 1.25rem;
    }

    .architecture {
      margin: 0 0 2rem;
    }

    .architecture h2, .flow h2 {
      font-size: 1.25rem;
      margin-bottom: 0.75rem;
    }

    .architecture p {
      color: var(--text-muted);
      margin-bottom: 0.75rem;
    }

    .architecture ul {
      color: var(--text-muted);
      padding-left: 1.25rem;
    }

    .architecture li {
      margin-bottom: 0.45rem;
    }

    /* ---------- 3D flow ---------- */
    .flow {
      margin-bottom: 2rem;
    }

    .flow-bar {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 0.75rem;
      margin-bottom: 0.75rem;
    }

    .group {
      display: flex;
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 3px;
    }

    .flow button {
      font: inherit;
      font-size: 0.88rem;
      line-height: 1.2;
      color: var(--muted);
      background: none;
      border: 0;
      border-radius: 7px;
      padding: 0.6rem 0.85rem;
      cursor: pointer;
      white-space: nowrap;
    }

    .flow button:hover {
      color: var(--text);
    }

    .flow button:focus-visible,
    .flow summary:focus-visible {
      outline: 2px solid var(--accent);
      outline-offset: 2px;
    }

    .flow .group button[aria-pressed="true"] {
      background: var(--surface-alt);
      color: var(--text);
    }

    .stage {
      position: relative;
      height: 540px;
      overflow: hidden;
      background: radial-gradient(ellipse at 50% 40%, #14213f 0%, var(--bg) 72%);
      border: 1px solid var(--border);
      border-radius: 12px 12px 0 0;
    }

    .stage canvas {
      position: absolute;
      inset: 0;
      display: block;
    }

    .labels {
      position: absolute;
      inset: 0;
      pointer-events: none;
    }

    .labels > div {
      position: absolute;
      left: 0;
      top: 0;
      white-space: nowrap;
      text-align: center;
      will-change: transform;
    }

    .node-label {
      font-size: 13px;
      font-weight: 600;
      line-height: 1.25;
      text-shadow: 0 0 6px var(--bg), 0 0 3px var(--bg);
    }

    .node-label small {
      display: block;
      font-size: 11.5px;
      font-weight: 400;
      color: var(--muted);
    }

    .server-label {
      font-size: 12px;
      color: var(--accent);
    }

    .msg-label {
      font-size: 12px;
      line-height: 16px;
      padding: 0 5px;
      border-radius: 4px;
      background: #0f1930;
      color: #cbd5e1;
    }

    .msg-label.now {
      color: var(--text);
      font-weight: 600;
    }

    .fallback {
      position: absolute;
      inset: 0;
      display: grid;
      place-items: center;
      padding: 2rem;
      text-align: center;
      color: var(--muted);
    }

    .caption {
      display: grid;
      grid-template-columns: 1fr auto;
      align-items: center;
      gap: 0.5rem 1.25rem;
      background: var(--surface-alt);
      border: 1px solid var(--border);
      border-top: 0;
      border-radius: 0 0 12px 12px;
      padding: 0.9rem 1.1rem;
    }

    .caption-text {
      min-height: 3.3em;
    }

    .caption-text strong {
      display: block;
    }

    .caption-text span {
      color: #cbd5e1;
      font-size: 0.92rem;
    }

    .controls {
      display: flex;
      align-items: center;
      gap: 0.25rem;
    }

    .flow .controls button {
      border: 1px solid var(--border);
      color: var(--text);
    }

    .flow .controls #play {
      min-width: 4.6rem;
      background: var(--accent);
      border-color: var(--accent);
      color: #082f49;
      font-weight: 600;
    }

    .key {
      display: flex;
      flex-wrap: wrap;
      gap: 0.3rem 1.2rem;
      margin: 0.75rem 0 0.5rem;
      font-size: 0.83rem;
      color: var(--muted);
    }

    .key i {
      display: inline-block;
      width: 0.6rem;
      height: 0.6rem;
      border-radius: 50%;
      margin-right: 0.4rem;
    }

    .flow summary {
      cursor: pointer;
      font-size: 0.88rem;
      color: var(--muted);
    }

    .flow ol {
      margin: 0.6rem 0 0 1.6rem;
      font-size: 0.92rem;
      color: #cbd5e1;
    }

    .flow ol li[aria-current] {
      color: var(--text);
      font-weight: 600;
    }

    @media (max-width: 640px) {
      .container { padding: 1.25rem 1rem; }
      .stage {
        height: 580px;
      }

      .flow button {
        padding: 0.7rem 0.6rem;
      }

      .group {
        width: 100%;
      }

      .group button {
        flex: 1;
      }

      .caption {
        grid-template-columns: 1fr;
      }

      .caption-text {
        min-height: 6.2em;
      }

      .node-label,
      .node-label small {
        font-size: 11.5px;
      }

      .labels.seq .node-label small {
        display: none;
      }
    }
  </style>
</head>
<body>
  <main class="container">
    <div class="header">
      <h1>Travel MCP Server</h1>
      <span class="status-badge">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect><path d="M7 11V7a5 5 0 0 1 10 0v4"></path></svg>
        Auth0 Protected
      </span>
    </div>

    <p class="subtitle">
      Model Context Protocol interface enabling AI agents to search flight offers and hotel rates.
    </p>

    <div class="auth-banner">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path></svg>
      <p>
        <strong>Authentication Required:</strong> Clients must include a valid Auth0 <strong>JWT Bearer token</strong> in the <code>Authorization</code> header to access <code>/mcp</code>. This overview and OAuth metadata are public.
      </p>
    </div>

    <section class="flow" aria-labelledby="flow-title">
      <h2 id="flow-title">How a Request Flows</h2>

      <div class="flow-bar">
        <div class="group" role="group" aria-label="View">
          <button type="button" data-view="arch" aria-pressed="true">Architecture</button>
          <button type="button" data-view="seq" aria-pressed="false">Sequence</button>
        </div>
        <div class="group" role="group" aria-label="Scenario">
          <button type="button" data-scenario="flight" aria-pressed="true">Flights</button>
          <button type="button" data-scenario="hotel" aria-pressed="false">Hotels</button>
          <button type="button" data-scenario="deny" aria-pressed="false">Missing token</button>
        </div>
      </div>

      <div class="stage" id="stage">
        <div class="labels" id="labels" aria-hidden="true"></div>
        <p class="fallback" id="fallback">Loading the 3D diagram&hellip;</p>
      </div>

      <div class="caption">
        <p class="caption-text"><strong id="cap-title"></strong><span id="cap-text"></span></p>
        <div class="controls">
          <button type="button" id="prev">Back</button>
          <button type="button" id="play">Pause</button>
          <button type="button" id="next">Next</button>
        </div>
      </div>

      <div class="key">
        <span><i style="background:var(--accent)"></i>Request</span>
        <span><i style="background:var(--ok)"></i>Response</span>
        <span><i style="background:var(--lock-text)"></i>Sign-in and token</span>
        <span><i style="background:var(--deny)"></i>Rejected</span>
      </div>

      <details id="steps">
        <summary>All steps as text</summary>
        <ol id="step-list"></ol>
      </details>
      <noscript>
        <style>.flow-bar, .stage, .caption, .key, #steps { display: none; }</style>
        <p>A traveller asks an AI client, which obtains an Auth0 token and calls the MCP server.
        The server validates the token and search inputs, requests flight offers from Duffel or
        hotel rates from LiteAPI, then returns summarized results to the client.</p>
      </noscript>
    </section>

    <section class="architecture" aria-labelledby="architecture-title">
      <h2 id="architecture-title">How it is built</h2>
      <p>
        An external AI client uses Model Context Protocol (MCP) to call the travel server.
        The AI model is provided by the client or its service, not this server.
      </p>
      <ul>
        <li><strong>Server:</strong> Python, FastMCP and Starlette expose the tools and the <code>plan_trip</code> prompt over HTTP.</li>
        <li><strong>Security:</strong> Auth0 issues tokens; PyJWT checks their RS256 signature, issuer, audience and expiration before MCP requests reach a tool.</li>
        <li><strong>Validation:</strong> Pydantic checks tool inputs; hotel searches also check date and stay limits.</li>
        <li><strong>Travel data:</strong> HTTPX sends asynchronous requests to Duffel for flights and LiteAPI for hotels. The server summarizes and sorts the results.</li>
        <li><strong>Configuration and tests:</strong> python-dotenv loads settings, and Python's unittest exercises the server and provider clients.</li>
      </ul>
    </section>

    <div class="section-title">Available Capabilities</div>
    <div class="tools-grid">
      <div class="tool-card">
        <div class="tool-header">
          <code>search_flights</code>
          <span class="tag">Tool</span>
        </div>
        <p class="tool-desc">Search live sandbox flight offers by departure/arrival route and travel dates.</p>
      </div>

      <div class="tool-card">
        <div class="tool-header">
          <code>search_hotels</code>
          <span class="tag">Tool</span>
        </div>
        <p class="tool-desc">Search available hotel rates and properties by destination city and check-in/out dates.</p>
      </div>

      <div class="tool-card">
        <div class="tool-header">
          <code>plan_trip</code>
          <span class="tag">Prompt</span>
        </div>
        <p class="tool-desc">Guided itinerary planning prompt that orchestrates flight and hotel searches together.</p>
      </div>
    </div>

    <div class="endpoint-box">
      <span>Connect your MCP client via Streamable HTTP / SSE:</span>
      <code>POST /mcp</code>
    </div>

    <p class="disclaimer">
      <strong>Sandbox Notice:</strong> Providers use test or sandbox credentials. This server only searches offers and does not book trips. Prices and availability can change; verify all conditions directly with the provider before booking.
    </p>
  </main>
  <script type="module">
    const THREE_URL = "https://cdn.jsdelivr.net/npm/three@0.187.0/build/three.module.js";

    /* ---------- Content: edit the flow here ---------- */
    // Each step: [from, to, kind, short label, title, explanation]. from === to means work inside one node.
    function searchSteps(tool, toolName, provider, providerName, ask, offers) {
      return [
        ["user", "client", "req", ask, "The user asks", "A traveller asks their AI client in plain language."],
        ["client", "auth0", "auth", "Sign in", "The client signs in", "The client goes to Auth0 to get access to this server."],
        ["auth0", "client", "auth", "JWT", "Auth0 issues a JWT", "The client receives a signed token to send with its MCP requests."],
        ["client", "gate", "req", "POST /mcp + Bearer JWT", "The client calls the server", "The tool call goes to /mcp with the token in the Authorization header."],
        ["gate", tool, "auth", "Token valid", "The token is checked", "The server validates the JWT first. Only then does the call reach " + toolName + "."],
        [tool, tool, "req", "Validate input", "The tool checks the input", "Pydantic validates the search details before any provider is contacted."],
        [tool, provider, "req", "Search", "The tool queries " + providerName, "An asynchronous HTTPX request goes out using test or sandbox credentials."],
        [provider, tool, "res", offers, providerName + " returns " + offers.toLowerCase(), "The raw provider results come back to the tool."],
        [tool, "client", "res", "Summary, sorted by price", "The server returns a summary", "The client receives summarized offers sorted by price. Nothing is booked."],
        ["client", "user", "res", "Answer", "The user gets an answer", "The AI client turns the offers into a reply."]
      ];
    }

    const SCENARIOS = {
      flight: {
        lanes: ["user", "client", "auth0", "gate", "flight", "duffel"],
        steps: searchSteps("flight", "search_flights", "duffel", "Duffel", "Find a flight", "Offers")
      },
      hotel: {
        lanes: ["user", "client", "auth0", "gate", "hotel", "liteapi"],
        steps: searchSteps("hotel", "search_hotels", "liteapi", "LiteAPI", "Find a hotel", "Rates")
      },
      deny: {
        lanes: ["user", "client", "auth0", "gate", "flight", "duffel"],
        steps: [
          ["user", "client", "req", "Find a flight", "The user asks", "Same question as before, but this client has not signed in."],
          ["client", "gate", "req", "POST /mcp, no token", "The client calls without a token", "The request reaches /mcp with no Bearer JWT in the Authorization header."],
          ["gate", "client", "deny", "401 Unauthorized", "The server rejects it", "The request stops at the token check. No tool runs and no provider is contacted."]
        ]
      }
    };

    // at: [along the flow, across the flow] in the architecture view
    const NODES = {
      user:    { label: "User",           sub: "",           at: [-7.6, 0],    color: 0xe2e8f0 },
      client:  { label: "AI client",      sub: "speaks MCP", at: [-4.4, 0],    color: 0x38bdf8 },
      auth0:   { label: "Auth0",          sub: "issues JWTs", at: [-4.4, -5], color: 0xf59e0b },
      gate:    { label: "JWT check",      sub: "every call", at: [-0.8, 0],    color: 0xfcd34d },
      flight:  { label: "search_flights", short: "Flights", sub: "tool", at: [2.6, -2.7], color: 0x38bdf8 },
      hotel:   { label: "search_hotels",  short: "Hotels",  sub: "tool", at: [2.6, 2.7],  color: 0x38bdf8 },
      duffel:  { label: "Duffel",         sub: "flight API", at: [7.2, -2.7],    color: 0x818cf8 },
      liteapi: { label: "LiteAPI",        sub: "hotel API",  at: [7.2, 2.7],     color: 0x818cf8 }
    };
    const EDGES = [["user", "client"], ["client", "auth0"], ["client", "gate"], ["gate", "flight"],
                   ["gate", "hotel"], ["flight", "duffel"], ["hotel", "liteapi"]];
    const SERVER = { at: [1.15, 0], size: [5.9, 10.6] };
    const KIND = { req: 0x38bdf8, res: 0x34d399, auth: 0xfcd34d, deny: 0xfb7185 };
    const TRAVEL = 1.4, HOLD = 1.5, END_HOLD = 3;

    /* ---------- Controls: work even without WebGL ---------- */
    const $ = (id) => document.getElementById(id);
    const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const state = { view: "arch", scenario: "flight", step: 0, clock: 0, playing: !reduced };
    let onScenario = () => {};
    const steps = () => SCENARIOS[state.scenario].steps;

    function showStep() {
      const s = steps()[state.step];
      $("cap-title").textContent = (state.step + 1) + " of " + steps().length + ": " + s[4];
      $("cap-text").textContent = s[5];
      [...$("step-list").children].forEach((li, i) =>
        i === state.step ? li.setAttribute("aria-current", "step") : li.removeAttribute("aria-current"));
    }
    function goTo(i) {
      state.step = (i + steps().length) % steps().length;
      state.clock = reduced ? TRAVEL : 0;
      showStep();
    }
    function setPlaying(on) {
      state.playing = on;
      $("play").textContent = on ? "Pause" : "Play";
    }
    function setScenario(name) {
      state.scenario = name;
      $("step-list").replaceChildren(...steps().map((s) => {
        const li = document.createElement("li");
        li.textContent = s[4] + ". " + s[5];
        return li;
      }));
      goTo(0);
      onScenario();
    }
    function press(attr, value) {
      document.querySelectorAll("[data-" + attr + "]").forEach((b) =>
        b.setAttribute("aria-pressed", String(b.dataset[attr] === value)));
    }
    document.querySelectorAll("[data-view]").forEach((b) => b.addEventListener("click", () => {
      state.view = b.dataset.view;
      press("view", state.view);
    }));
    document.querySelectorAll("[data-scenario]").forEach((b) => b.addEventListener("click", () => {
      press("scenario", b.dataset.scenario);
      setScenario(b.dataset.scenario);
    }));
    $("play").addEventListener("click", () => setPlaying(!state.playing));
    $("prev").addEventListener("click", () => { setPlaying(false); goTo(state.step - 1); });
    $("next").addEventListener("click", () => { setPlaying(false); goTo(state.step + 1); });
    setPlaying(state.playing);
    setScenario("flight");

    try {
      start3D(await import(THREE_URL));
      $("fallback").remove();
    } catch (err) {
      console.error("3D diagram unavailable:", err);
      $("fallback").textContent = "The 3D diagram could not load here. The steps are listed below.";
      $("steps").open = true;
      setPlaying(false);
      $("play").hidden = true;
      document.querySelectorAll("[data-view]").forEach((button) => button.disabled = true);
    }

    /* ---------- Scene ---------- */
    function start3D(THREE) {
      const stage = $("stage"), labels = $("labels");
      const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
      renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
      stage.prepend(renderer.domElement);

      const scene = new THREE.Scene();
      const camera = new THREE.PerspectiveCamera(22, 1, 0.1, 200);
      scene.add(new THREE.HemisphereLight(0xdbeafe, 0x1e293b, 1.6));
      const sun = new THREE.DirectionalLight(0xffffff, 2.4);
      sun.position.set(-5, 9, 8);
      scene.add(sun);

      const V = (x, y, z) => new THREE.Vector3(x, y, z);
      const clamp = (v) => Math.min(1, Math.max(0, v));
      const smooth = (v) => v * v * (3 - 2 * v);
      const mix = (a, b, t) => a + (b - a) * t;

      // Soft round glow, used for the travelling message and for active nodes
      const gc = document.createElement("canvas");
      gc.width = gc.height = 128;
      const g2 = gc.getContext("2d");
      const grad = g2.createRadialGradient(64, 64, 0, 64, 64, 64);
      grad.addColorStop(0, "rgba(255,255,255,1)");
      grad.addColorStop(0.25, "rgba(255,255,255,0.5)");
      grad.addColorStop(1, "rgba(255,255,255,0)");
      g2.fillStyle = grad;
      g2.fillRect(0, 0, 128, 128);
      const glowMap = new THREE.CanvasTexture(gc);
      function glow(color, size) {
        const s = new THREE.Sprite(new THREE.SpriteMaterial({
          map: glowMap, color, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending
        }));
        s.scale.setScalar(size);
        return s;
      }
      const flat = (color, opacity) => new THREE.MeshBasicMaterial({ color, transparent: true, opacity, depthWrite: false });

      const floor = new THREE.GridHelper(44, 44, 0x334155, 0x1e293b);
      floor.material.transparent = true;
      floor.position.y = -0.1;
      scene.add(floor);

      /* Nodes: one recognisable shape per role, each about 1.6 units tall and centred */
      function shape(id, mat, dark) {
        const g = new THREE.Group();
        const add = (geo, x = 0, y = 0, z = 0, m = mat) => {
          const mesh = new THREE.Mesh(geo, m);
          mesh.position.set(x, y, z);
          g.add(mesh);
          return mesh;
        };
        if (id === "user") {
          add(new THREE.SphereGeometry(0.36, 32, 20), 0, 0.45);
          add(new THREE.SphereGeometry(0.62, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), 0, -0.62);
        } else if (id === "client") {
          add(new THREE.BoxGeometry(1.7, 1.15, 0.14), 0, 0.15);
          add(new THREE.BoxGeometry(1.5, 0.95, 0.04), 0, 0.15, 0.08, dark);
          add(new THREE.BoxGeometry(0.85, 0.1, 0.04), -0.2, 0.34, 0.11);
          add(new THREE.BoxGeometry(1.15, 0.1, 0.04), -0.05, 0.1, 0.11);
          add(new THREE.BoxGeometry(0.16, 0.3, 0.12), 0, -0.55);
          add(new THREE.BoxGeometry(0.8, 0.08, 0.5), 0, -0.72);
        } else if (id === "auth0") {
          const s = new THREE.Shape();
          s.moveTo(0, 0.85);
          s.quadraticCurveTo(0.35, 0.62, 0.72, 0.6);
          s.quadraticCurveTo(0.76, -0.35, 0, -0.85);
          s.quadraticCurveTo(-0.76, -0.35, -0.72, 0.6);
          s.quadraticCurveTo(-0.35, 0.62, 0, 0.85);
          add(new THREE.ExtrudeGeometry(s, { depth: 0.18, bevelSize: 0.05, bevelThickness: 0.05, bevelSegments: 3 }), 0, 0, -0.09);
          add(new THREE.CylinderGeometry(0.17, 0.17, 0.1, 24), 0, 0.14, 0.17, dark).rotation.x = Math.PI / 2;
          add(new THREE.BoxGeometry(0.12, 0.42, 0.1), 0, -0.12, 0.17, dark);
        } else if (id === "gate") {
          g.ring = add(new THREE.TorusGeometry(0.72, 0.1, 16, 56));
          for (let i = 0; i < 8; i++) {
            const tooth = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.2, 0.2), mat);
            const a = i * Math.PI / 4;
            tooth.position.set(Math.cos(a) * 0.72, Math.sin(a) * 0.72, 0);
            tooth.rotation.z = a;
            g.ring.add(tooth);
          }
        } else if (id === "flight") {
          const p = new THREE.Group();
          const part = (geo, x, y, z) => {
            const m = new THREE.Mesh(geo, mat);
            m.position.set(x, y, z);
            p.add(m);
            return m;
          };
          part(new THREE.CapsuleGeometry(0.17, 1.25, 8, 20), 0, 0, 0);
          const wing = new THREE.Shape([[0, 0.3], [0.95, -0.22], [0.95, -0.4], [0, -0.18], [-0.95, -0.4], [-0.95, -0.22]]
            .map(([x, y]) => new THREE.Vector2(x, y)));
          part(new THREE.ExtrudeGeometry(wing, { depth: 0.06, bevelEnabled: false }), 0, 0.05, -0.03);
          part(new THREE.ExtrudeGeometry(wing, { depth: 0.05, bevelEnabled: false }), 0, -0.6, -0.02).scale.setScalar(0.42);
          part(new THREE.BoxGeometry(0.06, 0.3, 0.36), 0, -0.64, 0.2);
          p.rotation.z = -0.7;
          g.add(p);
        } else if (id === "hotel") {
          add(new THREE.BoxGeometry(1.05, 1.5, 0.6));
          for (let r = 0; r < 3; r++) for (let c = -1; c <= 1; c++)
            add(new THREE.BoxGeometry(0.18, 0.22, 0.04), c * 0.3, 0.45 - r * 0.37, 0.31, dark);
          add(new THREE.BoxGeometry(0.24, 0.26, 0.04), 0, -0.6, 0.31, dark);
        } else {
          for (let i = 0; i < 3; i++)
            add(new THREE.CylinderGeometry(0.66, 0.66, 0.4, 40), 0, 0.52 - i * 0.52);
        }
        return g;
      }

      function label(cls, html) {
        const el = document.createElement("div");
        el.className = cls;
        el.innerHTML = html;
        labels.append(el);
        return el;
      }

      const nodes = {};
      for (const [id, n] of Object.entries(NODES)) {
        const mat = new THREE.MeshStandardMaterial({ color: n.color, roughness: 0.38, metalness: 0.15, transparent: true, emissive: n.color, emissiveIntensity: 0.12 });
        const dark = new THREE.MeshStandardMaterial({ color: 0x0b1120, roughness: 0.6, transparent: true });
        const root = new THREE.Group();
        const body = shape(id, mat, dark);
        const halo = glow(n.color, 4);
        halo.position.z = -0.5;
        const life = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 0.02), flat(n.color, 0));
        root.add(halo, body);
        scene.add(root, life);
        nodes[id] = { id, root, body, halo, life, mat, dark, arch: V(), seq: V(), vis: 1, heat: 0, el: label("node-label", "") };
      }

      const edges = EDGES.map((ids) => {
        const mesh = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1, 8), flat(0x64748b, 0.6));
        scene.add(mesh);
        return { ids, mesh };
      });

      // The server is a floor slab in the architecture view and a backing panel in the sequence view
      const slab = new THREE.Group();
      const slabFill = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), flat(0x38bdf8, 0.1));
      const slabLine = new THREE.LineSegments(new THREE.EdgesGeometry(slabFill.geometry),
        new THREE.LineBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.6 }));
      slab.add(slabFill, slabLine);
      scene.add(slab);
      const slabEl = label("server-label", "Travel MCP Server at /mcp");
      const slabPose = { archPos: V(), archSize: V(1, 1, 1), seqPos: V(), seqSize: V(1, 1, 1), archLabel: V(), seqLabel: V() };

      const comet = Array.from({ length: 16 }, (_, i) => {
        const s = glow(0xffffff, 1);
        s.userData.k = i / 16;
        scene.add(s);
        return s;
      });

      let msgs = [];
      function buildMessages() {
        msgs.forEach((m) => {
          scene.remove(m.group);
          m.group.traverse((o) => o.geometry && o.geometry.dispose());
          m.mat.dispose();
          m.el.remove();
        });
        msgs = steps().map((s, i) => {
          const mat = flat(KIND[s[2]], 1);
          const group = new THREE.Group();
          const line = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 0.04), mat);
          const head = new THREE.Mesh(new THREE.ConeGeometry(0.5, 1, 20), mat);
          group.add(line, head);
          scene.add(group);
          return { group, line, head, mat, s, i, el: label("msg-label", ""), a: V(), b: V(), path: null };
        });
        layout();
      }

      /* Layout: recomputed on resize and when the scenario changes */
      let W = 1, H = 1, px = 1, narrow = false;
      const archCam = V(), archLook = V(), seqCam = V(0, 0, 32), look = V();

      function layout() {
        W = stage.clientWidth;
        H = stage.clientHeight;
        if (!W || !H) return;
        narrow = W < 640;
        renderer.setSize(W, H);
        camera.aspect = W / H;
        camera.updateProjectionMatrix();

        // Architecture: flows left to right, or top to bottom on a narrow screen
        const place = ([along, across], y) => narrow ? V(across * 0.75, y, along * 1.15) : V(along, y, across);
        for (const n of Object.values(nodes)) {
          n.arch.copy(place(NODES[n.id].at, 0.85));
          n.el.textContent = narrow && NODES[n.id].short || NODES[n.id].label;
          if (NODES[n.id].sub) {
            const sub = document.createElement("small");
            sub.textContent = NODES[n.id].sub;
            n.el.append(sub);
          }
        }
        const [along, across] = SERVER.size;
        slabPose.archPos.copy(place(SERVER.at, 0));
        slabPose.archSize.set(narrow ? across * 0.75 : along, narrow ? along * 1.2 : across, 0.12);
        slabPose.archLabel.copy(slabPose.archPos).add(V(0, 0, slabPose.archSize.y / 2));

        archLook.set(0, 0, narrow ? 0.4 : 0.1);
        const dir = (narrow ? V(0, 0.86, 0.52) : V(0, 0.66, 0.75)).normalize();
        const corners = Object.values(nodes).flatMap((n) => [n.arch.clone().add(V(-1.2, -2.3, 0)), n.arch.clone().add(V(1.1, 1, 0))]);
        for (let d = 14; d < 120; d += 0.5) {
          archCam.copy(archLook).addScaledVector(dir, d);
          camera.position.copy(archCam);
          camera.lookAt(archLook);
          camera.updateMatrixWorld();
          if (corners.every((c) => { const p = c.clone().project(camera); return Math.abs(p.x) < 0.97 && Math.abs(p.y) < 0.93; })) break;
        }

        // Sequence: lay out in pixels on the z = 0 plane so spacing suits any width
        const viewH = 2 * seqCam.z * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
        px = viewH / H;
        const X = (x) => (x - W / 2) * px, Y = (y) => (H / 2 - y) * px;
        const lanes = SCENARIOS[state.scenario].lanes;
        const pad = narrow ? 30 : 74;
        const laneX = (i) => X(pad + i * (W - 2 * pad) / (lanes.length - 1));
        const slot = { flight: 4, hotel: 4, duffel: 5, liteapi: 5 };
        for (const n of Object.values(nodes)) {
          const i = lanes.includes(n.id) ? lanes.indexOf(n.id) : slot[n.id];
          n.seq.set(laneX(i), Y(36), 0);
        }
        const top = 128, bottom = H - 44;
        const gap = Math.min(64, (bottom - top) / Math.max(1, msgs.length - 1));
        msgs.forEach((m) => {
          const [from, to, , short] = m.s;
          const y = Y(top + m.i * gap);
          m.self = from === to;
          m.a.set(nodes[from].seq.x, y, 0);
          m.b.set(nodes[to].seq.x, y, 0);
          m.el.textContent = narrow ? m.i + 1 : (m.i + 1) + "  " + short;
          // Server replies leave through the token check in the architecture view
          const via = ["flight", "hotel"].includes(from) && to === "client" ? [nodes.gate.arch] : [];
          const pts = [nodes[from].arch, ...via, nodes[to].arch];
          m.path = (t) => {
            const f = t * (pts.length - 1), k = Math.min(pts.length - 2, Math.floor(f));
            return pts[k].clone().lerp(pts[k + 1], f - k);
          };
        });
        const x0 = laneX(3) - (narrow ? 24 : 62) * px, x1 = laneX(4) + (narrow ? 24 : 62) * px;
        const y0 = Y(6), y1 = Y(H - 8);
        slabPose.seqPos.set((x0 + x1) / 2, (y0 + y1) / 2, -0.6);
        slabPose.seqSize.set(x1 - x0, y0 - y1, 0.12);
        slabPose.seqLabel.set((x0 + x1) / 2, Y(H - 20), -0.5);
        slabEl.textContent = narrow ? "Travel MCP" : "Travel MCP Server at /mcp";
      }

      function put(el, world, dx, dy, opacity, anchorY = "-50%") {
        const p = world.clone().project(camera);
        el.style.opacity = opacity;
        el.style.transform = "translate(" + ((p.x + 1) / 2 * W + dx) + "px," + ((1 - p.y) / 2 * H + dy) + "px) translate(-50%," + anchorY + ")";
      }

      const tilt = { x: 0, y: 0, tx: 0, ty: 0 };
      if (!reduced) {
        stage.addEventListener("pointermove", (e) => {
          if (e.pointerType === "touch") return;
          const r = stage.getBoundingClientRect();
          tilt.tx = (e.clientX - r.left) / r.width - 0.5;
          tilt.ty = (e.clientY - r.top) / r.height - 0.5;
        });
        stage.addEventListener("pointerleave", () => { tilt.tx = tilt.ty = 0; });
      }

      const up = V(0, 1, 0);
      let m = 0, time = 0, last = performance.now();

      function frame(now) {
        const dt = Math.min(0.05, (now - last) / 1000);
        last = now;
        if (!reduced) time += dt;

        // Back, Next and scenario changes still play the current message while paused
        if (state.playing || state.clock < TRAVEL) state.clock += dt;
        if (state.playing) {
          const end = state.step === steps().length - 1;
          if (state.clock > TRAVEL + (end ? END_HOLD : HOLD)) goTo(state.step + 1);
        }
        const t = smooth(clamp(state.clock / TRAVEL));
        const target = state.view === "seq" ? 1 : 0;
        m = reduced ? target : clamp(m + Math.sign(target - m) * Math.min(Math.abs(target - m), dt / 1.1));
        const e = smooth(m);
        labels.classList.toggle("seq", e > 0.5);

        tilt.x += (tilt.tx - tilt.x) * Math.min(1, dt * 4);
        tilt.y += (tilt.ty - tilt.y) * Math.min(1, dt * 4);
        camera.position.lerpVectors(archCam, seqCam, e);
        const sway = mix(9, 3, e);
        camera.position.x += tilt.x * sway + Math.sin(time * 0.25) * mix(0.8, 0, e);
        camera.position.y -= tilt.y * sway * 0.5;
        look.copy(archLook).multiplyScalar(1 - e);
        camera.lookAt(look);
        camera.updateMatrixWorld();

        const lanes = SCENARIOS[state.scenario].lanes;
        const reached = new Set(steps().flatMap((s) => [s[0], s[1]]));
        const now_ = steps()[state.step];

        for (const n of Object.values(nodes)) {
          const want = reached.has(n.id) ? 1 : mix(0.32, lanes.includes(n.id) ? 0.4 : 0, e);
          n.vis += (want - n.vis) * Math.min(1, dt * 7);
          const hot = (n.id === now_[0] && t < 0.6) || (n.id === now_[1] && t > 0.75) ? 1 : 0;
          n.heat += (hot - n.heat) * Math.min(1, dt * 7);
          n.root.position.lerpVectors(n.arch, n.seq, e);
          n.root.position.y += Math.sin(time * 1.3 + n.arch.x) * 0.06 * (1 - e);
          n.root.scale.setScalar(mix(narrow ? 0.95 : 1, (narrow ? 26 : 36) * px / 1.7, e) * (1 + n.heat * 0.12));
          n.root.visible = n.vis > 0.02;
          n.body.rotation.y = Math.sin(time * 0.6 + n.arch.z) * 0.22;
          if (n.body.ring) n.body.ring.rotation.z = time * 0.5;
          n.mat.opacity = n.dark.opacity = n.vis;
          n.mat.emissiveIntensity = 0.12 + n.heat * 0.5;
          n.halo.material.opacity = n.heat * 0.4 * n.vis;
          n.halo.material.color.setHex(n.id === "gate" && now_[2] === "deny" ? KIND.deny : NODES[n.id].color);

          // Lifeline grows down from the node in the sequence view
          const yTop = (H / 2 - 98) * px, yEnd = (H / 2 - (H - 34)) * px;
          const len = (yTop - yEnd) * e;
          n.life.position.set(n.root.position.x, yTop - len / 2, -0.03);
          n.life.scale.set(1.5 * px, Math.max(0.001, len), 1);
          n.life.material.opacity = 0.45 * n.vis * smooth(clamp(e * 2 - 1));
          const below = mix(1.05, 0, e);
          const anchor = n.root.position.clone().add(V(0, -below, 0));
          put(n.el, anchor, 0, mix(4, 24, e), n.vis < 0.05 ? 0 : Math.max(n.vis, 0.6), "0");
        }

        for (const { ids, mesh } of edges) {
          const a = nodes[ids[0]].root.position, b = nodes[ids[1]].root.position;
          const d = b.clone().sub(a);
          mesh.position.copy(a).addScaledVector(d, 0.5);
          mesh.scale.set(1, Math.max(0.001, d.length()), 1);
          mesh.quaternion.setFromUnitVectors(up, d.normalize());
          mesh.material.opacity = 0.6 * clamp(1 - e * 2) * Math.min(nodes[ids[0]].vis, nodes[ids[1]].vis);
        }

        slab.position.lerpVectors(slabPose.archPos, slabPose.seqPos, e);
        slab.scale.lerpVectors(slabPose.archSize, slabPose.seqSize, e);
        slab.rotation.x = -Math.PI / 2 * (1 - e);
        slabFill.material.opacity = mix(0.13, 0.07, e);
        slabLine.material.opacity = mix(0.65, 0.3, e);
        put(slabEl, slabPose.archLabel.clone().lerp(slabPose.seqLabel, e), 0, mix(13, 0, e), 1);
        floor.material.opacity = 0.55 * clamp(1 - e * 1.6);
        floor.visible = e < 0.6;

        const msgIn = smooth(clamp(e * 2 - 1));
        for (const q of msgs) {
          const done = q.i < state.step, active = q.i === state.step;
          const prog = done ? 1 : active ? t : 0;
          const show = msgIn * (done ? 0.6 : active ? 1 : 0);
          q.group.visible = show > 0.01 && prog > 0.01;
          q.mat.opacity = show;
          if (q.self) {
            // Work inside a node: a bar on its lifeline
            q.line.position.set(q.a.x, q.a.y, 0);
            q.line.scale.set(9 * px, 24 * px * prog, 1);
            q.head.visible = false;
          } else {
            const dirX = Math.sign(q.b.x - q.a.x), tip = mix(q.a.x, q.b.x, prog);
            const back = tip - dirX * 10 * px;
            q.line.position.set((q.a.x + back) / 2, q.a.y, 0);
            q.line.scale.set(Math.max(0.001, (back - q.a.x) * dirX), (active ? 2.5 : 1.75) * px, 1);
            q.head.position.set(tip - dirX * 5 * px, q.a.y, 0);
            q.head.rotation.z = -dirX * Math.PI / 2;
            q.head.scale.set(9 * px, 10 * px, 9 * px);
          }
          q.el.classList.toggle("now", active);
          const mid = q.a.clone().lerp(q.b, 0.5);
          const half = q.el.offsetWidth / 2;
          put(q.el, mid, q.self ? -(half + 11) : 0, q.self ? 0 : -12, msgIn * (done ? 0.85 : active ? clamp(t * 4) : 0));
        }

        const q = msgs[state.step];
        for (const s of comet) {
          const tt = clamp(t - s.userData.k * 0.2);
          const A = q.self ? q.path(0).add(V(Math.cos(tt * 12.57) * 1.15, 0, Math.sin(tt * 12.57) * 1.15)) : q.path(tt);
          const B = q.self ? q.a.clone().add(V(0, mix(12, -12, tt) * px, 0.2)) : q.a.clone().lerp(q.b, tt);
          s.position.lerpVectors(A, B, e);
          s.material.color.setHex(KIND[q.s[2]]);
          const fade = t >= 1 ? 0 : Math.min(1, t * 10) * Math.min(1, (1 - t) * 10);
          s.material.opacity = fade * (1 - s.userData.k);
          s.scale.setScalar(mix(1.5, 30 * px, e) * (1 - s.userData.k * 0.6));
        }

        renderer.render(scene, camera);
      }

      onScenario = buildMessages;
      buildMessages();
      new ResizeObserver(layout).observe(stage);

      // Stop rendering while the diagram is off screen
      new IntersectionObserver(([entry]) => {
        last = performance.now();
        renderer.setAnimationLoop(entry.isIntersecting ? frame : null);
      }).observe(stage);
    }
  </script>
</body>
</html>""")
