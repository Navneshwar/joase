import * as T from 'three'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'

export type Vec = [number, number, number]
export interface Item { id: string; label: string; group: T.Object3D; height: number; quiet?: boolean }
export interface World { scene: T.Scene; eye: Vec; look: Vec; items: Item[]; tick(dt: number, hover: string | null, selected: string | null): void }

export const RED = '#e4483b', YELLOW = '#f5b82e', BLUE = '#2f62d9', GREEN = '#2e9e6b', WHITE = '#f7fafc', NAVY = '#1d2b4f'
export const mat = (color: string, extra: T.MeshStandardMaterialParameters = {}) => new T.MeshStandardMaterial({ color, roughness: 0.45, ...extra })
export function mesh(geometry: T.BufferGeometry, material: T.Material, x = 0, y = 0, z = 0) {
  const m = new T.Mesh(geometry, material)
  m.position.set(x, y, z)
  m.castShadow = m.receiveShadow = true
  return m
}
export const box = (w: number, h: number, d: number, color: string, x: number, y: number, z: number) =>
  mesh(new RoundedBoxGeometry(w, h, d, 3, Math.min(w, h, d) * 0.14), mat(color), x, y, z)
export const ball = (r: number, color: string, x = 0, y = 0, z = 0) => mesh(new T.SphereGeometry(r, 24, 16), mat(color), x, y, z)
export function rod(from: Vec, to: Vec, r: number, color: string) {
  const a = new T.Vector3(...from), b = new T.Vector3(...to)
  const m = mesh(new T.CylinderGeometry(r, r, a.distanceTo(b), 10), mat(color))
  m.position.copy(a).lerp(b, 0.5)
  m.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), b.sub(a).normalize())
  return m
}
export function litScene(sky: string, ground: string, sun: string, strength: number) {
  const scene = new T.Scene(), light = new T.DirectionalLight(sun, strength)
  light.position.set(7, 14, 8)
  light.castShadow = true
  light.shadow.mapSize.set(2048, 2048)
  Object.assign(light.shadow.camera, { left: -16, right: 16, top: 16, bottom: -16 })
  scene.add(new T.HemisphereLight(sky, ground, 1.7), light)
  return scene
}
export const glide = (dt: number) => 1 - Math.exp(-dt * 8)
export function free(root: T.Object3D) {
  root.traverse(o => {
    if (!(o instanceof T.Mesh)) return
    o.geometry.dispose()
    for (const m of [o.material].flat() as T.MeshStandardMaterial[]) { m.map?.dispose(); m.dispose() }
  })
}
