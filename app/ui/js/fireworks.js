let frame131=0;
const reduce131=matchMedia('(prefers-reduced-motion: reduce)');
function fireworks131(){
 const c=$('sky131'),g=c.getContext('2d');
 cancelAnimationFrame(frame131);
 const active=document.body.classList.contains('festive13')&&!reduce131.matches;
 document.body.classList.toggle('sky131',active);
 if(!active||document.hidden)return;
 // Each launch has its own deterministic palette and burst geometry.
 const palettes=[['#ff536e','#ffcc57'],['#31eaff','#9880ff'],['#ffc14c','#fff0ad'],['#ff65e4','#67cfed'],['#3af8b9','#d1ff80']];
 const fract=v=>v-Math.floor(v),rand=k=>fract(Math.sin(k*78.233+4.1)*43758.5453);
 function streak(x,y,u,v,col,a,r){
  g.globalAlpha=Math.min(1,Math.max(0,a));g.strokeStyle=col;g.lineWidth=r;
  g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.stroke()
 }
 function glow(x,y,r,col,a){
  const light=g.createRadialGradient(x,y,0,x,y,r);
  light.addColorStop(0,col);light.addColorStop(1,col+'00');
  g.globalAlpha=a;g.fillStyle=light;g.fillRect(x-r,y-r,2*r,2*r)
 }
 function burst(x,y,t,k,scale){
  const type=k%4,[main,alt]=palettes[k%palettes.length],life=type===2?1.67:1.26;
  if(t<0||t>=life)return;
  const fade=1-t/life,n=scale<.7?22:type===2?46:58;
  glow(x,y,32*scale,main,.33*fade);
  if(t<.24)glow(x,y,13*scale,'#fff6d2',1-t/.24);
  for(let j=0;j<n;j++){
   const seed=k*113+j,s=rand(seed),angle=j*2.39996+k;
   const radius=scale*(type===1?(j%3?28:14):type===2?22+9*s:9+23*s);
   const vx=Math.cos(angle)*radius*1.25,vy=Math.sin(angle)*radius*.84;
   const end=life*(.65+.35*rand(seed+78));
   if(t>end)continue;
   const trail=Math.max(0,t-(type===2?.29:.12)),drag=type===2?3.5:5;
   const pos=1-Math.exp(-drag*t),prev=1-Math.exp(-drag*trail),gravity=type===2?21:13;
   const px=x+vx*pos,py=y+vy*pos+gravity*t*t;
   const a=Math.min(1,2.1*(1-t/end)),color=j%3?main:alt;
   streak(x+vx*prev,y+vy*prev+gravity*trail*trail,px,py,color,.85*a,scale*1.24);
   if(j%3===0)glow(px,py,3.8,color,.42*a);
   g.globalAlpha=a;g.fillStyle=j%5?color:'#fffde5';g.fillRect(px-.75,py-.75,1.5,1.5);
   if(type===3&&t>.39&&j%4===0){
    const l=7*(1-Math.exp(-8*(t-.39)));
    for(let b=0;b<3;b++)streak(px,py,px+l*Math.cos(angle+2.094*b),py+l*Math.sin(angle+2.094*b),alt,a,.9)
   }
   if(t>.3&&Math.sin(36*t+seed)>.94){
    streak(px-2,py,px+2,py,'#ffffdf',a,.8);streak(px,py-2,px,py+2,'#ffffdf',a,.8)
   }
  }
 }
 let last=0;
 function paint(ms){
  frame131=requestAnimationFrame(paint);
  if(ms-last<32)return;
  last=ms;
  const w=c.clientWidth,h=c.clientHeight;
  if(!w||!h)return;
  if(c.width!==2*w||c.height!==2*h){c.width=2*w;c.height=2*h}
  g.setTransform(2,0,0,2,0,0);g.clearRect(0,0,w,h);
  g.lineCap='round';g.globalCompositeOperation='lighter';
  const now=ms/1000+12,interval=w<160?.72:w<330?.53:w<470?.4:.32;
  for(let i=0;i<Math.floor(w/9);i++){
   g.globalAlpha=.24+.2*Math.cos(i+now*2);g.fillStyle='#badcff';
   g.fillRect(rand(i)*w,rand(i+9)*h,1,1)
  }
  for(let k=Math.floor(now/interval)-8;k<=now/interval;k++){
   const age=now-k*interval,flight=.48+.17*rand(k);
   const x=w*(.04+.92*fract(k*.618034)),y=h*(.41+.17*rand(k+33));
   if(age<flight){
    const drift=(rand(k+99)-.5)*Math.min(56,w/3);
    for(let j=0;j<14;j++){
     const a=1-age/flight+j*.025;
     const px=x+drift*a,py=y+(h-y+2)*a*a;
     streak(px,py,px+drift*.025,py+(h-y)*(.05*a+.000625),'#ffb643',1-j/14,1.7-j*.08);
     if(!j)glow(px,py,5,'#fffacb',.95)
    }
   }else{
    burst(x,y,age-flight,k,Math.min(1,h/58));
    if(k%4===0&&w>235)burst(x+(x>w/2?-46:46),y+7,age-flight-.19,k+1,.58)
   }
  }
 }
 frame131=requestAnimationFrame(paint)
}
function initSky131(){
 reduce131.addEventListener('change',()=>fireworks131());
 document.addEventListener('visibilitychange',()=>fireworks131());
 fireworks131()
}
