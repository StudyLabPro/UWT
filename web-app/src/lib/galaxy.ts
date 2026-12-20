// A logarithmic stellar disc, clouds and filaments in a single coordinate
// system. The vertex shader displaces this same point field during pulses.
const vertex = `#version 300 es
precision highp float;
in vec4 orbit;
in vec3 emission;
uniform vec2 view;
uniform vec3 spin;
uniform vec3 pulse;
uniform float dpi;
out vec3 flux;
out float haze;
mat2 turn(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
void main(){
  float r=orbit.x;
  float angle=orbit.y+spin.z*(.67+.12/(r+.25));
  float wave=exp(-pow(abs(r-pulse.x)*7.,2.))*pulse.y;
  vec3 p=vec3(r*cos(angle),orbit.z,r*sin(angle));
  p.y+=.115*wave;
  p.xz*=1.+.065*wave;
  p.xz*=turn(spin.x);
  p.yz*=turn(spin.y);
  p.xy*=turn(-.32);
  float projection=3.2/(3.2+p.z);
  vec2 extent=vec2(view.y/view.x,1.);
  gl_Position=vec4(p.xy*extent*projection*pulse.z,0.,1.);
  gl_PointSize=max(1.,orbit.w*dpi*projection);
  float twinkle=.85+.15*sin(angle*12.+r*19.+spin.z*19.);
  flux=emission*twinkle*projection*(1.+2.*wave);
  haze=step(12.,orbit.w);
}`
const fragment = `#version 300 es
precision highp float;
in vec3 flux;
in float haze;
out vec4 light;
void main(){
  vec2 xy=gl_PointCoord*2.-1.;
  float d=dot(xy,xy);
  if(d>1.)discard;
  float bloom=mix(.82*exp(-12.*d)+.18*exp(-3.*d),exp(-4.9*d),haze);
  light=vec4(flux*bloom,max(max(flux.r,flux.g),flux.b)*bloom);
}`

function disc() {
  let state=129
  const rand=()=>(state=Math.imul(state,1664525)+1013904223>>>0)/4294967296
  const normal=()=>rand()+rand()+rand()-1.5
  const points:number[]=[]
  const add=(r:number,a:number,y:number,s:number,w:number,b:number)=>{
    points.push(r,a,y,s,(.18+.82*w)*b,(.84-.46*w)*b,(1-.94*w)*b)
  }
  for(let i=0;i<34000;i++){
    const r=.017+Math.pow(rand(),1.36)*1.17
    const a=(i%3)*2.0944+Math.log(r+.2)*3.4+normal()*(rand()>.76?2.4:.52)
    const y=normal()*(.038+.12*Math.exp(-r*8))
    const amber=rand()<.18 || (Math.sin(a*3+.1-r*10)>.78&&rand()<.7)
    const weight=amber?.92:rand()*.3
    const bright=rand()**4
    add(r,a,y,1.25+bright*3.4,weight,(.16+bright*.78)*(1.24-r*.60))
    if(i%19===0) add(r,a,y,16+rand()*59,weight,.024*(1.47-r))
    if(i%187===0) add(r,a,y,6+rand()*5,weight,1.1)
  }
  for(let arm=0;arm<24;arm++){
    const s=rand()*.56+.021, len=.24+rand()*.63, a=arm*2.0944+normal()*.45
    for(let j=0;j<530;j++){
      const r=s+len*j/530, t=a+Math.log(r+.2)*3.4
      add(r,t,.038*Math.sin(t*4+arm),2.14+(.5+Math.sin(j/21+arm))*.51,arm%5===0?1:.08,.66*Math.sin(j/530*Math.PI))
    }
  }
  for(let arm=0;arm<3;arm++){
    const r=.68+arm*.225
    for(let i=0;i<1900;i++){
      const a=i*Math.PI/950
      const bright=.22+.16*Math.sin(3*a+arm)
      add(r,a,.055*Math.sin(3*a+arm),1.95,arm===1?1:.05,bright)
      if((i+211*arm)%710===0) {
        add(r,a,.055*Math.sin(3*a+arm),9,.26,2)
        add(r,a,.055*Math.sin(3*a+arm),54,.05,.14)
      }
    }
  }
  for(let i=0;i<1750;i++){
    const r=.09+rand()**2*.028
    add(r,rand()*6.283,normal()*.012,2.15,.06,.67)
  }
  for(let i=0;i<1050;i++)add(rand()*2,rand()*6.283,normal()*1.5,.9+rand()**8*3.2,rand()>.87?.95:.18,.25+rand()*.6)
  return new Float32Array(points)
}

export function galaxy(canvas: HTMLCanvasElement) {
  const gl=canvas.getContext('webgl2',{alpha:true,premultipliedAlpha:true,antialias:false})
  if(!gl)return null
  const program=gl.createProgram()
  function attach(type:number,source:string){
    const shader=gl.createShader(type)
    gl.shaderSource(shader,source)
    gl.compileShader(shader)
    if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(shader))
    gl.attachShader(program,shader)
    gl.deleteShader(shader)
  }
  attach(gl.VERTEX_SHADER,vertex)
  attach(gl.FRAGMENT_SHADER,fragment)
  gl.linkProgram(program)
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program))
  gl.useProgram(program)
  const points=disc(),buffer=gl.createBuffer()
  gl.bindBuffer(gl.ARRAY_BUFFER,buffer)
  gl.bufferData(gl.ARRAY_BUFFER,points,gl.STATIC_DRAW)
  function attribute(name:string,size:number,offset:number){
    const loc=gl.getAttribLocation(program,name)
    gl.enableVertexAttribArray(loc)
    gl.vertexAttribPointer(loc,size,gl.FLOAT,false,28,offset)
  }
  attribute('orbit',4,0)
  attribute('emission',3,16)
  const uniform=(name:string)=>gl.getUniformLocation(program,name)
  const view=uniform('view'),spin=uniform('spin'),pulse=uniform('pulse'),dpi=uniform('dpi')
  gl.enable(gl.BLEND)
  gl.blendFunc(gl.ONE,gl.ONE)
  gl.clearColor(0,0,0,0)
  function draw(t:number,x:number,y:number,ripple:number,zoom:number){
    const w=canvas.clientWidth,h=canvas.clientHeight
    const dpr=Math.min(1.65,devicePixelRatio,Math.sqrt(1700000/(w*h)))
    const width=Math.round(w*dpr),height=Math.round(h*dpr)
    if(width!==canvas.width||height!==canvas.height){
      canvas.width=width;canvas.height=height
      gl.viewport(0,0,width,height)
    }
    gl.clear(gl.COLOR_BUFFER_BIT)
    gl.uniform2f(view,w,h)
    gl.uniform1f(dpi,dpr*Math.max(.65,Math.min(1.5,w/870)))
    gl.uniform3f(spin,x,y,t*.099)
    gl.uniform3f(pulse,ripple,1,zoom*Math.min(.72*w/h,1.23))
    gl.drawArrays(gl.POINTS,0,points.length/7)
  }
  return {draw, count:points.length/7, dispose(){gl.deleteBuffer(buffer);gl.deleteProgram(program)}}
}
