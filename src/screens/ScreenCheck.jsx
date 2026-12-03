import { useState } from "react";
import "./ScreenCheck.css";
import calibrateInst1 from "../assets/calibrate-inst1.png";
import calibrateInst2 from "../assets/calibrate-inst2.png";

import { viewportChanged } from "../gaze/layout.js";
import { requestFullscreen, useViewport } from "../hooks/useViewport.js";

const isMac = typeof navigator !== "undefined" && /Mac/i.test(navigator.platform || navigator.userAgent);

/** Full-screen and camera guidance shown before calibration and the demo. */
export default function ScreenCheck({ purpose, modelDoc, onContinue, onBack }) {
  const viewport = useViewport();
  const [error, setError] = useState("");
  const calibrated = modelDoc?.calibration?.viewport;
  const mismatch = purpose === "demo" && calibrated && viewportChanged(viewport, calibrated);

  const enter = async () => {
    setError("");
    try {
      await requestFullscreen();
    } catch (fullscreenError) {
      setError(fullscreenError?.message || "The browser blocked full screen. Use the keyboard shortcut instead.");
    }
  };

  return (
    <main className="screen-check-page">
      <div className="screen-check__inner">
        {/* Top bar with Back Button and Stepper */}
        <div className="screen-check__top-bar">
          <button type="button" className="screen-check__back-top" onClick={onBack}>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M19 12H5M12 19l-7-7 7-7" />
            </svg>
            <span>Back</span>
          </button>
          <div className="screen-check__stepper" aria-hidden="true">
            <span className="screen-check__step screen-check__step--active" />
            <span className="screen-check__step-line" />
            <span className="screen-check__step" />
            <span className="screen-check__step-line" />
            <span className="screen-check__step" />
          </div>
        </div>

        {/* Heading & Subtitle */}
        <header className="screen-check__header">
          <h1 className="screen-check__title">
            Before <span className="screen-check__title-gradient">{purpose === "calibration" ? "calibrating" : "starting the demo"}</span>
          </h1>
          <p className="screen-check__subtitle">
            Follow the steps below to get the best results from I-Gaze.
          </p>
        </header>

        {/* 1. Full Screen Card */}
        <section className="screen-check__card screen-check__card--fullscreen" aria-labelledby="fullscreen-title">
          <div className="screen-check__card-body">
            {/* Left: Monitor Icon Tile */}
            <div className="screen-check__icon-tile" aria-hidden="true">
              <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <rect x="2" y="3" width="20" height="14" rx="2" ry="2" />
                <line x1="8" y1="21" x2="16" y2="21" />
                <line x1="12" y1="17" x2="12" y2="21" />
              </svg>
            </div>

            {/* Center-Left: Content */}
            <div className="screen-check__content">
              <div className="screen-check__card-header">
                <h2 id="fullscreen-title" className="screen-check__card-title">Full screen</h2>
                <span className={`screen-check__badge ${viewport.fullscreen ? "screen-check__badge--on" : "screen-check__badge--off"}`}>
                  {viewport.fullscreen ? "ON" : "OFF"}
                </span>
              </div>

              <p className="screen-check__desc">
                For the best results, use full-screen mode. The app then uses the whole display, and the
                screen area stays the same between calibration and the demo, so the model's coordinates
                line up with the keys.
              </p>

              <ul className="screen-check__list">
                <li>
                  Press the button below, or press <kbd>F11</kbd>
                  {isMac && <> (on a Mac: <kbd>Ctrl</kbd> + <kbd>⌘</kbd> + <kbd>F</kbd>)</>}. Some browsers and keyboards need <kbd>Fn</kbd> + <kbd>F11</kbd>.
                </li>
                <li>To leave full screen, press <kbd>Esc</kbd> or <kbd>F11</kbd> again.</li>
                <li>
                  If full screen is not available, maximize the window and keep it the same size from
                  calibration to demo. The app warns you if the size changes.
                </li>
              </ul>

              {!viewport.fullscreen && (
                <button type="button" className="screen-check__btn-fullscreen" onClick={enter}>
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
                    <polyline points="15 3 21 3 21 9" />
                    <polyline points="9 21 3 21 3 15" />
                    <line x1="21" y1="3" x2="14" y2="10" />
                    <line x1="3" y1="21" x2="10" y2="14" />
                  </svg>
                  <span>Enter full screen</span>
                </button>
              )}

              {error && <p className="notice notice--warn" role="status">{error}</p>}
              <p className="screen-check__telemetry">Current screen area: {viewport.width} × {viewport.height} px</p>
            </div>
          </div>

          {/* Right: Decorative Neon Laptop Illustration */}
          <div className="screen-check__illustration screen-check__illustration--fullscreen" aria-hidden="true">
            <img src={calibrateInst1} alt="" />
          </div>
        </section>

        {/* 2. Camera and Posture Card */}
        <section className="screen-check__card screen-check__card--posture" aria-labelledby="posture-title">
          <div className="screen-check__card-body">
            {/* Left: Camera Icon Tile */}
            <div className="screen-check__icon-tile" aria-hidden="true">
              <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z" />
                <circle cx="12" cy="13" r="4" />
              </svg>
            </div>

            {/* Center-Left: Content */}
            <div className="screen-check__content">
              <h2 id="posture-title" className="screen-check__card-title" style={{ marginBottom: "14px" }}>
                Camera and posture
              </h2>
              <ul className="screen-check__list" style={{ marginBottom: 0 }}>
                <li>Sit about an arm's length from the screen with your face centered in the camera.</li>
                <li>Light your face from the front; avoid a bright window behind you and reflections on glasses.</li>
                <li>Keep your head in a comfortable, steady position. Move your eyes, not your head.</li>
                <li>Recalibrate if you move the laptop, change seats or the lighting changes a lot.</li>
              </ul>
            </div>
          </div>

          {/* Right: Decorative Holographic Wireframe Face Illustration */}
          <div className="screen-check__illustration screen-check__illustration--posture" aria-hidden="true">
            <img src={calibrateInst2} alt="" />
          </div>
        </section>

        {mismatch && (
          <p className="notice notice--warn" role="status">
            This model was calibrated at {calibrated.width} × {calibrated.height} px, but the screen area is now{" "}
            {viewport.width} × {viewport.height} px. {calibrated.fullscreen && !viewport.fullscreen ? "Enter full screen again, " : "Restore the original window size, "}
            or recalibrate — otherwise the gaze point will be offset.
          </p>
        )}

        {/* Bottom Right Aligned Actions */}
        <div className="screen-check__actions">
          <button type="button" className="screen-check__btn-back" onClick={onBack}>
            Back
          </button>
          <button type="button" className="screen-check__btn-continue" onClick={onContinue} autoFocus>
            <span>{viewport.fullscreen ? "Continue in full screen" : "Continue without full screen"}</span>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M5 12h14M12 5l7 7-7 7" />
            </svg>
          </button>
        </div>
      </div>
    </main>
  );
}
