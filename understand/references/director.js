// Runs inside the offline lesson viewer. Only data, never user-provided scripts.
function modeOf({kind,labels,frames}){
  if(kind!=='auto')return kind
  const names=labels.join(' ')
  if(frames.some(f=>f.slice(2).includes('×'))||/编号|行号/.test(names))return 'rows'
  if(labels.length===2&&/服务器|云端|客户端|server/i.test(names))return 'transfer'
  if(frames.every(f=>f.slice(2).every(s=>/^\d+(\.\d+)?$/.test(s))))return 'meter'
  if(labels.length===2&&/对比|要求|报价|方案|实际|预期|标准/.test(names))return 'compare'
  return 'flow'
}
function direct(version,cases,initial,jump,from){
 const area=el('u-scene'),reduced=matchMedia('(prefers-reduced-motion:reduce)').matches
 area.innerHTML='<div class="u-cinema"><canvas role="img"></canvas><div class="u-controls"><button id="u-play"></button><button id="u-back">上一步</button><button id="u-step">下一步</button><button id="u-restart">重播</button><button id="u-wide">全屏</button><small></small></div></div><div class="u-action"></div><details class="u-alt"><summary>讲解文字与验证依据</summary><div></div></details>'
 const shell=area.firstElementChild,cv=shell.querySelector('canvas'),c=cv.getContext('2d'),play=el('u-play')
 let k=initial,i=from,t=reduced?1200:0,last=0,raf,playing=!reduced,disposed=false
 const pi=Math.PI,TAU=pi*2,clamp=n=>Math.max(0,Math.min(1,n)),ease=n=>clamp(n)**2*(3-2*clamp(n))
 const white='#f0f8ff',muted='#a9c5dd',blue='#5be0ff',colors={idle:blue,move:blue,ok:'#54f3c2',warn:'#ffc173',stop:'#ff936a'}
 function rect(x,y,w,h,r,color,border){
   c.beginPath();c.roundRect(x,y,w,h,r);c.fillStyle=color;c.fill()
   if(border){c.strokeStyle=border;c.lineWidth=2;c.stroke()}
 }
 function circle(x,y,r,h,color,border){
   c.beginPath();c.ellipse(x,y,r,h,0,0,TAU);c.fillStyle=color;c.fill()
   if(border){c.strokeStyle=border;c.lineWidth=2;c.stroke()}
 }
 function light(x,y,r,col){
   const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,col);g.addColorStop(1,col.slice(0,7)+'00')
   c.fillStyle=g;c.fillRect(x-r,y-r,r*2,r*2)
 }
 function grad(x,w,...cols){const g=c.createLinearGradient(x,0,x+w,0);cols.forEach((s,n)=>g.addColorStop(n/(cols.length-1),s));return g}
 function label(s,x,y,size,color=white,weight=550,max=1100,align='center'){
   c.font=weight+' '+size+'px Arial,"Microsoft YaHei",sans-serif';c.fillStyle=color;c.textAlign=align;c.textBaseline='middle'
   const m=c.measureText(s).width
   if(m>max*1.5&&s.length>3){
     const j=Math.ceil(s.length/2)
     c.fillText(s.slice(0,j),x,y-size*.47,max);c.fillText(s.slice(j),x,y+size*.47,max)
   }else c.fillText(s,x,y,max)
 }
 function line(x,y,a,b,col,w=2){c.beginPath();c.moveTo(x,y);c.lineTo(a,b);c.strokeStyle=col;c.lineWidth=w;c.stroke()}
 const duration=()=>i===version.animations[k].frames.length-1?4200:2700
 function paint(){
   const track=version.animations[k],{labels,frames}=track,mode=modeOf(track),f=frames[i],v=f.slice(2),old=frames[Math.max(0,i-1)].slice(2)
   const end=i===frames.length-1,n=labels.length,col=colors[f[1]],u=clamp(t/duration()),p=reduced?1:ease(t/950)
   const changed=v.map((value,j)=>value===old[j]?-1:j).filter(j=>j>=0)
   const focus=end&&track.focus!=null?track.focus:changed.length===1?changed[0]:-1
   const narrow=cv.clientWidth<570,stack=mode==='rows'||mode==='meter'||n>3||(narrow&&n>2)
   const W=narrow?760:1200,H=(narrow?760:640)+(stack?Math.max(0,n-4)*70:0)
   if(cv.width!==W||cv.height!==H){cv.width=W;cv.height=H}
   const y=H/2+34
   c.fillStyle='#050e1c';c.fillRect(0,0,W,H)
   light(W*.31,y,W*.57,'#155b8b65');light(W*.83,y,380,col+'19')
   for(let j=0;j<9;j++)for(let a=0;a<34;a++)circle((a+.5)*W/34,y+48+j*16,1.2,1.2,'#6ddfff23')
   const names={rows:'行变化',transfer:'数据传输',meter:'数值对比',flow:'业务流程',compare:'对照判断'}
   const info=cases[k],title=end&&f[0].length<5&&info[2].length<=22?info[2]:f[0],note=end?info[3]:info[1]
   label(names[mode]+'   /   '+info[0],42,45,narrow?26:23,muted,500,W-235,'left')
   label('场景 '+(k+1)+' / '+cases.length,W-42,45,23,col,600,150,'right')
   label(title,42,118,narrow?43:49,col,700,W-84,'left')
   const z=reduced?1:1+.047*Math.sin(pi*u),pan=focus<0||stack?0:(.5-focus/(n-1))*W*(z-1)
   c.save();c.translate(W/2+pan,y);c.scale(z,z);c.translate(-W/2,-y)
   if(stack){
     const rowH=Math.min(narrow?100:89,(H-327)/n),top=y-n*rowH/2-10
     const rank=(arr,j)=>arr.slice(0,j).filter(x=>(x==='×')===(arr[j]==='×')).length+(arr[j]==='×'?arr.filter(x=>x!=='×').length:0)
     const amount=s=>Number(s.replaceAll(',','')),meter=mode==='meter'&&frames.every(r=>r.slice(2).every(s=>Number.isFinite(amount(s))&&amount(s)>=0))
     const max=meter?Math.max(1,...frames.flatMap(r=>r.slice(2).map(amount))):1
     if(meter&&n===2&&end){
       const delta=Math.abs(amount(v[0])-amount(v[1]))
       const difference=delta===0?'两项相同':'相差 '+delta.toLocaleString('zh-CN',{maximumSignificantDigits:10})
       label(difference,W/2,top+rowH*n+34,29,col,650,W-100)
     }
     for(let j=0;j<n;j++){
       let yy=top+rowH*((1-p)*rank(old,j)+p*rank(v,j)),removed=v[j]==='×',changed=focus===j||(focus<0&&v[j]!==old[j])
       const xx=49+(!reduced&&mode==='rows'?Math.sin(pi*u)*5:0)
       rect(xx,yy,W-2*xx,rowH-9,10,removed?'#412938':changed?'#133449':'#0e2236',changed?col:'#234563')
       const cy=yy+(rowH-9)/2
       label(labels[j],xx+20,cy,26,removed?'#ffae98':white,550,W*.28,'left')
       if(meter){
         const a=amount(old[j])*(1-p)+amount(v[j])*p,bw=W*.39,bx=W*.38
         rect(bx,cy-9,bw,18,8,'#263c54')
         if(a)rect(bx,cy-9,bw*a/max,18,8,grad(bx,bw,'#168cb1',j%2?'#b7abff':'#62f6d5'))
         label(p===1?v[j]:a.toLocaleString('zh-CN',{maximumFractionDigits:2}),W-72,cy,30,white,650,W*.15,'right')
       }else{
         const before=frames[0][j+2]
         if(removed)line(xx+16,cy,xx+W*.28,cy,'#ff9371',3)
         if(before!==v[j]&&before!=='×')label(before+'   →',W*.56,cy,23,muted,500,W*.23,'right')
         label(removed?'已移除':v[j],W-73,cy,29,removed?'#ffb497':changed?col:white,650,W*.32,'right')
       }
     }
   }else{
     const bw=narrow?246:n===2?356:292
     const centers=n===2?[W*.235,W*.765]:[W*.18,W*.5,W*.82]
     const spin=reduced?0:Math.sin(pi*u)
     for(let j=0;j<n-1;j++){
       let a=centers[j]+bw/2,b=centers[j+1]-bw/2,m=(a+b)/2
       line(a,y,b,y,col+'6a',3)
       if(mode==='transfer'&&f[1]==='move'){
         const x=a+24+(b-a-48)*ease(u)
         light(x,y,58,col+'85')
         const r=22,h=9+spin*6
         c.save();c.translate(x,y)
         function face(path,tone){c.beginPath();path.forEach(([x,y],index)=>index?c.lineTo(x,y):c.moveTo(x,y));c.closePath();c.fillStyle=tone;c.fill();c.strokeStyle=col;c.stroke()}
         face([[-r,-r],[r,-r],[r-h,-r-h],[-r-h,-r-h]],col)
         face([[-r,-r],[-r-h,-r-h],[-r-h,r-h],[-r,r]],'#11769a')
         rect(-r,-r,44,44,1,'#123b55',col);label(v[0],0,0,22,white,600,40);c.restore()
       }else{
         circle(m,y,25,25,'#0b1a2b',col)
         label(mode==='compare'?'↔':mode==='transfer'?({idle:'·',warn:'!',stop:'×',ok:'✓'})[f[1]]:'→',m,y,27,col,650)
       }
     }
     centers.forEach((x,j)=>{
       const hot=focus===j||focus<0&&v[j]!==old[j],rim=hot?col:'#4d8aac',db=mode==='transfer'&&j===1
       c.save();c.translate(x,y)
       circle(0,139,bw*.48,21,'#061a29',rim+'65')
       circle(0,139,bw*.54,28,'transparent',rim+'38')
       if(focus>=0&&!hot)c.globalAlpha=.79
       if(db){
         const r=bw*.436
         for(let a=2;a>=0;a--){
           const yy=-96+a*(64+spin*3)
           const metal=grad(-r,2*r,'#265371','#112640','#28527a','#0a1b32','#34627c')
           circle(0,yy+54,r,30,metal,rim)
           c.fillStyle=metal;c.fillRect(-r,yy,2*r,54)
           circle(0,yy,r,30,'#15344d',rim)
           for(let l=0;l<3;l++)circle(-r*.79+l*10,yy+44,3,3,col)
         }
         label(labels[j],0,-96,23,white,600,bw*.63)
         rect(-bw*.3,-21,bw*.6,76,13,'#07172b',rim)
       }else{
         const angle=(j===0?-1:1)*(.042+spin*.03)
         c.transform(.98,angle,0,.99,0,0)
         for(let z=2;z>=0;z--)rect(-bw/2-z*5,-111+z*7,bw,220,18,z?'#10273e':grad(-bw/2,bw,'#193d59','#0e2139'),rim)
         for(let l=0;l<3;l++)circle(-bw/2+23+l*11,-90,3,3,l===0?rim:'#52738b')
         label(labels[j],0,-55,25,white,550,bw-28)
         rect(-bw*.41,-18,bw*.82,81,10,'#07192d',rim+'91')
       }
       const value=v[j]
       label(value,0,db?17:23,value.length>6?28:40,hot?col:white,700,bw*(db?.55:.74))
       if(hot){
         c.beginPath();c.ellipse(0,db?17:23,bw*(db?.34:.43),51,-.055,-pi*.6,-pi*.6+TAU*p);c.strokeStyle=col;c.lineWidth=2.5;c.stroke()
       }
       if(old[j]!==value&&old[j]!=='×')label('原值  '+old[j],0,db?108:87,19,muted,500,bw*.76)
       c.restore()
     })
   }
   c.restore()
   const bottom=note.length>(narrow?42:76)?note.slice(0,narrow?41:75)+'…':note
   label(bottom,42,H-76,narrow?29:25,white,500,W-84,'left')
   const len=(W-84)/frames.length
   frames.forEach((_,j)=>{
     rect(42+j*len,H-24,len-6,5,2,'#294258')
     const w=(len-6)*(j<i?1:j===i?u:0)
     if(w>0)rect(42+j*len,H-24,w,5,2,col)
   })
 }
 function sync(){
   const tr=version.animations[k],info=cases[k],f=tr.frames[i]
   cv.setAttribute('aria-label',[info[0],f[0],...tr.labels.map((l,j)=>l+' '+f[j+2]),info[3]].join('。'))
   cv.dataset.mode=modeOf(tr);cv.dataset.step=i;cv.dataset.case=k
   for(const [j,b] of [...el('u-switch').children].entries())b.setAttribute('aria-pressed',String(k===j))
   shell.querySelector('small').textContent='步骤 '+(i+1)+' / '+tr.frames.length+' · 模拟'
   area.querySelector('.u-alt div').textContent=info.slice(1).join('　·　')
   const actions=area.querySelector('.u-action');actions.replaceChildren()
   for(const [label,target,frame] of tr.actions||[]){
     const b=document.createElement('button');b.textContent=label;b.onclick=()=>jump(target,frame);actions.append(b)
   }
   el('u-back').disabled=!i&&!k
   play.textContent=playing?'暂停':'播放'
   paint()
 }
 function move(dir){
   i+=dir
   if(i<0){k=Math.max(0,k-1);i=version.animations[k].frames.length-1}
   if(i>=version.animations[k].frames.length){k=(k+1)%cases.length;i=0}
   t=playing?0:1200;sync()
 }
 let lastPaint=0
 function tick(now){
   if(disposed||!cv.isConnected)return
   if(playing&&!document.hidden){
     t+=last?Math.min(120,now-last):0
     if(t>=duration())move(1);else if(now-lastPaint>=32){paint();lastPaint=now}
   }
   last=now;raf=requestAnimationFrame(tick)
 }
 play.onclick=()=>{playing=!playing;play.textContent=playing?'暂停':'播放'}
 el('u-step').onclick=()=>{playing=false;move(1)}
 el('u-back').onclick=()=>{playing=false;move(-1)}
 el('u-restart').onclick=()=>{i=0;t=0;playing=true;sync()}
 const wide=el('u-wide')
 wide.hidden=!document.fullscreenEnabled
 wide.onclick=()=>document.fullscreenElement?document.exitFullscreen():shell.requestFullscreen()
 shell.onfullscreenchange=()=>{wide.textContent=document.fullscreenElement?'退出全屏':'全屏';paint()}
 const resize=new ResizeObserver(paint);resize.observe(shell)
 const watch=new MutationObserver(()=>{if(!cv.isConnected)dispose()})
 watch.observe(host||area.parentElement,{childList:true})
 function dispose(){disposed=true;cancelAnimationFrame(raf);resize.disconnect();watch.disconnect()}
 cleanup=dispose;sync();raf=requestAnimationFrame(tick)
}
