// usage: FMT=wide|tall node render.js <out.mp4> [frames]   |   FMT=.. node render.js <dir> stills t1,t2,...   |   node render.js <out.png> thumb (the finished site on its phone, without the caption)
const {chromium}=require('playwright');const {spawn}=require('child_process');const path=require('path');
(async()=>{
 const [out,a2,a3]=process.argv.slice(2);const fmt=process.env.FMT||'wide';
 const vp=fmt==='wide'?{width:1920,height:1080}:{width:1080,height:1920};
 const b=await chromium.launch();const pg=await b.newPage({viewport:vp,deviceScaleFactor:1});
 pg.on('pageerror',e=>console.error('PAGE ERROR',e.message));
 await pg.goto('file://'+path.resolve(__dirname,'video.html')+'?fmt='+fmt);
 await pg.evaluate(()=>window.ready);
 if(a2==='thumb'){await pg.evaluate(()=>{seek(17);document.querySelector('#cap').style.visibility='hidden'});await pg.screenshot({path:out,clip:{x:560,y:130,width:1360,height:768}});await b.close();return}
 if(a2==='stills'){for(const s of a3.split(',')){await pg.evaluate(t=>seek(t),+s);await pg.screenshot({path:`${out}/${fmt}_${s}.png`});}await b.close();return}
 const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p','-r','30',out],{stdio:['pipe','inherit','inherit']});
 const N=+(a2||1170);for(let i=0;i<N;i++){await pg.evaluate(t=>seek(t),i/30);const buf=await pg.screenshot({type:'jpeg',quality:95});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));}
 ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();
})();
