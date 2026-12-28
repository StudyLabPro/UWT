// A small, deterministic, dimensionless particle experiment. Each setting is
// an initial condition, not an assertion about a real material's phase.
export const phases = ['solid','liquid','gas'] as const
export type Phase = typeof phases[number]
export const count = 125
const side = 5
export const step = 1/120
const makeForces = () => new Float64Array(count * 3)
export const presets = {
  solid: { temperature: 6, spacing: .98, wall: 2.7 },
  liquid: { temperature: 36, spacing: 1.1, wall: 3.25 },
  gas: { temperature: 87, spacing: 1.74, wall: 4.8 },
}

// A smooth, finite force with an equilibrium separation of 1 and zero
// force at the cut-off. Unlike a Lennard-Jones core this remains bounded
// after even a very energetic local push. Contacts are geometric (r < 1.32).
export function createMatter(phase: Phase) {
  const p = makeForces(), v = makeForces(), f = makeForces()
  const contacts: number[] = []
  const { temperature, spacing, wall } = presets[phase]
  let random = 812
  const rand = () => (random = Math.imul(random, 1664525) + 1013904223 >>> 0) / 4294967296 - .5
  for (let i = 0; i < count; i++) {
    for (let axis = 0; axis < 3; axis++) {
      p[i*3+axis] = ((Math.floor(i / side**axis) % side) - 2 + .045 * rand()) * spacing
      v[i*3+axis] = rand() * temperature * .032
    }
  }
  let elapsed = 0, kinetic = 0, sample = 0
  const history: number[] = []
  function evaluate() {
    contacts.length = 0
    f.fill(0)
    for (let i = 0; i < p.length; i += 3) {
      for (let j = i+3; j < p.length; j += 3) {
        const x = p[j]-p[i], y = p[j+1]-p[i+1], z = p[j+2]-p[i+2]
        const d2 = x*x+y*y+z*z
        if (d2 >= 2.25) continue
        const d = Math.sqrt(d2)
        if (d < 1.32) contacts.push(i/3,j/3)
        const force = (d-1) * (d < 1 ? 140 : 34 * (3-2*d)**2) / Math.max(.00001, d)
        f[i] += x*force; f[i+1] += y*force; f[i+2] += z*force
        f[j] -= x*force; f[j+1] -= y*force; f[j+2] -= z*force
      }
    }
    kinetic = 0
    for (let k = 0; k < v.length; k++) kinetic += v[k]**2 / 2
    if (elapsed >= sample * .15) {
      history.push(contacts.length/2)
      if (history.length > 96) history.shift()
      sample++
    }
  }
  evaluate()
  function tick(heat: number) {
    // Semi-implicit Euler with a weak global velocity thermostat.
    const target = .5 * count * 3 * (.011 * heat)**2
    const gain = Math.max(.97, Math.min(1.035, 1 + .018 * (Math.sqrt(target / Math.max(kinetic, .001)) - 1)))
    for (let k=0; k<p.length; k++) {
      v[k] = v[k] * gain + f[k] * step
      p[k] += v[k] * step
      if (Math.abs(p[k]) > wall) {
        p[k] = Math.sign(p[k]) * wall
        v[k] *= -1
      }
    }
    elapsed += step
    evaluate()
  }
  function excite(atom: number) {
    // Radial pulse from the actual position selected in the viewport.
    const o=atom*3
    for (let i=0; i<p.length; i+=3) {
      const x=p[i]-p[o], y=p[i+1]-p[o+1], z=p[i+2]-p[o+2]
      const impulse = 7 * Math.exp(-.42 * (x*x+y*y+z*z))
      v[i]+=impulse*x; v[i+1]+=impulse*y; v[i+2]+=impulse*z
    }
    evaluate()
  }
  return {p,v,contacts,wall,tick,excite,history,
    get time(){return elapsed}, get energy(){return kinetic/count},
    get averageContacts(){return contacts.length / count},
  }
}
