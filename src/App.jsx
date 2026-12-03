import { useCallback, useEffect, useState } from "react";

import Home from "./screens/Home.jsx";
import ScreenCheck from "./screens/ScreenCheck.jsx";
import Calibration from "./screens/Calibration.jsx";
import Results from "./screens/Results.jsx";
import Demo from "./screens/Demo.jsx";
import { installModel, loadActiveModel } from "./gaze/modelStore.js";

// Screens: home -> check -> calibration -> results -> demo
//                 check -> demo
export default function App() {
  const [screen, setScreen] = useState({ name: "home" });
  const [model, setModel] = useState({ loading: true, doc: null, source: null, message: "" });

  const applyResult = useCallback((result) => {
    setModel({ loading: false, doc: result.doc, source: result.source ?? null, message: result.message ?? "" });
    return result.doc;
  }, []);

  const refreshModel = useCallback(async () => applyResult(await loadActiveModel()), [applyResult]);

  useEffect(() => {
    let cancelled = false;
    loadActiveModel().then((result) => {
      if (!cancelled) applyResult(result);
    });
    return () => {
      cancelled = true;
    };
  }, [applyResult]);

  const go = useCallback((name, props = {}) => setScreen({ name, ...props }), []);

  const handleInstall = useCallback(async (doc) => {
    installModel(doc);
    await refreshModel();
  }, [refreshModel]);

  switch (screen.name) {
    case "check":
      return (
        <ScreenCheck
          purpose={screen.next}
          modelDoc={model.doc}
          onContinue={() => go(screen.next)}
          onBack={() => go("home")}
        />
      );
    case "calibration":
      return (
        <Calibration
          onCancel={() => go("home")}
          onComplete={(result) => go("results", { result })}
        />
      );
    case "results":
      return (
        <Results
          result={screen.result}
          hasActiveModel={Boolean(model.doc)}
          onInstall={handleInstall}
          onStartDemo={() => go("demo")}
          onRecalibrate={() => go("check", { next: "calibration" })}
          onHome={() => go("home")}
        />
      );
    case "demo":
      return model.doc ? (
        <Demo
          modelDoc={model.doc}
          onExit={() => go("home")}
          onRecalibrate={() => go("check", { next: "calibration" })}
        />
      ) : (
        <Home model={model} onNavigate={go} onModelChanged={refreshModel} />
      );
    default:
      return <Home model={model} onNavigate={go} onModelChanged={refreshModel} />;
  }
}
