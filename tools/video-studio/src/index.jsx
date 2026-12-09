import React from 'react';
import {AbsoluteFill, Composition, registerRoot, useCurrentFrame, useVideoConfig, interpolate, Sequence, staticFile, OffthreadVideo, Img} from 'remotion';

const defaults={title:"BUILD BETTER",subtitle:"An editable video studio",duration:6,source:null,mattePrefix:null,screenshot:null,words:[{text:"Start",start:0,end:0.6},{text:"with a story.",start:0.6,end:1.6}],shots:[{start:0,end:2,type:"talk"},{start:2,end:4,type:"slider"},{start:4,end:6,type:"wall"}],wall:[],zoom:1.04};
function Visual({type,p}){
 const frame=useCurrentFrame(),{fps}=useVideoConfig();
 const slider=interpolate(frame,[0,fps*1.5],[5,95],{extrapolateRight:"clamp"});
 if(type==="wall")return <AbsoluteFill style={{padding:36,display:"grid",gridTemplateColumns:"repeat(3,1fr)",gridTemplateRows:"repeat(3,1fr)",gap:10,background:"#101316"}}>{Array.from({length:9},(_,i)=><div key={i} style={{overflow:"hidden",position:"relative",background:["#29342e","#59493e","#263849"][i%3]}}>{p.wall[i]?<OffthreadVideo muted src={staticFile(p.wall[i])} style={{width:"100%",height:"100%",objectFit:"cover"}}/>:<span style={{position:"absolute",bottom:12,left:12,color:"#fff",fontSize:24}}>0{i+1}</span>}</div>)}</AbsoluteFill>;
 if(type==="slider")return <AbsoluteFill style={{background:"#1b2734",justifyContent:"center",alignItems:"center"}}><div style={{position:"relative",width:"88%",height:"48%",background:"#788c97",overflow:"hidden"}}>{p.screenshot&&<Img src={staticFile(p.screenshot)} style={{width:"100%",height:"100%",objectFit:"cover"}}/>}<div style={{position:"absolute",inset:0,clipPath:"inset(0 "+(100-slider)+"% 0 0)",background:"rgba(220,135,50,.28)",backdropFilter:"saturate(.8) sepia(.35)"}}/><div style={{position:"absolute",top:0,bottom:0,left:slider+"%",width:5,background:"white"}}/></div></AbsoluteFill>;
 if(type==="timeline")return <AbsoluteFill style={{background:"#15191f",padding:48,justifyContent:"center"}}>{p.screenshot?<Img src={staticFile(p.screenshot)} style={{width:"100%"}}/>:<><div style={{fontSize:42,color:"white"}}>TIMELINE / MOCKUP</div>{[0,1,2].map((n)=><div key={n} style={{display:"flex",gap:10,marginTop:16}}>{[2,3,1].map((w,i)=><div key={i} style={{flex:w,height:64,background:["#457a92","#a57551","#668b72"][n],borderRadius:8}}/>)}</div>)}</>}</AbsoluteFill>;
 return null;
}
function Social(p){
 const f=useCurrentFrame(),{fps}=useVideoConfig(),t=f/fps;
 const active=p.words.findIndex(w=>t>=w.start&&t<w.end);
 const caption=active<0?"":p.words.slice(Math.max(0,active-3),active+1).map(w=>w.text.trim()).join(" ");
 const z=interpolate(f,[0,Math.max(1,p.duration*fps)],[1,Math.min(1.12,Math.max(1,p.zoom))],{extrapolateRight:"clamp"});
 return <AbsoluteFill style={{background:"#18231f",fontFamily:"Arial",color:"#fff",overflow:"hidden"}}>
 <AbsoluteFill style={{transform:"scale("+z+")"}}>{p.source&&<OffthreadVideo src={staticFile(p.source)} style={{width:"100%",height:"100%",objectFit:"cover"}}/>}
 <AbsoluteFill style={{justifyContent:"center",alignItems:"center",padding:42}}><div style={{fontFamily:"Georgia",fontWeight:900,fontSize:100,textAlign:"center",lineHeight:.9,letterSpacing:-5,color:"#f5e8ce"}}>{p.title}</div></AbsoluteFill>
 {p.mattePrefix&&<Img src={staticFile(p.mattePrefix+"/"+String(f+1).padStart(6,"0")+".png")} style={{width:"100%",height:"100%",objectFit:"cover"}}/>}</AbsoluteFill>
 {p.shots.filter(s=>s.type!=="talk").map((s,i)=><Sequence key={i} from={Math.round(s.start*fps)} durationInFrames={Math.max(1,Math.round((s.end-s.start)*fps))}><Visual type={s.type} p={p}/></Sequence>)}
 <div style={{position:"absolute",top:64,left:48,right:48,fontSize:30,fontWeight:700,letterSpacing:2,textShadow:"0 2px 6px #000"}}>{p.subtitle}</div>
 <svg viewBox="0 0 120 30" style={{position:"absolute",top:115,left:48,width:120}}><path d="M1 22 L36 4 L67 18 L119 2" stroke="#f1b56e" strokeWidth="4" fill="none"/></svg>
 <div style={{position:"absolute",left:58,right:58,bottom:230,fontSize:58,lineHeight:1.12,fontWeight:750,textAlign:"center",textShadow:"0 3px 8px #000,0 1px 3px #000"}}>{caption}</div>
 </AbsoluteFill>;
}
function Root(){return <><Composition id="SocialVertical" component={Social} width={1080} height={1920} fps={30} durationInFrames={180} defaultProps={defaults} calculateMetadata={({props})=>({durationInFrames:Math.max(1,Math.round(props.duration*30))})}/><Composition id="SocialSquare" component={Social} width={1080} height={1080} fps={30} durationInFrames={180} defaultProps={defaults} calculateMetadata={({props})=>({durationInFrames:Math.max(1,Math.round(props.duration*30))})}/><Composition id="SocialLandscape" component={Social} width={1920} height={1080} fps={30} durationInFrames={180} defaultProps={defaults} calculateMetadata={({props})=>({durationInFrames:Math.max(1,Math.round(props.duration*30))})}/></>}
registerRoot(Root);
