// Offline Windows export for the illustrated UI videos. Reuses the same SVG scene and audio timings.
const fs=require('fs'), path=require('path'), vm=require('vm');
const {Resvg}=require('@resvg/resvg-js');
const {spawn}=require('child_process');
const {once}=require('events');
const id=process.argv[2],fps=30;
if(!/^\d+-[a-z0-9-]+$/i.test(id))throw Error('Supply a numbered video ID');
const build=path.join(__dirname,'build',id);
const T=JSON.parse(fs.readFileSync(path.join(build,'timing.json')));
if(T.style==='mint' && T.voice!=='en-US-EmmaNeural')
 throw Error('Mint needs Emma. Sync audio.py and regenerate audio and timings for '+id);
if(!T.style||T.style==='classic'||!T.cards[0].cover||T.cards.some(c=>c.type!=='ui'))throw Error('Expected a themed UI video');
const html=fs.readFileSync(path.join(__dirname,'anim.html'),'utf8');
const context=vm.createContext({window:{},T});
vm.runInContext(html.split('<script>').at(-1).split('</script>')[0],context);
const defs=html.match(/<defs>[\s\S]*?<\/defs>/)[0];
const font={loadSystemFonts:false,defaultFontFamily:'Arial',
 fontFiles:['arial.ttf','arialbd.ttf'].map(f=>path.join(process.env.WINDIR,'Fonts',f))};
function svg(s,zoom=1,width=540){
 return new Resvg('<svg xmlns="http://www.w3.org/2000/svg" width="'+width+'" height="960" font-family="Arial">'+s+'</svg>',{font,fitTo:{mode:'zoom',value:zoom}});
}
const widths=new Map();
function width(text,size){
 const key=size+'-'+text;
 if(!widths.has(key)){
  const b=svg('<text x="0" y="100" font-weight="700" font-size="'+size+'">'+text+'</text>',1,2400).innerBBox();
  widths.set(key,b.width+3);
 }
 return widths.get(key);
}
function caption(words,t){
 const rows=[[]];
 for(const w of words){
  let row=rows.at(-1);
  if(row.length&&width([...row,w].map(x=>x.w).join(' '),40)>450){row=[];rows.push(row)}
  row.push(w);
 }
 if(rows.length>2)throw Error('Shorten caption: '+words.map(w=>w.w).join(' '));
 return rows.map((row,i)=>{
  let x=270-(row.reduce((n,w)=>n+width(w.w,40),0)+10*(row.length-1))/2;
  return row.map(w=>{
   const k=Math.min(1,Math.max(0,(t-w.t+.04)/.12));
   const el='<text font-weight="700" font-size="40" x="'+x+'" y="'+(176+(i-(rows.length-1)/2)*47+(1-k)*6)+'" fill="'+(w.a?'#bb321a':'#15263a')+'" opacity="'+k+'">'+w.w+'</text>';
   x+=width(w.w,40)+10;
   return el;
  }).join('');
 }).join('');
}
const draw=vm.runInContext(`(t,i)=>scene(t,i)+(left?'<g transform="translate(540 0) scale(-1 1)">'+man(t)+'</g>':man(t))`,context);
const open=vm.runInContext('opening',context);
function picture(t){
 let i=0;
 while(i<T.lines.length-1&&t>=T.lines[i+1].s-.1)i++;
 const phrases=T.lines[i].p;
 let p=0;
 while(p<phrases.length-1&&t>=phrases[p+1][0].t-.03)p++;
 if(!i&&!p)return defs+open(t).replace(/<text [^>]*class="headline"[^>]*>([^<]*)<\/text>/g,(line,txt)=>{
  const size=Math.min(62,Math.floor(62*444/(width(txt,62)-1.5*txt.length)));
  if(size<52)throw Error('Shorten headline: '+txt);
  return line.replace('size="62"','size="'+size+'"');
 });
 return defs+'<defs><pattern id="bg" width="24" height="24" patternUnits="userSpaceOnUse" y="'+t*4+'"><circle cx="3" cy="3" r="1.6" fill="#a9d3ea"/></pattern></defs><rect width="540" height="960" fill="#d9effb"/><rect width="540" height="960" fill="url(#bg)"/>'+draw(t,i)+caption(phrases[p],t);
}
async function render(){
 const speed=T.dur<20?.93:1;
 const frames=Math.ceil(T.dur*fps/speed);
 const output=path.resolve(__dirname,'..','learnx-'+id+'.mp4');
 const ff=spawn('ffmpeg',['-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-r','30','-i','-','-i',path.join(build,'mix.wav'),'-c:v','libx264','-threads','3','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-af','atempo='+speed,'-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',output],{stdio:['pipe','ignore','inherit']});
 const exit=once(ff,'close');
 try{
  for(let i=0;i<frames;i++){
   const rgba=svg(picture(i*speed/fps),2).render().pixels;
   if(!ff.stdin.write(rgba))await once(ff.stdin,'drain');
  }
 }finally{ff.stdin.end()}
 if((await exit)[0]!==0)throw Error('Encoding failed');
 console.log(id,frames,'frames');
}
const times=T.lines.flatMap(l=>l.p.map((ph,i)=>Math.max(0,(ph.at(-1).t+(l.p[i+1]?.[0].t??l.e))/2)));
const samples=[0,...times].map(t=>svg(picture(t),.4).render().asPng());
samples.forEach((s,i)=>fs.writeFileSync(path.join(build,'sample'+i+'.png'),s));
if(process.argv[3]!=='sheet')render().catch(e=>{console.error(e);process.exitCode=1});
