async ({background,route,offset,anchor})=>{
 const make=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c.getContext('2d',{alpha:false})}
 const bg=new Image();bg.src=background;await bg.decode()
 if(bg.naturalWidth!==1560 )throw Error('height '+bg.naturalHeight)
 const cells=await Promise.all([...document.querySelectorAll('.tile img')].map(async img=>{
   const raw=await (await fetch(img.src)).arrayBuffer()
   const decoder=new ImageDecoder({data:raw,type:'image/webp'})
   await decoder.tracks.ready
   const frames=[]
   for(let j=0;j<decoder.tracks.selectedTrack.frameCount;j++){const {image}=await decoder.decode({frameIndex:j});frames.push(await createImageBitmap(image));image.close()}
   decoder.close()
   return frames
 }))

 const xy=n=>[n%4*112,Math.floor(n/4)*112]
 function at(t,i){
   const time=t*12/10, k=Math.floor(time)
   const [x,y]=xy(route[k][i]),[a,b]=xy(route[k+1][i])
   const u=Math.min(1,Math.max(0,(time-k-.25)/.64)), s=u*u*u*(u*(6*u-15)+10)
   // One shared beat for all eight, including the shorter 6- and 8-frame loops.
   const f=Math.floor((((Math.round(t*20)+12)%20)/20)*cells[i].length)
   return [Math.round((x+(a-x)*s)*1.5),Math.round((y+(b-y)*s)*1.5),f]
 }
 const ctx=make(660,492),full=make(1560,bg.naturalHeight),small=make(1040,Math.round(bg.naturalHeight/1.5))
 const heart=new Path2D('M12 21.4C10.7 20.3 1 14.5 1 8.2 1 1.8 8.4-.1 12 5 15.6-.1 23 1.8 23 8.2c0 6.3-9.7 12.1-11 13.2Z')
 const board=(t)=>{
  ctx.fillStyle='#fff';ctx.fillRect(0,0,660,492)
  for(let i=0;i<8;i++){
   let [x,y,f]=at(t,i);x+=Math.round(anchor[0]);y+=Math.round(anchor[1])
   ctx.save();ctx.beginPath();ctx.roundRect(x,y,150,150,28)
   ctx.clip();ctx.fillStyle=i===3?'#fce7f3':'#f6f6f8';ctx.fillRect(x,y,150,150)
   ctx.imageSmoothingQuality='high';ctx.drawImage(cells[i][f],x,y,150,150)
   ctx.restore()
  }
  ctx.save();ctx.translate(414,246);ctx.rotate(-.15);ctx.scale(2.2,2.2);ctx.translate(-12,-12);ctx.fillStyle='#e4007f';ctx.fill(heart);ctx.restore()
 }
 window.render=(n,mode)=>{
    let t=n/20
    board(t)
    
    if(mode==='diff'){
      const rect=[]
      for(let i=0;i<8;i++){
        const a=at((n-1)/20,i),b=at(t,i)
        if(a.some((v,k)=>v!==b[k]))rect.push(a,b)
      }
      if(!rect.length)return null
      const xx=rect.map(a=>a[0]),yy=rect.map(a=>a[1])
      const x=Math.floor(Math.min(...xx)/8)*8,y=Math.floor(Math.min(...yy)/8)*8
      const w=Math.min(660,Math.ceil((Math.max(...xx)+156)/8)*8)-x,h=Math.min(492,Math.ceil((Math.max(...yy)+156)/8)*8)-y
      const patch=make(w,h)
      patch.drawImage(ctx.canvas,-x,-y)
      return [x+offset[0],y+offset[1],w,h,patch.canvas.toDataURL('image/webp',.80).split(',')[1]]
    }

    full.drawImage(bg,0,0);full.drawImage(ctx.canvas,...offset)
    if(mode==='small'){small.imageSmoothingQuality='high';small.drawImage(full.canvas,0,0,1040,Math.round(bg.naturalHeight/1.5));return small.canvas.toDataURL()}
    return full.canvas.toDataURL()
 }
}

