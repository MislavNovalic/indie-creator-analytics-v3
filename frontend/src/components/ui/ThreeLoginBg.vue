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
  g.addColorStop(0.35,'rgba(255,255,255,0.7)')
  g.addColorStop(1,   'rgba(255,255,255,0)')
  ctx.fillStyle = g
  ctx.fillRect(0, 0, 64, 64)
  return new THREE.CanvasTexture(c)
}

onMounted(() => {
  const canvas = el.value!
  const W = window.innerWidth
  const H = window.innerHeight

  const scene = new THREE.Scene()
  const camera = new THREE.PerspectiveCamera(75, W / H, 0.1, 200)
  camera.position.z = 30

  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: false })
  renderer.setSize(W, H)
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2))

  const sprite = makeGlowSprite()

  // Particle colours matching the brand palette
  const palette: [number, number, number][] = [
    [0.51, 0.40, 0.98], // indigo  #8266fa
    [0.55, 0.36, 0.98], // violet  #8b5cf6
    [0.23, 0.51, 0.97], // blue    #3b82f6
    [0.93, 0.29, 0.60], // pink    #ec4a99
    [0.02, 0.71, 0.83], // cyan    #06b5d4
  ]

  const N    = 120
  const pPos = new Float32Array(N * 3)
  const pCol = new Float32Array(N * 3)
  const vel  = new Float32Array(N * 2)

  for (let i = 0; i < N; i++) {
    pPos[i*3]   = (Math.random() - 0.5) * 60
    pPos[i*3+1] = (Math.random() - 0.5) * 40
    pPos[i*3+2] = (Math.random() - 0.5) * 4
    vel[i*2]    = (Math.random() - 0.5) * 0.055
    vel[i*2+1]  = (Math.random() - 0.5) * 0.055
    const c = palette[Math.floor(Math.random() * palette.length)]
    pCol[i*3] = c[0]; pCol[i*3+1] = c[1]; pCol[i*3+2] = c[2]
  }

  const ptGeo = new THREE.BufferGeometry()
  ptGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3))
  ptGeo.setAttribute('color',    new THREE.BufferAttribute(pCol, 3))

  const ptMat = new THREE.PointsMaterial({
    size: 0.75,
    map: sprite,
    vertexColors: true,
    transparent: true,
    opacity: 0.88,
    depthWrite: false,
    sizeAttenuation: true,
  })
  scene.add(new THREE.Points(ptGeo, ptMat))

  // Line segments connecting nearby particles
  const MAX_L = 300
  const lPos  = new Float32Array(MAX_L * 6)
  const lGeo  = new THREE.BufferGeometry()
  lGeo.setAttribute('position', new THREE.BufferAttribute(lPos, 3))
  lGeo.setDrawRange(0, 0)
  const lMat = new THREE.LineBasicMaterial({
    color: 0x818cf8,
    transparent: true,
    opacity: 0.28,
  })
  scene.add(new THREE.LineSegments(lGeo, lMat))

  const THR = 11  // connection distance

  let raf = 0
  function tick() {
    raf = requestAnimationFrame(tick)

    // Move particles & bounce off walls
    for (let i = 0; i < N; i++) {
      pPos[i*3]   += vel[i*2]
      pPos[i*3+1] += vel[i*2+1]
      if (pPos[i*3]   < -32 || pPos[i*3]   > 32) vel[i*2]   *= -1
      if (pPos[i*3+1] < -22 || pPos[i*3+1] > 22) vel[i*2+1] *= -1
    }
    ptGeo.attributes.position.needsUpdate = true

    // Rebuild line buffer
    let lc = 0
    outer: for (let i = 0; i < N; i++) {
      for (let j = i + 1; j < N; j++) {
        if (lc >= MAX_L) break outer
        const dx = pPos[i*3]   - pPos[j*3]
        const dy = pPos[i*3+1] - pPos[j*3+1]
        if (dx*dx + dy*dy < THR*THR) {
          const b = lc * 6
          lPos[b]   = pPos[i*3];   lPos[b+1] = pPos[i*3+1]; lPos[b+2] = 0
          lPos[b+3] = pPos[j*3];   lPos[b+4] = pPos[j*3+1]; lPos[b+5] = 0
          lc++
        }
      }
    }
    lGeo.setDrawRange(0, lc * 2)
    lGeo.attributes.position.needsUpdate = true

    renderer.render(scene, camera)
  }
  tick()

  function onResize() {
    const w = window.innerWidth, h = window.innerHeight
    camera.aspect = w / h
    camera.updateProjectionMatrix()
    renderer.setSize(w, h)
  }
  window.addEventListener('resize', onResize)

  _cleanup = () => {
    cancelAnimationFrame(raf)
    window.removeEventListener('resize', onResize)
    renderer.dispose()
    ptGeo.dispose(); ptMat.dispose(); sprite.dispose()
    lGeo.dispose();  lMat.dispose()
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
