"""Browser integration tests with inline local asset adapter for restricted environments.
Run: python tests/browser_test.py (requires Playwright and Chromium).
The harness uses the shipped code; only asset URLs and QA enablement are adapted.
"""
from pathlib import Path
import base64, json, re, os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
assets={f'assets/{p.name}':'data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode() for p in (ROOT/'assets').glob('*.png')}
html=(ROOT/'index.html').read_text()
html=html.replace('<link rel="stylesheet" href="style.css">','<style>'+(ROOT/'style.css').read_text()+'</style>')
html=re.sub(r'<script src="js/[^\"]+"></script>','',html)
for name,url in assets.items():html=html.replace('src="'+name+'"','src="'+url+'"')
checks=[]
def check(name,ok):
 assert ok,name
 checks.append(name);print('PASS:',name,flush=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1366,'height':768});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(html)
 page.evaluate('''(assets)=>{const descriptor=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');Object.defineProperty(HTMLImageElement.prototype,'src',{get:descriptor.get,set(v){descriptor.set.call(this,assets[v]||v);},configurable:true});const data={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>data[k]??null,setItem:(k,v)=>data[k]=String(v)},configurable:true});}''',assets)
 for name in ['sprite-bounds','audio','world','game']:
  code=(ROOT/'js'/f'{name}.js').read_text().replace("new URLSearchParams(location.search).get('qa')==='1'",'true')
  page.add_script_tag(content=code)
 page.wait_for_selector('#menu:visible',timeout=10000)
 check('Menu and all 52 local PNG assets load',page.evaluate('InkbreakQA.state().assets.length===52'))
 if os.environ.get('INK_SCREENSHOTS'): page.screenshot(path=os.path.join(os.environ['INK_SCREENSHOTS'],'menu.png'))
 page.keyboard.press('ArrowDown');page.keyboard.press('Enter');check('Keyboard navigation opens How to Play',page.locator('#help').is_visible())
 if os.environ.get('INK_SCREENSHOTS'):
  page.wait_for_timeout(230);page.screenshot(path=os.path.join(os.environ['INK_SCREENSHOTS'],'help.png'))
 page.keyboard.press('Escape')
 page.locator('#menu [data-action=settings]').click();page.locator('#master').fill('23');page.locator('[data-setting=mute]').check();check('Settings controls update and save values',page.evaluate('InkbreakQA.state().settings.master===23 && InkbreakQA.state().settings.mute && JSON.parse(localStorage.getItem("inkbreak.settings.v1")).master===23'))
 page.wait_for_timeout(150);check('Web Audio gain controls and mute',page.evaluate('InkbreakQA.state().audio.state==="running" && InkbreakQA.state().audio.master<0.03'));page.locator('[data-action=defaults]').click();page.locator('[data-action=settings-back]').click();page.locator('#menu [data-action=credits]').click();check('Credits opens',page.locator('#credits').is_visible());page.keyboard.press('Escape')
 page.locator('#menu [data-action=start]').click();check('Start opens story',page.locator('#intro').is_visible());page.locator('#intro [data-action=begin]').first.click();check('Story begins gameplay',page.locator('#hud').is_visible())
 page.keyboard.down('KeyD');page.wait_for_timeout(220);page.keyboard.up('KeyD');check('Real keyboard movement',page.evaluate('InkbreakQA.state().player.x>112'))
 page.keyboard.down('Space');page.wait_for_timeout(190);page.keyboard.up('Space');check('Real keyboard jump',page.evaluate('InkbreakQA.state().player.y<320'))
 if os.environ.get('INK_SCREENSHOTS'): page.screenshot(path=os.path.join(os.environ['INK_SCREENSHOTS'],'game.png'))
 page.keyboard.press('Escape');t=page.evaluate('InkbreakQA.state().runTime');page.wait_for_timeout(150);check('Pause freezes simulation',page.evaluate('InkbreakQA.state().runTime')==t)
 if os.environ.get('INK_SCREENSHOTS'): page.screenshot(path=os.path.join(os.environ['INK_SCREENSHOTS'],'pause.png'))
 page.locator('#pause [data-action=settings]').click();page.locator('[data-action=settings-back]').click();check('Pause settings returns to pause',page.locator('#pause').is_visible());page.keyboard.press('Escape')
 # Synchronous QA steps exercise exact simulation code, without wall-clock delays.
 check('Stomp, bounce, single award',page.evaluate('''()=>{let q=InkbreakQA;q.reset('play');let e=q.state().world.enemies[0];q.place(e.x,e.y-29,0,180);q.step(4);let s=q.state();return e.dead&&s.score===100&&s.player.vy<0;}'''))
 check('Side collision, invulnerability, no repeated loss',page.evaluate('''()=>{let q=InkbreakQA;q.reset('play');let e=q.state().world.enemies[0];q.place(e.x-15,e.y+1,0,0);q.step(1);let hp=q.state().player.health;q.damage(e);return hp===2&&q.state().player.health===2;}'''))
 check('Thorned Oni cannot be stomped: damage, no kill, no points',page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');let e=q.state().world.enemies.find(e=>e.type==='thorn');q.place(e.x+1,e.y-29,0,180);q.step(4);let s=q.state();return !e.dead&&s.player.health===2&&s.defeated===0&&s.score===0;}"""))
 check('Thorn side contact and temporary invulnerability',page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');let e=q.state().world.enemies.find(e=>e.type==='thorn');q.place(e.x-15,e.y+8);q.step(1);let s=q.state();let hp=s.player.health;q.damage(e);return hp===2&&q.state().player.health===2&&!e.dead&&s.score===0;}"""))
 check('Late variant placement preserves ordinary Oni and early enemies',page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');let e=q.state().world.enemies;return e.filter(x=>x.type==='thorn').length===2&&e.filter(x=>x.type==='thorn').every(x=>x.x>=8000&&!x.stompable)&&e.some(x=>x.type==='oni'&&x.stompable)&&e.filter(x=>x.x<8000).every(x=>x.stompable);}"""))
 check('Thorn patrols leave safe landing room before spikes and gaps',page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');let w=q.state().world;return w.enemies.filter(e=>e.type==='thorn').every(e=>w.hazards.every(h=>h.x+h.w+65<=e.min||h.x>=e.max+e.w+65));}"""))
 check('Seal scoring and no duplicates',page.evaluate('''()=>{let q=InkbreakQA;q.reset('play');let i=q.state().world.items.find(i=>i.type==='seal');q.place(i.x-16,i.y-14);q.step(1);let s=q.state(),before=s.score;q.step(10);return s.seals===1&&before>=500&&q.state().score===before;}'''))
 check('Checkpoint and pit respawn preserve score and seals',page.evaluate('''()=>{let q=InkbreakQA;let s=q.state(),before=s.score,c=s.world.checkpoints[1];q.place(c.x-16,336);q.step(2);before=q.state().score;q.place(700,399);q.step(2);s=q.state();return s.checkpoint.x===c.x&&Math.abs(s.player.x-(c.x-16.5))<3&&s.player.health===2&&s.seals===1&&s.score===before;}'''))
 check('Three-heart game over and restart',page.evaluate('''()=>{let q=InkbreakQA;q.reset('play');q.damage(null,true);q.damage(null,true);q.damage(null,true);q.step(100);let over=q.state().screen==='over';q.action('restart');let s=q.state();return over&&s.screen==='play'&&s.player.health===3&&s.score===0&&s.seals===0&&s.world.enemies.every(e=>!e.dead);}'''))
 check('Moving and fading platforms update',page.evaluate('''()=>{let q=InkbreakQA;q.reset('play');let w=q.state().world,m=w.platforms.find(p=>p.kind==='moving'),f=w.platforms.find(p=>p.kind==='fading'),x=m.x,changed=false;for(let i=0;i<650;i++){q.step(1);if(!f.solid)changed=true;}return Math.abs(x-m.x)>1&&changed;}'''))
 check('Shrine refuses entry without six seals',page.evaluate('''()=>{let q=InkbreakQA;q.reset('play');q.place(15000,336);q.step(1);q.place(q.state().world.goal.x-16,336);q.step(450);return q.state().screen==='play'&&document.getElementById('toast').textContent.includes('6 more');}'''))
 # Input-only navigation helper: select an adjacent reachable stair rather than teleporting.
 page.evaluate("""()=>{window.makeClimb=(w,route,side)=>{let top=w.platforms.find(p=>p.kind==='seal'&&p.route===route),cx=top.x+top.w/2;let steps=w.platforms.filter(p=>p.route===route&&p.kind==='stair'&&Math.sign(p.x+p.w/2-cx)===side).sort((a,b)=>b.y-a.y);return [...steps,top];};window.climbControl=(q,p,steps,tick,control)=>{let target=steps[control.index];if(!target)return false;let cx=p.x+p.w/2,tx=target.x+target.w/2,dx=tx-cx;if(p.grounded&&steps.indexOf(p.on)>=control.index){control.index=steps.indexOf(p.on)+1;target=steps[control.index];if(!target)return false;tx=target.x+target.w/2;dx=tx-cx;}
  q.key('KeyD',dx>6);q.key('KeyA',dx< -6);
  if(control.hold>0&&--control.hold===0)q.key('Space',false);
  if(p.grounded&&tick-control.lastJump>25&&control.hold===0&&Math.abs(dx)<90){q.key('Space',true);control.hold=68;control.lastJump=tick;}
  return true;};}""")
 climbs=page.evaluate("""()=>{let q=InkbreakQA,out=[];for(const route of [2,4,5])for(const side of [-1,1]){q.reset('play');let w=q.state().world,steps=makeClimb(w,route,side),first=steps[0],start=first.x+first.w/2+side*26;let ground=w.platforms.find(p=>p.kind==='ground'&&start>=p.x+18&&start<=p.x+p.w-18);if(!ground){start=first.x+first.w/2-side*12;ground=w.platforms.find(p=>p.kind==='ground'&&start>=p.x+18&&start<=p.x+p.w-18);}
  if(!ground){out.push({route,side,ok:false,reason:'No safe start'});continue;}q.place(start-16.5,336);q.step(2);let c={index:0,hold:0,lastJump:-1000};let ticks=0;for(;ticks<1800;ticks++){let p=q.state().player;if(!climbControl(q,p,steps,ticks,c))break;q.step(1);}let s=q.state();out.push({route,side,ok:c.index===steps.length&&s.seals===1&&s.player.health===3,ticks,landed:c.index,seals:s.seals,feet:s.player.y+29,x:s.player.x});}return out;}""")
 print('BIDIRECTIONAL CLIMBS:',json.dumps(climbs),flush=True)
 check('All three raised seal routes climbable from both directions without damage',all(x['ok'] for x in climbs))
 # New mechanics: real simulation with targeted setup, then keyboard-like QA inputs.
 check('Mystery block underside opens once and rewards collectible droplets',page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');let b=q.state().world.platforms.find(p=>p.blockType==='mystery'&&p.reward==='drops');q.place(b.x+16-16.5,336);q.step(2);q.key('Space',true);q.step(100);q.key('Space',false);let s=q.state(),rewards=s.world.items.filter(i=>String(i.id).startsWith('block'+b.id+'-')),score=s.score;q.key('Space',true);q.step(100);q.key('Space',false);return b.used&&b.solid&&!b.broken&&s.blocksHit===1&&rewards.length===3&&rewards.every(i=>i.collected)&&score>=30&&q.state().score===score&&q.state().world.items.filter(i=>String(i.id).startsWith('block'+b.id+'-')).length===3;}"""))
 check('Cracked ink block shatters and releases Golden Ink only once',page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');let b=q.state().world.platforms.find(p=>p.blockType==='breakable'&&p.reward==='golden');q.place(b.x+16-16.5,336);q.step(2);q.key('Space',true);q.step(100);q.key('Space',false);let s=q.state();return b.broken&&!b.solid&&b.used&&s.blocksHit===1&&s.player.golden>14&&s.world.items.filter(i=>i.id==='block'+b.id).length===1;}"""))
 check('Guardian pickup from a block absorbs exactly one hit',page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');let b=q.state().world.platforms.find(p=>p.reward==='guardian');q.place(b.x+16-16.5,336);q.step(2);q.key('Space',true);q.step(100);q.key('Space',false);let p=q.state().player;if(!p.guardian)return false;q.damage({x:p.x+40,w:20});let safe=p.health===3&&!p.guardian&&p.inv>0;q.step(190);q.damage({x:p.x+40,w:20});return safe&&p.health===2;}"""))
 check('Guardian absorbs a pit hit while still respawning at checkpoint',page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');let i=q.state().world.items.find(i=>i.type==='guardian');q.place(i.x-16.5,i.y-14);q.step(1);let p=q.state().player;let guarded=p.guardian;q.place(680,399);q.step(1);return guarded&&!p.guardian&&p.health===3&&Math.abs(p.x-(q.state().checkpoint.x-16.5))<1;}"""))
 check('Wind Spirit changes speed and jump height; expires after 12 simulation seconds',page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');let i=q.state().world.items.find(i=>i.type==='wind');q.place(i.x-16.5,i.y-14);q.step(1);let p=q.state().player;if(p.wind!==12)return false;q.place(4050,336);q.step(2);q.key('KeyD',true);q.step(27);let speed=p.vx;q.key('Space',true);q.step(1);let vy=p.vy;q.key('Space',false);q.key('KeyD',false);q.place(4060,336);q.step(1500);return speed>235&&vy< -460&&p.wind===0;}"""))
 check('Golden Ink doubles only droplets and its 15s timer freezes while paused',page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');let w=q.state().world,i=w.items.find(i=>i.type==='golden');q.place(i.x-16.5,i.y-14);q.step(1);let p=q.state().player;if(p.golden!==15)return false;let d=w.items.find(i=>i.type==='drop'&&!i.collected&&i.x>180&&i.x<210),before=q.state();if(!d)d=w.items.find(i=>i.type==='drop'&&!i.collected);q.place(d.x-16.5,d.y-14);q.step(1);let after=q.state(),double=after.drops>before.drops&&after.score-before.score===20*(after.drops-before.drops);let time=p.golden;q.action('pause');q.step(180);let frozen=p.golden===time;q.action('resume');q.place(110-16.5,336);q.step(1900);return double&&frozen&&p.golden===0;}"""))
 check('Spirit Dash unlocks in Area 2 and is single-use per airtime',page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');q.key('Space',true);q.step(8);q.key('ShiftLeft',true);q.key('ShiftLeft',false);let p=q.state().player,locked=!p.dashUnlocked&&q.state().dashes===0;q.key('Space',false);q.place(4180,336);q.step(2);let unlocked=p.dashUnlocked;q.key('ShiftLeft',true);q.key('ShiftLeft',false);let groundedNoDash=q.state().dashes===0;q.key('KeyD',true);q.key('Space',true);q.step(24);q.key('ShiftLeft',true);q.key('ShiftLeft',false);let started=p.dashTime>0&&q.state().dashes===1&&!p.dashReady;q.step(6);q.key('ShiftLeft',true);q.key('ShiftLeft',false);let once=q.state().dashes===1;q.key('KeyD',false);q.step(130);q.key('Space',false);return locked&&unlocked&&groundedNoDash&&started&&once&&p.grounded&&p.dashReady;}"""))
 check('Spirit Dash does not grant damage immunity',page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');q.place(4200,336);q.step(2);q.key('Space',true);q.step(14);q.key('ShiftLeft',true);q.key('ShiftLeft',false);let p=q.state().player,active=p.dashTime>0;q.damage({x:p.x+40,w:20});return active&&p.health===2&&p.dashTime===0&&p.inv>0;}"""))
 dash_routes=page.evaluate("""()=>{let q=InkbreakQA,out=[];for(const dir of [1,-1]){q.reset('play');let w=q.state().world,a=w.platforms.find(p=>p.x===6010&&p.kind==='bonus'),b=w.platforms.find(p=>p.x===6360&&p.kind==='bonus'),from=dir===1?a:b,to=dir===1?b:a,center=dir===1?from.x+from.w-20:from.x+20;let key=dir===1?'KeyD':'KeyA';q.place(center-16.5,from.y-29);q.step(2);q.key(key,true);q.step(6);q.key('Space',true);q.step(43);let start=q.state().player.x;q.key('ShiftLeft',true);q.key('ShiftLeft',false);let used=q.state().dashes;let landed=false,ticks=0;for(;ticks<160;ticks++){q.step(1);let p=q.state().player;if(p.grounded){landed=p.on===to;break;}}let s=q.state();out.push({dir,ok:landed&&used===1&&s.player.health===3&&s.player.dashReady,x:s.player.x,feet:s.player.y+29,ticks,secret:s.secretCount,distance:Math.abs(s.player.x-start)});}return out;}""")
 print('SKYBRIDGE DASH ROUTES:',json.dumps(dash_routes),flush=True)
 check('210px high Skybridge gap crossable with Spirit Dash in both directions',all(x['ok'] for x in dash_routes))
 spring_routes=page.evaluate("""()=>{let q=InkbreakQA,out=[];for(const [mx,groundX,targetX,secretName] of [[1930,1885,2070,'Lantern Canopy'],[14803,14750,14908,'Moon Lantern Sanctuary']]){q.reset('play');let w=q.state().world,secret=w.secrets.find(s=>s.name===secretName);q.place(groundX-16.5,336);q.step(2);q.key('Space',true);let launched=false,minFeet=365,ticks=0;for(;ticks<430;ticks++){let p=q.state().player,cx=p.x+16.5;if(p.spring)launched=true;let target=launched?targetX:mx;q.key('KeyD',cx<target-4);q.key('KeyA',cx>target+4);q.step(1);minFeet=Math.min(minFeet,p.y+29);if(secret.found)break;}let s=q.state();out.push({name:secretName,ok:launched&&secret.found&&s.player.health===3,minFeet,x:s.player.x,feet:s.player.y+29,ticks});}return out;}""")
 print('MUSHROOM ROUTES:',json.dumps(spring_routes),flush=True)
 check('Both mushroom sanctuaries accessible from ground by jump and bounce',all(x['ok'] for x in spring_routes))
 switch_route=page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');let w=q.state().world,sw=w.switches[0],steps=w.platforms.filter(p=>p.switchId===sw.id).sort((a,b)=>b.y-a.y),initial=steps.every(p=>!p.solid);q.place(sw.x-16.5,336);q.step(2);q.key('Space',true);q.step(105);q.key('Space',false);let active=sw.time>0&&steps.every(p=>p.solid);let c={index:0,hold:0,lastJump:-1000},ticks=0;for(;ticks<1300;ticks++){let p=q.state().player;if(!climbControl(q,p,steps,ticks,c))break;q.step(1);}let s=q.state(),found=w.secrets.find(s=>s.name==='Inkbound Vault').found;return {ok:initial&&active&&found&&s.player.health===3&&c.index===steps.length,initial,active,found,ticks,steps:c.index,health:s.player.health,time:sw.time};}""")
 print('SWITCH ROUTE:',json.dumps(switch_route),flush=True)
 check('Switch stairs lead from ground to Inkbound Vault with no damage',switch_route['ok'])
 check('Switch timeout and reactivation, secret discovery counted only once',page.evaluate("""()=>{let q=InkbreakQA,s=q.state(),w=s.world,sw=w.switches[0],steps=w.platforms.filter(p=>p.switchId===sw.id),before=s.secretCount;q.place(9500-16.5,336);q.step(1800);let expired=sw.time===0&&steps.every(p=>!p.solid);q.place(sw.x-16.5,sw.y-29);q.step(2);let reactivated=steps.every(p=>p.solid)&&sw.time>13;q.place(9625-16.5,145-29);q.step(2);return expired&&reactivated&&q.state().secretCount===before;}"""))
 check('All six enemy types present; restored Lost Spirit floats and awards 150',page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');let w=q.state().world,e=w.enemies.find(e=>e.type==='spirit');if(new Set(w.enemies.map(e=>e.type)).size!==6||!e)return false;let y=e.y;q.step(45);let moved=Math.abs(y-e.y)>1;q.place(e.x,e.y-29,0,200);q.step(5);let s=q.state();return moved&&e.dead&&s.defeated===1&&s.score>=150;}"""))
 check('Ink Hopper leaps, remains within its patrol, and awards 175 for a stomp',page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');let e=q.state().world.enemies.find(e=>e.type==='hopper');q.place(e.x-110,336);q.step(140);let hopped=e.y<e.baseY-20&&e.x>=e.min&&e.x<=e.max;let prev=q.state();q.place(e.x,e.y-29,0,200);q.step(4);let after=q.state();return hopped&&e.dead&&after.defeated===prev.defeated+1&&after.score-prev.score>=175;}"""))
 cursed_result=page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');let w=q.state().world,e=w.enemies.find(e=>e.type==='cursed');q.place(e.x+180,336);q.step(330);let warned=e.windup>0;q.step(90);let bolt=w.projectiles.find(b=>b.life>0);if(!bolt)return {ok:false,warned,count:w.projectiles.length,windup:e.windup};let direction=bolt.vx>0,x=bolt.x;q.step(4);let moved=bolt.x>x;q.place(bolt.x-5,bolt.y);q.step(1);let hit=q.state().player.health===2;return {ok:warned&&direction&&moved&&hit&&bolt.life<=0,warned,direction,moved,hit};}""")
 print('CURSED LANTERN:',json.dumps(cursed_result),flush=True)
 check('Cursed Lantern telegraphs, aims and fires a slow damaging projectile',cursed_result['ok'])
 check('Cursed Lantern stomp awards 225 once',page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');let e=q.state().world.enemies.find(e=>e.type==='cursed');q.place(e.x,e.y-29,0,220);q.step(5);let s=q.state(),n=s.score;q.step(8);return e.dead&&s.defeated===1&&n>=225&&q.state().score===n;}"""))
 check('Restart clears new mechanics; checkpoint respawn preserves consumed blocks and secret state',page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');let b=q.state().world.platforms.find(p=>p.blockType==='mystery'&&p.reward==='drops');q.place(b.x+16-16.5,336);q.step(2);q.key('Space',true);q.step(100);q.key('Space',false);let secret=q.state().world.secrets[0];q.place(secret.x+40-16.5,secret.y-29);q.step(2);let s=q.state(),score=s.score,found=s.secretCount;q.damage(null,true);let retained=b.used&&secret.found&&q.state().score===score&&q.state().secretCount===found&&q.state().player.dashReady;q.action('restart');let fresh=q.state();return retained&&fresh.blocksHit===0&&fresh.secretCount===0&&fresh.dashes===0&&!fresh.player.dashUnlocked&&!fresh.player.guardian&&fresh.world.platforms.every(p=>!p.used&&!p.broken)&&fresh.world.secrets.every(s=>!s.found);} """))
 access=page.evaluate("""()=>{let q=InkbreakQA,out=[];for(const [x,starts] of [[5955,[5918,6010]],[6550,[6504,6360]]]){q.reset('play');let w=q.state().world,steps=starts.map(x=>w.platforms.find(p=>p.x===x&&p.kind==='bonus'));q.place(x-16.5,336);q.step(2);let c={index:0,hold:0,lastJump:-1000},t=0;for(;t<1300;t++){let p=q.state().player;if(!climbControl(q,p,steps,t,c))break;q.step(1);}let s=q.state();out.push({x,ok:c.index===2&&s.player.health===3,ticks:t,steps:c.index});}return out;}""")
 print('SKYBRIDGE STAIR ACCESS:',json.dumps(access),flush=True)
 check('Skybridge takeoff and landing ledges accessible by steps from ground on both sides',all(x['ok'] for x in access))
 check('Progress is monotonic and restart resets it; camera look-ahead tracks forward movement',page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');q.place(4200,336);q.step(45);let before=q.state(),peak=before.peakProgress,camera=before.camera;q.key('KeyD',true);q.step(45);q.key('KeyD',false);let moving=q.state(),p=moving.player;let advanced=moving.peakProgress>peak&&moving.camera>camera&&p.x-moving.camera<768*.5;q.place(4000,336);q.step(100);let stable=q.state().peakProgress===moving.peakProgress;q.reset('play');return advanced&&stable&&q.state().peakProgress<.02;}"""))
 # Full route: no teleports, invulnerability overrides, or direct collection; deterministic key agent.
 route=page.evaluate("""()=>{const q=InkbreakQA;q.reset('play');const initial=q.state(),w=initial.world;let lastJump=-1000,hold=0,vis=new Set([0]),prev=0,tries=0,active=null,completed=new Set(),events=[],prevHp=3,prevGuard=false;
  const gaps=w.hazards.filter(h=>h.type!=='spike').sort((a,b)=>a.x-b.x),raised=w.platforms.filter(p=>p.kind==='seal'&&p.route!==undefined);
  for(let tick=0;tick<30000;tick++){
   let s=q.state(),p=s.player;vis.add(s.area);if(s.screen==='purify'){q.step(300);s=q.state();}if(s.screen!=='play')return {screen:s.screen,x:p.x,seals:s.seals,score:s.score,hp:p.health,time:s.runTime,areas:[...vis],tries,climbs:[...completed],events,dashes:s.dashes};
   if(p.health!==prevHp||p.guardian!==prevGuard){events.push({time:s.runTime,x:p.x,y:p.y,health:p.health,guard:p.guardian,cp:s.checkpoint.x,toast:document.getElementById('toast').textContent});prevHp=p.health;prevGuard=p.guardian;}let cx=p.x+p.w/2,front=p.x+p.w,feet=p.y+p.h;
   if(cx<prev-100){tries++;lastJump=-1000;active=null;hold=0;q.key('Space',false);}prev=cx;
   if(!active){let top=raised.find(z=>!completed.has(z.route)&&cx>z.x-240&&cx<z.x+z.w+30);if(top){active={steps:makeClimb(w,top.route,-1),index:0,hold,lastJump,route:top.route};}}
   if(active){if(climbControl(q,p,active.steps,tick,active)){q.step(1);continue;}completed.add(active.route);hold=active.hold;lastJump=active.lastJump;active=null;}
   let target=w.items.find(i=>i.type==='seal'&&!i.collected&&Math.abs(i.x-cx)<120&&i.y>280);
   let go=1;
   if(target&&cx>target.x+6)go=-1;
   if(target&&Math.abs(target.x-cx)<11)go=0;
   if(s.seals===6&&cx>w.goal.x)go=-1;
   q.key('KeyD',go===1);q.key('KeyA',go===-1);
   if(hold>0&&--hold===0)q.key('Space',false);
   if(p.grounded&&tick-lastJump>25&&hold===0){
    let nextGap=gaps.find(g=>g.x>=front-4&&g.x-front<45);
    let spike=w.hazards.find(h=>h.type==='spike'&&h.x>=front-5&&h.x-front<60);
    let foe=w.enemies.find(e=>!e.dead&&e.x>=front-3&&e.x-front<(e.type==='thorn'?38:75)&&Math.abs(e.y-feet)<85);
    let middle=gaps.find(g=>cx>g.x&&cx<g.x+g.w);
    if(target&&Math.abs(target.x-cx)<75||nextGap||spike||foe||middle){q.key('Space',true);hold=68;lastJump=tick;}
   }
   // Dash once near the apex across threatening enemies and wide water gaps.
   let dashThreat=w.enemies.some(e=>!e.dead&&e.x>=cx-10&&e.x-cx<140&&Math.abs(e.y-feet)<105&&(e.type==='thorn'||e.type==='hopper'))||gaps.some(g=>g.w>=125&&cx>=g.x-85&&cx<g.x+g.w-28);
   if(p.dashUnlocked&&p.dashReady&&!p.grounded&&p.vy>=-85&&p.vy<100&&go===1&&dashThreat){q.key('ShiftLeft',true);q.key('ShiftLeft',false);}
   q.step(1);
  }let s=q.state();return {screen:s.screen,x:s.player.x,seals:s.seals,hp:s.player.health,score:s.score,time:s.runTime,areas:[...vis],tries,climbs:[...completed],events,dashes:s.dashes,player:{x:s.player.x,y:s.player.y,vx:s.player.vx,vy:s.player.vy,grounded:s.player.grounded,on:s.player.on?.id,buffer:s.player.buffer,dashTime:s.player.dashTime},active:active&&{index:active.index,hold:active.hold,lastJump:active.lastJump,steps:active.steps.map(p=>({id:p.id,x:p.x,y:p.y}))}};}""")
 print('FULL ROUTE:',json.dumps(route),flush=True)
 check('End-to-end continuous route using only movement/jump/dash input',route['screen']=='victory' and route['seals']==6 and route['areas']==[0,1,2,3] and route['climbs']==[2,4,5])
 if os.environ.get('INK_SCREENSHOTS'):
  page.wait_for_timeout(260);page.screenshot(path=os.path.join(os.environ['INK_SCREENSHOTS'],'victory_run.png'))
 # Integration win test verifies all six actual item triggers and shrine, independently of agent.
 check('All six actual seals and victory, best score',page.evaluate('''()=>{let q=InkbreakQA;q.reset('play');let w=q.state().world;for(const i of w.items.filter(i=>i.type==='seal')){q.place(i.x-16,i.y-14);q.step(1);}q.place(w.goal.x-16,336);q.step(1);q.step(300);let s=q.state();return s.screen==='victory'&&s.seals===6&&s.score>=4000&&s.best>=s.score&&JSON.parse(localStorage.getItem('inkbreak.best.v1'))===s.best;}'''))
 if os.environ.get('INK_SCREENSHOTS'): page.screenshot(path=os.path.join(os.environ['INK_SCREENSHOTS'],'victory.png'))
 if os.environ.get('INK_SCREENSHOTS'):
  page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');q.place(10480,280);q.step(500);q.draw();}""")
  page.screenshot(path=os.path.join(os.environ['INK_SCREENSHOTS'],'raised.png'))
  page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');q.place(11008,336);q.step(500);q.draw();}""")
  page.screenshot(path=os.path.join(os.environ['INK_SCREENSHOTS'],'thorn.png'))
 check('Purification scene freezes the run and awards completion exactly once',page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');let w=q.state().world;for(const i of w.items.filter(i=>i.type==='seal')){q.place(i.x-16,i.y-14);q.step(1);}q.place(w.goal.x-16,336);q.step(1);let start=q.state();if(start.screen!=='purify')return false;q.step(120);let mid=q.state();if(mid.screen!=='purify'||mid.runTime!==start.runTime||mid.score!==start.score)return false;q.step(200);let end=q.state();q.step(200);return end.screen==='victory'&&end.score-start.score===1000&&q.state().score===end.score&&end.peakProgress===1&&document.querySelector('#win-stats').textContent.includes('SECRETS FOUND');}"""))
 page.evaluate("""()=>{let q=InkbreakQA;q.reset('play');let w=q.state().world;for(const i of w.items.filter(i=>i.type==='seal')){q.place(i.x-16,i.y-14);q.step(1);}q.place(w.goal.x-16,336);q.step(1);}""")
 page.keyboard.press('Enter');check('Keyboard skip from purification opens victory screen',page.locator('#victory').is_visible())
 if os.environ.get('INK_SCREENSHOTS'):
  for name,script in [
   ('mystery', "let q=InkbreakQA;q.reset('play');q.place(430,336);q.step(260);q.draw();"),
   ('canopy', "let q=InkbreakQA;q.reset('play');q.place(2045,122);q.step(180);q.draw();"),
   ('skybridge', "let q=InkbreakQA;q.reset('play');q.place(6100,224);q.step(180);q.draw();"),
   ('switch', "let q=InkbreakQA;q.reset('play');q.place(9320,336);q.step(440);q.place(9357-16.5,280);q.step(130);q.draw();"),
   ('cursed', "let q=InkbreakQA;q.reset('play');let e=q.state().world.enemies.find(e=>e.type==='cursed');q.place(e.x+180,336);q.step(330);q.draw();"),
   ('victory', "let q=InkbreakQA;q.reset('play');let w=q.state().world;for(const i of w.items.filter(i=>i.type==='seal')){q.place(i.x-16,i.y-14);q.step(1);}q.place(w.goal.x-16,336);q.step(300);q.draw();"),
   ('purification', "let q=InkbreakQA;q.reset('play');let w=q.state().world;for(const i of w.items.filter(i=>i.type==='seal')){q.place(i.x-16,i.y-14);q.step(1);}q.place(w.goal.x-280,336);q.step(180);q.place(w.goal.x-16,336);q.step(100);q.draw();")]:
   page.evaluate('()=>{'+script+'}');page.wait_for_timeout(260 if name=='victory' else 35);page.screenshot(path=os.path.join(os.environ['INK_SCREENSHOTS'],name+'.png'))
 check('No uncaught JavaScript exceptions in harness',not errors)
 print('RESULT',len(checks),'checks passed; route result above',flush=True);b.close()
