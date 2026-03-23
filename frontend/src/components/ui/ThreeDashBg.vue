<template>
  <canvas ref="el" class="three-canvas" />
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import * as THREE from 'three'

const el = ref<HTMLCanvasElement | null>(null)
let _cleanup: (() => void) | null = null

function makeGlowSprite() {
  const c = document.createElement('canvas')
  c.width = c.height = 64
  const ctx = c.getContext('2d')!
  const g = ctx.createRadialGradient(32, 32, 0, 32, 32, 32)
  g.addColorStop(0,   'rgba(255,255,255,1)')
  g.addColorStop(0.25,'rgba(255,255,255,0.6)')
  g.addColorStop(1,   'rgba(255,255,255,0)')
  ctx.fillStyle = g
  ctx.fillRect(0, 0, 64, 64)
  return new THREE.CanvasTexture(c)
}

onMounted(() => {
  const canvas  = el.value!
  const parent  = canvas.parentElement!
  const W = parent.clientWidth  || window.innerWidth
  const H = parent.clientHeight || window.innerHeight

  const scene    = new THREE.Scene()
  const camera   = new THREE.PerspectiveCamera(75, W / H, 0.1, 200)
  camera.position.set(0, 10, 38)
  camera.lookAt(0, 0, 0)

  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: false })
  renderer.setSize(W, H)
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2))

  const sprite = makeGlowSprite()

  // --- Spiral galaxy ---
  const COUNT    = 2400
  const RADIUS   = 30
  const BRANCHES = 3
  const SPIN     = 1.4   // how tightly the arms curl
  const RAND_POW = 3     // clumping near arms
  const RAND     = 3.5

  const positions = new Float32Array(COUNT * 3)
  const colors    = new Float32Array(COUNT * 3)

  const innerCol = new THREE.Color(0x6366f1) // indigo core
  const midCol   = new THREE.Color(0xa78bfa) // violet mid
  const outerCol = new THREE.Color(0x38bdf8) // sky-blue tips

  for (let i = 0; i < COUNT; i++) {
    const r           = Math.random() * RADIUS
    const spinAngle   = r * SPIN
    const branchAngle = ((i % BRANCHES) / BRANCHES) * Math.PI * 2

    const scatter = 1 - r / RADIUS
    const rx = Math.pow(Math.random(), RAND_POW) * (Math.random() < 0.5 ? 1 : -1) * RAND * scatter
    const ry = Math.pow(Math.random(), RAND_POW) * (Math.random() < 0.5 ? 1 : -1) * RAND * 0.35
    const rz = Math.pow(Math.random(), RAND_POW) * (Math.random() < 0.5 ? 1 : -1) * RAND * scatter

    positions[i*3]   = Math.cos(branchAngle + spinAngle) * r + rx
    positions[i*3+1] = ry
    positions[i*3+2] = Math.sin(branchAngle + spinAngle) * r + rz

    // colour: indigo → violet → sky-blue
    const t = r / RADIUS
    const col = t < 0.5
      ? innerCol.clone().lerp(midCol,   t * 2)
      : midCol.clone().lerp(outerCol,  (t - 0.5) * 2)
    colors[i*3]   = col.r
    colors[i*3+1] = col.g
    colors[i*3+2] = col.b
  }

  const geo = new THREE.BufferGeometry()
  geo.setAttribute('position', new THREE.BufferAttribute(positions, 3))
  geo.setAttribute('color',    new THREE.BufferAttribute(colors,    3))

  const mat = new THREE.PointsMaterial({
    size: 0.45,
    map: sprite,
    vertexColors: true,
    transparent: true,
    opacity: 0.65,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    sizeAttenuation: true,
  })

  const galaxy = new THREE.Points(geo, mat)
  scene.add(galaxy)

  let raf = 0
  function tick() {
    raf = requestAnimationFrame(tick)
    galaxy.rotation.y += 0.00065
    galaxy.rotation.x  = 0.25 + Math.sin(Date.now() * 0.0002) * 0.05
    renderer.render(scene, camera)
  }
  tick()

  const ro = new ResizeObserver(() => {
    const w = parent.clientWidth  || window.innerWidth
    const h = parent.clientHeight || window.innerHeight
    camera.aspect = w / h
    camera.updateProjectionMatrix()
    renderer.setSize(w, h)
  })
  ro.observe(parent)

  _cleanup = () => {
    cancelAnimationFrame(raf)
    ro.disconnect()
    renderer.dispose()
    geo.dispose(); mat.dispose(); sprite.dispose()
  }
})

onUnmounted(() => _cleanup?.())
</script>

<style scoped>
.three-canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 0;
}
</style>
