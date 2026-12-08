// Brand Drop: word blocks and confetti cubes fall, collide and settle with real
// Rapier physics. Everything is set by URL params, so one build serves every video:
//   ?text=Your Brand&color=#1F6FEB&bg=#0E1116&count=80&seed=7
//   &capture=1&fps=30   (capture: physics and rendering advance only when the
//                        recorder calls window.__advance(), frame-exact video)
import { useEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import { Canvas, useThree } from "@react-three/fiber";
import { Environment, Lightformer } from "@react-three/drei";
import {
  CuboidCollider, InstancedRigidBodies, Physics, RigidBody, useRapier,
} from "@react-three/rapier";

const q = new URLSearchParams(location.search);
const P = {
  text: q.get("text") || "Your Brand",
  color: q.get("color") || "#1F6FEB",
  bg: q.get("bg") || "#0E1116",
  count: Number(q.get("count") || 80),
  seed: Number(q.get("seed") || 7),
  capture: q.get("capture") === "1",
  fps: Number(q.get("fps") || 30),
  font: q.get("font") || "Noto Sans Arabic, Cairo, Arial, sans-serif",
};

// small seeded RNG so a capture is identical every run
function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const isRTL = (s) => /[֐-ࣿ]/.test(s);

// a word painted on a canvas, used as the front face of its block (Arabic shapes correctly)
function wordTexture(word, color) {
  const c = document.createElement("canvas");
  const ctx = c.getContext("2d");
  const fontPx = 150;
  ctx.font = `800 ${fontPx}px ${P.font}`;
  const w = Math.max(260, ctx.measureText(word).width + 120);
  c.width = w; c.height = 240;
  ctx.fillStyle = color; ctx.fillRect(0, 0, c.width, c.height);
  ctx.fillStyle = "#ffffff";
  ctx.font = `800 ${fontPx}px ${P.font}`;
  ctx.textAlign = "center"; ctx.textBaseline = "middle";
  ctx.direction = isRTL(word) ? "rtl" : "ltr";
  ctx.fillText(word, c.width / 2, c.height / 2 + 8);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return { tex, aspect: c.width / c.height };
}

function WordBlock({ word, x, y, delayRot }) {
  const { tex, aspect } = useMemo(() => wordTexture(word, P.color), [word]);
  const h = 1.1, w = Math.min(h * aspect, 6.5), d = 0.9;
  const mats = useMemo(() => {
    const side = new THREE.MeshStandardMaterial({ color: P.color, roughness: 0.35, metalness: 0.1 });
    const front = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.4 });
    return [side, side, side, side, front, side]; // +x -x +y -y +z(front) -z
  }, [tex]);
  return (
    <RigidBody colliders="cuboid" position={[x, y, 0]} rotation={[0, 0, delayRot]}
      restitution={0.25} friction={0.8} angularDamping={0.6}>
      <mesh castShadow receiveShadow material={mats}>
        <boxGeometry args={[w, h, d]} />
      </mesh>
    </RigidBody>
  );
}

function Confetti({ count, rand }) {
  const instances = useMemo(() => Array.from({ length: count }, (_, i) => ({
    key: i,
    position: [(rand() - 0.5) * 7, 9 + rand() * 14, (rand() - 0.5) * 2.5],
    rotation: [rand() * 6, rand() * 6, rand() * 6],
  })), [count, rand]);
  const ref = useRef();
  useEffect(() => {
    // tint each cube with a shade of the brand colour
    const mesh = ref.current; if (!mesh) return;
    const base = new THREE.Color(P.color), c = new THREE.Color();
    for (let i = 0; i < count; i++) {
      const k = rand();
      c.copy(base).offsetHSL((k - 0.5) * 0.08, 0, (k - 0.4) * 0.35);
      mesh.setColorAt(i, k > 0.85 ? c.set("#ffffff") : c);
    }
    mesh.instanceColor.needsUpdate = true;
  }, [count, rand]);
  return (
    <InstancedRigidBodies instances={instances} colliders="cuboid" restitution={0.35} friction={0.6}>
      <instancedMesh ref={ref} args={[undefined, undefined, count]} castShadow receiveShadow>
        <boxGeometry args={[0.28, 0.28, 0.28]} />
        <meshStandardMaterial roughness={0.3} metalness={0.2} />
      </instancedMesh>
    </InstancedRigidBodies>
  );
}

function Stage() {
  // floor + invisible walls keep everything in frame
  return (
    <>
      <RigidBody type="fixed" colliders={false}>
        <CuboidCollider args={[20, 0.5, 20]} position={[0, -0.5, 0]} />
        <CuboidCollider args={[0.5, 30, 5]} position={[-4.6, 15, 0]} />
        <CuboidCollider args={[0.5, 30, 5]} position={[4.6, 15, 0]} />
        <CuboidCollider args={[10, 30, 0.5]} position={[0, 15, -1.8]} />
        <CuboidCollider args={[10, 30, 0.5]} position={[0, 15, 1.8]} />
      </RigidBody>
      <mesh rotation-x={-Math.PI / 2} receiveShadow>
        <planeGeometry args={[60, 60]} />
        <meshStandardMaterial color={P.bg} roughness={0.9} />
      </mesh>
    </>
  );
}

// capture mode: expose a frame-exact stepper to the recorder
function Recorder() {
  const { step } = useRapier();
  const { advance } = useThree();
  useEffect(() => {
    if (!P.capture) return;
    let t = 0;
    window.__advance = (n = 1) => {
      for (let i = 0; i < n; i++) step(1 / P.fps);
      t += 1000 / P.fps;
      advance(t);
      return true;
    };
    advance(0);
    window.__ready = true;
  }, [step, advance]);
  return null;
}

export default function App() {
  const rand = useMemo(() => rng(P.seed), []);
  const words = useMemo(() => P.text.split(/\s+/).filter(Boolean), []);
  const portrait = innerHeight > innerWidth;
  return (
    <Canvas shadows frameloop={P.capture ? "never" : "always"}
      gl={{ preserveDrawingBuffer: true, antialias: true }}
      camera={{ position: [0, portrait ? 6.5 : 4.2, portrait ? 17 : 12], fov: portrait ? 40 : 35 }}
      onCreated={({ camera }) => camera.lookAt(0, portrait ? 3.2 : 1.8, 0)}>
      <color attach="background" args={[P.bg]} />
      <fog attach="fog" args={[P.bg, 18, 40]} />
      <ambientLight intensity={0.35} />
      <directionalLight position={[5, 12, 6]} intensity={2.2} castShadow
        shadow-mapSize={[2048, 2048]} shadow-camera-left={-8} shadow-camera-right={8}
        shadow-camera-top={12} shadow-camera-bottom={-2} />
      <Environment resolution={256}>
        <Lightformer form="rect" intensity={3} position={[0, 5, 6]} scale={[10, 4, 1]} />
        <Lightformer form="rect" intensity={2} color={P.color} position={[-6, 3, -2]} scale={[3, 8, 1]} />
      </Environment>
      <Physics gravity={[0, -14, 0]} paused={P.capture} timeStep={1 / 60}>
        <Recorder />
        <Stage />
        {words.map((w, i) => (
          <WordBlock key={i} word={w} x={(rand() - 0.5) * 1.5}
            y={4 + i * 2.6} delayRot={(rand() - 0.5) * 0.5} />
        ))}
        <Confetti count={P.count} rand={rand} />
      </Physics>
    </Canvas>
  );
}
