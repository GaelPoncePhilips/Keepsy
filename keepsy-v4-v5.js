// Keepsy — V3 restore + V4 (current) + V5 (custom glass). Run once via use_figma on file Xy6mIIuhXAAOAn6igV14I5.
const FONT='Google Sans Flex';
await Promise.all(['Regular','Medium','SemiBold','Bold'].map(s=>figma.loadFontAsync({family:FONT,style:s})));
const hex=h=>({r:parseInt(h.slice(1,3),16)/255,g:parseInt(h.slice(3,5),16)/255,b:parseInt(h.slice(5,7),16)/255});
const cols=await figma.variables.getLocalVariablesAsync('COLOR');
const VV=n=>cols.find(v=>v.name==='color/'+n);
const paint=(n,h)=>figma.variables.setBoundVariableForPaint({type:'SOLID',color:hex(h)},'color',VV(n));
const v3=await figma.getNodeByIdAsync("13:15");
// ---------- V4 = current state
const v4=v3.clone(); v4.name='Keepsy · Feed v4 — Blob orgánico'; v4.x=v3.x+482; v4.y=v3.y;
// ---------- restore V3
const oldBlob=v3.findOne(n=>n.name==='Blob · glass'); const idx=v3.children.indexOf(oldBlob);
const polar=(cx,cy,R,n,amp,rot=0)=>{let d='';const N=180;for(let i=0;i<N;i++){const t=i/N*2*Math.PI;const r=R*(1-amp+amp*Math.cos(n*(t+rot)));d+=(i?'L':'M')+(cx+r*Math.cos(t)).toFixed(2)+' '+(cy+r*Math.sin(t)).toFixed(2)+' ';}return d+'Z';};
const shapes=[[0,0],[9,0.07],[4,0.13,Math.PI/4],[8,0.05],[6,0.09]];const cxs=[52,138,224,310,396];
const holes=shapes.map((s,i)=>polar(cxs[i],152,36,s[0],s[1],s[2]||0)).join(' ');
const outer='M0 0 L402 0 L402 786 L110 786 C90 786 74 798 74 816 L74 834 C74 852.78 58.78 868 40 868 C21.22 868 6 852.78 6 834 L6 806 C6 796 3 789 0 786 Z';
const postHole='M104 300 L350 300 C372 300 390 318 390 340 L390 640 C390 662 372 680 350 680 L52 680 C30 680 12 662 12 640 L12 310 C12 292 18 282 18 262 C18 247.64 29.64 236 44 236 C58.36 236 70 247.64 70 262 C70 284 82 300 104 300 Z';
const nb=figma.createNodeFromSvg(`<svg width="402" height="874" viewBox="0 0 402 874" xmlns="http://www.w3.org/2000/svg"><path fill-rule="evenodd" d="${outer} ${postHole} ${holes}" fill="#19172C"/></svg>`);
nb.name='Blob · glass';nb.fills=[];v3.insertChild(idx,nb);nb.x=0;nb.y=0;
const orig=await figma.getNodeByIdAsync('7:44');const nv=nb.findAll(c=>c.type==='VECTOR')[0];nv.name='blob';nv.fills=orig.fills;nv.effects=orig.effects;
oldBlob.remove();
const sel3=v3.findOne(n=>n.name==='destination/Inicio · selected');
const ic3=sel3.findOne(n=>n.name==='icon/home');
const ind=figma.createAutoLayout('HORIZONTAL');ind.name='active-indicator';sel3.insertChild(0,ind);
ind.resize(56,32);ind.primaryAxisSizingMode='FIXED';ind.counterAxisSizingMode='FIXED';ind.primaryAxisAlignItems='CENTER';ind.counterAxisAlignItems='CENTER';ind.cornerRadius=16;ind.fills=[paint('primary-container','#4F378B')];
ind.appendChild(ic3);for(const v of ic3.findAll(n=>n.type==='VECTOR'))v.fills=[paint('on-primary-container','#EADDFF')];
sel3.itemSpacing=4;sel3.x=12;sel3.y=806;
// ---------- V5 = V4 + custom glass
const v5=v4.clone(); v5.name='Keepsy · Feed v5 — Glass propio'; v5.x=v4.x+482; v5.y=v3.y;
const bf=v5.findOne(n=>n.name==='Blob · glass'); bf.name='Blob · custom glass';
const bv=bf.findOne(n=>n.name==='blob'); bv.name='blob · base';
// base: translucent tint + aesthetic background blur + rim highlights
bv.fills=[{type:'SOLID',color:hex('#1C1A25'),opacity:0.72}];
bv.strokes=[{type:'SOLID',color:{r:1,g:1,b:1},opacity:0.10}];bv.strokeWeight=1;bv.strokeAlign='INSIDE';
bv.effects=[
 {type:'BACKGROUND_BLUR',blurType:'NORMAL',radius:28,visible:true},
 {type:'INNER_SHADOW',color:{r:1,g:1,b:1,a:0.16},offset:{x:0,y:1.5},radius:1,spread:0,visible:true,blendMode:'NORMAL'},
 {type:'INNER_SHADOW',color:{r:1,g:1,b:1,a:0.05},offset:{x:0,y:0},radius:22,spread:0,visible:true,blendMode:'NORMAL'}
];
// light component (any colour: override the fill on each instance)
const comp=figma.createComponent();comp.name='Blob light';comp.resize(160,160);comp.cornerRadius=9999;
comp.fills=[{type:'SOLID',color:hex('#CFBCFF')}];comp.effects=[{type:'LAYER_BLUR',blurType:'NORMAL',radius:48,visible:true}];
comp.description='Foco de luz del blob. Cambiá el color del relleno, el tamaño y la opacidad por instancia. Va dentro del grupo "Lights" (enmascarado por la forma del blob), blend Screen.';
comp.x=v5.x+482;comp.y=v3.y;
const mask=bv.clone();mask.name='mask · blob shape';bf.insertChild(bf.children.indexOf(bv)+1,mask);mask.x=bv.x;mask.y=bv.y;mask.effects=[];mask.strokes=[];mask.fills=[{type:'SOLID',color:{r:1,g:1,b:1}}];mask.isMask=true;
const OX=-bf.x, OY=-bf.y; // root coords -> blob frame coords
const light=(name,color,size,cx,cy,op,blur)=>{const l=comp.createInstance();l.name=name;bf.appendChild(l);l.resize(size,size);l.x=cx+OX-size/2;l.y=cy+OY-size/2;l.fills=[{type:'SOLID',color:hex(color)}];l.opacity=op;l.blendMode='SCREEN';if(blur)l.effects=[{type:'LAYER_BLUR',blurType:'NORMAL',radius:blur,visible:true}];return l;};
const lights=[
 light('light/main · halo','#CFBCFF',170,40,822,0.85),
 light('light/main · core','#F3EDFF',54,40,822,0.9,16),
 light('light/extra · pink (ejemplo)','#FFB1C6',260,330,470,0.18),
 light('light/extra · cyan (ejemplo)','#8ED9F5',220,-40,130,0.14)
];
const grp=figma.group([mask,...lights],bf);grp.name='Lights';
await v5.screenshot({scale:1});
return {v3:v3.id,v4:v4.id,v5:v5.id,comp:comp.id,lightsGroup:grp.id,restoredBlob:nb.id};
