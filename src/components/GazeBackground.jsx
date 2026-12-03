import { useEffect, useRef, useState } from "react";
import * as THREE from "three";
import "./GazeBackground.css";

/**
 * Creates a circular glowing particle texture with soft gaussian falloff.
 * Smooth, elegant, non-blinding.
 */
function createSoftParticleTexture() {
  const canvas = document.createElement("canvas");
  canvas.width = 64;
  canvas.height = 64;
  const ctx = canvas.getContext("2d");
  if (!ctx) return null;

  const gradient = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
  gradient.addColorStop(0, "rgba(255, 255, 255, 0.95)");
  gradient.addColorStop(0.2, "rgba(6, 182, 212, 0.75)");
  gradient.addColorStop(0.55, "rgba(37, 99, 235, 0.3)");
  gradient.addColorStop(0.85, "rgba(124, 58, 237, 0.08)");
  gradient.addColorStop(1, "rgba(0, 0, 0, 0)");

  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, 64, 64);

  const texture = new THREE.CanvasTexture(canvas);
  texture.needsUpdate = true;
  return texture;
}

/**
 * Custom shader material for the 3D elliptical optical tunnel rings.
 * Pure Electric Cyan -> Deep Sapphire -> Royal Violet.
 * Strictly NO white saturation, NO pinks, NO harsh rim bloom.
 */
