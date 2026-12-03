import { useRef, useState } from "react";
import "./Home.css";
import GazeBackground from "../components/GazeBackground.jsx";
import homeCalibration from "../assets/home-calibration.png";
import homeDemo from "../assets/home-demo.png";

import {
  downloadModel,
  hasPreviousModel,
  installModel,
  readModelFile,
  restorePreviousModel,
} from "../gaze/modelStore.js";
import { readViewport, viewportChanged } from "../gaze/layout.js";
import { formatDate, formatPx } from "../ui/format.js";

export default function Home({ model, onNavigate, onModelChanged }) {
  const fileRef = useRef(null);
  const [notice, setNotice] = useState(null);
  const [previousAvailable, setPreviousAvailable] = useState(() => hasPreviousModel());
  const doc = model.doc;
  const validation = doc?.metrics?.validation;

  const importFile = async (event) => {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) return;
    try {
      const imported = await readModelFile(file);
      installModel(imported);
      await onModelChanged();
      setPreviousAvailable(hasPreviousModel());
      const calibrated = imported.calibration.viewport;
      const current = readViewport();
      const sizeNote = viewportChanged(current, calibrated)
        ? ` It was calibrated at ${calibrated.width}×${calibrated.height} px but this screen area is ${current.width}×${current.height} px, so the gaze point will be offset until you restore that size or recalibrate.`
        : "";
      setNotice({ tone: sizeNote ? "warn" : "success", text: `Imported and installed ${file.name}.${sizeNote}` });
    } catch (error) {
      setNotice({ tone: "danger", text: `Import failed: ${error.message} The current model was not changed.` });
    }
  };

  const restore = async () => {
    try {
      restorePreviousModel();
      await onModelChanged();
      setNotice({ tone: "success", text: "The previous model is active again." });
    } catch (error) {
      setNotice({ tone: "danger", text: error.message });
    }
  };

  return (
    <main className="page">
      <GazeBackground />
      <div className="page__inner">
        <header className="hero">
          <div className="hero__badge">● OPTICAL EYE-TRACKING SYSTEM</div>
          <h1 className="hero__title">I-Gaze</h1>
          <p className="hero__lead">
            Type and communicate with your eyes using a laptop camera. All processing happens on this
            device: no video or images leave the browser.
          </p>
        </header>

        {/* Gaze Model Card */}
        <section className="card model-card" aria-live="polite">
          <div className="model-card__header">
            <div className="model-card__identity">
              <div className="model-card__icon" aria-hidden="true">
                <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M12 2L2 7l10 5 10-5-10-5z" />
                  <path d="M2 17l10 5 10-5" />
                  <path d="M2 12l10 5 10-5" />
                </svg>
              </div>
              <h2 className="card__title">Gaze model</h2>
            </div>
            <div className="model-card__dots" aria-hidden="true">•••</div>
          </div>

          {model.loading ? (
            <div className="model-card__status-bar">
              <p className="muted">Checking for an installed model…</p>
            </div>
          ) : doc ? (
            <dl className="facts">
              <div><dt>Status</dt><dd><span className="pill pill--success">Ready</span> {model.source === "file" ? "deployed default file" : "installed in this browser"}</dd></div>
              <div><dt>Calibrated</dt><dd>{formatDate(doc.createdAt)} at {doc.calibration.viewport.width}×{doc.calibration.viewport.height}</dd></div>
              {validation && (
                <div>
                  <dt>Held-out error</dt>
                  <dd>{formatPx(validation.meanErrorPx)} mean · {Math.round(validation.directKeyHitRate * 100)}% of frames on the right key</dd>
                </div>
              )}
              <div><dt>Keyboard</dt><dd>{doc.recommendedMode === "direct" ? "All keys (accuracy is good enough)" : "Two-step large tiles (recommended for this accuracy)"}</dd></div>
            </dl>
          ) : (
            <div className="model-card__status-bar">
              <p className="muted">{model.message || "No gaze model is installed yet. Run calibration to create one."}</p>
            </div>
          )}
        </section>

        {/* Two-Column Action Cards */}
        <div className="choice-grid">
          {/* Start demo card */}
          <button
            type="button"
            className="choice choice--demo"
            disabled={!doc}
            onClick={() => onNavigate("check", { next: "demo" })}
          >
            <div className="choice__media" aria-hidden="true">
              <img src={homeDemo} alt="" className="choice__image" />
              <div className="choice__overlay" />
            </div>
            <div className="choice__content">
              <div className="choice__icon choice__icon--demo" aria-hidden="true">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M8 5v14l11-7z" />
                </svg>
              </div>
              <span className="choice__title">Start demo</span>
              <span className="choice__text">
                {doc ? "Type with your gaze using the installed model." : "Calibrate first — the demo needs a model."}
              </span>
            </div>
            <span className="choice__arrow" aria-hidden="true">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M5 12h14M12 5l7 7-7 7" />
              </svg>
            </span>
          </button>

          {/* Calibrate card */}
          <button
            type="button"
            className="choice choice--primary choice--calibrate"
            onClick={() => onNavigate("check", { next: "calibration" })}
          >
            <div className="choice__media" aria-hidden="true">
              <img src={homeCalibration} alt="" className="choice__image" />
              <div className="choice__overlay" />
            </div>
            <div className="choice__content">
              <div className="choice__icon choice__icon--calibrate" aria-hidden="true">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <circle cx="12" cy="12" r="9" />
                  <circle cx="12" cy="12" r="3" />
                  <line x1="12" y1="1" x2="12" y2="5" />
                  <line x1="12" y1="19" x2="12" y2="23" />
                  <line x1="1" y1="12" x2="5" y2="12" />
                  <line x1="19" y1="12" x2="23" y2="12" />
                </svg>
              </div>
              <span className="choice__title">{doc ? "Recalibrate" : "Calibrate"}</span>
              <span className="choice__text">
                About one minute. Follow a dot with your eyes; the model trains instantly. Your current
                model stays active until you accept the new one.
              </span>
            </div>
            <span className="choice__arrow" aria-hidden="true">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M5 12h14M12 5l7 7-7 7" />
              </svg>
            </span>
          </button>
        </div>

        {/* Action Toolbar */}
        <div className="toolbar-row">
          <button type="button" className="btn" onClick={() => fileRef.current?.click()}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
              <polyline points="17 8 12 3 7 8" />
              <line x1="12" y1="3" x2="12" y2="15" />
            </svg>
            Import model file…
          </button>
          <input ref={fileRef} type="file" accept="application/json,.json" hidden onChange={importFile} />
          {doc && (
            <button type="button" className="btn" onClick={() => downloadModel(doc)}>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                <polyline points="7 10 12 15 17 10" />
                <line x1="12" y1="15" x2="12" y2="3" />
              </svg>
              Download current model
            </button>
          )}
          {previousAvailable && (
            <button type="button" className="btn" onClick={restore}>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
                <polyline points="1 4 1 10 7 10" />
                <path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10" />
              </svg>
              Restore previous model
            </button>
          )}
        </div>

        {notice && <p className={`notice notice--${notice.tone}`} role="status">{notice.text}</p>}
      </div>
    </main>
  );
}
