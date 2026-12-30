// node tightest.js > tightest.csv. All dimensions in metres. No external packages.
let seed=73131;
function rand(){seed=(Math.imul(1664525,seed)+1013904223)>>>0; return seed/4294967296}
function normal(){return Math.sqrt(-2*Math.log(1-rand()))*Math.cos(6.283185307*rand())}
const cv=Number(process.env.CV||.065), knee=Number(process.env.KNEE||.35),
      ratio=Number(process.env.SIDE||.51), gap=Number(process.env.GAP||0);
function body(f,p){
 const h=(f?1.539:1.633)*(1+.045*normal()), w=(f?.43:.46)*(1+cv*normal());
 return [[w,.51*w],[w,knee*h],[ratio*w,h],[w,h]][p].map(x=>x-gap)
}
// Pack a prefix without rejecting large people. Sort shelves by depth.
// For staggered ellipses scale the depth axis to make circles, then use
// bands of hexagonal cells sized for the largest occupant in each band.
function rows(pool,L,W,p){
 let best=0
 for(let flip=0;flip<2;flip++) for(let band of (p||gap?[0]:[0,4,8])){
  const X=flip?W:L,Y=flip?L:W;
  function fit(n){
   let a=pool.slice(0,n).sort((a,b)=>b[1]-a[1]);
   let y=0,i=0
   while(i<n){
    let d=a[i][1],b=a[i][0],x=0;
    if(band){
     for(let j=0;j<band&&i<n;j++){
      let m=Math.floor(X/b-(j%2)*.5); if(m<=0)return false
      y+=d*(j?.866025403784439:1);i+=m
     }
    }else{
     if(b>X)return false
     while(i<n&&x+a[i][0]<=X)x+=a[i++][0]
     y+=d
    }
    if(y>Y)return false
   }
   return true
  }
  let lo=best,hi=pool.length+1
  while(hi-lo>1){let mid=(hi+lo)>>1;if(fit(mid))lo=mid;else hi=mid}
  best=lo
 }
 return best
}
// Conservative random branch: bounding boxes for ellipses. Arbitrary
// headings. Separating axes of both rectangles give minimum translation.
function randomFit(pool,L,W,n){
 let a=pool.slice(0,n).map(([w,h])=>{
  let r=rand()*Math.PI,c=Math.cos(r),s=Math.sin(r)
  return {x:rand()*L,y:rand()*W,u:w/2,v:h/2,axes:[[c,s],[-s,c]],
    dx:(Math.abs(c)*w+s*h)/2,dy:(s*w+Math.abs(c)*h)/2}
 }).filter(t=>2*t.dx<L&&2*t.dy<W)
 function radius(t,x,y){let [c,s]=t.axes[0];return t.u*Math.abs(c*x+s*y)+t.v*Math.abs(c*y-s*x)}
 let max=Math.max(...a.map(t=>t.dx))
 for(let k=0;k<=40;k++){
  let last=k===40
  for(let t of a){t.x=Math.max(t.dx,Math.min(t.x,L-t.dx));t.y=Math.max(t.dy,Math.min(t.y,W-t.dy))}
  a.sort((a,b)=>a.x-b.x)
  for(let i=0;i<a.length;i++){
   let t=a[i];if(t.out)continue
   pairs:for(let j=i+1;j<a.length;j++){
    let z=a[j],dx=z.x-t.x,dy=z.y-t.y
    if(dx>t.dx+max)break
    if(z.out||Math.abs(dy)>t.dy+z.dy||Math.abs(dx)>t.dx+z.dx)continue
    let min=Infinity,rx,ry
    for(let axes of [t.axes,z.axes])for(let [x,y] of axes){
     let proj=x*dx+y*dy,over=radius(t,x,y)+radius(z,x,y)-Math.abs(proj)
     if(over< -1e-10)continue pairs
     if(over<min){min=over;rx=proj<0?-x:x;ry=proj<0?-y:y}
    }
    if(last)z.out=true
    else {let step=min*.51+1e-9;t.x-=rx*step;t.y-=ry*step;z.x+=rx*step;z.y+=ry*step}
   }
  }
 }
 return a.filter(t=>!t.out).length
}
const dims=[[18.4,4.3],[25,4.3],[45,4.3],[19.2,4.6],[25.6,4.7],[45.7,4.9],[11.1,2],[11.1,3.4]]
console.log('trial,pose,room,rows,random,best')
for(let trial=1;trial<=30;trial++)for(let p=0;p<4;p++)for(let [L,W] of dims){
 let f=L===11.1,pool=[],area=0
 while(area<1.65*L*W){let b=body(f,p);area+=b[0]*b[1];pool.push(b)}
 let r=rows(pool,L,W,p),s=process.env.FAST?0:randomFit(pool,L,W,Math.ceil(r*1.03))
 console.log([trial,['stand','sit','side','back'][p],L+'x'+W,r,s,Math.max(r,s)].join(','))
}
