# React Three Rapier (pmndrs/react-three-rapier, MIT)

Real 3D physics (Rapier, WASM) for React Three Fiber: rigid bodies, colliders, joints, collisions.

## Template: Brand Drop (`assets/r3f-rapier`)
Words of the brand text fall as blocks (word painted on the front face, Arabic shaped by the browser), confetti
cubes in brand shades rain down, everything collides and settles on a floor inside invisible walls.
URL params: `text`, `color`, `bg`, `count`, `seed`, `font`; `capture=1&fps=30` for recording.

```sh
cp -r <skill>/assets/r3f-rapier ./brand-drop && cd brand-drop
npm install && npm run build          # or npm run dev for a live page
python3 <skill>/scripts/r3f_record.py --dist dist --size 1080x1920 --seconds 6 \
    --params "text=Your Brand اسم العلامة&color=#1F6FEB&count=80" --audio drop_sfx.mp3 --out drop.mp4
```

## How the recording stays frame-exact
In capture mode the Canvas uses `frameloop="never"` and `<Physics paused>`. The page exposes
`window.__advance()`, which calls Rapier's manual `step(1/fps)` then R3F's `advance()`. The recorder (Playwright +
headless Chrome with SwiftShader) calls it once per frame and screenshots the canvas into ffmpeg. No dropped frames,
the same video every run for the same `seed`. Tested: 150 frames at 540x960 in ~25 s.

## Ideas
- Product images as textures on falling boxes (`useTexture`), a logo that shatters (many small bodies + impulse),
  coins pouring into a cart, a "sale" word knocked over by a ball (`applyImpulse`).
- Joints (`useSphericalJoint`) for a swinging price tag; `onCollisionEnter` to trigger a sound in the live page.
Docs: the package readme (Context7 `/pmndrs/react-three-rapier`).
