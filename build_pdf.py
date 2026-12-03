"""
Generates the complete, high-fidelity HTML analysis document for I-Gaze
including all exact text, tables, glossary, explanations, and embedded SVG diagrams.
Then converts it directly into a polished A4 PDF using Chrome headless.
"""
import os
import subprocess

html_content = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>I-Gaze Project — Complete Comprehensive Analysis</title>
<style>
  @page {
    size: A4;
    margin: 14mm 14mm 16mm 14mm;
    @bottom-right {
      content: counter(page);
      font-size: 8pt;
      color: #64748b;
    }
  }

  :root {
    --primary: #1d4ed8;
    --primary-light: #eff6ff;
    --primary-border: #bfdbfe;
    --accent: #6d28d9;
    --accent-light: #f5f3ff;
    --success: #15803d;
    --success-light: #f0fdf4;
    --warn: #b45309;
    --warn-light: #fffbeb;
    --danger: #b91c1c;
    --slate-50: #f8fafc;
    --slate-100: #f1f5f9;
    --slate-200: #e2e8f0;
    --slate-300: #cbd5e1;
    --slate-600: #475569;
    --slate-700: #334155;
    --slate-800: #1e293b;
    --slate-900: #0f172a;
  }

  * { box-sizing: border-box; margin: 0; padding: 0; }

  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: var(--slate-800);
    line-height: 1.6;
    font-size: 9.5pt;
    background: #ffffff;
  }

  /* Cover Page */
  .cover {
    min-height: 85vh;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
    padding: 60px 30px;
    border-bottom: 2px solid var(--slate-200);
    margin-bottom: 30px;
    page-break-after: always;
  }

  .cover-badge {
    display: inline-block;
    padding: 6px 16px;
    background: var(--primary-light);
    color: var(--primary);
    border: 1px solid var(--primary-border);
    border-radius: 999px;
    font-size: 9pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 20px;
  }

  .cover h1 {
    font-size: 32pt;
    font-weight: 800;
    color: var(--slate-900);
    line-height: 1.2;
    margin-bottom: 12px;
  }

  .cover .subtitle {
    font-size: 14pt;
    font-weight: 600;
    color: var(--primary);
    margin-bottom: 24px;
    max-width: 650px;
  }

  .cover .tagline {
    font-size: 10.5pt;
    color: var(--slate-600);
    max-width: 620px;
    line-height: 1.7;
    margin-bottom: 40px;
    background: var(--slate-50);
    padding: 16px 20px;
    border-radius: 8px;
    border-left: 4px solid var(--primary);
  }

  .cover-meta {
    font-size: 9pt;
    color: var(--slate-600);
    border-top: 1px solid var(--slate-200);
    padding-top: 20px;
    width: 80%;
    display: flex;
    justify-content: space-around;
  }

  .cover-meta div span {
    display: block;
    font-weight: 700;
    color: var(--slate-800);
  }

  /* Section Headings */
  h1 {
    font-size: 16pt;
    font-weight: 800;
    color: var(--slate-900);
    margin: 26px 0 12px;
    padding-bottom: 6px;
    border-bottom: 2px solid var(--primary);
    page-break-after: avoid;
  }

  h2 {
    font-size: 13pt;
    font-weight: 700;
    color: var(--primary);
    margin: 20px 0 8px;
    page-break-after: avoid;
  }

  h3 {
    font-size: 10.5pt;
    font-weight: 700;
    color: var(--slate-800);
    margin: 14px 0 6px;
    page-break-after: avoid;
  }

  p { margin: 6px 0 8px; }

  ul, ol {
    margin: 6px 0 10px 22px;
  }

  li { margin-bottom: 4px; }

  strong { font-weight: 700; color: var(--slate-900); }

  /* Callouts & Quotes */
  blockquote {
    border-left: 4px solid var(--primary);
    background: var(--primary-light);
    padding: 10px 14px;
    margin: 10px 0;
    border-radius: 0 6px 6px 0;
    font-style: normal;
    color: var(--slate-800);
  }

  .callout {
    border-left: 4px solid;
    padding: 10px 14px;
    margin: 12px 0;
    border-radius: 0 6px 6px 0;
    page-break-inside: avoid;
  }

  .callout-important {
    border-color: var(--accent);
    background: var(--accent-light);
  }
  .callout-important .callout-title { color: var(--accent); font-weight: 800; margin-bottom: 3px; }

  .callout-warning {
    border-color: var(--warn);
    background: var(--warn-light);
  }
  .callout-warning .callout-title { color: var(--warn); font-weight: 800; margin-bottom: 3px; }

  /* Tables */
  table {
    width: 100%;
    border-collapse: collapse;
    margin: 10px 0 14px;
    font-size: 8.5pt;
    page-break-inside: avoid;
  }

  th, td {
    border: 1px solid var(--slate-200);
    padding: 6px 9px;
    text-align: left;
    vertical-align: top;
  }

  th {
    background: var(--slate-100);
    font-weight: 700;
    color: var(--slate-900);
  }

  tr:nth-child(even) td { background: var(--slate-50); }

  /* Code */
  code {
    font-family: Consolas, "Courier New", monospace;
    background: var(--slate-100);
    padding: 1.5px 4.5px;
    border-radius: 3px;
    font-size: 8.5pt;
    color: #0f172a;
  }

  pre {
    background: var(--slate-900);
    color: #e2e8f0;
    padding: 12px 14px;
    border-radius: 6px;
    margin: 10px 0;
    font-family: Consolas, "Courier New", monospace;
    font-size: 8pt;
    line-height: 1.5;
    page-break-inside: avoid;
    white-space: pre-wrap;
    word-break: break-all;
  }

  pre code {
    background: none;
    color: inherit;
    padding: 0;
  }

  .file-tree {
    background: #0f172a;
    color: #94a3b8;
    padding: 14px 16px;
    border-radius: 6px;
    font-family: Consolas, "Courier New", monospace;
    font-size: 8pt;
    line-height: 1.6;
    margin: 10px 0 14px;
    page-break-inside: avoid;
  }
  .file-tree .dir { color: #60a5fa; font-weight: 700; }
  .file-tree .file { color: #f8fafc; font-weight: 600; }
  .file-tree .comment { color: #64748b; font-style: italic; }

  /* Diagram Containers */
  .diagram-container {
    background: var(--slate-50);
    border: 1.5px solid var(--slate-200);
    border-radius: 8px;
    padding: 14px 12px;
    margin: 12px 0 16px;
    page-break-inside: avoid;
    text-align: center;
  }

  .diagram-title {
    font-size: 9pt;
    font-weight: 700;
    color: var(--slate-700);
    margin-bottom: 8px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }

  .diagram-svg {
    max-width: 100%;
    height: auto;
    display: block;
    margin: 0 auto;
  }

  .page-break {
    page-break-before: always;
  }

  .summary-box {
    background: linear-gradient(135deg, #eff6ff 0%, #f5f3ff 100%);
    border: 2px solid var(--primary);
    border-radius: 8px;
    padding: 14px 18px;
    margin: 14px 0;
    font-size: 9.5pt;
    line-height: 1.7;
    page-break-inside: avoid;
  }

  .summary-box h3 {
    color: var(--primary);
    margin-top: 0;
    margin-bottom: 6px;
  }

  /* Keyboard Layout Visuals */
  .keyboard-visual {
    display: flex;
    flex-direction: column;
    gap: 4px;
    background: #1e293b;
    padding: 10px;
    border-radius: 8px;
    margin: 10px 0;
    page-break-inside: avoid;
  }
  .key-row {
    display: flex;
    gap: 4px;
    justify-content: center;
  }
  .key-btn {
    background: #334155;
    color: #f8fafc;
    border-radius: 4px;
    padding: 6px 10px;
    font-family: Consolas, monospace;
    font-weight: 700;
    font-size: 8pt;
    min-width: 28px;
    text-align: center;
    border: 1px solid #475569;
  }
  .key-action {
    background: #2563eb;
    color: #ffffff;
    flex: 1;
  }
  .key-danger {
    background: #dc2626;
  }
  .key-tile {
    background: #3b82f6;
    color: #ffffff;
    padding: 12px 14px;
    border-radius: 6px;
    font-weight: 700;
    font-size: 9pt;
    flex: 1;
    text-align: center;
  }
</style>
</head>
<body>

<!-- ============ COVER ============ -->
<div class="cover">
  <div class="cover-badge">Engineering & Architecture Documentation</div>
  <h1>I-Gaze Project</h1>
  <div class="subtitle">Complete Beginner-Friendly & Technical Analysis</div>
  
  <div class="tagline">
    <strong>Webcam Eye-Gaze Typing System for Hands-Free Accessibility.</strong><br>
    The system allows users with severe motor impairments to type text and trigger computer actions
    entirely through eye movements using standard laptop webcams. Zero external hardware required.
    100% private: all computer vision, ML regression, smoothing, and typing run locally inside the browser.
  </div>

  <div class="cover-meta">
    <div><span>PROJECT</span>I-Gaze Prototype</div>
    <div><span>ENGINE</span>TensorFlow.js + MediaPipe FaceMesh</div>
    <div><span>REGRESSION</span>Ridge Closed-Form (Cholesky)</div>
    <div><span>TARGET OS</span>Browser (Localhost / PWA)</div>
    <div><span>DATE</span>October 2026</div>
  </div>
</div>

<!-- ============ TABLE OF CONTENTS ============ -->
<h1>Table of Contents</h1>
<table style="margin-top: 14px;">
  <tr><th>#</th><th>Section Name</th><th>Core Content</th></tr>
  <tr><td><strong>1</strong></td><td>What is I-Gaze? (The Big Picture)</td><td>Mission, target users, privacy architecture, key capabilities</td></tr>
  <tr><td><strong>2</strong></td><td>Project Folder Structure</td><td>Exhaustive breakdown of every folder and source file</td></tr>
  <tr><td><strong>3</strong></td><td>Key Terms Dictionary (Glossary)</td><td>30+ terms in web development, computer vision, and machine learning</td></tr>
  <tr><td><strong>4</strong></td><td>The 14 Extracted Features</td><td>Exact meaning, geometric formula, and role of each feature</td></tr>
  <tr><td><strong>5</strong></td><td>Complete Application Workflow</td><td>7 distinct lifecycle phases from terminal boot to key selection</td></tr>
  <tr><td><strong>6</strong></td><td>File-by-File Deep Dive</td><td>Detailed code architecture, exported APIs, algorithms, and math</td></tr>
  <tr><td><strong>7</strong></td><td>Data Flow Architecture Diagram</td><td>Complete hardware to UI pipeline with subgraphs and feedback loops</td></tr>
  <tr><td><strong>8</strong></td><td>The Model File (JSON Schema)</td><td>Saved model structure, weights, normalization params, and metrics</td></tr>
  <tr><td><strong>9</strong></td><td>Why Ridge Regression vs Neural Networks?</td><td>Mathematical and practical justification of algorithm selection</td></tr>
  <tr><td><strong>10</strong></td><td>System Limitations & Physical Constraints</td><td>Hardware realities, environmental limits, and mitigation strategies</td></tr>
  <tr><td><strong>11</strong></td><td>Commands Reference</td><td>Dev server, testing, building, linting, and previewing scripts</td></tr>
  <tr><td><strong>12</strong></td><td>Executive Summary for Your Guide</td><td>Precise, polished elevator pitch ready to present to professors/guides</td></tr>
</table>

<div class="page-break"></div>

<!-- ============ SECTION 1 ============ -->
<h1>1. What is I-Gaze? (The Big Picture)</h1>
<p><strong>I-Gaze</strong> is a lightweight, high-performance <strong>browser-based eye-gaze communication aid</strong> designed to enable individuals who cannot use their hands to communicate by typing on a virtual keyboard purely through eye gaze.</p>

<h3>Who is it for?</h3>
<p>People living with severe motor speech and physical disabilities, including:</p>
<ul>
  <li><strong>ALS (Amyotrophic Lateral Sclerosis)</strong> / Motor Neuron Disease</li>
  <li><strong>High-level spinal cord injuries</strong> (quadriplegia)</li>
  <li><strong>Cerebral palsy</strong> or severe muscular dystrophy</li>
  <li>Patients in intensive care or recovery who cannot operate physical keyboards or touchscreens</li>
</ul>

<h3>Key Promise: Complete Client-Side Privacy</h3>
<blockquote>
  <strong>"Everything runs locally: camera frames never leave the browser."</strong>
</blockquote>
<p>In standard healthcare and assistive technology contexts, privacy is paramount. I-Gaze never transmits video streams, face images, or eye crops to any cloud server or API. All video decoding, neural network facial landmark detection, mathematical feature extraction, machine learning model fitting, smoothing, and key selection happen <strong>in real time on the user's local machine inside the browser's JavaScript engine and WebGL GPU pipeline</strong>.</p>

<div class="page-break"></div>

<!-- ============ SECTION 2 ============ -->
<h1>2. Project Folder Structure (Every File Explained)</h1>
<p>Below is the complete repository file tree with the exact purpose of every file and directory:</p>

<div class="file-tree">
<span class="dir">I_Gaze_prototype-main/</span>
├── <span class="file">.gitignore</span>              <span class="comment">← Git ignore rules (node_modules, dist, temp files)</span>
├── <span class="file">.oxlintrc.json</span>          <span class="comment">← Configuration for OxLint (ultra-fast JS linter)</span>
├── <span class="file">README.md</span>               <span class="comment">← Core documentation, architectural decisions, and usage guide</span>
├── <span class="file">index.html</span>              <span class="comment">← Single HTML host page with mount point &lt;div id="root"&gt;</span>
├── <span class="file">package.json</span>            <span class="comment">← NPM project manifest, dependencies, and execution scripts</span>
├── <span class="file">package-lock.json</span>       <span class="comment">← Cryptographic lockfile for deterministic dependency tree</span>
├── <span class="file">vite.config.js</span>          <span class="comment">← Vite bundler configuration (React plugin, dev server ports)</span>
├── <span class="file">run-project.bat</span>         <span class="comment">← Windows double-click automated setup and launcher script</span>
├── <span class="dir">dist/</span>                   <span class="comment">← Production distribution output generated by Vite build</span>
├── <span class="dir">legacy/</span>                 <span class="comment">← Archived earlier prototype code (kept for historical reference)</span>
├── <span class="dir">node_modules/</span>           <span class="comment">← Downloaded third-party packages (React, TensorFlow.js, etc.)</span>
├── <span class="dir">public/</span>                 <span class="comment">← Static assets served unbundled</span>
│   ├── <span class="file">favicon.svg</span>         <span class="comment">← Vector browser tab icon (stylized eye icon)</span>
│   ├── <span class="file">icons.svg</span>           <span class="comment">← SVG sprite sheet containing UI icons (settings, play, check)</span>
│   └── <span class="dir">models/</span>             <span class="comment">← Pre-packaged default calibration models</span>
│       └── <span class="file">igaze-model.json</span><span class="comment">← Fallback pre-trained model for immediate demo mode</span>
├── <span class="dir">tests/</span>                  <span class="comment">← Automated unit and regression test suite</span>
│   ├── <span class="file">gaze.test.js</span>        <span class="comment">← Unit tests for feature extraction, model math, filters, layout</span>
│   └── <span class="file">modelStore.test.js</span>  <span class="comment">← Unit tests for localStorage saving, loading, export, import</span>
└── <span class="dir">src/</span>                    <span class="comment">← Application source code</span>
    ├── <span class="file">main.jsx</span>            <span class="comment">← Entry point: binds React DOM to &lt;div id="root"&gt; in StrictMode</span>
    ├── <span class="file">App.jsx</span>             <span class="comment">← Top-level state machine router managing active screen state</span>
    ├── <span class="file">index.css</span>           <span class="comment">← Comprehensive stylesheet (responsive tokens, animations, layout)</span>
    ├── <span class="dir">gaze/</span>               <span class="comment">← Pure mathematics and gaze engine (zero React dependencies)</span>
    │   ├── <span class="file">featureExtractor.js</span>  <span class="comment">← Computes 14 normalized geometric features from 478 landmarks</span>
    │   ├── <span class="file">ridgeModel.js</span>        <span class="comment">← Ridge regression solver, cross-validation, prediction engine</span>
    │   ├── <span class="file">calibrationData.js</span>   <span class="comment">← Blink filtering, MAD outlier pruning, training orchestration</span>
    │   ├── <span class="file">tracker.js</span>           <span class="comment">← MediaPipe FaceMesh lifecycle, camera stream, WebGL warmup</span>
    │   ├── <span class="file">filters.js</span>           <span class="comment">← One Euro adaptive smoothing filter &amp; dwell state machine</span>
    │   ├── <span class="file">layout.js</span>            <span class="comment">← Screen geometry, key hit-testing, snake calibration plan</span>
    │   ├── <span class="file">modelStore.js</span>        <span class="comment">← Persistence layer: localStorage active/backup swap, JSON file IO</span>
    │   └── <span class="file">simulator.js</span>         <span class="comment">← Synthetic mouse-driven gaze simulator for testing without camera</span>
    ├── <span class="dir">hooks/</span>              <span class="comment">← Custom React hooks connecting gaze engine to React lifecycle</span>
    │   ├── <span class="file">useGazeTracker.js</span>    <span class="comment">← Hook managing camera init, detector loop, FPS tracking, errors</span>
    │   └── <span class="file">useViewport.js</span>       <span class="comment">← Hook listening to window resize, fullscreen state, and DPI</span>
    ├── <span class="dir">screens/</span>            <span class="comment">← UI View components</span>
    │   ├── <span class="file">Home.jsx</span>             <span class="comment">← Dashboard: active model info, accuracy score, navigation</span>
    │   ├── <span class="file">ScreenCheck.jsx</span>      <span class="comment">← Pre-flight check: fullscreen lock, posture guidance, resolution</span>
    │   ├── <span class="file">Calibration.jsx</span>      <span class="comment">← 33-point interactive calibration sequence with audio/visuals</span>
    │   ├── <span class="file">Results.jsx</span>          <span class="comment">← Calibration diagnostic dashboard: error heatmap, hit rates, CSV</span>
    │   └── <span class="file">Demo.jsx</span>             <span class="comment">← Real-time typing keyboard with dwell selection &amp; speech synthesis</span>
    └── <span class="dir">ui/</span>                 <span class="comment">← UI formatting utilities</span>
        └── <span class="file">format.js</span>            <span class="comment">← Millisecond, pixel, percentage, and date string formatters</span>
</div>

<div class="page-break"></div>

<!-- ============ SECTION 3 ============ -->
<h1>3. Key Terms Dictionary (Beginner Glossary)</h1>

<h3>Web &amp; Software Engineering Terms</h3>
<table>
  <tr><th>Term</th><th>Clear &amp; Simple Explanation</th></tr>
  <tr><td><strong>React</strong></td><td>A declarative JavaScript UI framework developed by Meta. Instead of manually editing HTML elements, developers declare reusable components (like <code>&lt;Demo /&gt;</code>) whose render tree updates reactively whenever internal state changes.</td></tr>
  <tr><td><strong>JSX</strong></td><td>JavaScript XML — an ergonomic syntax extension allowing developers to write HTML-like tag structures directly inside JavaScript code. It is compiled down to standard <code>React.createElement()</code> function calls.</td></tr>
  <tr><td><strong>Vite</strong></td><td>A next-generation frontend build tool and dev server that uses native ES Modules (ESM) to serve source files instantly without bundling during development, providing sub-millisecond hot module replacement (HMR).</td></tr>
  <tr><td><strong>npm</strong></td><td>Node Package Manager — the primary registry and command-line tool used to install, manage, and audit third-party open-source libraries required by the project.</td></tr>
  <tr><td><strong>Node.js</strong></td><td>A server-side JavaScript runtime built on Chrome's V8 engine. Used locally by developers to run the build tools, package managers, and automated test suites.</td></tr>
  <tr><td><strong>localStorage</strong></td><td>A browser web storage API providing persistent key-value storage (typically up to 5MB) on the client machine. In I-Gaze, it preserves the trained eye-tracking model across page reloads and browser sessions.</td></tr>
  <tr><td><strong>WebGL</strong></td><td>Web Graphics Library — a JavaScript API for rendering interactive 2D/3D graphics and performing GPU-accelerated parallel tensor computations directly in the browser without plugins.</td></tr>
  <tr><td><strong>TensorFlow.js</strong></td><td>An open-source library from Google that executes machine learning and deep neural network models client-side in the browser using WebGL or WebGPU hardware acceleration.</td></tr>
  <tr><td><strong>MediaPipe FaceMesh</strong></td><td>A lightweight deep learning computer vision pipeline that estimates 478 3D facial landmark points (including high-resolution iris tracking) in real time from a single RGB camera frame.</td></tr>
  <tr><td><strong>React Hook</strong></td><td>Special functions starting with <code>use</code> (e.g., <code>useState</code>, <code>useEffect</code>, <code>useRef</code>) that enable functional components to tap into React state management and component lifecycle mechanics.</td></tr>
  <tr><td><strong>Component</strong></td><td>A self-contained, modular building block of a user interface that encapsulates its own presentation logic, internal state, and event handlers.</td></tr>
  <tr><td><strong>State</strong></td><td>An object or variable stored inside a component representing data that can change over time (e.g., typed text, current screen). When state mutates, React triggers a re-render.</td></tr>
  <tr><td><strong>Props</strong></td><td>Properties passed from an ancestor component down to child components, acting as read-only configuration arguments similar to function parameters.</td></tr>
</table>

<h3>Gaze-Tracking &amp; Machine Learning Terms</h3>
<table>
  <tr><th>Term</th><th>Clear &amp; Simple Explanation</th></tr>
  <tr><td><strong>Gaze Coordinate</strong></td><td>The 2D point <code>(x, y)</code> on the computer monitor where the user's optical visual axis intersects the screen surface.</td></tr>
  <tr><td><strong>Facial Landmark</strong></td><td>A specific, biologically meaningful landmark point detected on the face (e.g., inner eye corner, eyelid margin, nasal tip, chin, pupil center). FaceMesh tracks 478 such points.</td></tr>
  <tr><td><strong>Iris</strong></td><td>The pigmented annular structure of the eye surrounding the pupil. FaceMesh provides 5 specific landmarks per iris (landmarks 468–472 for right, 473–477 for left) to calculate gaze vector.</td></tr>
  <tr><td><strong>Feature Vector</strong></td><td>A numeric array consisting of 14 normalized scalar values extracted from the landmarks for a single video frame, summarizing eye positions, head rotation, and face scale.</td></tr>
  <tr><td><strong>Calibration</strong></td><td>The training procedure where the user fixates on known screen locations (dots) so the mathematical model can discover the mapping function from eye features to screen coordinates.</td></tr>
  <tr><td><strong>Ridge Regression</strong></td><td>A regularized linear regression technique (also called Tikhonov regularization) that minimizes squared prediction error while penalizing large model coefficients via penalty parameter &lambda;.</td></tr>
  <tr><td><strong>Overfitting</strong></td><td>A machine learning failure mode where a model learns idiosyncratic noise in the training set instead of true generalizable patterns, causing poor performance on unseen real-world data.</td></tr>
  <tr><td><strong>Cross-Validation (CV)</strong></td><td>A statistical validation methodology. I-Gaze uses <em>Leave-One-Point-Out CV</em>: it trains on 32 calibration dots and tests on the 1 held-out dot, cycling through all dots to reliably score model accuracy.</td></tr>
  <tr><td><strong>Dwell Selection</strong></td><td>A hands-free interaction technique where an action or keystroke is triggered when the user holds their gaze fixated within a target boundary for a predefined duration (e.g., 1000ms).</td></tr>
  <tr><td><strong>One Euro Filter</strong></td><td>An adaptive first-order low-pass filter specifically designed for human-computer interaction. It uses high cutoff frequency during high-speed movements to eliminate lag, and low cutoff during fixations to eliminate tremor/jitter.</td></tr>
  <tr><td><strong>Normalized Coordinates</strong></td><td>A screen-resolution-independent coordinate space where <code>(0, 0)</code> represents the top-left screen corner and <code>(1, 1)</code> represents the bottom-right corner.</td></tr>
  <tr><td><strong>Hysteresis</strong></td><td>State-dependent boundary padding (stickiness). Once gaze enters a key, the target's effective boundary expands by 2%, preventing rapid, flickering selection changes along borders.</td></tr>
  <tr><td><strong>Recenter Offset</strong></td><td>A runtime 2-second recalibration mechanism. If the user shifts posture during typing, looking at a center dot allows the system to compute an <code>(&Delta;x, &Delta;y)</code> delta to re-align predictions.</td></tr>
  <tr><td><strong>Blink Rejection</strong></td><td>An algorithmic guard that detects sudden drops in vertical palpebral fissure (eyelid gap) and discards corrupt camera frames captured while the eyelids are occluding the pupil.</td></tr>
</table>

<div class="page-break"></div>

<!-- ============ SECTION 4 ============ -->
<h1>4. The 14 Extracted Features — Detailed Breakdown</h1>
<p>From every camera frame, the feature extractor condenses the 478 3D landmarks into an exact <strong>14-dimensional feature vector</strong>:</p>

<table>
  <tr><th>#</th><th>Feature Identifier</th><th>Physical Measurement</th><th>Geometric Calculation</th><th>Biomechanical Role</th></tr>
  <tr>
    <td><strong>1</strong></td>
    <td><code>rightIrisX</code></td>
    <td>Right eye horizontal gaze offset</td>
    <td>Horizontal distance from right eye inner corner to right iris center, normalized by eye width</td>
    <td>Primary signal for looking left vs. right on screen. As eyes rotate horizontally, iris shifts within the sclera.</td>
  </tr>
  <tr>
    <td><strong>2</strong></td>
    <td><code>rightIrisY</code></td>
    <td>Right eye vertical gaze offset</td>
    <td>Vertical distance from right eye upper lid to right iris center, normalized by eye height</td>
    <td>Signal for looking up vs. down. Provides vertical positioning, though naturally constrained by eyelid coverage.</td>
  </tr>
  <tr>
    <td><strong>3</strong></td>
    <td><code>leftIrisX</code></td>
    <td>Left eye horizontal gaze offset</td>
    <td>Horizontal distance from left eye inner corner to left iris center, normalized by eye width</td>
    <td>Redundant left-eye horizontal gaze signal. Combining both eyes improves signal-to-noise ratio and mitigates occlusions.</td>
  </tr>
  <tr>
    <td><strong>4</strong></td>
    <td><code>leftIrisY</code></td>
    <td>Left eye vertical gaze offset</td>
    <td>Vertical distance from left eye upper lid to left iris center, normalized by eye height</td>
    <td>Redundant left-eye vertical gaze signal.</td>
  </tr>
  <tr>
    <td><strong>5</strong></td>
    <td><code>lidRatio</code></td>
    <td>Relative iris position between eyelids</td>
    <td>Position of iris center along the vertical line connecting upper and lower eyelid centers (0=top, 1=bottom)</td>
    <td>Significantly improves vertical gaze resolution by decoupling iris motion from overall facial movement.</td>
  </tr>
  <tr>
    <td><strong>6</strong></td>
    <td><code>eyeOpenness</code></td>
    <td>Palpebral fissure height ratio</td>
    <td>Vertical distance between upper/lower eyelid margins divided by horizontal intercanthal distance</td>
    <td>Primary indicator for <strong>blink detection</strong>. Frames dropping below 70% of running baseline are rejected immediately.</td>
  </tr>
  <tr>
    <td><strong>7</strong></td>
    <td><code>headRoll</code></td>
    <td>Head lateral tilt angle</td>
    <td>Angle of the line connecting left and right eye centers relative to horizontal image axis (in radians)</td>
    <td>Compensates for ear-to-shoulder tilting. Head tilt rotates perceived eye landmarks relative to the monitor plane.</td>
  </tr>
  <tr>
    <td><strong>8</strong></td>
    <td><code>headYaw</code></td>
    <td>Head turning left/right</td>
    <td>Nose tip horizontal displacement relative to the midpoint between both outer eye corners</td>
    <td>Accounts for natural head turning. People instinctively turn their heads slightly when glancing toward screen edges.</td>
  </tr>
  <tr>
    <td><strong>9</strong></td>
    <td><code>headPitch</code></td>
    <td>Head nodding up/down</td>
    <td>Nose tip vertical displacement relative to eye center line, normalized by face height</td>
    <td>Accounts for chin raising or lowering, which dramatically shifts where eyes must angle to look at screen.</td>
  </tr>
  <tr>
    <td><strong>10</strong></td>
    <td><code>headYawDepth</code></td>
    <td>3D depth-derived head yaw</td>
    <td>Difference in Z-coordinates (depth) between left and right outer eye canthi</td>
    <td>Provides robust 3D rotational perspective invariant to lighting and camera lens focal distortions.</td>
  </tr>
  <tr>
    <td><strong>11</strong></td>
    <td><code>headPitchDepth</code></td>
    <td>3D depth-derived head pitch</td>
    <td>Difference in Z-coordinates between forehead landmark and chin landmark</td>
    <td>3D depth verification of head tilt angle.</td>
  </tr>
  <tr>
    <td><strong>12</strong></td>
    <td><code>faceX</code></td>
    <td>Face center horizontal position</td>
    <td>X coordinate of face midpoint (between eyes and mouth) within the camera frame (range 0.0 to 1.0)</td>
    <td>Detects physical lateral body translation (e.g. leaning left or right in chair).</td>
  </tr>
  <tr>
    <td><strong>13</strong></td>
    <td><code>faceY</code></td>
    <td>Face center vertical position</td>
    <td>Y coordinate of face midpoint within camera frame (range 0.0 to 1.0)</td>
    <td>Detects physical slouching or sitting upright.</td>
  </tr>
  <tr>
    <td><strong>14</strong></td>
    <td><code>faceScale</code></td>
    <td>User distance to webcam</td>
    <td>Euclidean distance between eye centers divided by camera frame width</td>
    <td>Acts as an optical distance gauge. Closer to screen = larger face = angular scaling adjustment needed.</td>
  </tr>
</table>

<div class="page-break"></div>

<!-- ============ SECTION 5 ============ -->
<h1>5. Complete Application Workflow (Step by Step)</h1>
<p>The I-Gaze system operates as an end-to-end state machine consisting of 7 distinct operational phases:</p>

<h3>Phase 1: Starting the Application</h3>
<p>When the user runs <code>npm run dev</code> or double-clicks <code>run-project.bat</code>:</p>

<div class="diagram-container">
  <div class="diagram-title">Phase 1: System Boot Sequence</div>
  <svg class="diagram-svg" viewBox="0 0 760 90" width="760" height="90">
    <defs>
      <marker id="arrow" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#2563eb"/>
      </marker>
    </defs>
    <!-- Node 1 -->
    <rect x="10" y="20" width="125" height="50" rx="8" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
    <text x="72" y="42" font-family="sans-serif" font-size="10" font-weight="700" fill="#1e293b" text-anchor="middle">Terminal</text>
    <text x="72" y="56" font-family="monospace" font-size="9" fill="#2563eb" text-anchor="middle">npm run dev</text>
    
    <line x1="135" y1="45" x2="165" y2="45" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>
    
    <!-- Node 2 -->
    <rect x="165" y="20" width="135" height="50" rx="8" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
    <text x="232" y="42" font-family="sans-serif" font-size="10" font-weight="700" fill="#1e293b" text-anchor="middle">Vite Dev Server</text>
    <text x="232" y="56" font-family="monospace" font-size="9" fill="#2563eb" text-anchor="middle">localhost:5173</text>
    
    <line x1="300" y1="45" x2="330" y2="45" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>
    
    <!-- Node 3 -->
    <rect x="330" y="20" width="125" height="50" rx="8" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
    <text x="392" y="42" font-family="sans-serif" font-size="10" font-weight="700" fill="#1e293b" text-anchor="middle">Browser Engine</text>
    <text x="392" y="56" font-family="monospace" font-size="9" fill="#2563eb" text-anchor="middle">index.html</text>
    
    <line x1="455" y1="45" x2="485" y2="45" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>
    
    <!-- Node 4 -->
    <rect x="485" y="20" width="125" height="50" rx="8" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
    <text x="547" y="42" font-family="sans-serif" font-size="10" font-weight="700" fill="#1e293b" text-anchor="middle">React Bootstrap</text>
    <text x="547" y="56" font-family="monospace" font-size="9" fill="#2563eb" text-anchor="middle">main.jsx &lt;App /&gt;</text>
    
    <line x1="610" y1="45" x2="635" y2="45" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>
    
    <!-- Node 5 -->
    <rect x="635" y="20" width="115" height="50" rx="8" fill="#10b981" stroke="#059669" stroke-width="2"/>
    <text x="692" y="42" font-family="sans-serif" font-size="10" font-weight="700" fill="#ffffff" text-anchor="middle">Active UI</text>
    <text x="692" y="56" font-family="sans-serif" font-size="9" font-weight="600" fill="#ffffff" text-anchor="middle">Home Screen</text>
  </svg>
</div>

<h3>Phase 2: Home Dashboard (Home.jsx)</h3>
<ul>
  <li>Inspects browser <code>localStorage</code> for key <code>igaze_active_model</code>.</li>
  <li>If not found, asynchronously fetches fallback bundled model from <code>/models/igaze-model.json</code>.</li>
  <li>Displays active calibration status: training timestamp, cross-validation pixel error, and recommended keyboard layout (Direct vs. Grouped).</li>
  <li>Presents options: <strong>"Start Typing Demo"</strong> (enabled if valid model exists), <strong>"New Calibration"</strong>, <strong>"Import JSON Model"</strong>, or <strong>"Export Active Model"</strong>.</li>
</ul>

<h3>Phase 3: Screen &amp; Hardware Pre-flight Check (ScreenCheck.jsx)</h3>
<ul>
  <li>Requests browser <strong>Full-Screen Mode</strong> to guarantee pixel-perfect coordinate alignment.</li>
  <li>Samples current display viewport resolution (e.g. 1920 &times; 1080) and checks against calibration metadata.</li>
  <li>Provides physical setup tips: position webcam at eye level, sit arm's length (50–70cm) away, ensure front-facing ambient lighting with no blinding backlight.</li>
</ul>

<div class="page-break"></div>

<h3>Phase 4: Calibration Sequence (Calibration.jsx)</h3>
<p>The interactive learning stage where mathematical relationship between eye features and screen coordinates is established:</p>

<div class="diagram-container">
  <div class="diagram-title">Phase 4: 33-Point Calibration Sequence &amp; Outlier Rejection Loop</div>
  <svg class="diagram-svg" viewBox="0 0 740 330" width="740" height="330">
    <!-- Start -->
    <rect x="280" y="10" width="180" height="38" rx="19" fill="#1e293b" stroke="#0f172a" stroke-width="2"/>
    <text x="370" y="34" font-family="sans-serif" font-size="10" font-weight="700" fill="#ffffff" text-anchor="middle">User Initiates Calibration</text>
    
    <line x1="370" y1="48" x2="370" y2="68" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>
    
    <!-- Init hardware & model -->
    <rect x="230" y="68" width="280" height="42" rx="6" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
    <text x="370" y="86" font-family="sans-serif" font-size="9.5" font-weight="700" fill="#1e293b" text-anchor="middle">Camera Acquisition &amp; WebGL Warmup</text>
    <text x="370" y="100" font-family="sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">Webcam 640x480 @ 30fps | MediaPipe FaceMesh loaded</text>
    
    <line x1="370" y1="110" x2="370" y2="130" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>
    
    <!-- Grid generation -->
    <rect x="230" y="130" width="280" height="42" rx="6" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
    <text x="370" y="148" font-family="sans-serif" font-size="9.5" font-weight="700" fill="#1e293b" text-anchor="middle">33 Screen Targets in Snake Path</text>
    <text x="370" y="162" font-family="sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">25 Training Dots (5x5 Grid) + 8 Held-Out Validation Dots</text>
    
    <line x1="370" y1="172" x2="370" y2="192" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>
    
    <!-- Per dot loop box -->
    <rect x="60" y="192" width="620" height="74" rx="8" fill="#f8fafc" stroke="#6366f1" stroke-width="2" stroke-dasharray="4"/>
    <text x="75" y="210" font-family="sans-serif" font-size="9" font-weight="800" fill="#4f46e5">PER-DOT COLLECTION LOOP:</text>
    
    <!-- Settle -->
    <rect x="80" y="218" width="160" height="38" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>
    <text x="160" y="234" font-family="sans-serif" font-size="9" font-weight="700" fill="#1e293b" text-anchor="middle">1. Settle (700ms)</text>
    <text x="160" y="248" font-family="sans-serif" font-size="8" fill="#64748b" text-anchor="middle">Saccadic frames dropped</text>
    
    <line x1="240" y1="237" x2="270" y2="237" stroke="#6366f1" stroke-width="2" marker-end="url(#arrow)"/>
    
    <!-- Collect -->
    <rect x="270" y="218" width="180" height="38" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>
    <text x="360" y="234" font-family="sans-serif" font-size="9" font-weight="700" fill="#1e293b" text-anchor="middle">2. Capture (&gt;=900ms)</text>
    <text x="360" y="248" font-family="sans-serif" font-size="8" fill="#64748b" text-anchor="middle">Extract 14 features | Filter blinks</text>
    
    <line x1="450" y1="237" x2="480" y2="237" stroke="#6366f1" stroke-width="2" marker-end="url(#arrow)"/>
    
    <!-- Outlier -->
    <rect x="480" y="218" width="180" height="38" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>
    <text x="570" y="234" font-family="sans-serif" font-size="9" font-weight="700" fill="#1e293b" text-anchor="middle">3. Outlier Pruning</text>
    <text x="570" y="248" font-family="sans-serif" font-size="8" fill="#64748b" text-anchor="middle">Median Absolute Deviation (MAD)</text>
    
    <line x1="370" y1="266" x2="370" y2="286" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>
    
    <!-- Train Finish -->
    <rect x="220" y="286" width="300" height="36" rx="6" fill="#10b981" stroke="#059669" stroke-width="2"/>
    <text x="370" y="308" font-family="sans-serif" font-size="10" font-weight="700" fill="#ffffff" text-anchor="middle">Train Ridge Regression Engine (&lt; 1 Second) &rarr; Results</text>
  </svg>
</div>

<p><strong>Detailed Dot Execution Protocol:</strong></p>
<ol>
  <li><strong>Settle Phase (700 ms):</strong> Target dot renders at screen coordinates. The user's eyes require travel latency (saccade) to locate and lock fixation on the dot. All video frames during this 700ms window are intentionally ignored.</li>
  <li><strong>Collection Phase (&ge; 900 ms):</strong> Webcam captures frames at ~30 FPS. For each frame, FaceMesh computes landmarks, 14 features are extracted, and frames where eye openness drops below 70% of running baseline (blinks) are discarded.</li>
  <li><strong>Sample Validation &amp; Outlier Rejection:</strong> A minimum of 15 valid frames are required per dot. Once collected, <strong>Median Absolute Deviation (MAD)</strong> filtering identifies and strips gaze frames where eye wandering occurred. If fewer than 15 valid frames remain, the dot is automatically re-run (up to 2 retries).</li>
</ol>

<div class="page-break"></div>

<h3>Phase 5: Machine Learning Model Training (ridgeModel.js)</h3>
<p>Once all 33 targets are captured, training begins automatically. Unlike iterative deep neural networks that require minutes of gradient descent, Ridge Regression is solved in a few milliseconds via closed-form matrix algebra:</p>

<div class="diagram-container">
  <div class="diagram-title">Phase 5: Hyperparameter Grid Search &amp; Cross-Validation</div>
  <svg class="diagram-svg" viewBox="0 0 740 180" width="740" height="180">
    <!-- Box 1 -->
    <rect x="10" y="40" width="155" height="70" rx="8" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
    <text x="87" y="66" font-family="sans-serif" font-size="9.5" font-weight="700" fill="#1e293b" text-anchor="middle">Dataset Assembly</text>
    <text x="87" y="82" font-family="sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">Feature vectors paired with</text>
    <text x="87" y="96" font-family="sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">normalized (x, y) coordinates</text>
    
    <line x1="165" y1="75" x2="195" y2="75" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>
    
    <!-- Box 2 -->
    <rect x="195" y="40" width="165" height="70" rx="8" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
    <text x="277" y="66" font-family="sans-serif" font-size="9.5" font-weight="700" fill="#1e293b" text-anchor="middle">14 Candidate Models</text>
    <text x="277" y="82" font-family="sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">2 Feature Bases (Linear, Quad)</text>
    <text x="277" y="96" font-family="sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">&times; 7 Regularization &lambda; values</text>
    
    <line x1="360" y1="75" x2="390" y2="75" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>
    
    <!-- Box 3 -->
    <rect x="390" y="40" width="165" height="70" rx="8" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
    <text x="472" y="66" font-family="sans-serif" font-size="9.5" font-weight="700" fill="#1e293b" text-anchor="middle">Leave-One-Point CV</text>
    <text x="472" y="82" font-family="sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">Hides 1 calibration dot,</text>
    <text x="472" y="96" font-family="sans-serif" font-size="8.5" fill="#475569" text-anchor="middle">evaluates hold-out error</text>
    
    <line x1="555" y1="75" x2="585" y2="75" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>
    
    <!-- Box 4 -->
    <rect x="585" y="40" width="145" height="70" rx="8" fill="#10b981" stroke="#059669" stroke-width="2"/>
    <text x="657" y="66" font-family="sans-serif" font-size="9.5" font-weight="700" fill="#ffffff" text-anchor="middle">Optimal Model</text>
    <text x="657" y="82" font-family="sans-serif" font-size="8.5" fill="#ffffff" text-anchor="middle">Refit on all 33 targets</text>
    <text x="657" y="96" font-family="sans-serif" font-size="8.5" fill="#ffffff" text-anchor="middle">Package JSON document</text>
  </svg>
</div>

<p><strong>Mathematical Formulation of Prediction:</strong></p>
<pre><code>screen_x = bias_x + w1 &times; f1 + w2 &times; f2 + ... + wn &times; fn
screen_y = bias_y + w1 &times; f1 + w2 &times; f2 + ... + wn &times; fn</code></pre>
<p>Where weights are solved via Cholesky decomposition: <code>W = (X<sup>T</sup>X + &lambda;I)<sup>-1</sup> X<sup>T</sup>Y</code>.</p>
<ul>
  <li><strong>Linear Basis (14 inputs):</strong> Direct standardized features.</li>
  <li><strong>Quadratic Basis (20 inputs):</strong> Appends 6 polynomial cross-terms (<code>leftIrisX&sup2;</code>, <code>rightIrisX&sup2;</code>, <code>leftIrisX &times; headYaw</code>, etc.) to capture optical distortion near display corners.</li>
</ul>

<h3>Phase 6: Results &amp; Model Diagnostics (Results.jsx)</h3>
<ul>
  <li>Reports performance computed on the <strong>8 independent validation dots</strong> that were never seen during training parameter fits.</li>
  <li>Displays <strong>Mean Absolute Error</strong> in pixels (e.g. <code>58 px</code>) and <strong>Key Hit Rate Percentage</strong> (e.g. <code>87.5%</code>).</li>
  <li>Assigns quality band: <strong>Good</strong> (&ge;85%), <strong>Fair</strong> (70–84%), or <strong>Limited</strong> (&lt;70%).</li>
  <li>Auto-selects recommended keyboard mode: <strong>Direct Mode</strong> for hit rates &ge;70%; <strong>Grouped Mode</strong> (large tiles) for hit rates &lt;70%.</li>
</ul>

<div class="page-break"></div>

<h3>Phase 7: Real-Time Typing Demo (Demo.jsx)</h3>
<p>In this phase, the user operates the typing system using the live real-time pipeline:</p>

<div class="diagram-container">
  <div class="diagram-title">Phase 7: Live Real-Time Per-Frame Gaze Pipeline (~30 FPS / 33ms Cycle)</div>
  <svg class="diagram-svg" viewBox="0 0 740 250" width="740" height="250">
    <!-- Top Row -->
    <!-- 1. Video -->
    <rect x="20" y="20" width="115" height="50" rx="6" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
    <text x="77" y="42" font-family="sans-serif" font-size="9" font-weight="700" fill="#1e293b" text-anchor="middle">1. Camera Frame</text>
    <text x="77" y="56" font-family="sans-serif" font-size="8" fill="#64748b" text-anchor="middle">640x480 @ 30 FPS</text>
    
    <line x1="135" y1="45" x2="160" y2="45" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>
    
    <!-- 2. FaceMesh -->
    <rect x="160" y="20" width="125" height="50" rx="6" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
    <text x="222" y="42" font-family="sans-serif" font-size="9" font-weight="700" fill="#1e293b" text-anchor="middle">2. FaceMesh Model</text>
    <text x="222" y="56" font-family="sans-serif" font-size="8" fill="#64748b" text-anchor="middle">478 3D Landmarks (GPU)</text>
    
    <line x1="285" y1="45" x2="310" y2="45" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>
    
    <!-- 3. Features -->
    <rect x="310" y="20" width="120" height="50" rx="6" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
    <text x="370" y="42" font-family="sans-serif" font-size="9" font-weight="700" fill="#1e293b" text-anchor="middle">3. Feature Engine</text>
    <text x="370" y="56" font-family="sans-serif" font-size="8" fill="#64748b" text-anchor="middle">Extract 14 Numbers</text>
    
    <line x1="430" y1="45" x2="455" y2="45" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>
    
    <!-- 4. Blink -->
    <rect x="455" y="20" width="120" height="50" rx="6" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
    <text x="515" y="42" font-family="sans-serif" font-size="9" font-weight="700" fill="#1e293b" text-anchor="middle">4. Blink Rejection</text>
    <text x="515" y="56" font-family="sans-serif" font-size="8" fill="#64748b" text-anchor="middle">&lt; 70% Openness = Drop</text>
    
    <line x1="575" y1="45" x2="600" y2="45" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>
    
    <!-- 5. Ridge -->
    <rect x="600" y="20" width="120" height="50" rx="6" fill="#f5f3ff" stroke="#7c3aed" stroke-width="2"/>
    <text x="660" y="42" font-family="sans-serif" font-size="9" font-weight="700" fill="#6d28d9" text-anchor="middle">5. Ridge Predict</text>
    <text x="660" y="56" font-family="sans-serif" font-size="8" fill="#7c3aed" text-anchor="middle">Raw (x, y) Viewport</text>

    <!-- Turn around arrow to second row -->
    <path d="M 660 70 L 660 105 L 80 105 L 80 135" fill="none" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>

    <!-- Bottom Row -->
    <!-- 6. Filter -->
    <rect x="20" y="135" width="120" height="50" rx="6" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
    <text x="80" y="157" font-family="sans-serif" font-size="9" font-weight="700" fill="#1e293b" text-anchor="middle">6. One Euro Filter</text>
    <text x="80" y="171" font-family="sans-serif" font-size="8" fill="#64748b" text-anchor="middle">Adaptive Smoothing</text>
    
    <line x1="140" y1="160" x2="165" y2="160" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>
    
    <!-- 7. Hit Test -->
    <rect x="165" y="135" width="125" height="50" rx="6" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
    <text x="227" y="157" font-family="sans-serif" font-size="9" font-weight="700" fill="#1e293b" text-anchor="middle">7. Key Hit Testing</text>
    <text x="227" y="171" font-family="sans-serif" font-size="8" fill="#64748b" text-anchor="middle">2% Hysteresis Border</text>
    
    <line x1="290" y1="160" x2="315" y2="160" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>
    
    <!-- 8. Dwell Accumulator -->
    <rect x="315" y="135" width="135" height="50" rx="6" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
    <text x="382" y="157" font-family="sans-serif" font-size="9" font-weight="700" fill="#1e293b" text-anchor="middle">8. Dwell State Machine</text>
    <text x="382" y="171" font-family="sans-serif" font-size="8" fill="#64748b" text-anchor="middle">Accumulate Fixation Time</text>
    
    <line x1="450" y1="160" x2="480" y2="160" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>
    
    <!-- 9. Decision Selection -->
    <rect x="480" y="130" width="240" height="60" rx="8" fill="#10b981" stroke="#059669" stroke-width="2"/>
    <text x="600" y="155" font-family="sans-serif" font-size="10" font-weight="800" fill="#ffffff" text-anchor="middle">DWELL THRESHOLD REACHED (1.0s)</text>
    <text x="600" y="172" font-family="sans-serif" font-size="8.5" font-weight="600" fill="#f0fdf4" text-anchor="middle">&rarr; Key Selected | Letter Typed | Speech Spoken</text>
  </svg>
</div>

<p><strong>Two Complementary Keyboard Layouts:</strong></p>

<h3>Layout A: Direct 28-Key Layout (For Good Calibration: Hit Rate &ge; 70%)</h3>
<p>Presents all 28 character keys at once in a 7-column &times; 4-row grid, accompanied by action keys at the bottom:</p>

<div class="keyboard-visual">
  <div class="key-row">
    <div class="key-btn">A</div><div class="key-btn">B</div><div class="key-btn">C</div><div class="key-btn">D</div><div class="key-btn">E</div><div class="key-btn">F</div><div class="key-btn">G</div>
  </div>
  <div class="key-row">
    <div class="key-btn">H</div><div class="key-btn">I</div><div class="key-btn">J</div><div class="key-btn">K</div><div class="key-btn">L</div><div class="key-btn">M</div><div class="key-btn">N</div>
  </div>
  <div class="key-row">
    <div class="key-btn">O</div><div class="key-btn">P</div><div class="key-btn">Q</div><div class="key-btn">R</div><div class="key-btn">S</div><div class="key-btn">T</div><div class="key-btn">U</div>
  </div>
  <div class="key-row">
    <div class="key-btn">V</div><div class="key-btn">W</div><div class="key-btn">X</div><div class="key-btn">Y</div><div class="key-btn">Z</div><div class="key-btn">.</div><div class="key-btn">?</div>
  </div>
  <div class="key-row" style="margin-top: 4px;">
    <div class="key-btn key-action">SPACE (1.0x)</div>
    <div class="key-btn key-action">DELETE (1.0x)</div>
    <div class="key-btn key-action key-danger">CLEAR (1.6x)</div>
    <div class="key-btn key-action">SPEAK (1.2x)</div>
    <div class="key-btn key-action key-danger">ALERT (1.6x)</div>
  </div>
</div>

<h3>Layout B: Grouped Two-Step Layout (For Fair/Limited Calibration: Hit Rate &lt; 70%)</h3>
<p>Provides huge, easy-to-hit targets for users with challenging camera angles, glasses reflections, or coarse calibration:</p>

<div class="keyboard-visual">
  <div class="key-row">
    <div class="key-tile">A &nbsp; B &nbsp; C &nbsp; D &nbsp; E</div>
    <div class="key-tile">F &nbsp; G &nbsp; H &nbsp; I &nbsp; J</div>
    <div class="key-tile">K &nbsp; L &nbsp; M &nbsp; N &nbsp; O</div>
  </div>
  <div class="key-row" style="margin-top: 4px;">
    <div class="key-tile">P &nbsp; Q &nbsp; R &nbsp; S &nbsp; T</div>
    <div class="key-tile">U &nbsp; V &nbsp; W &nbsp; X &nbsp; Y</div>
    <div class="key-tile">Z &nbsp; . &nbsp; ?</div>
  </div>
</div>
<p style="font-size: 8.5pt; color: #64748b;"><em>Step 1: Fixate on group tile &rarr; Step 2: The tile zooms into individual large letter buttons + a "Back" button.</em></p>

<div class="callout callout-important">
  <div class="callout-title">⚠️ SYSTEM SAFETY NOTE REGARDING THE ALERT ACTION</div>
  The <strong>ALERT</strong> button is strictly a <strong>local audible alarm</strong>. It renders a prominent red alert banner on the host computer, sounds an audio buzzer, and speaks <em>"I need help"</em> via local speech synthesis. It does <strong>not</strong> send cellular emergency notifications or network alerts.
</div>

<div class="page-break"></div>

<!-- ============ SECTION 6 ============ -->
<h1>6. File-by-File Deep Dive</h1>
<p>Exhaustive architectural breakdown of the source codebase located under <code>src/</code>:</p>

<h3>index.html &amp; main.jsx</h3>
<ul>
  <li><code>index.html</code>: Minimal HTML5 host shell containing viewport meta tags and <code>&lt;div id="root"&gt;&lt;/div&gt;</code>.</li>
  <li><code>main.jsx</code>: Boots the React 18 application using <code>ReactDOM.createRoot()</code> inside <code>React.StrictMode</code>.</li>
</ul>

<h3>App.jsx — Master State Machine Router</h3>
<ul>
  <li>Maintains the top-level application state object: <code>screen = { name: 'home' | 'check' | 'calibration' | 'results' | 'demo', props }</code>.</li>
  <li>Houses navigation dispatcher <code>go(name, props)</code>.</li>
  <li>On initial mount, asynchronously initializes <code>modelStore.loadActiveModel()</code> and sets active model metadata.</li>
</ul>

<h3>featureExtractor.js — Geometric Feature Extraction Engine</h3>
<ul>
  <li>Maintains strict mathematical specification identifier: <code>FEATURE_VERSION = 'igaze-landmarks-v3'</code>.</li>
  <li><code>extractGazeFeatures(landmarks, frameSize)</code>: Core pure function. Computes eye canthi vectors, calculates 2D bounding boxes of eyes, evaluates pupil center relative to eye corners, computes head yaw/pitch/roll using spatial trigonometry, and returns <code>Float64Array[14]</code>.</li>
  <li><code>validateFeatureVector(features)</code>: Bounds checker ensuring every value sits within physical human anatomical tolerances (rejects <code>NaN</code>, <code>Infinity</code>, or unrealistic angles).</li>
</ul>

<h3>ridgeModel.js — Closed-Form Machine Learning Solver</h3>
<ul>
  <li><code>fitRidge(samples, { basis, lambda })</code>: Performs feature standardization (zero mean, unit variance), appends polynomial features if quadratic basis is chosen, builds normal equations matrix <code>(X<sup>T</sup>X + &lambda;I)</code>, and solves for weights using numerical <code>choleskySolve()</code>.</li>
  <li><code>predictRaw(params, features)</code>: Projects live feature vector through standardized weights and biases to yield normalized <code>(x, y)</code> screen coordinates.</li>
  <li><code>crossValidate(samples, viewport, options)</code>: Executes Leave-One-Point-Out cross-validation across all calibration dots.</li>
  <li><code>trainGazeRegressor(samples, viewport)</code>: Orchestrates exhaustive grid search across 14 candidate parameter combinations (Linear vs. Quadratic &times; &lambda; values [0.01, 0.05, 0.1, 0.3, 1.0, 3.0, 10.0]), picks lowest cross-validation RMSE, and refits final model on 100% of samples.</li>
</ul>

<h3>calibrationData.js — Data Cleaning &amp; Metrics</h3>
<ul>
  <li><code>isBlink(openness, runningMedian)</code>: Detects blinks when instantaneous palpebral ratio drops below 70% of running baseline.</li>
  <li><code>removeOutliers(frames)</code>: Computes median iris center and Median Absolute Deviation (MAD), discarding frames deviating beyond 2.5 MADs.</li>
  <li><code>evaluate(model, samples, viewport)</code>: Calculates pixel error distributions, Root-Mean-Square Error (RMSE), and key hit rate percentages.</li>
  <li><code>buildValidationCsv(evalResults)</code>: Generates exportable CSV formatted dataset for scientific auditing.</li>
</ul>

<h3>tracker.js — Camera Stream &amp; MediaPipe FaceMesh Lifecycle</h3>
<ul>
  <li><code>loadDetector()</code>: Singleton pattern managing the MediaPipe FaceMesh detector instance, prioritizing WebGL GPU acceleration with automatic fallback to CPU.</li>
  <li><code>requestCamera()</code>: Requests webcam video stream at 640&times;480 resolution, 30 FPS.</li>
  <li><code>warmUpDetector(detector)</code>: Executes one dummy inference cycle on an empty canvas to force GPU shader compilation before user interaction starts, eliminating initial UI stutter.</li>
  <li><code>startFrameLoop(video, detector, onFrame)</code>: Non-overlapping <code>requestAnimationFrame</code> loop that executes inference only when new camera video frames are presented.</li>
</ul>

<h3>filters.js — Adaptive Smoothing &amp; Dwell State Machine</h3>
<ul>
  <li><code>OneEuroFilter</code>: Implementation of Casiez et al.'s 1€ filter. Configured with <code>minCutoff = 0.8 Hz</code> (strong smoothing during slow fixations) and <code>beta = 2.5</code> (low lag during rapid eye saccades).</li>
  <li><code>createDwellSelector({ dwellMs: 1000, graceMs: 250, rearmMs: 200, cooldownMs: 400 })</code>: Robust dwell state machine featuring:
    <ul>
      <li><strong>Grace Period (250 ms):</strong> Forgives blinks or transient single-frame tracking dropouts without resetting accumulated dwell progress.</li>
      <li><strong>Selection Lock &amp; Rearm (200 ms):</strong> Forces user to shift gaze away from a key before that same key can be typed again (prevents endless character repeats).</li>
      <li><strong>Global Cooldown (400 ms):</strong> Enforces brief pause between any two consecutive keystrokes.</li>
    </ul>
  </li>
</ul>

<h3>layout.js — Geometric Screen Layouts &amp; Hit Testing</h3>
<ul>
  <li>Normalizes screen targets into <code>{ id, x, y, width, height }</code> rectangles.</li>
  <li><code>hitTest(point, targets, currentId, stickiness)</code>: Finds target key enclosing gaze coordinates, applying 2% boundary hysteresis if gaze was already hovering over <code>currentId</code>.</li>
  <li><code>createCalibrationPlan(viewport)</code>: Generates 33 target locations in a snake sequence to minimize eye travel fatigue.</li>
</ul>

<h3>modelStore.js — Client Persistence</h3>
<ul>
  <li>Manages active and backup model slots in <code>localStorage</code> (<code>igaze_active_model</code> and <code>igaze_backup_model</code>).</li>
  <li>Provides validation and serialization for importing and exporting <code>.json</code> model files.</li>
</ul>

<div class="page-break"></div>

<!-- ============ SECTION 7 ============ -->
<h1>7. Complete Data Flow Architecture Diagram</h1>
<p>The following architectural diagram illustrates the complete end-to-end data pipeline, demonstrating how physical light entering the webcam is transformed into on-screen typed text and spoken audio entirely within the browser sandbox:</p>

<div class="diagram-container">
  <div class="diagram-title">System Architecture: Complete End-to-End Client Data Flow</div>
  <svg class="diagram-svg" viewBox="0 0 740 520" width="740" height="520">
    <defs>
      <marker id="arrowhead" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#1d4ed8"/>
      </marker>
    </defs>

    <!-- Subgraph: Physical Hardware -->
    <rect x="20" y="20" width="700" height="60" rx="8" fill="#f8fafc" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="4"/>
    <text x="35" y="38" font-family="sans-serif" font-size="9" font-weight="800" fill="#475569">PHYSICAL HARDWARE LAYER</text>
    <rect x="230" y="32" width="280" height="38" rx="6" fill="#1e293b" stroke="#0f172a" stroke-width="1.5"/>
    <text x="370" y="55" font-family="sans-serif" font-size="10" font-weight="700" fill="#ffffff" text-anchor="middle">Standard Laptop Webcam (640&times;480 @ 30 FPS)</text>

    <!-- Connecting line down -->
    <line x1="370" y1="70" x2="370" y2="105" stroke="#1d4ed8" stroke-width="2" marker-end="url(#arrowhead)"/>
    <text x="375" y="92" font-family="sans-serif" font-size="8" fill="#1d4ed8">RGB Video Stream</text>

    <!-- Subgraph: Browser Client Sandbox -->
    <rect x="20" y="105" width="700" height="395" rx="8" fill="#ffffff" stroke="#2563eb" stroke-width="2"/>
    <text x="35" y="125" font-family="sans-serif" font-size="10" font-weight="800" fill="#1d4ed8">LOCAL BROWSER CLIENT SANDBOX (ZERO CLOUD TRANSMISSION)</text>

    <!-- Stage 1: FaceMesh -->
    <rect x="40" y="140" width="310" height="60" rx="6" fill="#eff6ff" stroke="#3b82f6" stroke-width="1.5"/>
    <text x="55" y="160" font-family="sans-serif" font-size="9.5" font-weight="700" fill="#1e293b">1. FaceMesh Neural Network (GPU WebGL)</text>
    <text x="55" y="176" font-family="sans-serif" font-size="8.5" fill="#475569">Detects 478 3D facial landmarks from video frame</text>
    <text x="55" y="190" font-family="sans-serif" font-size="8" fill="#2563eb">Includes 10 iris boundary landmarks (468&ndash;477)</text>

    <line x1="350" y1="170" x2="390" y2="170" stroke="#1d4ed8" stroke-width="2" marker-end="url(#arrowhead)"/>
    <text x="370" y="163" font-family="sans-serif" font-size="7.5" fill="#1d4ed8" text-anchor="middle">Landmarks</text>

    <!-- Stage 2: Feature Extraction -->
    <rect x="390" y="140" width="310" height="60" rx="6" fill="#eff6ff" stroke="#3b82f6" stroke-width="1.5"/>
    <text x="405" y="160" font-family="sans-serif" font-size="9.5" font-weight="700" fill="#1e293b">2. Geometric Feature Extractor</text>
    <text x="405" y="176" font-family="sans-serif" font-size="8.5" fill="#475569">Calculates 14 normalized scalar gaze features</text>
    <text x="405" y="190" font-family="sans-serif" font-size="8" fill="#2563eb">Iris ratios, lid openings, head roll/pitch/yaw, face scale</text>

    <!-- Connector down -->
    <line x1="545" y1="200" x2="545" y2="235" stroke="#1d4ed8" stroke-width="2" marker-end="url(#arrowhead)"/>

    <!-- Stage 3: Blink & Outlier Guard -->
    <rect x="390" y="235" width="310" height="55" rx="6" fill="#fffbeb" stroke="#f59e0b" stroke-width="1.5"/>
    <text x="405" y="254" font-family="sans-serif" font-size="9.5" font-weight="700" fill="#92400e">3. Blink Guard &amp; Outlier Rejection</text>
    <text x="405" y="270" font-family="sans-serif" font-size="8.5" fill="#78350f">Eye openness &lt; 70% median &rarr; discard frame</text>
    <text x="405" y="282" font-family="sans-serif" font-size="8" fill="#b45309">Protects downstream predictor from corrupted eyelid occlusion</text>

    <!-- Connector left -->
    <line x1="390" y1="262" x2="350" y2="262" stroke="#1d4ed8" stroke-width="2" marker-end="url(#arrowhead)"/>
    <text x="370" y="255" font-family="sans-serif" font-size="7.5" fill="#1d4ed8" text-anchor="middle">Valid Vector</text>

    <!-- Stage 4: Ridge Model -->
    <rect x="40" y="235" width="310" height="55" rx="6" fill="#f5f3ff" stroke="#8b5cf6" stroke-width="1.5"/>
    <text x="55" y="254" font-family="sans-serif" font-size="9.5" font-weight="700" fill="#5b21b6">4. Ridge Regression Predictor (Trained Model)</text>
    <text x="55" y="270" font-family="sans-serif" font-size="8.5" fill="#4c1d95">Applies weights &amp; bias &rarr; raw screen coordinates (x, y)</text>
    <text x="55" y="282" font-family="sans-serif" font-size="8" fill="#6d28d9">Adds real-time drift correction via recenter offset</text>

    <!-- Connector down -->
    <line x1="195" y1="290" x2="195" y2="325" stroke="#1d4ed8" stroke-width="2" marker-end="url(#arrowhead)"/>

    <!-- Stage 5: One Euro Filter -->
    <rect x="40" y="325" width="310" height="55" rx="6" fill="#eff6ff" stroke="#3b82f6" stroke-width="1.5"/>
    <text x="55" y="344" font-family="sans-serif" font-size="9.5" font-weight="700" fill="#1e293b">5. One Euro Adaptive Smoothing Filter</text>
    <text x="55" y="360" font-family="sans-serif" font-size="8.5" fill="#475569">Adapts cutoff: heavy smoothing on fixations (no jitter)</text>
    <text x="55" y="372" font-family="sans-serif" font-size="8" fill="#2563eb">Low smoothing on rapid saccades (no perceptual lag)</text>

    <line x1="350" y1="352" x2="390" y2="352" stroke="#1d4ed8" stroke-width="2" marker-end="url(#arrowhead)"/>
    <text x="370" y="345" font-family="sans-serif" font-size="7.5" fill="#1d4ed8" text-anchor="middle">Smooth (x, y)</text>

    <!-- Stage 6: Hit Testing & Dwell -->
    <rect x="390" y="325" width="310" height="55" rx="6" fill="#eff6ff" stroke="#3b82f6" stroke-width="1.5"/>
    <text x="405" y="344" font-family="sans-serif" font-size="9.5" font-weight="700" fill="#1e293b">6. Key Hit Testing &amp; Dwell Selector</text>
    <text x="405" y="360" font-family="sans-serif" font-size="8.5" fill="#475569">2% boundary hysteresis stickiness + grace timer</text>
    <text x="405" y="372" font-family="sans-serif" font-size="8" fill="#2563eb">Accumulates dwell progress bar toward 1.0s trigger</text>

    <!-- Connector down -->
    <line x1="545" y1="380" x2="545" y2="415" stroke="#1d4ed8" stroke-width="2" marker-end="url(#arrowhead)"/>

    <!-- Stage 7: User Interface Actions -->
    <rect x="40" y="415" width="660" height="70" rx="8" fill="#f0fdf4" stroke="#10b981" stroke-width="2"/>
    <text x="55" y="435" font-family="sans-serif" font-size="10" font-weight="800" fill="#047857">7. USER INTERFACE &amp; MULTIMODAL OUTPUT</text>
    <text x="55" y="452" font-family="sans-serif" font-size="9" fill="#065f46">&bull; <strong>Character Append:</strong> Types letter into textarea with caret management</text>
    <text x="55" y="466" font-family="sans-serif" font-size="9" fill="#065f46">&bull; <strong>Speech Output:</strong> Reads completed message via browser Web Speech Synthesis API</text>
    <text x="55" y="480" font-family="sans-serif" font-size="9" fill="#065f46">&bull; <strong>Storage Loop:</strong> Calibrated model saved/restored locally from browser localStorage</text>
  </svg>
</div>

<div class="page-break"></div>

<!-- ============ SECTION 8 ============ -->
<h1>8. The Model File (JSON Structure)</h1>
<p>When an I-Gaze model is trained or exported, it is formatted as a transparent, portable JSON document:</p>

<pre><code>{
  "format": "igaze-ridge-gaze-model",
  "version": 3,
  "featureVersion": "igaze-landmarks-v3",
  "featureNames": [
    "rightIrisX", "rightIrisY", "leftIrisX", "leftIrisY",
    "lidRatio", "eyeOpenness", "headRoll", "headYaw",
    "headPitch", "headYawDepth", "headPitchDepth",
    "faceX", "faceY", "faceScale"
  ],
  "outputCoordinates": "normalized-viewport, origin top-left, x right, y down",
  "createdAt": "2026-10-21T10:30:00.000Z",
  "recommendedMode": "direct",
  "selection": {
    "basis": "quadratic",
    "lambda": 0.3
  },
  "calibration": {
    "viewport": { "width": 1920, "height": 1080 },
    "trainSamples": 450,
    "validationSamples": 120
  },
  "metrics": {
    "trainErrorPx": 35,
    "crossValidationErrorPx": 68,
    "validation": {
      "meanErrorPx": 72,
      "directKeyHitRate": 0.82
    }
  },
  "params": {
    "basis": "quadratic",
    "lambda": 0.3,
    "mean": [0.45, 0.52, 0.44, 0.51, 0.48, 0.28, 0.01, -0.02, 0.05, -0.01, 0.04, 0.51, 0.49, 0.22, ...],
    "std":  [0.08, 0.07, 0.08, 0.07, 0.09, 0.05, 0.04,  0.06, 0.05,  0.04, 0.05, 0.03, 0.04, 0.02, ...],
    "weightsX": [-1.42, 0.15, -1.38, 0.12, 0.05, 0.02, -0.22, 0.85, -0.04, 0.42, -0.02, 0.78, -0.01, 0.11, ...],
    "weightsY": [0.08, 1.82, 0.07, 1.78, 0.95, -0.12, 0.05, 0.02, 1.15, 0.01, 0.65, 0.02, 0.84, -0.25, ...],
    "biasX": 0.502,
    "biasY": 0.498
  }
}</code></pre>

<h3>Anatomy of Key Fields:</h3>
<ul>
  <li><code>featureVersion</code>: Guarantees backward and forward compatibility; models reject mismatched runtime features.</li>
  <li><code>selection</code>: Records the winning mathematical basis (linear vs. quadratic) and regularization parameter &lambda;.</li>
  <li><code>params.mean</code> &amp; <code>params.std</code>: Z-score standardization vectors used to normalize runtime inputs prior to inference.</li>
  <li><code>params.weightsX</code> &amp; <code>params.weightsY</code>: Multipliers that convert features into screen coordinate deltas.</li>
  <li><code>params.biasX</code> &amp; <code>params.biasY</code>: Intercept points aligning predictions to screen center.</li>
</ul>

<div class="page-break"></div>

<!-- ============ SECTION 9 ============ -->
<h1>9. Why Ridge Regression Instead of a Neural Network?</h1>
<p>A central architectural decision in I-Gaze is the choice of <strong>Ridge Regression</strong> over a deep Artificial Neural Network (ANN) for mapping facial features to screen coordinates. The table below outlines the mathematical and practical engineering rationale:</p>

<table>
  <tr><th>Evaluation Criterion</th><th>Ridge Regression (Selected)</th><th>Deep Neural Network (Rejected)</th></tr>
  <tr>
    <td><strong>Effective Training Sample Size</strong></td>
    <td><strong>Excellent for small data:</strong> 33 target dots yield ~33 distinct geometric clusters. Ridge regression fits cleanly without memorization.</td>
    <td><strong>Catastrophic Overfitting:</strong> Deep ANNs require thousands of diverse data points to generalize. With 33 points, ANNs easily overfit.</td>
  </tr>
  <tr>
    <td><strong>Training Execution Speed</strong></td>
    <td><strong>Sub-second (&lt; 100 ms):</strong> Analytical closed-form matrix solution via Cholesky decomposition. Zero iteration loops.</td>
    <td><strong>Slow (&gt; 60 seconds):</strong> Requires hundreds of gradient descent epochs with backpropagation, freezing the browser thread.</td>
  </tr>
  <tr>
    <td><strong>Display Edge Behavior</strong></td>
    <td><strong>Linear Extrapolation:</strong> Smooth continuous linear response that naturally extrapolates out to display corners without warping.</td>
    <td><strong>Sigmoid Squashing:</strong> Nonlinear activation functions tend to squash extreme predictions inward toward the screen center.</td>
  </tr>
  <tr>
    <td><strong>Model Storage Footprint</strong></td>
    <td><strong>~2 Kilobytes:</strong> Lightweight plain JSON file containing small scalar arrays of weights and biases.</td>
    <td><strong>&gt; 500 Kilobytes:</strong> Bulky binary weight files (<code>weights.bin</code>) plus topology JSON definitions.</td>
  </tr>
  <tr>
    <td><strong>Determinism &amp; Debuggability</strong></td>
    <td><strong>100% Deterministic:</strong> Exact closed-form solution with zero random weight initializations. Fully inspectable in plain text.</td>
    <td><strong>Stochastic &amp; Opaque:</strong> Susceptible to local minima, random seed variance, and black-box interpretability issues.</td>
  </tr>
</table>

<!-- ============ SECTION 10 ============ -->
<h1>10. System Limitations &amp; Physical Constraints</h1>
<div class="callout callout-warning">
  <div class="callout-title">⚠️ BIOMECHANICAL &amp; HARDWARE CONSTRAINTS</div>
  <ul>
    <li><strong>Webcam Precision vs. Dedicated Infrared Eye Trackers:</strong> Consumer webcams lack infrared corneal reflection illumination. Anticipate visual accuracy within 1.5&deg;–3.0&deg; of visual angle (approximately 50–90 screen pixels).</li>
    <li><strong>Asymmetric Vertical Accuracy:</strong> Human vertical iris displacement is physically smaller than horizontal displacement and is partially masked by upper and lower eyelids. Horizontal gaze tracking is inherently more accurate than vertical.</li>
    <li><strong>Head Pose Dependency:</strong> Significant translation or tilting after calibration introduces tracking drift. Users must maintain a steady posture or trigger the 2-second <strong>Recenter</strong> procedure.</li>
    <li><strong>Environmental Interference:</strong> Strong backlight (e.g. windows behind user), harsh glare, low-light video noise, and thick eyeglasses with reflective coatings degrade landmark accuracy.</li>
    <li><strong>Viewport Binding:</strong> Gaze regression models are fitted to the screen aspect ratio active during calibration. Changing browser window dimensions requires recalibration.</li>
  </ul>
</div>

<!-- ============ SECTION 11 ============ -->
<h1>11. Commands Reference</h1>
<table>
  <tr><th>Command</th><th>Target Action</th><th>Context / Notes</th></tr>
  <tr><td><code>npm install</code></td><td>Installs all dependencies from package.json</td><td>Executes once upon cloning project</td></tr>
  <tr><td><code>npm run dev</code></td><td>Boots local Vite development server</td><td>Launches interactive app at <code>http://localhost:5173</code></td></tr>
  <tr><td><code>npm test</code></td><td>Runs automated unit test suites</td><td>Executes Vitest tests for math, models, and layout</td></tr>
  <tr><td><code>npm run lint</code></td><td>Static code quality analysis</td><td>Runs OxLint across JavaScript files</td></tr>
  <tr><td><code>npm run build</code></td><td>Generates production distribution bundle</td><td>Compiles optimized bundles into <code>dist/</code> folder</td></tr>
  <tr><td><code>npm run preview</code></td><td>Serves production distribution build</td><td>Tests production artifacts locally before deployment</td></tr>
</table>

<div class="page-break"></div>

<!-- ============ SECTION 12 ============ -->
<h1>12. Executive Summary for Your Guide</h1>
<p>You can use the following concise, academically rigorous summary to introduce and explain the project to your faculty advisor or project guide:</p>

<div class="summary-box">
  <h3>Project Overview &amp; Technical Summary</h3>
  <p>
    <strong>I-Gaze</strong> is an accessible, client-side assistive technology system designed to provide hands-free communication for individuals with severe physical disabilities such as ALS and quadriplegia.
  </p>
  <p>
    The system operates completely within modern web browsers without requiring specialized or expensive infrared hardware. Utilizing Google's <strong>MediaPipe FaceMesh</strong> running via <strong>TensorFlow.js WebGL GPU acceleration</strong>, the application tracks 478 3D facial landmarks from a standard 30 FPS webcam feed.
  </p>
  <p>
    From these landmarks, the engine computes a <strong>14-dimensional geometric feature vector</strong> capturing horizontal/vertical iris positions, palpebral aperture (eyelid opening), 3D head yaw, pitch, and roll, as well as face distance scale.
  </p>
  <p>
    During a rapid 1-minute 33-point interactive calibration sequence, the system trains a <strong>Ridge Regression model</strong> using closed-form Cholesky decomposition and Leave-One-Point-Out cross-validation, selecting between linear and quadratic polynomial bases to map eye features to normalized screen coordinates.
  </p>
  <p>
    During real-time typing, frames undergo <strong>blink rejection</strong>, <strong>One Euro adaptive low-pass filtering</strong> to eliminate physiological jitter without introducing lag, and <strong>hysteresis-padded key hit testing</strong>. Characters are selected via <strong>dwell-time fixation</strong> (1000ms), and completed text is vocalized through the browser's native Speech Synthesis API.
  </p>
  <p>
    <strong>Crucially, all processing is performed locally on the user's device: camera frames never leave the browser sandbox, guaranteeing complete user privacy.</strong>
  </p>
</div>

</body>
</html>
"""

# Write HTML file
output_html_path = r"C:\Users\asus\Desktop\I_Gaze_prototype-main (1)\I_Gaze_prototype-main\I_Gaze_prototype-main\I_Gaze_Project_Analysis_Full.html"
with open(output_html_path, "w", encoding="utf-8") as f:
    f.write(html_content)

print("HTML written successfully. Size:", len(html_content), "bytes")

# Convert to PDF using Chrome Headless
pdf_path = r"C:\Users\asus\Desktop\I_Gaze_prototype-main (1)\I_Gaze_prototype-main\I_Gaze_prototype-main\I_Gaze_Project_Analysis.pdf"
desktop_pdf_path = r"C:\Users\asus\Desktop\I_Gaze_Project_Analysis.pdf"

chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
cmd = [
    chrome_path,
    "--headless=new",
    "--disable-gpu",
    "--no-sandbox",
    f"--print-to-pdf={pdf_path}",
    f"file:///{output_html_path.replace(os.sep, '/')}"
]

print("Executing Chrome headless print-to-pdf...")
res = subprocess.run(cmd, capture_output=True, text=True)
print("Return code:", res.returncode)
print("Stderr:", res.stderr)

if os.path.exists(pdf_path):
    size = os.path.getsize(pdf_path)
    print(f"SUCCESS: Generated {pdf_path} ({size:,} bytes)")
    
    # Also copy a copy directly to Desktop for easiest user access
    import shutil
    shutil.copyfile(pdf_path, desktop_pdf_path)
    print(f"Also copied to Desktop: {desktop_pdf_path}")
else:
    print("ERROR: PDF file was not created!")
