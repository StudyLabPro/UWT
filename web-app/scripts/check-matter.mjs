// Run with node --experimental-strip-types --test scripts/check-matter.mjs
import test from 'node:test'
import assert from 'node:assert/strict'
import { count, createMatter, phases, presets, step } from '../src/lib/matter.ts'

function checkContacts(sample){
  const expected=[]
  for(let i=0;i<count;i++){
    for(let j=i+1;j<count;j++){
      const p=sample.p
      const delta=[0,1,2].map(k=>p[3*i+k]-p[3*j+k])
      if(Math.hypot(...delta)<1.32)expected.push(i,j)
    }
  }
  assert.deepEqual(sample.contacts,expected)
  assert.equal(sample.averageContacts,expected.length/count)
}

for(const phase of phases){
  test(phase+' replays identically after a pulse',()=>{
    const replay=()=>{
      const sample=createMatter(phase)
      checkContacts(sample)
      for(let i=0;i<180;i++)sample.tick(presets[phase].temperature)
      const {energy}=sample
      sample.excite(112)
      assert.ok(sample.energy>energy)
      for(let i=0;i<180;i++)sample.tick(90)
      assert.ok(Math.abs(sample.time-360*step)<1e-10)
      checkContacts(sample)
      return [sample.p,sample.v,sample.history]
    }
    assert.deepEqual(replay(),replay())
  })
}

test('temperature affects the lattice and extreme inputs stay finite',()=>{
  const cold=createMatter('solid')
  const hot=createMatter('solid')
  for(let i=0;i<600;i++){
    cold.tick(0)
    hot.tick(100)
  }
  assert.ok(hot.energy>cold.energy)
  assert.ok(hot.contacts.length<cold.contacts.length)
  for(let i=0;i<1800;i++){
    if(i%19===0)hot.excite(i%count)
    hot.tick(100)
  }
  assert.ok(hot.p.every(x=>Math.abs(x)<=hot.wall))
  assert.ok(hot.v.every(Number.isFinite))
  assert.equal(hot.history.length,96)
  checkContacts(hot)
})
