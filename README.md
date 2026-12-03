# 👁️ I-Gaze: Browser-Based Webcam Eye-Gaze Communication Platform

<div align="center">

![I-Gaze Banner](src/assets/home-demo.png)

[![React 19](https://img.shields.io/badge/React-19.2-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-8.3-646CFF?logo=vite&logoColor=white)](https://vitejs.dev/)
[![TensorFlow.js](https://img.shields.io/badge/TensorFlow.js-4.22-FF6F00?logo=tensorflow&logoColor=white)](https://www.tensorflow.org/js)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-FaceMesh_478_Landmarks-0078D4?logo=google&logoColor=white)](https://developers.google.com/mediapipe)
[![Tests Passing](https://img.shields.io/badge/Tests-19%2F19%20Passing-success?logo=node.js&logoColor=white)](tests/)
[![Three.js](https://img.shields.io/badge/Three.js-0.186-black?logo=three.js&logoColor=white)](https://threejs.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Privacy: 100% Local](https://img.shields.io/badge/Privacy-100%25%20On--Device-brightgreen)](#-privacy--security-by-design)

**Zero-hardware, privacy-first augmentative and alternative communication (AAC) interface powered by webcam iris tracking and client-side machine learning.**

[Key Features](#-key-features) • [How It Works](#-how-it-works) • [System Architecture](#-system-architecture) • [Getting Started](#-getting-started) • [Usage Guide](#-step-by-step-usage-guide) • [Technical Specifications](#-technical-specifications) • [Testing](#-testing--quality-assurance)

</div>

---

## 📌 Overview

**I-Gaze** is an open-source assistive communication system engineered to enable individuals with severe motor disabilities, speech impairments, or neuromuscular conditions (such as ALS, quadriplegia, and cerebral palsy) to type, synthesize speech, and trigger alerts using **only eye movements** captured through a standard consumer webcam.

Unlike conventional commercial eye-tracking systems that demand specialized, costly infrared illuminators and custom hardware dongles, **I-Gaze operates entirely within modern web browsers** using commodity hardware. By synthesizing high-density facial landmark detection with regularized machine learning and jitter-filtering mathematics, I-Gaze brings accessible gaze-typing to any laptop or desktop computer.

### 🛡️ Privacy & Security by Design
- **100% Client-Side Processing**: Every camera frame is captured and processed strictly in browser memory via WebGL acceleration.
- **Zero Cloud Transmission**: Video feeds and biometric facial landmarks **never leave your local device**.
- **Offline Capable**: Once model weights are cached on the initial launch, the application functions completely offline without active internet connectivity.

---

## ✨ Key Features

| Capability | Description |
| :--- | :--- |
| **Commodity Hardware Gaze** | Runs on any standard built-in or external USB webcam (640×480 or higher). |
| **Sub-Minute Calibration** | Interactive 33-point target calibration (25 training + 8 holdout validation targets) completed in ~60 seconds. |
| **Real-Time Accuracy Diagnostics** | Automated Leave-One-Point-Out Cross-Validation (LOOCV), holdout error reporting, hit-rate probability estimation, and exportable CSV telemetry. |
| **Adaptive Layout Engine** | Dynamically toggles between a direct **28-key full keyboard** and a **2-step hierarchical layout** (6 high-tolerance regional clusters) based on empirical user accuracy. |
| **Anti-Jitter Signal Smoothing** | Dual-stage **One Euro ($1€$) Filter** dampens stationary micro-saccades and pupil tremor while maintaining zero lag during quick intentional gaze shifts. |
| **Intentional Dwell-Time Typing** | Radial progress indicators with adaptive dwell intervals (default 1.0s) and hysteresis locks to eliminate the "Midas Touch" problem (unintended selections). |
| **Assistive Voice & Alert Suite** | Native browser Text-to-Speech (TTS) engine integration for audible phrase synthesis and an emergency auditory alarm trigger. |
| **Head-Pose Drift Invariance** | Decouples facial orientation (yaw, pitch, roll) and distance from ocular pupil vectors, featuring an instant 2-second "Recenter" target to correct slight posture shifts. |
| **Headless Simulator Mode** | Built-in mouse-driven iris simulation (`?simulate`) for rapid algorithmic testing, UI design, and automated headless validation. |

---

## 🔬 How It Works

```mermaid
flowchart LR
    A["Webcam Feed\n640x480 @ 30fps"] --> B["MediaPipe FaceMesh\n478 3D Landmarks"]
    B --> C["Feature Extractor\n14 Normalized Metrics"]
    C --> D["Ridge Regression Engine\nLinear / Quadratic LOOCV"]
    D --> E["Screen Coordinates\nNormalized [0, 1] Viewport"]
    E --> F["One Euro Filter\nAdaptive Jitter Damping"]
    F --> G["Hit-Testing & Hysteresis\nKey Boundary Checks"]
    G --> H["Dwell State Machine\n1.0s Dwell + Lockout"]
    H --> I["Typed Output / TTS / Alert"]
```

### The 6-Stage Gaze Pipeline

1. **Facial & Iris Landmark Detection**:
   Using `@mediapipe/face_mesh` compiled to TensorFlow.js WebGL backend, the system tracks 478 3D facial landmarks at up to 60 FPS, isolating 5 dedicated iris landmarks per eye (4 boundary points + 1 pupil center).
2. **14-Dimensional Invariant Feature Vector**:
   Raw pixel coordinates are transformed into scale-invariant, distance-invariant, and roll-compensated features:
   - Relative iris horizontal and vertical offsets inside each eye's local coordinate frame.
   - Eyelid aperture ratio and eye openness metrics (used for active blink suppression).
   - Head orientation angles (Euler Roll, Pitch, and Yaw).
   - Facial bounding centroid and volumetric scale relative to the webcam viewport.
3. **Leave-One-Point-Out Ridge Regression**:
   Calibration data fits an $L_2$-regularized linear or quadratic polynomial model mapping iris/head features to screen coordinate space $(X, Y) \in [0, 1]^2$. Model complexity is autonomously selected based on cross-validation performance.
4. **Outlier & Saccade Filtering**:
   Calibration samples undergo Tukey interquartile range (IQR) and blink rejection, discarding glances away from target centers.
5. **One Euro Dynamic Filtering**:
   Real-time coordinate streams pass through a calibrated $1€$ filter with dynamic cutoff frequencies, eliminating high-frequency tremor during fixation while instantly tracking high-velocity saccadic jumps.
6. **Hysteresis Dwell Selection**:
   Keys require continuous fixation over an adjustable dwell period (0.6s – 1.8s). A selection triggers a transient lockout preventing repeat-fire errors until the gaze leaves the key boundary.

---

## 🏗️ System Architecture & File Structure

```
I_Gaze_prototype/
├── public/
│   ├── favicon.ico
│   └── models/               # Pre-trained default model configurations
├── src/
│   ├── assets/               # Interface artwork, diagrams, and media
│   ├── components/
│   │   ├── GazeBackground.jsx # Three.js interactive ambient background
│   │   └── GazeBackground.css
│   ├── gaze/                 # Core Algorithmic & Mathematical Modules
│   │   ├── calibrationData.js# Outlier rejection, IQR filters, telemetry & CSV exporter
│   │   ├── featureExtractor.js# 14-feature geometric contract & landmark transformation
│   │   ├── filters.js        # One Euro filter implementation & dwell selection state machine
│   │   ├── layout.js         # Viewport coordinate mappings, keyboard grids, hit testing
│   │   ├── modelStore.js     # localStorage model persistence, JSON schema validation
│   │   ├── ridgeModel.js     # Ridge regression, polynomial expansions, LOOCV fitting
│   │   ├── simulator.js      # Mouse-driven synthetic eye/iris feature simulator
│   │   └── tracker.js        # MediaPipe detector lifecycle, WebGL pipeline & frame loops
│   ├── hooks/
│   │   ├── useGazeTracker.js # Reactive React hook managing tracking loops and states
│   │   └── useViewport.js   # Dynamic screen aspect ratio and resolution observer
│   ├── screens/              # Accessible Multi-Step User Experience
│   │   ├── Home.jsx          # Dashboard, model status, and navigation
│   │   ├── ScreenCheck.jsx   # Fullscreen alignment, camera framing, posture checks
│   │   ├── Calibration.jsx   # 33-point interactive training procedure
│   │   ├── Results.jsx       # Diagnostic charts, accuracy verification, model manager
│   │   └── Demo.jsx          # AAC keyboard interface with TTS & dwell feedback
│   ├── ui/
│   │   └── format.js         # Numeric formatting and visual helper utilities
│   ├── App.jsx               # Root application router and global state provider
│   ├── index.css             # High-contrast accessible styling
│   └── main.jsx              # React 19 bootstrap entrypoint
├── tests/                    # Comprehensive Automated Test Suite
│   ├── calibrationData.test.js
│   ├── featureExtractor.test.js
│   ├── filters.test.js
│   ├── layout.test.js
│   ├── modelStore.test.js
│   └── ridgeModel.test.js
├── legacy/                   # Historical reference implementations
├── package.json
├── vite.config.js
└── run-project.bat           # One-click Windows startup script
```

---

## 🚀 Getting Started

### Prerequisites
- **Node.js**: Version `20.0.0` or higher
- **Browser**: Modern Chromium-based browser (Google Chrome or Microsoft Edge recommended for optimized WebGL MediaPipe execution). Firefox works but exhibits lower WebGL throughput.
- **Webcam**: Any built-in or USB webcam (720p @ 30fps recommended).

### Installation

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/Devakumar-A/I_Gaze_prototype.git
   cd I_Gaze_prototype
   ```

2. **Install Dependencies**:
   ```bash
   npm install
   ```

3. **Launch the Development Server**:
   ```bash
   npm run dev
   ```
   Open your browser to `http://localhost:5173`.

> 💡 **Windows Quickstart**: Double-click `run-project.bat`. The script automatically checks Node.js, installs missing dependencies, compiles the dev server, and opens your default browser.

---

## 📖 Step-by-Step Usage Guide

<div align="center">
  <img src="src/assets/home-calibration.png" width="48%" alt="Calibration Overview" />
  <img src="src/assets/calibrate.png" width="48%" alt="Interactive Calibration Target" />
</div>

### 1. Pre-Flight Setup & Positioning
- Ensure your room has even ambient lighting. Avoid sharp backlighting or direct sun behind your head.
- Position your webcam at eye level, roughly 50–70 cm (arm's length) from your face.
- Launch the application and select **Start Calibration**. Press **F11** or click **Enter Full Screen** for maximal tracking accuracy.

### 2. Fast 33-Point Calibration
- The system sequentially renders **33 visual fixation targets**:
  - **25 Training Points**: Spread across an even 5×5 viewport grid covering screen extremities.
  - **8 Check Points**: Interleaved at unseen test coordinates to compute genuine generalization error.
- Fixate on the pulsating center of each point until its progress ring completes (~1.2s per point).
- *Need a break?* Press the **Spacebar** or click **Pause** at any time. Completed points are preserved.

### 3. Review Accuracy Diagnostics
- Model training executes in **< 150 ms** directly inside the browser.
- The **Results** dashboard displays:
  - **Mean Angular / Coordinate Error**: Euclidean distance on unseen validation targets.
  - **Predicted Key Accuracy**: Monte Carlo simulated hit probability on virtual keyboard buttons.
  - **Validation Telemetry CSV**: Raw target coordinates vs. predicted coordinates available for inspection or download.
- Click **Use this model** to save it to browser storage.

### 4. Gaze Typing & Interaction
- Navigate to the **Typing Demo**.
- **Fixate on a Key**: A radial dwell bar fills as you hold your gaze (1.0s default). Once filled, the letter commits.
- **Available Actions**:
  - `A–Z`: Character input.
  - `SPACE` / `DELETE`: Text editing.
  - `CLEAR`: Reset buffer (protected with longer 2.0s dwell to prevent accidental wipes).
  - `SPEAK`: Synthesize the written sentence via the browser SpeechSynthesis API.
  - `ALERT`: Trigger an immediate audible local siren for urgent assistance.
  - `RECENTER`: Stare at the center recalibration dot for 2.0s to nullify constant drift from posture changes.

---

## ⌨️ Adaptive Keyboard Layouts

Depending on your measured calibration accuracy and display resolution, I-Gaze provides two typing paradigms:

```
┌────────────────────────────────────────────────────────┐
│ [ A ] [ B ] [ C ] [ D ] [ E ] [ F ] [ G ] [ H ] [ I ]  │
│ [ J ] [ K ] [ L ] [ M ] [ N ] [ O ] [ P ] [ Q ] [ R ]  │  DIRECT 28-KEY LAYOUT
│ [ S ] [ T ] [ U ] [ V ] [ W ] [ X ] [ Y ] [ Z ]        │  (High Accuracy)
│ [   SPACE   ] [  DELETE  ] [  SPEAK  ] [  ALERT  ]     │
└────────────────────────────────────────────────────────┘

┌────────────────────────────┬───────────────────────────┐
│        [ A  B  C  D ]      │       [ E  F  G  H ]      │  2-STEP HIERARCHICAL
├────────────────────────────┼───────────────────────────┤  (High Tolerance /
│        [ I  J  K  L ]      │       [ M  N  O  P ]      │   Lower Accuracy)
├────────────────────────────┼───────────────────────────┤
│        [ Q  R  S  T ]      │     [ U  V  W  X  Y  Z ]  │
└────────────────────────────┴───────────────────────────┘
```

1. **Direct 28-Key Layout**: Fast, single-dwell input suitable for calibrated systems with $< 40\text{px}$ average error.
2. **2-Step Hierarchical Layout**: First fixate on a broad letter cluster (e.g., `A–D`), which expands into an oversized 4-key selection stage. Minimizes misclicks under challenging lighting or low webcam fidelity.

---

## 🛠️ Development & Simulation

### Hardware-Free Simulator
Test and develop without a webcam using the integrated input synthesizer:
```bash
# Launch dev server
npm run dev
```
Navigate to: `http://localhost:5173/?simulate`
- **Cursor Tracking**: Iris orientation dynamically tracks your mouse cursor.
- **`B` Key**: Triggers a simulated blink (eye aperture contraction).
- **`F` Key**: Simulates transient face loss / occlusion.

### Available Scripts

| Command | Action |
| :--- | :--- |
| `npm run dev` | Starts Vite local development server at `localhost:5173`. |
| `npm test` | Executes the 19 automated unit tests using Node.js test runner. |
| `npm run lint` | Runs `oxlint` high-speed static code analysis. |
| `npm run build` | Bundles and minifies client application into `dist/`. |
| `npm run preview` | Serves production build locally for verification. |

---

## 🧪 Testing & Quality Assurance

I-Gaze maintains rigorous unit testing across core mathematical, spatial, and state-machine modules:

```bash
npm test
```

```
TAP version 13
ok 1 - feature contract: names, ranges and validation agree
ok 2 - iris features respond to gaze and are invariant to face scale, position and roll
ok 3 - extractor rejects missing landmarks and missing frame size
ok 4 - ridge regression recovers a known mapping and generalizes to unseen positions
ok 5 - predictions near the edges are not compressed toward the center
ok 6 - cross-validation holds out whole targets
ok 7 - full training pipeline produces a valid, self-describing model document and CSV
ok 8 - model validation rejects old TF.js files, other feature versions and corrupt numbers
ok 9 - outlier removal drops glances away but keeps the fixation cluster
ok 10 - layout targets stay inside the viewport and never overlap
ok 11 - calibration covers every region the demo uses, including corners
ok 12 - hit testing uses gaps, hysteresis and edge clamping
ok 13 - viewport change detection
ok 14 - one euro filter smooths jitter but follows large moves quickly
ok 15 - dwell selects once per look, survives blinks and needs re-entry to repeat
ok 16 - a downloaded model file imports unchanged (export and import use one format)
ok 17 - legacy TF.js files are rejected with a specific explanation
ok 18 - each kind of invalid file gets its own message
ok 19 - a failed import never replaces the working model; backup and restore still work

1..19
# tests 19 | pass 19 | fail 0
```

---

## ⚠️ Limitations & Best Practices

- **Webcam vs. Infrared Trackers**: Commodity RGB webcams do not have infrared glint reflection sensors. Expect an accuracy envelope of approximately $1^\circ - 2.5^\circ$ visual angle.
- **Lighting Sensitivity**: Strong backlight or uneven shadows across the eye sockets can degrade landmark precision. Warm, diffused frontal lighting yields optimal results.
- **Eyewear**: Heavy refractive prescriptions, bifocals, or anti-reflective coating glare can occasionally introduce iris jitter.
- **Head Movement**: Minor natural head bobbing is compensated by the 14-feature head-pose tracker, but large posture changes benefit from a quick 2-second **Recenter** or re-calibration.

---

## 📄 License

This project is licensed under the [MIT License](LICENSE) — free for personal, academic, and commercial use.

---

<div align="center">
<sub>Engineered with care for accessibility, privacy, and universal digital inclusion.</sub>
</div>
