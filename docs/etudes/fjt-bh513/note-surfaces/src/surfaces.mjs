// Simulation des surfaces Konseyali (11/11/2026) sur le scénario retenu du FJT : rétrécit les logements autour du noyau, garde fixes les bouts raccordés
import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
const ROOT='C:/GITHUB/code-runner'; globalThis.window=globalThis;
const imp=p=>import(pathToFileURL(path.join(ROOT,p)).href).then(m=>m.default||m);
const C=await imp('src/bve/bve-collectif.mjs'), CC=await imp('src/bve/bve-collectif-composition.mjs');
const r2=v=>Math.round(v*100)/100, clone=o=>JSON.parse(JSON.stringify(o));
const SC={
 p0:{titre:'Surfaces du programme (T1 sous 20 m²)', L:{T1s:3.3,T1bis:5.1,T2:8.1}, typo:{}},
 s1:{titre:'Scénario 1 : T1 de 16 m²', L:{T1s:2.7,T1bis:5.4,T2:8.1}, typo:{}},
 s2:{titre:'Scénario 2 : T1 bis → T1 de 25 m², T2 → T1 bis de 30 m²', L:{T1s:3.6,T1bis:4.2,T2:5.4}, typo:{T1bis:'T1s',T2:'T1bis'}},
 s3:{titre:'Scénario 3 : réductions cumulées', L:{T1s:2.7,T1bis:4.2,T2:5.4}, typo:{T1bis:'T1s',T2:'T1bis'}},
};
const GARDE={'Bât. A':'fin','Bât. B':'debut','Bât. A’ (sur parking)':'debut','Bât. B’ (sur parking)':'fin'};
const SUF={T1s:'T1',T1bis:'T1bis',T2:'T2'};
function mapper(units,N){ // units: [{a,b,w2}] ; N ancre (noyau)
  const R=units.filter(u=>u.a>=N-0.01).sort((p,q)=>p.a-q.a), Lf=units.filter(u=>u.b<=N+0.01).sort((p,q)=>q.b-p.b);
  return x=>{ let s=0;
    if(x>=N){ for(const u of R){ const d=(u.b-u.a)-u.w2; if(u.b<=x+1e-6) s+=d; else if(u.a<x) s+=(x-u.a)*(d/(u.b-u.a)); } return r2(x-s); }
    for(const u of Lf){ const d=(u.b-u.a)-u.w2; if(u.a>=x-1e-6) s+=d; else if(u.b>x) s+=(u.b-x)*(d/(u.b-u.a)); } return r2(x+s); };
}
const src=JSON.parse(fs.readFileSync(ROOT+'/data/projets/p_fjtbh513final.json','utf8'));
const rapport={};
for(const [k,sc] of Object.entries(SC)){
  const P=clone(src); P.id='p_fjtbh513surf'+k; P.fiche=Object.assign({},P.fiche,{titre:'FJT Mille Roches — '+sc.titre, notes:(P.fiche.notes||'')+' · Simulation des surfaces demandée par Konseyali (mail du 11/11/2026), 16/11/2026.'});
  const ops=P.delta.scenarios.v1.ops; rapport[k]={titre:sc.titre,blocs:[]};
  for(const o of ops.filter(o=>o.type==='build')){
    const b=o.block, len=b.len;
    let comp=b.composition;
    if(!comp){ const fb=C.forBlock(Object.assign({},b),{typo:b.typo||'lame',mix:b.mix||'foyer',varangue:true,largeurs:b.largeurs}); comp=CC.figer(fb.levels.map((l,i)=>({level:l.level,niveau:i,plan:l.plan})),{source:'simulation-surfaces'}); delete b.travees; }
    comp=clone(comp);
    // mapping par niveau (niveaux sans logement : celui du premier niveau habité)
    const maps=comp.levels.map(l=>{ const pl=l.plan, esc=pl.circs.find(c=>c.type==='escalier'||c.id==='escalier'); const W=Math.max(...pl.contour.map(p=>p.x));
      const N=esc? esc.x+esc.w/2 : (b.noyauCote==='fin'? W : 0);
      const units=pl.rooms.filter(r=>r.logt).map(r=>({a:r.x,b:r.x+r.w,w2:sc.L[r.typo]!=null?sc.L[r.typo]:r.w}));
      return units.length? mapper(units,N): null; });
    const ref=maps.find(m=>m); comp.levels.forEach((l,i)=>{ const m=maps[i]||ref, pl=l.plan;
      const mr=r=>{ const x1=m(r.x), x2=m(r.x+r.w); r.x=x1; r.w=r2(x2-x1); };
      pl.rooms.forEach(r=>{ mr(r); if(r.logt && sc.typo[r.typo]){ const t=sc.typo[r.typo]; r.typo=t; if(r.code) r.code=r.code.replace(/-[^-]+$/,'-'+SUF[t]); if(r.label) r.label=r.code||r.label; } });
      pl.circs.forEach(mr); pl.contour.forEach(p=>{p.x=m(p.x);}); });
    const xs=comp.levels.flatMap(l=>l.plan.contour.map(p=>p.x)), minL=Math.min(...xs), maxR=Math.max(...xs);
    const shift = GARDE[b.name]==='fin' ? len-maxR : -minL;
    comp.levels.forEach(l=>{ const pl=l.plan, z=x=>r2(x-minL); pl.rooms.forEach(r=>r.x=z(r.x)); pl.circs.forEach(c=>c.x=z(c.x)); pl.contour.forEach(p=>p.x=z(p.x)); });
    const newLen=r2(maxR-minL), az=b.az*Math.PI/180, u=[Math.sin(az),-Math.cos(az)], dc=(minL+maxR)/2+shift-len/2;
    o.at={x:r2(o.at.x+u[0]*dc), z:r2(o.at.z+u[1]*dc)}; if(o.block.at) o.block.at=o.at;
    comp.date=new Date().toISOString(); comp.source='simulation-surfaces-'+k; if(comp.largeur!=null) comp.largeur=newLen;
    b.composition=comp; b.len=newLen; b.largeurs=Object.assign({},b.largeurs||{},sc.L); if(b.noyauX!=null){ b.noyauX=r2(maps.find(m=>m)(b.noyauX)-minL); }
    const lg=comp.levels.flatMap(l=>l.plan.rooms.filter(r=>r.logt));
    rapport[k].blocs.push({nom:b.name,lenAvant:len,lenApres:newLen,depth:b.depth,deplacement:r2(dc),logements:lg.length,shab:r2(lg.reduce((s,r)=>s+r.w*r.d,0)),
      parType:lg.reduce((a,r)=>{const t=r.typo+' '+r2(r.w*r.d); a[t]=(a[t]||0)+1; return a;},{})});
  }
  fs.writeFileSync(ROOT+'/data/projets/'+P.id+'.json',JSON.stringify(P));
}
fs.writeFileSync(process.argv[2]||'rapport-surfaces.json',JSON.stringify(rapport,null,1));
for(const [k,r] of Object.entries(rapport)){ console.log('==',k,r.titre); let n=0,s=0; for(const b of r.blocs){ n+=b.logements; s+=b.shab; console.log('  ',b.nom,b.lenAvant,'→',b.lenApres,'dépl',b.deplacement,b.logements,'lgts',b.shab,'m²',JSON.stringify(b.parType)); } console.log('   total',n,'lgts',r2(s),'m² SHAB'); }
process.exit(0);