function createRefinedRingMaterial() {
  return new THREE.ShaderMaterial({
    uniforms: {
      uTime: { value: 0 },
      uGlowIntensity: { value: 0.85 },
    },
    vertexShader: `
      varying vec3 vPosition;
      varying vec3 vNormal;
      void main() {
        vPosition = position;
        vNormal = normalize(normalMatrix * normal);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: `
      uniform float uTime;
      uniform float uGlowIntensity;
      varying vec3 vPosition;
      varying vec3 vNormal;

      void main() {
        float angle = atan(vPosition.y, vPosition.x);
        float normAngle = (angle + 3.14159265) / (2.0 * 3.14159265);

        // Calibrated colors: Electric Cyan (#00d4ff) -> Deep Sapphire (#1244c5) -> Royal Violet (#7024cc)
        vec3 colCyan   = vec3(0.0, 0.83, 1.0);
        vec3 colBlue   = vec3(0.07, 0.27, 0.77);
        vec3 colViolet = vec3(0.44, 0.14, 0.80);

        vec3 color;
        if (normAngle < 0.5) {
          color = mix(colCyan, colBlue, normAngle * 2.0);
        } else {
          color = mix(colBlue, colViolet, (normAngle - 0.5) * 2.0);
        }

        // Restrained smooth rim lighting (soft fresnel, never harsh)
        float rim = 1.0 - abs(dot(vNormal, vec3(0.0, 0.0, 1.0)));
        rim = pow(rim, 2.5) * 0.40;

        // Subtle traveling pulse along the ring
        float pulse = sin(normAngle * 6.0 - uTime * 0.8) * 0.08 + 0.92;

        vec3 finalColor = color * (0.75 + rim) * pulse * uGlowIntensity;
        float alpha = clamp(0.35 + rim * 0.5, 0.0, 0.8);

        gl_FragColor = vec4(finalColor, alpha);
      }
    `,
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    side: THREE.DoubleSide,
  });
}

/**
 * Creates soft volumetric atmospheric light beam texture
 */
function createLightBeamTexture() {
  const canvas = document.createElement("canvas");
  canvas.width = 128;
  canvas.height = 256;
  const ctx = canvas.getContext("2d");
  if (!ctx) return null;

  const gradient = ctx.createLinearGradient(0, 0, 0, 256);
  gradient.addColorStop(0, "rgba(14, 165, 233, 0.22)");
  gradient.addColorStop(0.3, "rgba(59, 130, 246, 0.14)");
  gradient.addColorStop(0.7, "rgba(124, 58, 237, 0.05)");
  gradient.addColorStop(1, "rgba(0, 0, 0, 0)");

  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, 128, 256);

  const texture = new THREE.CanvasTexture(canvas);
  texture.needsUpdate = true;
  return texture;
}

export default function GazeBackground() {
  const containerRef = useRef(null);
  const [webGlSupported, setWebGlSupported] = useState(true);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    // Check WebGL availability
    const testCanvas = document.createElement("canvas");
    const gl = testCanvas.getContext("webgl") || testCanvas.getContext("experimental-webgl");
    if (!gl) {
      setWebGlSupported(false);
      return;
    }

    const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const speedMultiplier = prefersReducedMotion ? 0.2 : 1.0;

    let width = container.clientWidth || window.innerWidth;
    let height = container.clientHeight || window.innerHeight;

    // Scene & Fog
    const scene = new THREE.Scene();
    scene.fog = new THREE.FogExp2(0x000000, 0.012);

    const camera = new THREE.PerspectiveCamera(50, width / height, 0.1, 1000);
    camera.position.set(0, 0.5, 36);

    const renderer = new THREE.WebGLRenderer({
      antialias: true,
      alpha: true,
      powerPreference: "high-performance",
    });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(width, height);
    renderer.setClearColor(0x000000, 1);
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.domElement.className = "gaze-background-canvas";
    container.appendChild(renderer.domElement);

    const pointTexture = createSoftParticleTexture();
    const beamTexture = createLightBeamTexture();

    // =========================================================================
    // LAYER A — REFINED 3D OPTICAL TUNNEL & ORBITAL RINGS
    // Centered at y: 6.8 (directly behind the I-Gaze portal)
    // Deep perspective corridor + outer sweeping boundary rings
    // =========================================================================
    const tunnelGroup = new THREE.Group();
    tunnelGroup.position.set(0, 6.4, -10);
    scene.add(tunnelGroup);

    const ringMaterial = createRefinedRingMaterial();

    // Receding corridor rings centered behind the heading
    const tunnelRingConfigs = [
      { radius: 10.8, tube: 0.045, scaleX: 1.45, scaleY: 1.15, posZ: 4,   rotZ: -0.04 },
      { radius: 9.2,  tube: 0.040, scaleX: 1.40, scaleY: 1.10, posZ: -6,  rotZ: 0.04 },
      { radius: 7.8,  tube: 0.035, scaleX: 1.35, scaleY: 1.05, posZ: -16, rotZ: -0.03 },
      { radius: 6.4,  tube: 0.032, scaleX: 1.30, scaleY: 1.00, posZ: -28, rotZ: 0.03 },
      { radius: 5.2,  tube: 0.028, scaleX: 1.25, scaleY: 0.94, posZ: -42, rotZ: -0.02 },
      { radius: 4.0,  tube: 0.024, scaleX: 1.20, scaleY: 0.88, posZ: -58, rotZ: 0.02 },
      { radius: 3.0,  tube: 0.020, scaleX: 1.15, scaleY: 0.82, posZ: -76, rotZ: 0.0 },
      { radius: 2.0,  tube: 0.016, scaleX: 1.10, scaleY: 0.76, posZ: -98, rotZ: 0.0 },
    ];

    const rings = [];
    tunnelRingConfigs.forEach((cfg) => {
      const geom = new THREE.TorusGeometry(cfg.radius, cfg.tube, 16, 120);
      const mesh = new THREE.Mesh(geom, ringMaterial);
      mesh.scale.set(cfg.scaleX, cfg.scaleY, 1.0);
      mesh.position.set(0, 0, cfg.posZ);
      mesh.rotation.set(0.06, 0, cfg.rotZ);
      tunnelGroup.add(mesh);
      rings.push({ mesh, baseRotZ: cfg.rotZ });
    });

    // Outer framing boundary rings sweeping both top and bottom edges
    const outerRingGroup = new THREE.Group();
    outerRingGroup.position.set(0, 0.0, -14);
    scene.add(outerRingGroup);

    const outerRingConfigs = [
      { radius: 25.0, tube: 0.030, scaleX: 1.90, scaleY: 0.95, posZ: 0,   rotZ: -0.06, rotX: 0.12, posY: 4.5 },
      { radius: 22.0, tube: 0.026, scaleX: 1.80, scaleY: 0.85, posZ: -10, rotZ: 0.06,  rotX: 0.10, posY: 3.5 },
      { radius: 24.0, tube: 0.032, scaleX: 1.85, scaleY: 0.75, posZ: -4,  rotZ: -0.04, rotX: -0.25, posY: -8.0 },
    ];

    const outerRings = [];
    outerRingConfigs.forEach((cfg) => {
      const geom = new THREE.TorusGeometry(cfg.radius, cfg.tube, 16, 140);
      const mesh = new THREE.Mesh(geom, ringMaterial);
      mesh.scale.set(cfg.scaleX, cfg.scaleY, 1.0);
      mesh.position.set(0, cfg.posY || 0, cfg.posZ);
      mesh.rotation.set(cfg.rotX, 0, cfg.rotZ);
      outerRingGroup.add(mesh);
      outerRings.push({ mesh, baseRotZ: cfg.rotZ });
    });

    // =========================================================================
    // LAYER B — DIGITAL PARTICLE WAVES & CYBER FLOOR (COVERS FULL BOTTOM)
    // Dynamic sinusoidal wave flow with full coverage of the bottom viewport
    // =========================================================================
    const isMobile = width < 768;
    const cols = isMobile ? 80 : 130;
    const rows = isMobile ? 65 : 95;
    const numParticles = cols * rows;

    const particleGeometry = new THREE.BufferGeometry();
    const positions = new Float32Array(numParticles * 3);
    const colors = new Float32Array(numParticles * 3);
    const baseCoords = new Float32Array(numParticles * 2);

    const colorCyan = new THREE.Color(0x00f0ff);
    const colorBlue = new THREE.Color(0x2563eb);
    const colorViolet = new THREE.Color(0x9333ea);

    let idx = 0;
    const xSpan = 110;
    const zSpan = 64;

    for (let i = 0; i < cols; i++) {
      const u = (i / (cols - 1)) * 2 - 1; // -1 to +1
      const x = u * (xSpan / 2);

      for (let j = 0; j < rows; j++) {
        const v = j / (rows - 1); // 0 to 1
        const z = -48 + v * zSpan; // From deep horizon (-48) to foreground (+16)

        positions[idx * 3] = x;
        positions[idx * 3 + 1] = -9.2; // Elevated floor height so it fills bottom of screen
        positions[idx * 3 + 2] = z;

        baseCoords[idx * 2] = x;
        baseCoords[idx * 2 + 1] = z;

        // Color based on position and lateral spread
        const distFromCenter = Math.abs(u);
        const pColor = new THREE.Color();
        if (distFromCenter < 0.45) {
          pColor.lerpColors(colorCyan, colorBlue, distFromCenter / 0.45);
        } else {
          pColor.lerpColors(colorBlue, colorViolet, (distFromCenter - 0.45) / 0.55);
        }

        // Only attenuate directly behind cards in upper region (v < 0.46)
        // Below v = 0.46 (the entire bottom half), particles are 100% visible
        const inCardArea = Math.abs(u) < 0.38 && (v > 0.08 && v < 0.46);
        const cardMask = inCardArea ? 0.08 : 1.0;

        // Soft depth fade near back and front edges
        const backFade = Math.min(v / 0.08, 1.0);
        const frontFade = v > 0.88 ? (1.0 - (v - 0.88) / 0.12) : 1.0;
        const finalAlpha = cardMask * backFade * frontFade * 0.95;

        colors[idx * 3] = pColor.r * finalAlpha;
        colors[idx * 3 + 1] = pColor.g * finalAlpha;
        colors[idx * 3 + 2] = pColor.b * finalAlpha;

        idx++;
      }
    }

    particleGeometry.setAttribute("position", new THREE.BufferAttribute(positions, 3));
    particleGeometry.setAttribute("color", new THREE.BufferAttribute(colors, 3));

    const particleMaterial = new THREE.PointsMaterial({
      size: isMobile ? 0.52 : 0.68,
      vertexColors: true,
      map: pointTexture,
      transparent: true,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });

    const particleSystem = new THREE.Points(particleGeometry, particleMaterial);
    scene.add(particleSystem);

    // Glowing Perspective Cyber Grid covering entire bottom floor
    const gridHelper = new THREE.GridHelper(160, 44, 0x00f0ff, 0x1d4ed8);
    gridHelper.position.set(0, -9.4, -6);
    gridHelper.rotation.x = 0.06;
    if (gridHelper.material) {
      gridHelper.material.transparent = true;
      gridHelper.material.opacity = 0.28;
      gridHelper.material.blending = THREE.AdditiveBlending;
      gridHelper.material.depthWrite = false;
    }
    scene.add(gridHelper);

    // =========================================================================
    // LAYER C — CENTRAL OPTICAL PORTAL (Directly behind I-Gaze heading)
    // Concentric technical rings, dotted orbital paths, and dark backing
    // =========================================================================
    const portalGroup = new THREE.Group();
    portalGroup.position.set(0, 6.8, -5);
    scene.add(portalGroup);

    // 1. Outer cyan technical ring
    const portalRingGeom1 = new THREE.RingGeometry(6.6, 6.68, 64);
    const portalRingMat1 = new THREE.MeshBasicMaterial({
      color: 0x00d4ff,
      transparent: true,
      opacity: 0.38,
      side: THREE.DoubleSide,
      blending: THREE.AdditiveBlending,
    });
    const portalRing1 = new THREE.Mesh(portalRingGeom1, portalRingMat1);
    portalGroup.add(portalRing1);

    // 2. Dotted orbital circle (fine tracking points)
    const dotCount = 42;
    const dotGeom = new THREE.BufferGeometry();
    const dotPos = new Float32Array(dotCount * 3);
    for (let d = 0; d < dotCount; d++) {
      const ang = (d / dotCount) * Math.PI * 2;
      dotPos[d * 3] = Math.cos(ang) * 5.6;
      dotPos[d * 3 + 1] = Math.sin(ang) * 5.6;
      dotPos[d * 3 + 2] = 0;
    }
    dotGeom.setAttribute("position", new THREE.BufferAttribute(dotPos, 3));
    const dotMat = new THREE.PointsMaterial({
      size: 0.50,
      color: 0x38bdf8,
      map: pointTexture,
      transparent: true,
      opacity: 0.65,
      blending: THREE.AdditiveBlending,
    });
    const dottedCircle = new THREE.Points(dotGeom, dotMat);
    portalGroup.add(dottedCircle);

    // 3. Middle sapphire ring with delicate technical width
    const portalRingGeom2 = new THREE.RingGeometry(4.6, 4.67, 54);
    const portalRingMat2 = new THREE.MeshBasicMaterial({
      color: 0x2563eb,
      transparent: true,
      opacity: 0.42,
      side: THREE.DoubleSide,
      blending: THREE.AdditiveBlending,
    });
    const portalRing2 = new THREE.Mesh(portalRingGeom2, portalRingMat2);
    portalGroup.add(portalRing2);

    // 4. Inner subtle royal violet ring
    const portalRingGeom3 = new THREE.RingGeometry(3.3, 3.36, 48);
    const portalRingMat3 = new THREE.MeshBasicMaterial({
      color: 0x8b5cf6,
      transparent: true,
      opacity: 0.40,
      side: THREE.DoubleSide,
      blending: THREE.AdditiveBlending,
    });
    const portalRing3 = new THREE.Mesh(portalRingGeom3, portalRingMat3);
    portalGroup.add(portalRing3);

    // Dark backdrop disk behind portal to ensure 100% heading legibility
    const darkDiskGeom = new THREE.CircleGeometry(5.2, 36);
    const darkDiskMat = new THREE.MeshBasicMaterial({
      color: 0x000000,
      transparent: true,
      opacity: 0.65,
      depthWrite: false,
    });
    const darkDisk = new THREE.Mesh(darkDiskGeom, darkDiskMat);
    darkDisk.position.set(0, 0, -0.6);
    portalGroup.add(darkDisk);

    // =========================================================================
    // LAYER D — RESTRAINED ATMOSPHERIC LIGHT SHAFTS & MICRO DRIFTERS
    // Subdued optical laboratory ambiance
    // =========================================================================
    const atmosphericGroup = new THREE.Group();
    scene.add(atmosphericGroup);

    // Two soft angled light beams at top left and top right
    const beamGeom = new THREE.PlaneGeometry(16, 32);
    const beamMat = new THREE.MeshBasicMaterial({
      map: beamTexture,
      transparent: true,
      opacity: 0.12,
      blending: THREE.AdditiveBlending,
      side: THREE.DoubleSide,
      depthWrite: false,
    });

    const leftBeam = new THREE.Mesh(beamGeom, beamMat);
    leftBeam.position.set(-18, 14, -15);
    leftBeam.rotation.set(0, 0, -0.45);
    atmosphericGroup.add(leftBeam);

    const rightBeam = new THREE.Mesh(beamGeom, beamMat);
    rightBeam.position.set(18, 14, -15);
    rightBeam.rotation.set(0, 0, 0.45);
    atmosphericGroup.add(rightBeam);

    // Rare, tiny ambient micro-luminous particles (subtle stardust drifting slowly)
    const drifterCount = 38;
    const drifterGeom = new THREE.BufferGeometry();
    const drifterPositions = new Float32Array(drifterCount * 3);
    const drifterSpeeds = new Float32Array(drifterCount);

    for (let d = 0; d < drifterCount; d++) {
      // Keep away from center text
      const sign = Math.random() > 0.5 ? 1 : -1;
      drifterPositions[d * 3] = sign * (14 + Math.random() * 20);
      drifterPositions[d * 3 + 1] = -10 + Math.random() * 24;
      drifterPositions[d * 3 + 2] = -30 + Math.random() * 35;
      drifterSpeeds[d] = 0.008 + Math.random() * 0.015;
    }

    drifterGeom.setAttribute("position", new THREE.BufferAttribute(drifterPositions, 3));
    const drifterMat = new THREE.PointsMaterial({
      size: 0.38,
      color: 0x38bdf8,
      map: pointTexture,
      transparent: true,
      opacity: 0.45,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });
    const drifterPoints = new THREE.Points(drifterGeom, drifterMat);
    atmosphericGroup.add(drifterPoints);

    // =========================================================================
    // INTERACTION & ANIMATION LOOP (Smooth 60 FPS)
    // =========================================================================
    let mouseX = 0;
    let mouseY = 0;
    let targetX = 0;
    let targetY = 0;

    const handleMouseMove = (e) => {
      mouseX = (e.clientX / window.innerWidth) * 2 - 1;
      mouseY = -(e.clientY / window.innerHeight) * 2 + 1;
    };

    window.addEventListener("mousemove", handleMouseMove, { passive: true });

    let animationFrameId;
    let startTime = performance.now();

    const animate = () => {
      animationFrameId = requestAnimationFrame(animate);

      const elapsedTime = (performance.now() - startTime) * 0.001 * speedMultiplier;

      ringMaterial.uniforms.uTime.value = elapsedTime;

      // Parallax camera easing (centered so top and bottom both fit in view)
      targetX += (mouseX * 1.5 - targetX) * 0.035;
      targetY += (mouseY * 1.0 - targetY) * 0.035;
      camera.position.x = targetX;
      camera.position.y = 0.5 + targetY;
      camera.lookAt(0, 0.5, 0);

      // Animate Tunnel Rings (gentle, slow rotation)
      rings.forEach((r, i) => {
        const dir = i % 2 === 0 ? 1 : -1;
        r.mesh.rotation.z = r.baseRotZ + Math.sin(elapsedTime * 0.22 + i * 0.3) * 0.035 * dir;
      });

      // Animate Outer Framing Rings (gentle counter-rotation)
      outerRings.forEach((r, i) => {
        const dir = i % 2 === 0 ? -1 : 1;
        r.mesh.rotation.z = r.baseRotZ + Math.sin(elapsedTime * 0.15 + i) * 0.02 * dir;
      });

      // Animate Particle Waves (smooth sinusoidal flow spanning entire bottom)
      const posAttr = particleGeometry.attributes.position;
      const posArr = posAttr.array;

      for (let k = 0; k < numParticles; k++) {
        const bx = baseCoords[k * 2];
        const bz = baseCoords[k * 2 + 1];

        // Motion is only subdued directly behind the cards; bottom half (bz > -5) has 100% full motion
        const distCenter = Math.abs(bx);
        const inCardBox = distCenter < 14.0 && (bz > -35 && bz < -4);
        const motionAmp = inCardBox ? 0.12 : 1.0;

        const wave1 = Math.sin(bx * 0.11 + elapsedTime * 0.85) * Math.cos(bz * 0.07 + elapsedTime * 0.55) * 2.2;
        const wave2 = Math.sin((bx + bz) * 0.05 - elapsedTime * 0.35) * 1.2;

        posArr[k * 3 + 1] = -9.2 + (wave1 + wave2) * motionAmp;
      }
      posAttr.needsUpdate = true;

      // Animate Central Portal (smooth independent rotations)
      portalRing1.rotation.z += 0.0018;
      dottedCircle.rotation.z -= 0.0028;
      portalRing2.rotation.z += 0.0032;
      portalRing3.rotation.z -= 0.0022;

      // Animate Atmospheric Drifters (slow upward drift)
      const driftAttr = drifterGeom.attributes.position;
      const driftArr = driftAttr.array;
      for (let d = 0; d < drifterCount; d++) {
        driftArr[d * 3 + 1] += drifterSpeeds[d];
        if (driftArr[d * 3 + 1] > 16) {
          driftArr[d * 3 + 1] = -10;
        }
      }
      driftAttr.needsUpdate = true;

      // Subtle breath on light beams
      const beamPulse = Math.sin(elapsedTime * 0.5) * 0.02 + 0.11;
      beamMat.opacity = beamPulse;

      renderer.render(scene, camera);
    };

    animate();

    const handleResize = () => {
      width = container.clientWidth || window.innerWidth;
      height = container.clientHeight || window.innerHeight;

      camera.aspect = width / height;
      camera.updateProjectionMatrix();

      renderer.setSize(width, height);
      renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    };

    window.addEventListener("resize", handleResize);

    const handleVisibilityChange = () => {
      if (document.hidden) {
        cancelAnimationFrame(animationFrameId);
      } else {
        startTime = performance.now();
        animate();
      }
    };

    document.addEventListener("visibilitychange", handleVisibilityChange);

    return () => {
      cancelAnimationFrame(animationFrameId);
      window.removeEventListener("mousemove", handleMouseMove);
      window.removeEventListener("resize", handleResize);
      document.removeEventListener("visibilitychange", handleVisibilityChange);

      if (container && renderer.domElement) {
        container.removeChild(renderer.domElement);
      }

      rings.forEach((r) => r.mesh.geometry.dispose());
      outerRings.forEach((r) => r.mesh.geometry.dispose());
      ringMaterial.dispose();
      particleGeometry.dispose();
      particleMaterial.dispose();
      portalRingGeom1.dispose();
      portalRingGeom2.dispose();
      portalRingGeom3.dispose();
      portalRingMat1.dispose();
      portalRingMat2.dispose();
      portalRingMat3.dispose();
      dotGeom.dispose();
      dotMat.dispose();
      darkDiskGeom.dispose();
      darkDiskMat.dispose();
      beamGeom.dispose();
      beamMat.dispose();
      drifterGeom.dispose();
      drifterMat.dispose();
      pointTexture.dispose();
      beamTexture.dispose();
      renderer.dispose();
    };
  }, []);

  return (
    <div ref={containerRef} className="gaze-background-container" aria-hidden="true">
      {!webGlSupported && <div className="gaze-background-fallback" />}
      <div className="gaze-background-overlay" />
    </div>
  );
}
