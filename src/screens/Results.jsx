import { useEffect, useMemo, useRef, useState } from "react";
import "./Result.css";

import { downloadModel, downloadText } from "../gaze/modelStore.js";
import { DIRECT_MODE_MIN_HIT_RATE } from "../gaze/calibrationData.js";
import { formatMs, formatPercent, formatPx } from "../ui/format.js";

const CSV_PREVIEW_ROWS = 200;

export default function Results({ result, hasActiveModel, onInstall, onStartDemo, onRecalibrate, onHome }) {
  const { doc, metrics, recommendedMode, timings } = result;
  const validation = metrics.validation;
  const viewport = doc.calibration.viewport;
  const [installState, setInstallState] = useState({ installed: false, error: "" });
  const [showCsv, setShowCsv] = useState(false);
  // Whether a working model existed before this calibration (fixed at mount).
  const [hadModel] = useState(hasActiveModel);
  const autoInstalled = useRef(false);

  const install = async () => {
    try {
      await onInstall(doc);
      setInstallState({ installed: true, error: "" });
    } catch (error) {
      setInstallState({ installed: false, error: error?.message || String(error) });
    }
  };

  // With no working model to protect, install the new one right away.
  useEffect(() => {
    if (hadModel || autoInstalled.current) return;
    autoInstalled.current = true;
    onInstall(doc)
      .then(() => setInstallState({ installed: true, error: "" }))
      .catch((error) => setInstallState({ installed: false, error: error?.message || String(error) }));
  }, [hadModel, onInstall, doc]);

  const quality = validation.directKeyHitRate >= 0.85 ? "good" : validation.directKeyHitRate >= DIRECT_MODE_MIN_HIT_RATE ? "fair" : "limited";
  const csvRows = useMemo(() => result.csv.split("\n").map((line) => line.split(",")), [result.csv]);

  return (
    <main className="results-page">
      <div className="results__inner">
        {/* Top bar with Pill-shaped Back Button */}
        <div className="results__top-bar">
          <button type="button" className="results__back-btn" onClick={onHome}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
              <polyline points="15 18 9 12 15 6" />
            </svg>
            <span>Back</span>
          </button>
        </div>

        {/* Heading: Calibration results */}
        <header className="results__header">
          <h1 className="results__title">
            Calibration <span className="results__title-gradient">results</span>
          </h1>
        </header>

        {/* 1. Accuracy Summary Card */}
        <section className="results__card" aria-labelledby="accuracy-title">
          <div className="results__card-header">
            <h2 id="accuracy-title" className="results__card-title">
              Accuracy at new screen positions
            </h2>
            <span className={`results__badge ${quality === "good" ? "results__badge--success" : quality === "fair" ? "results__badge--warn" : "results__badge--danger"}`}>
              {quality}
            </span>
          </div>

          <p className="results__card-desc">
            Measured on the {doc.calibration.validationTargets} check points, which the evaluation model never saw
            during training ({validation.count} camera frames). Errors are per frame, before smoothing, at your
            screen size of {viewport.width}×{viewport.height} px.
          </p>

          {/* 4 Metric Cards Row */}
          <div className="results__metrics-grid">
            {/* Metric 1 — Mean error */}
            <div className="results__metric-card">
              <div className="results__metric-icon results__metric-icon--1" aria-hidden="true">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <circle cx="12" cy="12" r="10" />
                  <circle cx="12" cy="12" r="6" />
                  <circle cx="12" cy="12" r="2" />
                  <line x1="12" y1="2" x2="12" y2="4" />
                  <line x1="12" y1="20" x2="12" y2="22" />
                  <line x1="2" y1="12" x2="4" y2="12" />
                  <line x1="20" y1="12" x2="22" y2="12" />
                </svg>
              </div>
              <div className="results__metric-content">
                <span className="results__metric-label">Mean error</span>
                <span className="results__metric-value">{formatPx(validation.meanErrorPx)}</span>
                <span className="results__metric-hint">{validation.meanErrorPercentOfDiagonal.toFixed(1)}% of the screen diagonal</span>
              </div>
            </div>

            {/* Metric 2 — Median error */}
            <div className="results__metric-card">
              <div className="results__metric-icon results__metric-icon--2" aria-hidden="true">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <line x1="18" y1="20" x2="18" y2="10" />
                  <line x1="12" y1="20" x2="12" y2="4" />
                  <line x1="6" y1="20" x2="6" y2="14" />
                </svg>
              </div>
              <div className="results__metric-content">
                <span className="results__metric-label">Median error</span>
                <span className="results__metric-value">{formatPx(validation.medianErrorPx)}</span>
                <span className="results__metric-hint">90% of frames within {formatPx(validation.p90ErrorPx)}</span>
              </div>
            </div>

            {/* Metric 3 — Horizontal / vertical MAE */}
            <div className="results__metric-card">
              <div className="results__metric-icon results__metric-icon--3" aria-hidden="true">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <polyline points="15 3 21 3 21 9" />
                  <polyline points="9 21 3 21 3 15" />
                  <line x1="21" y1="3" x2="14" y2="10" />
                  <line x1="3" y1="21" x2="10" y2="14" />
                </svg>
              </div>
              <div className="results__metric-content">
                <span className="results__metric-label">Horizontal / vertical MAE</span>
                <span className="results__metric-value">{formatPx(validation.maeXPx)} / {formatPx(validation.maeYPx)}</span>
                <span className="results__metric-hint">RMSE {formatPx(validation.rmsePx)}</span>
              </div>
            </div>

            {/* Metric 4 — Frames on the right key */}
            <div className="results__metric-card">
              <div className="results__metric-icon results__metric-icon--4" aria-hidden="true">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <rect x="3" y="3" width="7" height="7" rx="1.5" />
                  <rect x="14" y="3" width="7" height="7" rx="1.5" />
                  <rect x="14" y="14" width="7" height="7" rx="1.5" />
                  <rect x="3" y="14" width="7" height="7" rx="1.5" />
                </svg>
              </div>
              <div className="results__metric-content">
                <span className="results__metric-label">Frames on the right key</span>
                <span className="results__metric-value">{formatPercent(validation.directKeyHitRate)} / {formatPercent(validation.groupedKeyHitRate)}</span>
                <span className="results__metric-hint">all-keys layout / large-tile layout</span>
              </div>
            </div>
          </div>

          {/* Informational Notice Box */}
          <div className="results__notice" role="status">
            <div className="results__notice-icon" aria-hidden="true">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="12" cy="12" r="10" />
                <line x1="12" y1="16" x2="12" y2="12" />
                <line x1="12" y1="8" x2="12.01" y2="8" />
              </svg>
            </div>
            <p className="results__notice-text">
              {recommendedMode === "direct"
                ? "Accuracy is good enough for the full keyboard. The demo starts with all keys visible."
                : "At this accuracy, small keys would often be missed, so the demo starts with the two-step layout of large tiles. You can switch layouts in the demo."}
            </p>
          </div>
        </section>

        {/* 2. Details Card */}
        <section className="results__card" aria-labelledby="details-title">
          <div className="results__card-header">
            <h2 id="details-title" className="results__card-title">Details</h2>
          </div>

          {/* Two-Column Details Grid */}
          <div className="results__details-grid">
            {/* Left Column 1: Error on training points */}
            <div className="results__detail-row">
              <div className="results__detail-left">
                <div className="results__detail-icon" aria-hidden="true">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <circle cx="12" cy="12" r="10" />
                    <circle cx="12" cy="12" r="4" />
                    <line x1="12" y1="2" x2="12" y2="6" />
                    <line x1="12" y1="18" x2="12" y2="22" />
                    <line x1="2" y1="12" x2="6" y2="12" />
                    <line x1="18" y1="12" x2="22" y2="12" />
                  </svg>
                </div>
                <span className="results__detail-label">Error on training points (in-sample)</span>
              </div>
              <span className="results__detail-value">{formatPx(metrics.trainErrorPx)}</span>
            </div>

            {/* Right Column 1: Leave-one-point-out cross-validation */}
            <div className="results__detail-row">
              <div className="results__detail-left">
                <div className="results__detail-icon" aria-hidden="true">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M3 7V5a2 2 0 0 1 2-2h2" />
                    <path d="M17 3h2a2 2 0 0 1 2 2v2" />
                    <path d="M21 17v2a2 2 0 0 1-2 2h-2" />
                    <path d="M7 21H5a2 2 0 0 1-2-2v-2" />
                    <circle cx="12" cy="12" r="3" />
                    <line x1="12" y1="6" x2="12" y2="8" />
                    <line x1="12" y1="16" x2="12" y2="18" />
                  </svg>
                </div>
                <span className="results__detail-label">Leave-one-point-out cross-validation</span>
              </div>
              <span className="results__detail-value">{formatPx(metrics.crossValidationErrorPx)}</span>
            </div>

            {/* Left Column 2: Held-out check points */}
            <div className="results__detail-row">
              <div className="results__detail-left">
                <div className="results__detail-icon" aria-hidden="true">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <rect x="3" y="3" width="7" height="7" rx="1.5" />
                    <rect x="14" y="3" width="7" height="7" rx="1.5" />
                    <rect x="14" y="14" width="7" height="7" rx="1.5" />
                    <rect x="3" y="14" width="7" height="7" rx="1.5" />
                  </svg>
                </div>
                <span className="results__detail-label">Held-out check points</span>
              </div>
              <span className="results__detail-value">{formatPx(validation.meanErrorPx)}</span>
            </div>

            {/* Right Column 2: Model */}
            <div className="results__detail-row">
              <div className="results__detail-left">
                <div className="results__detail-icon" aria-hidden="true">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z" />
                    <polyline points="3.27 6.96 12 12.01 20.73 6.96" />
                    <line x1="12" y1="22.08" x2="12" y2="12" />
                  </svg>
                </div>
                <span className="results__detail-label">Model</span>
              </div>
              <span className="results__detail-value">
                Ridge regression, {doc.selection.basis} features, λ = {doc.selection.lambda}
              </span>
            </div>

            {/* Left Column 3: Samples */}
            <div className="results__detail-row">
              <div className="results__detail-left">
                <div className="results__detail-icon" aria-hidden="true">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <ellipse cx="12" cy="5" rx="9" ry="3" />
                    <path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3" />
                    <path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5" />
                  </svg>
                </div>
                <span className="results__detail-label">Samples</span>
              </div>
              <span className="results__detail-value">
                {doc.calibration.trainSamples} training · {doc.calibration.validationSamples} check
              </span>
            </div>

            {/* Right Column 3: Calibration time */}
            <div className="results__detail-row">
              <div className="results__detail-left">
                <div className="results__detail-icon" aria-hidden="true">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <circle cx="12" cy="12" r="10" />
                    <polyline points="12 6 12 12 16 14" />
                  </svg>
                </div>
                <span className="results__detail-label">Calibration time</span>
              </div>
              <span className="results__detail-value">
                {formatMs(timings.calibrationMs - timings.pausedMs)} active{timings.pausedMs > 0 ? ` (+${formatMs(timings.pausedMs)} paused)` : ""}
              </span>
            </div>

            {/* Left Column 4: Training + validation time */}
            <div className="results__detail-row">
              <div className="results__detail-left">
                <div className="results__detail-icon" aria-hidden="true">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <polyline points="22 12 18 12 15 21 9 3 6 12 2 12" />
                  </svg>
                </div>
                <span className="results__detail-label">Training + validation time</span>
              </div>
              <span className="results__detail-value">{formatMs(timings.trainingMs)}</span>
            </div>
          </div>

          <div className="results__details-footer">
            <p>
              The installed model is refitted on all {doc.calibration.trainTargets + doc.calibration.validationTargets} points
              with the same settings, so it should be at least as accurate as the numbers above. Real use also depends on
              keeping the same posture, lighting and screen size.
            </p>

            <details className="results__expander">
              <summary className="results__expander-summary">
                <span className="results__expander-icon" aria-hidden="true">▶</span>
                <span>Error per check point</span>
              </summary>
              <div className="results__table-container">
                <table className="results__table">
                  <thead>
                    <tr>
                      <th>Point</th>
                      <th>Position</th>
                      <th>Frames</th>
                      <th>Mean error</th>
                      <th>Systematic offset</th>
                    </tr>
                  </thead>
                  <tbody>
                    {validation.perTarget.map((row) => (
                      <tr key={row.group}>
                        <td>{row.group}</td>
                        <td>{Math.round(row.target.x * 100)}%, {Math.round(row.target.y * 100)}%</td>
                        <td>{row.count}</td>
                        <td>{formatPx(row.meanErrorPx)}</td>
                        <td>{formatPx(row.biasPx)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </details>
          </div>
        </section>

        {installState.error && (
          <p className="results__status-msg results__status-msg--danger" role="alert">
            Could not install the model: {installState.error}
          </p>
        )}
        {installState.installed && (
          <p className="results__status-msg results__status-msg--success" role="status">
            The new model is installed in this browser and will be used by the demo.
            {hadModel ? " The previous model is kept as a backup on the home screen." : ""}
          </p>
        )}

        {/* Action Buttons Toolbar */}
        <div className="results__actions">
          {!installState.installed && (
            <button type="button" className="results__btn results__btn--primary" onClick={install}>
              Use this model
            </button>
          )}
          {installState.installed && (
            <button type="button" className="results__btn results__btn--primary" onClick={onStartDemo}>
              Start demo
            </button>
          )}
          <button type="button" className="results__btn" onClick={() => setShowCsv(true)}>
            View validation CSV
          </button>
          <button type="button" className="results__btn" onClick={() => downloadText(result.csv, "igaze-validation.csv", "text/csv;charset=utf-8")}>
            Download CSV
          </button>
          <button type="button" className="results__btn" onClick={() => downloadModel(doc)}>
            Download model
          </button>
          <button type="button" className="results__btn" onClick={onRecalibrate}>
            Recalibrate
          </button>
          <button type="button" className="results__btn" onClick={onHome}>
            {installState.installed ? "Home" : "Discard and go home"}
          </button>
        </div>
      </div>

      {/* Validation CSV Modal Preview */}
      {showCsv && (
        <div className="results__modal-overlay" role="dialog" aria-modal="true" aria-label="Validation CSV">
          <div className="results__modal-dialog">
            <h2 className="results__modal-title">Validation CSV</h2>
            <p className="results__modal-desc">
              split = validation: held-out check-point frames; split = train: in-sample frames. Coordinates are normalized
              (0–1) and in pixels; error_* = prediction − target. Showing {Math.min(CSV_PREVIEW_ROWS, csvRows.length - 1)} of {csvRows.length - 1} rows.
            </p>
            <div className="results__modal-table-scroll">
              <table className="results__table">
                <thead>
                  <tr>{csvRows[0].map((cell) => <th key={cell}>{cell}</th>)}</tr>
                </thead>
                <tbody>
                  {csvRows.slice(1, CSV_PREVIEW_ROWS + 1).map((row, rowIndex) => (
                    <tr key={rowIndex}>
                      {row.map((cell, cellIndex) => <td key={cellIndex}>{cell}</td>)}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="results__modal-actions">
              <button type="button" className="results__btn" onClick={() => downloadText(result.csv, "igaze-validation.csv", "text/csv;charset=utf-8")}>
                Download CSV
              </button>
              <button type="button" className="results__btn results__btn--primary" onClick={() => setShowCsv(false)} autoFocus>
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </main>
  );
}
