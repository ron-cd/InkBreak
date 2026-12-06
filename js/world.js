/* Hand-authored continuous level. All distances are logical Canvas pixels.
   Platforms use one-way collision, as in Adventure Quest. */
window.InkWorld = (() => {
  const AREA_WIDTH=4000, LENGTH=16000, FLOOR=365;
  const names=['Whispering Woods','The Forgotten Crossing','The Inkbound Forest','The Moonlit Shrine'];
  const taglines=['Learn the rhythm of the forest.','Follow the lanterns across the water.','The ink grows stronger here.','Return the six seals to the shrine.'];
  const gaps=[[[650,735],[1500,1600],[2220,2320],[3300,3420]],[[440,555],[1280,1420],[2180,2390],[3250,3370]],[[420,545],[1160,1280],[1970,2170],[2850,2980],[3510,3630]],[[470,610],[1300,1490],[2270,2395],[3100,3310]]];
  const sealPositions=[{x:1040,y:294},{x:2850,y:294},{x:5760,y:228,tier:2},{x:8570,y:294},{x:10660,y:175,tier:3},{x:14560,y:172,tier:3}];
  function build(){
    const platforms=[],items=[],enemies=[],hazards=[],checkpoints=[],decor=[],signs=[],mushrooms=[],switches=[],secrets=[],projectiles=[];let id=0;
    const addP=(x,y,w,h,kind='static',extra={})=>{let p={id:id++,x,y,w,h,kind,baseX:x,baseY:y,dx:0,dy:0,solid:true,...extra};platforms.push(p);return p;};
    const addItem=(type,x,y)=>items.push({id:id++,type,x,y,collected:false});
    const addEnemy=(type,x,y,min,max)=>enemies.push({id:id++,type,x,y,baseY:y,min,max,w:type==='thorn'?36:type==='oni'?31:27,h:type==='thorn'?36:type==='oni'?29:25,stompable:type!=='thorn',dir:1,dead:false,phase:(x%300)/50});
    const addCP=x=>checkpoints.push({x,y:FLOOR,active:false});
    for(let a=0;a<4;a++){
      let base=a*AREA_WIDTH,from=base;
      for(let [start,end] of gaps[a]){
        start+=base;end+=base;
        addP(from,FLOOR,start-from,95,'ground',{area:a});
        // Reliable fixed stepping stones supplement moving/fading platforms on wide crossings.
        if(end-start>=175){
          addP(start+(end-start)/2-26,FLOOR-22,52,16,'bridge',{area:a});
          addP(start+12,FLOOR-66,52,13,a===1?'moving':'fading',{area:a,amplitude:a===1?28:0,period:3.8,phase:a*.4});
        }else if(a>=1&&end-start>=120){
          addP(start+(end-start)/2-24,FLOOR-30,48,14,a===1?'moving':'fading',{area:a,amplitude:18,period:3.4,phase:start%7/5});
        }
        hazards.push({type:a<2?'water':'ink',x:start,y:395,w:end-start,h:45,area:a});
        // A short arc of droplets guides the jump; none are mandatory.
        for(let i=1;i<=3;i++)addItem('drop',start+(end-start)*i/4,FLOOR-43-Math.sin(i*Math.PI/4)*25);
        from=end;
      }
      addP(from,FLOOR,base+AREA_WIDTH-from,95,'ground',{area:a});
      addCP(base+110);addCP(base+2420+(a===3?50:0));
      if(a===0)addCP(1790);if(a===1)addCP(base+1770);if(a===2)addCP(base+1500);if(a===3)addCP(base+1800);
      // Place collectible and foe encounters in the interior of each safe ground run.
      const grounds=platforms.filter(p=>p.area===a&&p.kind==='ground');
      for(let g of grounds){
        for(let x=g.x+155;x<g.x+g.w-90;x+=235){
          if(Math.abs(x-(base+110))<110)continue;
          for(let j=0;j<3;j++)addItem('drop',x+j*18,FLOOR-22-(j===1?9:0));
        }
        for(let x=g.x+220;x<g.x+g.w-180;x+=a===0?460:365){
          if(x<400||x>LENGTH-470||checkpoints.some(c=>Math.abs(c.x-x)<150)||sealPositions.some(s=>Math.abs(s.x-x)<125))continue;
          let t=a===0?'slime':a===1?(Math.floor(x/180)%2?'spirit':'slime'):(Math.floor(x/210)%2?'oni':'spirit');
          // Introduce the spiked variant after the ordinary Oni. Keep a normal
          // Oni earlier in each late-game area, and keep thorn patrols clear of seal stairs.
          if(t==='oni'&&((a===2&&x>10980)||(a===3&&x>13490&&x<14395)))t='thorn';
          const patrol=t==='thorn'?54:80;
          addEnemy(t,x,FLOOR-(t==='spirit'?63:t==='thorn'?36:t==='oni'?29:25),Math.max(g.x+50,x-patrol),Math.min(g.x+g.w-65,x+patrol));
        }
        for(let x=g.x+80;x<g.x+g.w-28;x+=137){
          let type=(Math.floor(x/137)%4===0)?'tree':(Math.floor(x/137)%4===1)?'bamboo':(Math.floor(x/137)%4===2)?'fern':'lantern';
          if(a===3&&type==='tree')type='torii';
          decor.push({type,x,y:FLOOR,area:a,scale:type==='tree'?1.35:type==='torii'?1.12:type==='bamboo'?1.05:1});
        }
        if(g.w>550){
          let x=g.x+g.w*.48;
          if(!sealPositions.some(s=>Math.abs(s.x-x)<130)&&!checkpoints.some(c=>Math.abs(c.x-x)<120)){
            addP(x,FLOOR-53,112,20,'static',{area:a});for(let j=0;j<4;j++)addItem('drop',x+13+j*28,FLOOR-73);
          }
        }
      }
      signs.push({x:base+205,y:FLOOR,text:a===0?'A / D to move. Hold SPACE to jump.':taglines[a]});
      // Healing is deliberately single-use and distributed after harder sections.
      for(const x of [base+1750,base+2650])if(grounds.some(g=>x>g.x+45&&x<g.x+g.w-45))addItem('heart',x,FLOOR-23);
      decor.push({type:'torii',x:base+290,y:FLOOR,area:a,scale:1.2});
    }
    // Bidirectional stepped routes. Every step rises at most 57 pixels;
    // a held jump can rise about 83 pixels. One-way ledges allow safe backtracking.
    // Higher seals are mandatory; the flanking steps and their droplets guide the climb.
    sealPositions.forEach((s,i)=>{
      const area=Math.floor(s.x/AREA_WIDTH),top=s.y+25;
      if(s.tier){
        for(const side of [-1,1]){
          const step=(offset,y,w)=>{
            const center=s.x+side*offset;
            addP(center-w/2,y,w,24,'stair',{area,route:i});
            for(let j=-1;j<=1;j++)addItem('drop',center+j*19,y-23);
          };
          if(s.tier===2)step(108,FLOOR-56,100);
          else{step(150,FLOOR-56,80);step(101,FLOOR-112,90);}
        }
        addP(s.x-57,top,114,28,'seal',{area,route:i});
      }else addP(s.x-57,top,114,18,'seal',{area});
      addItem('seal',s.x,s.y);
      for(let j=-2;j<=2;j++)if(j!==0)addItem('drop',s.x+j*20,s.y+9);
    });
    // Carefully spaced hazards on solid ground, introduced gradually.
    for(const [x,w] of [[3590,32],[4890,32],[6830,48],[9010,32],[9680,48],[11370,48],[12360,32],[13690,48],[15280,48]]){
      if(platforms.some(p=>p.kind==='ground'&&x>p.x+45&&x+w<p.x+p.w-45)&&!checkpoints.some(c=>Math.abs(c.x-x)<95)&&!sealPositions.some(s=>Math.abs(s.x-x)<105))hazards.push({type:'spike',x,y:FLOOR-15,w,h:15});
    }
    signs.push({x:520,y:FLOOR,text:'Jump over the gap. Follow the jade droplets.'},{x:970,y:FLOOR,text:'Sacred seal ahead. All six are required.'},{x:4080,y:FLOOR,text:'Moving platforms carry you.'},{x:8120,y:FLOOR,text:'Fading platforms flash before vanishing.'},{x:11040,y:FLOOR,text:'THORNED ONI / Jump over its spikes. Never stomp it.'},{x:5480,y:FLOOR,text:'Follow the raised ledges to the seal. Hold jump.'},{x:10210,y:FLOOR,text:'Climb the three stone steps for the high seal.'},{x:14410,y:FLOOR,text:'Climb the shrine terraces to the final seal.'},{x:15520,y:FLOOR,text:'The shrine awaits all six sacred seals.'});
    // Spirit Awakening. All new routes are optional; no secret or power-up gates a seal.
    const block=(x,y,type,reward)=>addP(x,y,32,32,'block',{area:Math.floor(x/AREA_WIDTH),blockType:type,reward,used:false,broken:false,bump:0});
    const ledge=(x,y,w,extra={})=>addP(x,y,w,24,'bonus',{area:Math.floor(x/AREA_WIDTH),...extra});
    const trail=(x,y,n=5)=>{for(let i=0;i<n;i++)addItem('drop',x+i*22,y);};
    const secret=(name,x,y,w)=>secrets.push({id:id++,name,x,y,w,h:40,found:false});
    const mushroom=(x,y)=>mushrooms.push({x,y,w:40,h:30,cooldown:0});
    // Early teaching blocks: free standing, no collision at ground height.
    block(465,287,'mystery','drops');block(503,287,'mystery','heart');
    block(1200,287,'mystery','guardian');block(1240,287,'mystery','drops');
    ledge(1880,309,105);mushroom(1930,309);ledge(1992,151,188);trail(2010,130,7);addItem('guardian',2150,129);secret('Lantern Canopy',1992,151,188);
    signs.push({x:455,y:FLOOR,tutorial:true,text:'Jump up into a gold spirit block to release its reward.'},{x:1860,y:FLOOR,tutorial:true,text:'Climb to the jade mushroom. Bounce into the lantern canopy.'});
    // A high crossing has a 210 px air gap, intended for Spirit Dash.
    ledge(5918,309,104);ledge(6010,253,140);ledge(6360,253,150);ledge(6504,309,100);
    trail(6390,230,5);addItem('wind',6490,230);secret('Skybridge Cache',6360,253,150);
    signs.push({x:4210,y:FLOOR,tutorial:true,text:'SPIRIT DASH / Jump and tap SHIFT. Recharge by landing.'},{x:6000,y:FLOOR,tutorial:true,text:'Take the high route. Jump + SHIFT across the skybridge.'});
    block(5170,287,'mystery','wind');block(7100,287,'mystery','drops');
    // v1.1 had the Lost Spirit atlas and AI but its generated encounters never selected it.
    ledge(7835,253,150);trail(7853,230,4);addEnemy('spirit',7940,190,7910,7950);
    const hopper=enemies.find(e=>e.x===6975);if(hopper)Object.assign(hopper,{type:'hopper',hopTime:0});
    addEnemy('hopper',5080,FLOOR-25,5060,5120);enemies[enemies.length-1].hopTime=0;
    // A timed switch illuminates stepping stones leading to a hidden ink vault.
    ledge(9310,309,94);switches.push({id:'vault',x:9357,y:309,time:0,duration:14});
    ledge(9400,253,94,{switchId:'vault',solid:false});ledge(9490,197,94,{switchId:'vault',solid:false});
    ledge(9580,145,95,{switchId:'vault',solid:false});
    // Crack the lower blocks from underneath for power-up rewards.
    block(9800,287,'breakable','golden');block(9840,287,'breakable','drops');block(9890,287,'breakable','drops');
    trail(9592,123,4);addItem('golden',9658,123);secret('Inkbound Vault',9580,145,95);
    signs.push({x:9310,y:FLOOR,tutorial:true,text:'SPIRIT SWITCH / Stand on the violet plate to reveal the jade stairs.'},{x:9790,y:FLOOR,tutorial:true,text:'Cracked ink blocks break when struck from below.'});
    // Shrine summit: optional bounce route, with a ranged foe on a nearby terrace.
    mushroom(14803,312);ledge(14885,158,158);trail(14905,136,5);addItem('guardian',15023,136);secret('Moon Lantern Sanctuary',14885,158,158);
    block(12660,287,'mystery','guardian');block(12700,287,'mystery','golden');block(15360,287,'breakable','drops');
    addEnemy('cursed',12965,312-25,12955,13005);addEnemy('cursed',14932,158-25,14925,14985);
    for(const e of enemies.filter(e=>e.type==='cursed'))Object.assign(e,{shotClock:0,shotDelay:2.7,windup:0,aim:1});
    signs.push({x:13060,y:FLOOR,tutorial:true,text:'CURSED LANTERN / Its glow warns of incoming ink bolts.'},{x:14800,y:FLOOR,tutorial:true,text:'Bounce high to the Moon Lantern Sanctuary.'});
    checkpoints.sort((a,b)=>a.x-b.x);checkpoints[0].active=true;
    return {platforms,items,enemies,hazards,checkpoints,decor,signs,mushrooms,switches,secrets,projectiles,goal:{x:LENGTH-220,y:FLOOR},length:LENGTH};
  }
  return {build,names,taglines,AREA_WIDTH,LENGTH,FLOOR,sealPositions};
})();
