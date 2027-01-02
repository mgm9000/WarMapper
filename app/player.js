/* Analytics (app/analytics.js, 19 Dec 2026): page view, map opened, time on the map. Loaded after the page, so it never delays a map; a missing file changes nothing. */
(function(){try{var me=document.currentScript;if(!me||!me.src||/^file:/.test(location.protocol))return;var a=document.createElement('script');a.src=me.src.replace(/player\.js(\?.*)?$/,'analytics.js');a.async=true;document.head.appendChild(a)}catch(e){}})();
/* WarMapper player: the playback itself, the same for every battle.
   WM.play(battleFile) reads the battle file (core.js: WM.battle) and runs the whole page from it:
   - where each unit is at a given time (the rules are below, one set for battles followed by the clock and one for battles followed by the day);
   - which units fold into their parent when zoomed out; how symbols, lines and names are laid out and drawn;
   - the base maps and the switch between them; the controls; the timeline; the date box; the side panel.
   What differs from battle to battle is data: the battle file's "playback" section (docs/battle-file.md). No battle has code of its own. */
(function(global){
"use strict";
var WM=global.WM,EARTH=40075016.686;

/* how a recorded place was found, in words */
var FOUND={map_read:'read from a period map',sketch_read:'read from a period sketch',modern_map:'a named place on the current map',marker:'a marker at the spot',derived:'worked out from other points',estimate:'estimated from a description'};
/* what the state of a unit means: [title, explanation] */
var KIND={stated:['Placed by a source','A source puts the unit here.'],
  inferred:['Inferred position','Worked out from the sequence of events or from other units; no source states it.'],
  moving:['Moving: interpolated','No source records this stretch. The unit is drawn between two recorded positions.'],
  early:['Arrived: time inferred','No source says when the unit got here. It is shown leaving when its last record ends, moving at a march pace, and waiting here for its next record.'],
  after:['Last recorded position','The data has nothing later for this unit.'],
  unplaced:['No position recorded','The sources read so far do not say where the unit was at this time.'],
  offmap:['Off this map',''],
  offthis:['Not on this map','This position lies outside what this map shows. Switch to the current map to see it.'],
  lost:['Not followed','The sources read stop following this unit after the record below. It is taken off the map two days later.']};
var ECH={army:'XXXX',corps:'XXX',division:'XX',brigade:'X',regiment:'III',battalion:'II',battery:'I',company:'I',section:'••',squadrons:'••',detachment:'•',headquarters:'',fleet:'',squadron:'',unstated:''};   // fleet, squadron (30 Nov 2026): no echelon mark on a ship; unstated (Fix 13, 16 Dec 2026): a militia body whose size is not stated, no mark
/* base-map line widths in screen pixels, [casing, fill], by road class: for a battlefield (tactical) and for a front (operational) */
var ROADS={tactical:{m:[5,3.6],p:[4.4,3],s:[3.8,2.5],t:[3.2,2],u:[2.8,1.7],r:[2.3,1.3],v:[1.5,0.8],_:'r'},operational:{m:[3.4,2.2],r:[2.9,1.7],s:[2.2,1.1],_:'s'}};

/* A chapter preview (10 Dec 2026, "Greene's southern campaign" preview; Session 1 of the Greene brief prompt).
   A page opened with ?chapter=<id> in its address reads chapters/<id>.json from the site and shows itself that chapter's way: the clashes it
   names left off or drawn with their result, its own Next and Back, links to the full battles, its gates (a scorecard and the next phase's
   plans), opening boxes that wait for Next, the standard key, and presenter mode. The page's own battle file is not changed, and a page opened
   without ?chapter= never reads the file: it plays exactly as before. The chapter file is written by tools/export_battles.py (docs/chapter-file.md). */
WM.chapterId=function(){var m=/[?&]chapter=([a-z0-9][a-z0-9-]{0,63})(?:&|$)/.exec(String(location.search||''));return m?m[1]:null};
WM.applyChapter=function(raw,ch,id){var e=(ch.playbacks||[]).filter(function(x){return x.file===raw.id})[0]||null;raw.__ch={id:ch.id||id,title:ch.title||'',chapter:ch,entry:e};if(!e)return raw;
  var mergeIn=function(a,b){for(var k in b){if(b[k]&&typeof b[k]==='object'&&!Array.isArray(b[k])&&a[k]&&typeof a[k]==='object'&&!Array.isArray(a[k]))mergeIn(a[k],b[k]);else a[k]=b[k]}};
  raw.playback=raw.playback||{};if(e.playback)mergeIn(raw.playback,e.playback);
  /* Fix 13 (16 Dec 2026, Morgan: "All militia in this chapter"): playback.symbols.marks, {unit id: {branch, echelon}}: how a unit of a standard page is
     marked when the page is opened from the chapter (the Militia frame at Cowpens and Guilford). The page's own file is not changed. */
  var MK=(raw.playback.symbols||{}).marks;if(MK){(raw.units||[]).forEach(function(u){var m=MK[u.id];if(!m)return;if(m.branch)u.branch=m.branch;if(m.echelon)u.echelon=m.echelon});
    (raw.tracks||[]).forEach(function(tr){var m=MK[tr.unit];if(m&&m.echelon&&tr.echelon)tr.echelon=m.echelon})}
  /* Fix 18 (16 Dec 2026, Morgan: "The info box states that Morgan marches north east, but the unit symbol on the map shows Greene"):
     playback.symbols.split, {track id: {until, id, label, echelon}}: a force that one track of a standard page draws under two commanders is shown, from the
     chapter, as two: its rows up to and with `until` as a symbol of their own with that name and size, the rest as before, and the first symbol gives way to the second at the moment the second comes on. No row is changed. */
  var SP=(raw.playback.symbols||{}).split;if(SP)raw.tracks=(raw.tracks||[]).reduce(function(o,tr){var m=SP[tr.id],st=tr.steps||[],k=-1;if(m)st.forEach(function(q,i){if(q.id===m.until)k=i});if(k<0||k>=st.length-1){o.push(tr);return o}
    var f={};for(var q in tr)f[q]=tr[q];f.id=m.id;f.label=m.label;if(m.echelon)f.echelon=m.echelon;f.steps=st.slice(0,k+1);f.handed=st[k+1].show[0];tr.takes=true;tr.steps=st.slice(k+1);o.push(f,tr);return o},[]);
  var C=e.clashes||{},evAt={};(raw.events||[]).forEach(function(x){evAt[x.id]=x.start||x.at||''});
  if(C.from){var keep=function(d){return !d||String(d)>=C.from};raw.clashes=(raw.clashes||[]).filter(function(c){return keep(evAt[c.event])});raw.events=(raw.events||[]).filter(function(x){return keep(x.start)});
    raw.summaries=(raw.summaries||[]).filter(function(x){return x.kind!=='year'||String(x.to||'')>=C.from})}
  (C.result||[]).forEach(function(cid){(raw.clashes||[]).forEach(function(c){if(c.id===cid)delete c.ahead})});
  if(e.links)raw.links=e.links;
  if(e.gates)raw.gates=e.gates;
  if(e.event_view)raw.event_view=e.event_view;   // Fix 14 (16 Dec 2026): a battle with a wide opening and a box of key events, from the chapter only (Cowpens)
  if(e.views&&e.views.length)raw.views=e.views;   // Fix 11 (15 Dec 2026): a page shown in views from the chapter only (the campaign's six legs); its own file has none
  if(e.opening_boxes)raw.summaries=(raw.summaries||[]).concat(e.opening_boxes.map(function(x){var y={};for(var k in x)y[k]=x[k];y.kind='opening-box';return y}));
  if(e.opens_at&&!/[#&]at=/.test(String(location.hash||'')))try{raw.__ch.atSet=true;history.replaceState(null,'',location.pathname+location.search+'#at='+encodeURIComponent(e.opens_at))}catch(_){ }
  if(e.noindex!==false&&document.head){var mt=document.createElement('meta');mt.name='robots';mt.content='noindex';document.head.appendChild(mt)}
  return raw};
/* A battle's regional map from the chapter only (25 Dec 2026, the Trenton chapter, D-475; Morgan: "New Jersey map only from the chapter"). The chapter's
   entry for a page may name `regional`: {page, base, under, zooms?, skip?}: the base map `base` of another page of the chapter goes under this page's own
   base `under`, as `bases[].region` does in a battle's own file (SR-36), with its lines, its names and their sources. It is read from that page's battle
   file, so it is kept in one place; if it cannot be had, the battle opens on its own map alone. A page opened by itself never asks for it. */
WM.addRegional=function(raw,o,R){var P=raw.playback=raw.playback||{},BS=P.bases||[],by=function(a,id){return (a||[]).filter(function(x){return x&&x.id===id})[0]||null},
    b=by((o.playback||{}).bases,R.base),rc=b&&by(o.reconstructions,b.recon),u=by(BS,R.under);if(!b||!rc||!u||u.region||by(raw.reconstructions,rc.id))return false;
  var n={},k;for(k in b)if(!/^region/.test(k))n[k]=b[k];n.id=by(BS,'rgn')?'rgn-'+b.id:'rgn';n.hidden=true;BS.push(n);u.region=n.id;u.region_quiet=true;   // region_quiet: the field's heights are named only once its relief has come up, not bunched over the region
  if(R.zooms)u.region_zooms=R.zooms;
  raw.reconstructions=[rc].concat(raw.reconstructions||[]);raw.labels=(o.labels||[]).filter(function(l){return l.recon===rc.id&&(R.skip||[]).indexOf(l.text)<0}).concat(raw.labels||[]);
  raw.sources=raw.sources||{};var cites=JSON.stringify([rc,n]).match(/"S\d+"/g)||[];cites.forEach(function(q){q=q.slice(1,-1);if(!raw.sources[q]&&(o.sources||{})[q])raw.sources[q]=o.sources[q]});return true};
/* Where the site's own folders (chapters/, playbacks/) stand, seen from this page. The link at the top left names it in data-root: since 31 Dec 2026 its
   href is the map's campaign page (tools/build.py, way_back). */
WM.root=function(){var h=document.querySelector('a.home');return h?h.getAttribute('data-root')||h.getAttribute('href'):'../../'};
WM.loadChapter=function(id,raw,done){var home=WM.root();
  fetch(home+'chapters/'+id+'.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw new Error(r.status);return r.json()})
    .then(function(ch){var e=(ch.playbacks||[]).filter(function(x){return x.file===raw.id})[0],R=e&&e.regional,go=function(){WM.applyChapter(raw,ch,id);done()};if(!R){go();return}
      fetch(home+'playbacks/'+encodeURIComponent(R.page)+'/battle.json').then(function(r){if(!r.ok)throw new Error(r.status);return r.json()}).then(function(o){WM.addRegional(raw,o,R)}).then(go,go)},function(){raw.__ch='none';done()})};

WM.play=function(raw){
if(raw.__ch==null){var chq=WM.chapterId();if(chq){raw.__ch='loading';WM.loadChapter(chq,raw,function(){WM.play(raw)});return null}}   // a chapter preview: read its file first
var B=WM.battle(raw),P=raw.playback||{},Z=P.zoom||{},RU=P.rules||{};
if(global.__wmRules)for(var rk in global.__wmRules)RU[rk]=global.__wmRules[rk];   // for tests: try a rule on a page before its preset sets it (C-3, 5 Dec 2026)
var $=WM.$,esc=WM.esc,chip=WM.chip,lerpG=WM.lerpG,cen=WM.cen,plen=WM.plen;
var byDay=B.unit==='day',style=P.style||(byDay?'operational':'tactical'),compact=style==='operational',ORI=style==='orientation';   // ORI: an orientation (clashes and places, no units; since 25 Nov 2026)
var T0=B.T0,T1=B.T1;
/* BP-34: a campaign and the battles inside it link to each other (raw.links: written by the exporter from the Links sheet; a battle file
   with no links has none, and nothing below shows). A campaign lists its battles and marks their dates on the timeline; while the clock is
   on a battle's dates the pane offers to open it there. A battle offers the way back to its campaign at the date on its clock.
   Since 25 Nov 2026 (the South Carolina chapter) a playback can also name the one that comes next in a course chapter (kind
   "next": offered at its end, "Next in this chapter") and the one before it (kind "previous": offered at the top of the pane throughout).
   The next one opens on its own opening view, wide and with nothing drawn until play (SR-02, SR-04), unless the link gives an `at`; the
   one before opens at its `at`, its end by default (the exporter fills it in). */
var LINKS=(raw.links||[]).map(function(x){if(x.course)return {kind:x.kind,id:'course:'+x.course,name:x.label||x.title,url:x.url,course:true,from:'',to:'',t0:0,t1:0};   // the last of a chapter leads back to its course page (27 Nov 2026)
  return {kind:x.kind,id:(x.full?'full:':'')+x.playback,page:x.playback,name:x.label||x.title,from:x.from,to:x.to,at:x.at||x.from,at0:x.at||null,t0:B.time(x.from),t1:B.time(x.to),full:!!x.full}});   // D-171 (27 Dec 2026): a full battle's link has an id of its own: Cowpens is both the page before the campaign and its full battle, and openLink took the first of the two
/* The chapter preview's state (see WM.applyChapter): none of it exists on a page opened without ?chapter=, or on a battle file with no gates,
   opening boxes or presenter setting, so every existing page plays as before. */
var CH=(raw.__ch&&typeof raw.__ch==='object')?raw.__ch:null;
/* One bar across the pages of a chapter (25 Dec 2026, the Trenton chapter, D-475; Morgan: "One 1 to 4 bar across the pages"). The chapter file's `steps`
   ([{n, page, view?, title}]: every view of its pages in views, and each other page as one step) numbers the bar of a page in views through the whole
   chapter: this page's steps go to its views, the others open their page, at their view. Back into a page in views opens its last view. A page
   not in views (the battle) keeps its time bar. A chapter with no `steps`, and every page opened by itself, is as before. */
var CHS=(CH&&CH.entry&&Array.isArray(CH.chapter.steps)&&CH.chapter.steps.length)?CH.chapter.steps:null;
function chsMine(x){return x.page===CH.entry.page}
function chsNo(v){var q=CHS?CHS.filter(function(x){return chsMine(x)&&x.view===v.n})[0]:null;return q?q.n:v.n}   // a view's number: the chapter's where it numbers its steps, else the page's own
function chsLast(page){var k=0;(CHS||[]).forEach(function(x){if(x.page===page&&x.view)k=Math.max(k,x.view)});return k}
function chsOpen(x){var home=WM.root(),url=home+'playbacks/'+encodeURIComponent(x.page)+'/?chapter='+CH.id+(x.view?'#vw='+x.view:'');clk.setPlaying(false);if(/^https?:/.test(home))window.open(url,'_blank','noopener');else location.href=url}
/* Small screens (Fix 21, 19 Dec 2026; Morgan: "On small screens remove all sourcing in the description", every map): where the text is a sheet under
   the map (860 px wide or less), and a phone on its side, the pane and the sheet draw no source lines (smallScreen() is asked wherever one is drawn).
   Every source the page cites is under the i button at every size: "Sources for this page" (refsHtml). No row loses a source. */
var SMQ=window.matchMedia?matchMedia('(max-width:860px),(orientation:landscape) and (max-height:500px)'):null;
function smallScreen(){return !!(SMQ&&SMQ.matches)}
if(SMQ&&SMQ.addEventListener)SMQ.addEventListener('change',function(){panelKey='';if(opbOn)opbRender();if(mv)mv.kick()});   // turned, or the window resized across the line: the text is drawn again
var GATES=(raw.gates||[]).map(function(g,i){var v=B.time(g.at);return {i:i,id:g.id||('G'+i),g:g,t:isFinite(v)?Math.min(v,T1):T1}}).sort(function(a,b){return a.t-b.t}),gateHeld=null,chStopKind=null;
var PRS=!!(P.presenter&&P.presenter.offer),prOn=false,prHeld=false,prTick=0,PRP=null;   // presenter mode (BP-51): offered where the playback (or its chapter) says so, off until the reader turns it on
var VWR=(raw.views&&raw.views.length)?raw.views:null,VW=[],vwOn=false,vwI=-1,vwSt=null,VN={},CL_AT={},INT_PTS={},vwBoxKey='',vwFontPx=0,vwOverPx=0;   // a page in views (12 Dec 2026): see "a page in views" below; null on every other page
var KB=(raw.event_view&&!VWR&&!byDay&&!ORI)?raw.event_view:null,KS=null;   // a battle with a box of key events (Fix 14, 16 Dec 2026): see "a battle with a box of key events" below; null on every page opened without the chapter, and on every other page
var SHIP_SET=!!(P.symbols&&+P.symbols.ship_scale),SHIP_SC=SHIP_SET?+P.symbols.ship_scale:1.7;   // D-157 (12 Dec 2026): a fleet's ship mark, 1.7 unless the page (or its chapter) sets symbols.ship_scale
var OPB=(raw.summaries||[]).filter(function(x){return x.kind==='opening-box'}).sort(function(a,b){return String(a.order||'').localeCompare(String(b.order||''))}),opbOn=false,opbDone=false,opbI=0;   // opening boxes (BP-49)
var LMON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
/* The phase clock (30 Nov 2026, the Punic Wars): a battle whose sources give the order of events and no hours. The file's time.phases lists the
   phases in order, each an equal stretch of the playback's clock (time.phases[].from, .to); the clock shows "Phase 3 of 7" and the phase's
   title, never an hour, and the timeline is numbered by phase. The record's own times stay null (SR-25 holds: no note that times are estimates). */
var PHS=(raw.time.phases||[]).length?raw.time.phases.map(function(p,i){return {n:p.n||i+1,id:p.id,title:p.title||'',text:p.text||'',basis:p.basis||'',sources:p.sources||[],t0:B.time(p.from),t1:B.time(p.to),date:p.date||null}}):null;   // date (2 Dec 2026): a phase with a date of its own, where the phases of one playback are seasons apart (the siege of Carthage)
/* Place names (30 Nov 2026, the Punic Wars; Morgan: every playback with a names index): raw.names.places holds, for each place of the index the
   playback names, its modern name and its ancient forms [name, language, kind, valid from, valid to]. Map options > Place names shows Ancient,
   Modern or Both (raw.names.default, Both unless set). Ancient: the main form valid on the clock's date (the Latin leads); Both: that, with the
   modern name beneath it once zoomed in (zoom.full_names). Labels and control places that name an index place (place) follow it. */
var NMS=raw.names&&raw.names.places?raw.names:null,nmMode=NMS?(NMS.default||'both'):null;
try{if(NMS){var nmS=localStorage.getItem('wm.'+B.id+'.pnames');if(/^(ancient|modern|both)$/.test(nmS||''))nmMode=nmS}}catch(_){ }
function nmAncient(pid,v){var p=NMS&&NMS.places[pid];if(!p)return null;var d=WM.dpart(B.isoOf(Math.floor(v+1e-6))),D=WM.dk(d),hit=null,any=null;
  (p.forms||[]).forEach(function(f){if(f[2]&&f[2]!=='main'&&f[2]!=='earlier'&&f[2]!=='later')return;if(!any||f[2]==='main')any=any&&any[2]==='main'?any:f;
    if((!f[3]||WM.dk(f[3])<=D)&&(!f[4]||WM.dk(f[4])>=D)&&(!hit||f[2]==='main'))hit=f});return (hit||any||[null])[0]}
function nmLive(pid,v){var p=NMS&&NMS.places[pid],fs=p&&p.forms||[];if(!fs.length)return true;var D=WM.dk(WM.dpart(B.isoOf(Math.floor(v+1e-6))));   // a place founded in the wars (a colony, a camp) is on the map only from its first dated form (SR-31; 30 Nov 2026, Session 2)
  if(fs.every(function(f){return f[3]})&&D<Math.min.apply(null,fs.map(function(f){return WM.dk(f[3])})))return false;if(fs.every(function(f){return f[4]})&&D>Math.max.apply(null,fs.map(function(f){return WM.dk(f[4])})))return false;return true}
function nmPair(pid,fallback,v){var p=NMS&&NMS.places[pid];if(!p)return [fallback,''];var a=nmAncient(pid,v)||fallback,m=p.modern||'';
  return nmMode==='modern'?[m||a,'']:nmMode==='ancient'?[a,'']:[a,m&&m!==a?m:'']}
function phaseAt(v){if(!PHS)return null;for(var i=PHS.length-1;i>=0;i--)if(v>=PHS[i].t0-1e-6)return PHS[i];return PHS[0]}
function lday(s){var p=WM.ymd(WM.dpart(s));return p[2]+' '+LMON[p[1]-1]}
function lspan(x){if(x.course)return 'All the maps';var a=WM.dpart(x.from),b=WM.dpart(x.to),A=WM.ymd(a),Bq=WM.ymd(b),y=' '+WM.yr(Bq[0]);
  if(Bq[0]<=0)return A[0]===Bq[0]?WM.yr(A[0]):WM.yr(A[0]).replace(/ BCE$/,'')+' to '+WM.yr(Bq[0]);   // before 1 CE: years only, as the sources give them (1 Dec 2026, the Punic Wars; SR-44)
  if(a===b)return lday(a)+y;if(A[0]!==Bq[0])return WM.yr(A[0])+' to '+lday(b)+y;   // over more than a year: "1775 to 17 Jan 1781"
  return (A[1]===Bq[1]?A[2]:lday(a))+' to '+lday(b)+y}
function linkNow(x){if(x.full)return !landing&&t>=Math.floor(x.t0+1e-6)-(byDay?0:1)-1e-6;return (x.kind==='battle'&&t>=x.t0-1e-6&&t<=x.t1+(byDay?0.999:0))||(x.kind==='next'&&!landing&&t>=T1-1e-6)}   // a next link: once the clock is at the end
function linkAt(x){   // where the other playback opens: the battle at its start, or at the campaign's day if later; the campaign at the battle's day
  if(x.kind==='next')return x.at0;   // null: on its own opening view
  if(x.kind==='previous')return x.at0||x.to;
  if(x.kind==='battle'){var d=WM.dpart(B.isoOf(Math.floor(t+1e-6)))+'T00:00';return WM.cmp(d,x.at)>0?(WM.cmp(d,x.to)<0?d:x.to):x.at}
  var e=WM.dpart(B.isoOf(t)),f=WM.dpart(x.from),g=WM.dpart(x.to);return WM.cmp(e,f)<0?f:WM.cmp(e,g)>0?g:e}
function openLink(id){var x=LINKS.filter(function(l){return l.id===id})[0];if(!x)return;var home=WM.root();
  if(x.course){clk.setPlaying(false);var cu=/^https?:/.test(home)?home+x.url.replace(/^(\.\.\/)+/,''):x.url;if(/^https?:/.test(home))window.open(cu,'_blank','noopener');else location.href=cu;return}   // back to the course page
  if(x.full){var fu=home+'playbacks/'+encodeURIComponent(x.page)+'/';if(vwOn)vwGone={at:null};window.open(fu,'_blank','noopener');return}   // the full battle, on its own page as it stands, in a new tab: the chapter keeps its place (Greene preview)
  var
  a=linkAt(x),hq=(a?['at='+encodeURIComponent(a)]:[]).concat(x.kind==='previous'&&chsLast(x.id)?['vw='+chsLast(x.id)]:[]).concat(BXSW&&BXM!==BXM_DEF?['boxes='+BXM]:[]),url=home+'playbacks/'+encodeURIComponent(x.id)+'/'+(CH?'?chapter='+CH.id:'')+(hq.length?'#'+hq.join('&'):'');clk.setPlaying(false);   // N-2b: the reader's choice of boxes goes with the link
  if(/^https?:/.test(home))window.open(url,'_blank','noopener');else location.href=url}   // from an offline copy the site opens in a new tab
function linksHtml(){var pre=opbPaneHtml();if(!LINKS.length)return pre;var h=pre,now=LINKS.filter(function(x){return x.kind==='battle'&&linkNow(x)}),bt=LINKS.filter(function(x){return x.kind==='battle'&&!x.full});
  LINKS.forEach(function(x){if(x.kind==='previous')h+='<div class="cbl"><span class="eyebrow">Before this, in the chapter</span><button data-lnk="'+esc(x.id)+'">'+esc(x.name)+' <span class="cbs">'+esc(lspan(x))+'</span><span class="cbg">&larr; Open it '+(linkAt(x)===x.to?'where it ends':'at '+esc(lday(linkAt(x).slice(0,10))))+'</span></button></div>'});
  LINKS.forEach(function(x){if(x.kind==='next'&&linkNow(x))h+='<div class="cbl on"><span class="eyebrow">Next in this chapter</span><button data-lnk="'+esc(x.id)+'">'+esc(x.name)+' <span class="cbs">'+esc(lspan(x))+'</span><span class="cbg">Open it &rarr;</span></button></div>'});
  LINKS.forEach(function(x){if(x.kind==='campaign')h+='<div class="cbl"><span class="eyebrow">Part of a campaign</span><button data-lnk="'+esc(x.id)+'">'+esc(x.name)+' <span class="cbs">'+esc(lspan(x))+'</span><span class="cbg">Open the campaign at this date &rarr;</span></button></div>'});
  now.forEach(function(x){if(x.full){h+='<div class="cbl on"><span class="eyebrow">The full battle</span><button data-lnk="'+esc(x.id)+'">'+esc(x.name)+' <span class="cbs">'+esc(lspan(x))+'</span><span class="cbg">Open the full battle &#8599;</span></button></div>';return}h+='<div class="cbl on"><span class="eyebrow">A battle on this date</span><button data-lnk="'+esc(x.id)+'">'+esc(x.name)+' <span class="cbs">'+esc(lspan(x))+'</span><span class="cbg">Open the battle &rarr;</span></button></div>'});
  if(bt.length){h+='<details class="evs cbls"'+(lnkOpen?' open':'')+'><summary>Battles in this campaign ('+bt.length+')</summary><ul class="evl">';
    bt.forEach(function(x){h+='<li><button data-lnk="'+esc(x.id)+'"><span class="tm">'+esc(lspan(x))+'</span><span>'+esc(x.name)+'</span></button></li>'});h+='</ul></details>'}
  return h}
var lnkOpen=false;
/* BP-32: events tied to the map. An event lists the position rows it rests on (steps); the units are the tracks that carry them (and the
   formations above those, so a regiment folded into its brigade still counts). While an event is current, and for a while after its mark
   (the record's end, or 45 minutes / 2 days at least), its units and their arrows stand out and the other symbols are dimmed. Picking an
   event in the pane moves the clock to it and frames its units; a unit's details list the events that name it. Nothing new in the file. */
var EVT={},EVOF={},EVDIM=(P.event_dim!=null?P.event_dim:0.32),EVHOLD=byDay?2:45,EVEASE=600,evCur={};   // EVDIM: how faint the units not in the current event are; EVEASE: ms over which a unit fades or comes back
B.events.forEach(function(e){var m={};
  B.tracks.forEach(function(tr){if(tr.k.some(function(k){return !k.virtual&&e.steps.indexOf(k.id)>=0})){m[tr.id]=1;(EVOF[tr.id]=EVOF[tr.id]||[]).push(e.id)}});
  var own=Object.keys(m);
  own.forEach(function(id){var tr=B.track(id),n=0;while(tr&&tr.parent&&n++<6){m[tr.parent]=1;tr=B.track(tr.parent)}});   // the formations above count too
  B.tracks.forEach(function(tr){var p=tr,n=0;while(p&&p.parent&&n++<6){if(own.indexOf(p.parent)>=0){m[tr.id]=1;break}p=B.track(p.parent)}});   // and the parts below (a brigade's regiments, zoomed in)
  EVT[e.id]=m});
var EVH_OK=B.events.some(function(e){return e.steps.length}),evhOn=EVH_OK,evf=null;
function evFocus(){if(!evhOn||landing||sel||vwOn)return null;var e=curEvent();if(!e||!e.steps.length||!Object.keys(EVT[e.id]).length)return null;
  return t>Math.max(e.t1==null?e.t:e.t1,e.t)+EVHOLD?null:EVT[e.id]}
function frameEvent(e){   // frame the event's own rows, wherever they are on the map now
  if(base.own||!e)return;var x0=1e18,y0=1e18,x1=-1e18,y1=-1e18;
  B.tracks.forEach(function(tr){tr.k.forEach(function(k){if(k.g&&!k.virtual&&e.steps.indexOf(k.id)>=0)k.g.forEach(function(p){x0=Math.min(x0,p[0]);y0=Math.min(y0,p[1]);x1=Math.max(x1,p[0]);y1=Math.max(y1,p[1])})})});
  if(x0>x1)return;var mn=((P.follow||{}).min)||(byDay?[30000,22000]:[900,650]),cx=(x0+x1)/2,cy=(y0+y1)/2,w=Math.max(x1-x0,mn[0]),hh=Math.max(y1-y0,mn[1]);
  setFollow(false);setPreset(null);mv.jump(mv.cameraFor([cx-w/2,cy-hh/2,cx+w/2,cy+hh/2],{t:60,b:40,l:30,r:30}))}
function setEvh(v){evhOn=v;tick('cEvh',v);remember('evh',v);mv.kick()}
/* ---------- orientation playbacks (since 25 Nov 2026: the South Carolina chapter) ----------
   A playback with style "orientation" has no unit detail. Its clashes (battle file: clashes) are crossed-swords symbols in the colour and
   shape of the side that won: square, circle, triangle by the side's colour (red, blue, black), a grey diamond where no side won. Colour is
   never the only cue. A capture with no fight recorded is a small flag; a side's ships, where they fought, a small ship beside the symbol;
   a dagger marks a result the sources dispute. A clash comes on at its event's mark, fades in at its own size with a ring through its calendar
   month, then stays at full strength (Morgan, 25 Nov 2026), so the end shows the whole record. Places (battle file: places) carry a small
   marker of the same shapes for the side that held them then, or a hollow diamond when contested. Time runs month by month: about a
   second a month, more for a month with more events (playback.orientation.month_seconds, event_seconds, speeds). There is no stop during
   play; at the end the pane gives the closing summary, the wins by side and year, and who held what. */
var OR=P.orientation||{},OC=[],OPL=[],OEVR={},orSel=null,ocOn=true,octlOn=true,okeyOn=true;
/* R-2 (4 Dec 2026, the Punic Wars, SR-55; Morgan: "a unit must not disappear unless I approve"): playback.lifecycle.on gives every force an end
   state and an origin, and boxes that explain (playback.boxes.<kind>.seconds, .hold). Off, nothing below changes a playback. */
var LC=(P.lifecycle&&P.lifecycle.on)?P.lifecycle:null,LC_DIM=LC&&LC.stay_dim!=null?+LC.stay_dim:0.7,BXS=P.boxes||{},LC_ENG=!!(LC&&BXS.engagement);
/* N-2 (9 Dec 2026; Morgan's rules for info boxes; the Punic Wars, preset punic-wars): boxes.read {words_second, floor_seconds} ties a box's
   life to what it tells and to the time it takes to read; boxes.long {km, phases} gives every long move a box. See SR-66. */
var BXR=((LC||BXS.read_alone)&&BXS.read)?{wps:+(BXS.read.words_second||3),floor:+(BXS.read.floor_seconds||4),wait:+(BXS.read.wait_seconds||20)}:null,BXL=(LC&&BXS.long)?{km:+(BXS.long.km||100),ph:+(BXS.long.phases||1)}:null;
/* N-2b (SR-68, 9 Dec 2026; Morgan: "Info boxes: Full / Headlines / Off"): a reader's switch (playback.boxes.switch, the preset all) on a page that has
   boxes (a lifecycle, or an orientation's stops). full: as built. short: each box in its short form (the date, who, what happens or the result), read in
   the floor alone. off: no box and no stop bubble on the map and the clock never waits for one; the daggers and the clash marks stay. Read once from the
   page's link (boxes=full|short|off), else Headlines on a phone (under 560 px) and Full anywhere else. No browser storage. */
var BXSW=!!(BXS.switch&&(LC||ORI)),BXM_DEF=(BXSW&&window.innerWidth<560)?'short':'full',BXM=BXM_DEF;
(function(){if(!BXSW)return;var m=/[#&]boxes=(full|short|off)(?:&|$)/.exec(String(location.hash||''));if(m)BXM=m[1]})();
function bxN(){return !!BXR&&BXM!=='off'}   // the N-2 boxes are in force: read, placed, and the clock waits for them
function bxOff(){return BXM==='off'}
function bxShortOf(narrow){return !!narrow||BXM==='short'}   // a phone has always shown the short form; Headlines asks for it everywhere
function lcNoEng(a){return LC_ENG?a.filter(function(c){return c.raw.ahead}):a}   // SR-60 (C-2): a battle ahead stands at the page's very end, a moment the clock reaches only after the last stop, so its box is shown at that stop   // with an engagement box at each clash's own moment, a stop does not show the clash again
var O_MS=OR.month_seconds||1,O_ES=OR.event_seconds!=null?OR.event_seconds:0.5,O_SP=(OR.speeds&&OR.speeds.length)?OR.speeds:[2,1,0.5];
var O_GAPS=(OR.gaps||[]).map(function(g){return {t0:B.time(g.from),t1:B.time(g.to),text:g.text||''}});
/* phases (Morgan, 25 Nov 2026, South Carolina): a stretch played event by event, each event a set time after the one before however far
   apart their dates (event_seconds, 0.5), that can stop at its end (stop, true unless false) with a recap of the years it covered, after
   which the playback runs month by month. playback.orientation.phases: [{from?, until, event_seconds?, stop?, title?}]. */
var O_RT=1;
var O_PH=(OR.phases||[]).map(function(p){return {t0:p.from?B.time(p.from):T0,t1:B.time(p.until),sec:p.event_seconds!=null?+p.event_seconds:0.5,stop:p.stop!==false,title:p.title||''}}),oHalt=null;
function oPhase(v){for(var i=0;i<O_PH.length;i++)if(v>=O_PH[i].t0-1e-6&&v<O_PH[i].t1-1e-6)return O_PH[i];return null}
function oMarks(p){var m=[p.t0];B.events.forEach(function(e){if(e.t>p.t0+1e-6&&e.t<p.t1-1e-6&&m.indexOf(e.t)<0)m.push(e.t)});m.push(p.t1);return m.sort(function(a,b){return a-b})}   // the moments an event-by-event stretch steps through
function oAround(m,v){var a=m[0],b=m[m.length-1];for(var i=0;i<m.length;i++){if(m[i]<=v+1e-6)a=m[i];if(m[i]>v+1e-6){b=m[i];break}}return [a,b]}
function oStopAt(a,b){if(O_RA.length||O_RV){for(var j=0;j<O_RA.length;j++){var A=O_RA[j].t;if(A>a+1e-6&&A<=b+1e-9){oStopKind='rev';return A}}
    if(O_RV&&O_RV.stop&&!O_RV.halted&&Math.abs(a-O_RV.t1)<1e-6&&Date.now()>=holdUntil){oStopKind='halt';return a}}   // after the last year's reveal, the recap
  for(var i=0;i<O_PH.length;i++){var p=O_PH[i];if(p.stop&&p.t1>a+1e-6&&p.t1<=b+1e-9)return p.t1}return null}
function oOnStop(b){if(oStopKind==='rev'){oStopKind=null;oRevStart(b);return}oStopKind=null;if(O_RV&&Math.abs(b-O_RV.t1)<1e-6)O_RV.halted=true;
  oHalt=b;orSel=null;panelKey='';$('contTx').textContent='Continue';$('cont').hidden=false;mv.kick()}
/* the year reveal (Morgan, 26 Nov 2026, South Carolina): up to playback.orientation.reveal.until the map moves a year at a time. All of a
   year's clashes come on together: each grows slowly into a large symbol and ring, the map stops there while a bubble beside each says
   what happened and when (hold_seconds, 3), the bubbles fade, and the symbols shrink to their standard size; then the next year. The clock
   passes through the year itself in a moment, and the year's clashes stay off the map until its reveal. At the end of the last year the
   map stops (stop, true unless false) with a recap and who held what; after it, the playback runs month by month.
   playback.orientation.reveal: {until, grow_seconds?, fade_seconds?, hold_seconds?, shrink_seconds?, scale?, stop?, title?} */
var O_RV=OR.reveal&&OR.reveal.until?{t1:Math.min(T1,B.time(OR.reveal.until)),grow:+(OR.reveal.grow_seconds||1.6),fade:+(OR.reveal.fade_seconds||0.5),hold:+(OR.reveal.hold_seconds!=null?OR.reveal.hold_seconds:3),
  shrink:+(OR.reveal.shrink_seconds||1.6),scale:+(OR.reveal.scale||2.3),empty:OR.reveal.empty_seconds!=null?+OR.reveal.empty_seconds:null,etext:OR.reveal.empty_text||'',ehold:+(OR.reveal.empty_hold_seconds!=null?OR.reveal.empty_hold_seconds:3),
  months:!!OR.reveal.months,many:+(OR.reveal.many||3),holdMany:+(OR.reveal.hold_many_seconds!=null?OR.reveal.hold_many_seconds:(OR.reveal.hold_seconds!=null?OR.reveal.hold_seconds:3)),stop:OR.reveal.stop!==false,title:OR.reveal.title||'',halted:false}:null,O_RA=[],oRev=null,oStopKind=null,oBubKey='',oBubs=[];
function oInRev(v){return !!O_RV&&v<=O_RV.t1+1e-6}
/* flags on the towns (Morgan, 26 Nov 2026, South Carolina: "at end of 1780 fade out all the actions to the default fade %; show which towns
   are controlled by British with a small Union Jack wavy flag, or the Americans with the original American wavy flag"). At the end of the
   day `from` the map stops: over fade_seconds (2) every clash so far fades to the playback's event_dim (0.7, SR-11) and each town a side holds
   takes that side's flag in place of its small square or circle; the stop holds hold_seconds (3) more. Clashes after it come on at full
   strength. playback.orientation.flags: {from, fade_seconds?, hold_seconds?, dim?, scale? (1), sides: {side code: union-1606 | stars-stripes-1777 | grand-union-1776}} */
var O_FL=OR.flags&&(OR.flags.from||OR.flags.sides)?{t:OR.flags.from?B.time(OR.flags.from)+0.995:T1-0.05,fade:+(OR.flags.fade_seconds||2),hold:+(OR.flags.hold_seconds!=null?OR.flags.hold_seconds:3),
  dim:OR.flags.dim!=null?+OR.flags.dim:(P.event_dim!=null?+P.event_dim:0.7),scale:+(OR.flags.scale||1),sides:OR.flags.sides||{}}:null;
function oFlagF(v,K){if(!O_FL||v<O_FL.t-1e-6)return 0;if(K&&oRev&&oRev.kind==='flags')return K.f;return 1}   // how far the flags have come: 0 before, 1 after
/* a small wavy flag on a staff, its foot at (0,0): the Union flag of 1606 (the crosses of St George and St Andrew; St Patrick's came in 1801)
   or the Stars and Stripes of the Flag Resolution of 14 June 1777 (13 stripes, 13 stars on blue); or, before that resolution, the Continental
   Colors, also called the Grand Union flag (25 Dec 2026; Morgan: "For Trenton use the 1776 flag"): the same 13 stripes with the Union flag of 1606
   in the corner. It marks who holds a town; no page may say that a regiment carried it (claude/trenton-key-events-source-check.md) */
function oFlag(kind,sc,op){var w=15*sc,h=9.5*sc,y0=-19*sc,A=1.15*sc;
  var P=function(u,v){var d=A*Math.sin(u*Math.PI*1.8)*Math.min(1,u*2.5);return [u*w,y0+v*h+d]};
  var poly=function(pts,fill){var out=[];for(var i=0;i<pts.length;i++){var a=pts[i],b=pts[(i+1)%pts.length],n=Math.max(1,Math.ceil(Math.abs(b[0]-a[0])*14));
      for(var k=0;k<n;k++){var f=k/n,q=P(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f);out.push(f1(q[0])+' '+f1(q[1]))}}
    return '<path d="M'+out.join('L')+'Z" fill="'+fill+'"/>'};
  var R=[[0,0],[1,0],[1,1],[0,1]],g='<path d="M0 1.5V'+f1(y0-0.5)+'" stroke="var(--u-halo)" stroke-width="'+f1(3*sc)+'" stroke-linecap="round"/>'+poly(R,'var(--u-halo)').replace('/>',' stroke="var(--u-halo)" stroke-width="'+f1(2.6*sc)+'" stroke-linejoin="round"/>')+
    '<path d="M0 1.5V'+f1(y0-0.5)+'" stroke="#4a3b2a" stroke-width="'+f1(1.1*sc)+'" stroke-linecap="round"/>';
  if(/^pennant-/.test(kind)){var pc={red:'var(--m-red)',purple:'var(--m-purple)',black:'var(--m-black)',blue:'var(--m-blue)'}[kind.slice(8)]||'var(--m-grey)';   // a plain pennant in the side's colour: no invented heraldry (30 Nov 2026, the Punic Wars)
    g=g.replace(poly(R,'var(--u-halo)'),poly([[0,0],[1,0.5],[0,1]],'var(--u-halo)'));g+=poly([[0,0],[1,0.5],[0,1]],pc)}
  else if(kind==='union-1606'){var t=0.13,cw=(h/3)/w,rw=(h/5)/w;
    g+=poly(R,'#012169')+poly([[0,0],[t,0],[1,1-t],[1,1],[1-t,1],[0,t]],'#fff')+poly([[1,0],[1,t],[t,1],[0,1],[0,1-t],[1-t,0]],'#fff')+
      poly([[0,1/3],[1,1/3],[1,2/3],[0,2/3]],'#fff')+poly([[0.5-cw/2,0],[0.5+cw/2,0],[0.5+cw/2,1],[0.5-cw/2,1]],'#fff')+
      poly([[0,0.4],[1,0.4],[1,0.6],[0,0.6]],'#c8102e')+poly([[0.5-rw/2,0],[0.5+rw/2,0],[0.5+rw/2,1],[0.5-rw/2,1]],'#c8102e')}
  else if(kind==='grand-union-1776'){g+=poly(R,'#b22234');for(var j=1;j<13;j+=2)g+=poly([[0,j/13],[1,j/13],[1,(j+1)/13],[0,(j+1)/13]],'#fff');
    var U=0.5,V=7/13,q2=function(pts,fill){return poly(pts.map(function(p){return [p[0]*U,p[1]*V]}),fill)},d=0.15,W=0.36*(h*V)/(w*U),H=0.36,W2=W*0.56,H2=H*0.56;   // the corner: seven stripes deep and half the fly, its crosses a little stouter than on the whole flag, so that they hold at this size
    g+=q2(R,'#012169')+q2([[0,0],[d,0],[1,1-d],[1,1],[1-d,1],[0,d]],'#fff')+q2([[1,0],[1,d],[d,1],[0,1],[0,1-d],[1-d,0]],'#fff')+
      q2([[0,0.5-H/2],[1,0.5-H/2],[1,0.5+H/2],[0,0.5+H/2]],'#fff')+q2([[0.5-W/2,0],[0.5+W/2,0],[0.5+W/2,1],[0.5-W/2,1]],'#fff')+
      q2([[0,0.5-H2/2],[1,0.5-H2/2],[1,0.5+H2/2],[0,0.5+H2/2]],'#c8102e')+q2([[0.5-W2/2,0],[0.5+W2/2,0],[0.5+W2/2,1],[0.5-W2/2,1]],'#c8102e')}
  else{g+=poly(R,'#b22234');for(var k=1;k<13;k+=2)g+=poly([[0,k/13],[1,k/13],[1,(k+1)/13],[0,(k+1)/13]],'#fff');
    g+=poly([[0,0],[0.4,0],[0.4,7/13],[0,7/13]],'#3c3b6e');var c=[0.2,3.5/13];
    for(var i=0;i<13;i++){var a=i/13*2*Math.PI,q=P(c[0]+0.072*Math.cos(a),c[1]+0.112*Math.sin(a));g+='<circle cx="'+f1(q[0])+'" cy="'+f1(q[1])+'" r="'+f1(0.26*sc)+'" fill="#fff"/>'}}
  return '<g opacity="'+op.toFixed(2)+'">'+g+'</g>'}
function oRevOf(v){if(!oInRev(v))return null;var y=oYM(v)[0];for(var i=0;i<O_RA.length;i++)if(O_RA[i].kind==='year'&&O_RA[i].y===y)return O_RA[i];return null}   // the reveal year that v falls in
/* the stops' timings: the reveal's where there is one, otherwise the legs' (playback.orientation.legs: hold_seconds 3, hold_many_seconds 5 with
   many 3 or more bubbles, fade_seconds 0.5), the same as South Carolina's month stops (27 Nov 2026) */
var OLG=OR.legs||{},O_SC=O_RV||{fade:+(OLG.fade_seconds||0.5),hold:+(OLG.hold_seconds!=null?OLG.hold_seconds:3),holdMany:+(OLG.hold_many_seconds!=null?OLG.hold_many_seconds:5),many:+(OLG.many||3),ehold:3,grow:1.6,shrink:1.6,scale:2.3};
function oRevHold(a){return a.kind==='calm'?O_SC.ehold:a.n>=O_SC.many?O_SC.holdMany:O_SC.hold}   // 3 or more bubbles: a longer stop (Morgan, 26 Nov 2026: 5 seconds)
function oRevDur(a){if(a.kind==='flags')return O_FL.fade+O_FL.hold;return a.kind==='year'?O_SC.grow+2*O_SC.fade+oRevHold(a)+O_SC.shrink:2*O_SC.fade+oRevHold(a)}
function oRevStart(b){var a=null;O_RA.forEach(function(x){if(Math.abs(x.t-b)<1e-6)a=x});if(!a)return;oRev={kind:a.kind,y:a.y,t:a.t,at:Date.now(),ids:a.ids,trk:a.trk||[],t0:a.t0,H:oRevHold(a)};oBubKey='';holdUntil=LC?Math.max(holdUntil,Date.now()+oRevDur(a)*1000):Date.now()+oRevDur(a)*1000;panelKey='';clk.setPlaying(true);$('clockdate').textContent='';mv.kick()}   // no day under the month while it stops
function oRevK(){   // where the running reveal stands: s, the scale of its symbols; b, its bubbles' opacity; o, the symbols' opacity
  if(!oRev)return null;if(!clk.playing||Math.abs(t-oRev.t)>1e-6){oRev=null;holdUntil=0;return null}   // a pause or a jump ends it; its symbols stay at their standard size
  var e=(Date.now()-oRev.at)/1000,G=O_SC.grow,F=O_SC.fade,H=oRev.H,X=O_SC.shrink,big=O_SC.scale;
  if(oRev.kind==='flags'){if(e<O_FL.fade+O_FL.hold)return {s:1,b:0,o:1,f:oEase(e/O_FL.fade)};oRev=null;return null}   // the flags: the clashes fade, the flags come up, then a hold
  if(oRev.kind!=='year'){if(e<F)return {s:1,b:oEase(e/F),o:1};e-=F;if(e<H)return {s:1,b:1,o:1};e-=H;if(e<F)return {s:1,b:1-oEase(e/F),o:1};oRev=null;return null}   // a month, or the calm box: no growing, only the bubbles
  if(e<G){var f=oEase(e/G);return {s:0.25+(big-0.25)*f,b:0,o:Math.min(1,0.1+1.4*f)}}e-=G;
  if(e<F)return {s:big,b:oEase(e/F),o:1};e-=F;if(e<H)return {s:big,b:1,o:1};e-=H;if(e<F)return {s:big,b:1-oEase(e/F),o:1};e-=F;
  if(e<X)return {s:big+(1-big)*oEase(e/X),b:0,o:1};oRev=null;return null}
var O_MS_T=[];   // the start of each month the playback runs through, and of the month after
function oYM(v){var p=WM.ymd(WM.dpart(B.isoOf(Math.floor(v+1e-6))));return [p[0],p[1]]}
function oP2(n){return (n<10?'0':'')+n}
function oDay(iso){if(!iso)return '';var p=WM.ymd(WM.dpart(iso));return p[2]+' '+WM.MONTHS[p[1]-1].slice(0,3)+' '+WM.yr(p[0])}   // "21 Apr 1775", "2 Aug 216 BCE" (SR-01: dates only)
var SEASON={spring:'spring',summer:'summer',autumn:'autumn',fall:'autumn',winter:'winter'};
function oWhen(e){var p=e&&e.precision;if(!p||p==='day'||!e.start)return oSpan(e.start||'',e.end||'');var a=WM.ymd(WM.dpart(e.start));   // a date as closely as the sources give it (30 Nov 2026): "summer 256 BCE", "Oct 218 BCE", "256 BCE"
  if(p==='year')return WM.yr(a[0]);if(p==='season')return (SEASON[String(e.season||'').toLowerCase()]||'')+(e.season?' ':'')+WM.yr(a[0]);if(p==='month')return WM.MONTHS[a[1]-1].slice(0,3)+' '+WM.yr(a[0]);return oSpan(e.start||'',e.end||'')}
function oDayP(iso){if(B.cal.precision==='year'&&iso)return WM.yr(WM.ymd(WM.dpart(iso))[0]);if(B.cal.precision==='month'&&iso)return oMon(iso);return oDay(iso)}
function oMon(iso){var p=WM.ymd(WM.dpart(iso));return WM.MONTHS[p[1]-1].slice(0,3)+' '+WM.yr(p[0])}   // "Dec 218 BCE": a playback dated by months (2 Dec 2026, the Punic Wars 2a): never a day the sources do not give
function oMonths(a,b){var A=WM.ymd(WM.dpart(a)),Z=WM.ymd(WM.dpart(b));if(A[0]===Z[0]&&A[1]===Z[1])return oMon(a);if(A[0]===Z[0])return WM.MONTHS[A[1]-1].slice(0,3)+' to '+oMon(b);return oMon(a).replace(/ BCE$/,'')+' to '+oMon(b)}   // a day, or only its year where the playback is dated by years (1 Dec 2026, SR-44)
function oYears(a,b){var A=WM.ymd(WM.dpart(a))[0],Z=WM.ymd(WM.dpart(b))[0];return A===Z?WM.yr(A):WM.yr(A).replace(/ BCE$/,'')+' to '+WM.yr(Z)}   // a span in years only (1 Dec 2026, SR-44)
function oSpan(a,b){if(!b||WM.dpart(a)===WM.dpart(b))return oDay(a);var A=WM.ymd(WM.dpart(a)),Bq=WM.ymd(WM.dpart(b));if(!A)return oDay(a)+' – '+oDay(b);
  if(A[0]===Bq[0]&&A[1]===Bq[1])return (+A[2])+'–'+oDay(b);if(A[0]===Bq[0])return (+A[2])+' '+WM.MONTHS[+A[1]-1].slice(0,3)+' – '+oDay(b);return oDay(a)+' – '+oDay(b)}
if(ORI){
  (raw.events||[]).forEach(function(e){OEVR[e.id]=e});
  var oev={};B.events.forEach(function(e){oev[e.id]=e});
  OC=(raw.clashes||[]).map(function(c){var e=oev[c.event],tt=e?e.t:T0;if(c.ahead&&tt>T1-0.1)tt=T1-0.1;return {raw:c,id:c.id,ev:e,t:tt,p:B.fromLL(c.at)}}).sort(function(a,b){return a.t-b.t});   // SR-60: a battle ahead at the very end comes on with the last stop, so its box shows there
  OPL=(raw.places||[]).map(function(p){return {raw:p,id:p.id,p:B.fromLL(p.at),ctl:(p.control||[]).map(function(h){return {raw:h,t:B.time(h.from),by:h.held_by}})}});
  (function(){var a=oYM(T0),y=a[0],m=a[1],v;for(var n=0;n<2400;n++){v=B.time(y+'-'+oP2(m)+'-01');O_MS_T.push(v);if(v>T1)break;m++;if(m>12){m=1;y++}}})();
}
/* movements (27 Nov 2026): a force's symbol in an orientation walks its route between dated waypoints; while one moves (and for
   move_tail_days after, so its route can fade) the clock runs a day at a time, move_day_seconds (0.3) a day, then months again. */
var O_MD=+(OR.move_day_seconds||0.3),O_MT=OR.move_tail_days!=null?+OR.move_tail_days:5,O_MV=[];
/* A march at a pace (29 Nov 2026, Morgan: "Unit movements should be smoother"; "the dotted line route of Lincoln does not fade away"): on an
   orientation or a campaign, a force between two places on record waits at the first and sets out in time to arrive at the second at
   march_km_day (25 km a day unless the playback says otherwise), instead of creeping across the whole gap. A gap too short for the pace
   is crossed in the whole gap, as before. The wait is drawn as the last position on record (dashed). */
var PACE_D=ORI&&byDay?+(OR.march_km_day||25):0;
/* The pace on the screen (30 Nov 2026, Morgan: "Make unit movements slower and less jerky on the screen"; "Clinton is also moving too fast";
   forces "flashing on screen too quickly"). Measured before this: a day's march was drawn in 0.4 s, 150 to 500 px a second on a desktop, and a
   force standing at a fight for a day was at full strength for 0.3 to 0.5 s. So the clock now gives way to what the viewer sees:
   - march_km_second: while forces move, the clock slows so the fastest of them crosses no more than this much ground a second of play
     (voyage_km_second for a force at sea, twice the march unless set), and takes march_ramp_seconds (0.6) to gather speed and to slow;
   - stand_seconds: a force whose whole record is a stand of under 3 days is on the map, placed, for at least this long;
   - force_fade_seconds (0.8): a force never comes on faster than this, however fast the clock runs.
   Neither changes a date or a place: only how long the clock takes to pass them. Without the settings an orientation plays as before. */
/* march_px_second (30 Nov 2026, the Punic Wars; Morgan: keep the glide he approved at each map's own scale): the pace in screen pixels a second
   at the playback's own view (its extent across the map's width), turned once into km a second, so the clock does not change speed with the zoom */
var O_KPP=(function(){var el=document.getElementById('map'),w=Math.max(320,(el&&el.clientWidth)||1000);return Math.abs(B.ext[2]-B.ext[0])/w/1000})();
if(OR.march_px_second){OR.march_km_second=+OR.march_px_second*O_KPP;if(OR.voyage_px_second)OR.voyage_km_second=+OR.voyage_px_second*O_KPP}   // a first guess, until the map can say
var O_PXD=0;function oPxFix(){if(!OR.march_px_second||O_PXD||!mv||!mv.map)return;O_PXD=1;   // the playback's own view as the camera frames it: its pixels to the metre
  var c=preset?cameraOf(preset):mv.cameraFor(EXT,{t:48,b:22,l:14,r:14}),lat=Array.isArray(c.center)?c.center[1]:c.center.lat,ppm=512*Math.pow(2,c.zoom)/(40075016.686*Math.cos(lat*Math.PI/180));
  O_MK=+OR.march_px_second/ppm/1000;O_VK=(+OR.voyage_px_second||2*OR.march_px_second)/ppm/1000}
var O_MK=+(OR.march_km_second||0),O_VK=+(OR.voyage_km_second||0)||O_MK*2,O_RAMP=Math.max(0.05,+(OR.march_ramp_seconds||0.6)),O_ST=+(OR.stand_seconds||0),O_FS=OR.force_fade_seconds!=null?+OR.force_fade_seconds:0.8,O_SD=[];
function oPace(v){oPxFix();var best=1e9;if(!O_MK)return best;   // the fastest the clock may run at v, in days a second
  var pmL=0,pmS=0;if(PM){var mp=pmMpp(v)/1000;pmL=PM_L*mp;pmS=PM_S*mp}   // N-3 (pace.move): the pace at the scale the camera shows at v, not the page's own view
  B.tracks.forEach(function(tr){var S=smoothOf(tr);if(!S)return;var kn=S.kn,n=kn.length;if(v<=kn[0][0]||v>=kn[n-1][0])return;var i=0;while(i+2<n&&v>kn[i+1][0])i++;
    var h=kn[i+1][0]-kn[i][0],u=(v-kn[i][0])/h,p0=kn[i][1],p1=kn[i+1][1],m0=S.m[i]*h,m1=S.m[i+1]*h;if(p1-p0<1)return;
    var sp=Math.abs((6*u*u-6*u)*(p0-p1)+(3*u*u-4*u+1)*m0+(3*u*u-2*u)*m1)/h/1000,ac=Math.abs((12*u-6)*(p0-p1)+(6*u-4)*m0+(6*u-2)*m1)/(h*h)/1000,cap=PM?(S.vy[i]?pmS:pmL):(S.vy[i]?O_VK:O_MK);   // km a day, km a day a day
    if(sp>1e-6)best=Math.min(best,cap/sp);if(ac>1e-6)best=Math.min(best,Math.sqrt(cap/O_RAMP/ac))});
  return best}
function oStand(v){for(var i=0;i<O_SD.length;i++)if(v>=O_SD[i][0]-1e-6&&v<O_SD[i][1])return O_SD[i][1]-O_SD[i][0];return 0}
function vlen(V){var L=0;for(var i=1;i<V.length;i++)L+=Math.hypot(V[i][0]-V[i-1][0],V[i][1]-V[i-1][1]);return L}
function legStart(a,b,V){if(b._ls!=null)return b._ls;var e=a.t1,li=RU.lead||0.35,s=e;if(PACE_D&&V&&V.length>1){var d=vlen(V)/(PACE_D*1000);s=Math.max(e,b.t0-li-Math.max(1,d))}return (b._ls=s)}
/* When each leg of an orientation's force sets out (_ls) and arrives (_la), worked out once (30 Nov 2026). As before, a force arrives as its
   next row begins and sets out at the march pace or, where the gap is shorter, as its last row ends. New: where two rows meet on the same
   day (no gap to march in) the march takes the last day of the first row's time, instead of the force creeping towards its next place
   through the whole of its stay (Moultrie drifted from Black Swamp for a week, 23 to 30 Apr 1779, while his row said he stood there);
   and a row that begins the day its force reached the row before is reached later that day (at that row's end). */
/* A march through its dated rows (SR-63, 5 Dec 2026, C-3 of Morgan's review of Chapter 2, TT1 and TT5: "jerky movements", "pauses in June"; every
   war, Morgan: "Every war"). Under the march at a pace above, a force stood at each row of its march and set out again only in time to reach
   the next at the pace, so rows two to four days apart (Hannibal past Arretium on 14 June 217 and Cortona on 18 June) were a stop, a slow start
   and a slow arrival each (1.3 s and 0.6 s of play standing at Arretium and Cortona), and the symbol went from full strength moving to 80 per
   cent standing and back. orientation.pass_days (5, the length of a move's tail): where a force reached a row by a route and goes on by a
   route, and would stand there less than this many days, it passes through the row without stopping: it sets out again as it arrives, so
   the march is one move through the row's place on the row's day, slower over the next stretch rather than stopping. A row of more than a
   day, a row with a clash of its own, and a longer stand (a rest, a winter, a siege) keep their stop. */
var O_PASS=ORI&&byDay?+(OR.pass_days||0):0,O_CROW={};if(O_PASS){var _cl={};(raw.clashes||[]).forEach(function(c){_cl[c.event||c.id]=1});(raw.events||[]).forEach(function(e){if(_cl[e.id])(e.steps||[]).forEach(function(sid){O_CROW[sid]=1})})}
if(ORI&&byDay)B.tracks.forEach(function(tr){var ks=tr.k,li=RU.lead||0.35,A=ks[0].t0-li;for(var i=1;i<ks.length;i++){var a=ks[i-1],b=ks[i];if(!a.g||!b.g){A=b.t0-li;continue}
    var V=(b.via&&b.via.length>1)?b.via:[cen(a.g),cen(b.g)],dur=Math.max(1,vlen(V)/(PACE_D*1000)),arr=b.t0-li,dep;
    if(arr<A+0.2)arr=Math.max(A+0.2,Math.min(a.t1,b.t1));
    if(arr-a.t1>=0.5)dep=Math.max(a.t1,arr-dur);else dep=Math.min(arr-0.1,Math.max(A+Math.min(1,(arr-A)/2),arr-1));
    if(O_PASS&&a._la!=null&&a.via&&a.via.length>1&&b.via&&b.via.length>1&&a.t1-a.t0<1.5&&!O_CROW[a.id]&&dep>A&&dep-A<O_PASS&&arr>A+0.2){dep=A;a._pass=true}   // SR-63: through the row, not a stop at it
    b._ls=dep;b._la=arr;A=arr}});
var O_MV0=[];if(ORI){B.tracks.forEach(function(tr){for(var i=1;i<tr.k.length;i++){var a=tr.k[i-1],b=tr.k[i];if(b.via&&b.t0>a.t1-1e-6){O_MV.push([legStart(a,b,b.via)-0.5,b.t0+O_MT]);O_MV0.push([legStart(a,b,b.via)-0.5,b.t0+1])}}
    tr.k.forEach(function(k){if(k.t1-k.t0<3){O_MV.push([k.t0-2,k.t1+3]);O_MV0.push([k.t0-2,k.t1+3])}});if(O_ST&&tr.k.length===1&&tr.k[0].t1-tr.k[0].t0<3)O_SD.push([tr.k[0].t0-(RU.lead||0.35),tr.k[0].t1]);var lk=tr.k[tr.k.length-1];O_MV.push([lk.t1-0.5,lk.t1+6]);O_MV0.push([lk.t1-0.5,lk.t1+6])});   // and its fading off, a day at a time   // a force on the map for a day or two plays a day at a time too, so it does not flash past (Morgan, 29 Nov 2026: "units flash very quickly")
  O_MV.sort(function(p,q){return p[0]-q[0]});O_MV=O_MV.reduce(function(m,w){var l=m[m.length-1];if(l&&w[0]<=l[1]+1e-6)l[1]=Math.max(l[1],w[1]);else m.push(w.slice());return m},[])}
function oInMove(v){for(var i=0;i<O_MV.length;i++)if(v>=O_MV[i][0]-1e-6&&v<O_MV[i][1]-1e-6)return true;return false}
function oYearMoves(y){var a=B.time(y+'-01-01'),b=B.time((y+1)+'-01-01');return O_MV.some(function(w){return w[1]>a&&w[0]<b})}   // a reveal year with a force on the move plays its months (Morgan, 27 Nov 2026)
/* legs (27 Nov 2026): a campaign orientation plays in named stretches of days (Summaries kind leg), legs.day_seconds (0.5) a day, each
   ending in a stop with a bubble on each of its clashes and on each force whose waypoint in the leg carries a callout; then it runs on. */
var O_LD=+(OLG.day_seconds||0.5),LEGS=(raw.summaries||[]).filter(function(x){return x.kind==='leg'}).map(function(x,i){return {i:i,t0:B.time(x.from),t1:B.time(x.to)+0.995,raw:x}}).sort(function(p,q){return p.t0-q.t0});
function oLeg(v){for(var i=0;i<LEGS.length;i++)if(v>=LEGS[i].t0-1e-6&&v<=LEGS[i].t1+1e-6)return LEGS[i];return null}
function oCallTracks(a,b){var out=[];B.tracks.forEach(function(tr){var k=null;tr.k.forEach(function(x){if(x.co&&x.t0>=a-1e-6&&x.t0<=b+1e-6)k=x});if(k)out.push({id:tr.id,k:k})});return out}   // forces with a callout on a waypoint in the stretch: the latest one
if(ORI){(function(){var y0=oYM(T0)[0],y1=O_RV?oYM(O_RV.t1)[0]:y0-1,has={},run=false,mk=function(kind,y,t,cs,a0){var tk=a0!=null?oCallTracks(a0,t):[];return {kind:kind,y:y,t:t,t0:a0,ids:cs.map(function(c){return c.id}),trk:tk,n:cs.length+tk.length}};
  OC.forEach(function(c){has[oYM(c.t)[0]]=1});
  for(var y=y0;y<=y1;y++){ if(O_RV.empty==null||has[y]||y===y1){O_RA.push(mk('year',y,Math.min(O_RV.t1,B.time(y+'-12-31')),OC.filter(function(c){return oYM(c.t)[0]===y}),B.time(y+'-01-01')));run=false}   // empty_seconds set: a year with no clash gets no reveal of its own
    else{if(!run&&O_RV.etext)O_RA.push(mk('calm',y,B.time(y+'-01-01'),[]));run=true}}   // a run of years with no clash: one box on the map, at its start (empty_text)
  /* without legs (an orientation like 1a): a force's box comes when it reaches the waypoint that carries it, a short stop then and there
     (Morgan, 29 Nov 2026: "May 1779 Moultrie and Prevost. There are no info boxes"; "On 31 May 1780 units move around Camden. Why is there
     no info box for that movement?"); the month's own stop keeps the boxes of its clashes */
  var WPS=!LEGS.length;if(WPS){var seen={};B.tracks.forEach(function(tr){tr.k.forEach(function(k){if(!k.co)return;var at=Math.max(k.t0,T0)+0.45;if(at>=T1-0.5||seen[at.toFixed(2)])return;seen[at.toFixed(2)]=1;O_RA.push(mk('month',oYM(at)[0],at,[],at-0.46))})})}
  if(O_RV&&O_RV.months)for(var i=0;i+1<O_MS_T.length;i++){var a=O_MS_T[i],b=O_MS_T[i+1],at=b-0.01;if(a<O_RV.t1+1e-6||at>=T1-0.5)continue;   // month by month after the reveal: a stop at a month's end with a bubble on each of its clashes
    var cs=lcNoEng(OC.filter(function(c){return c.t>=a-1e-6&&c.t<b-1e-6}));if(cs.length||(!WPS&&oCallTracks(a,at).length))O_RA.push(mk('month',oYM(a)[0],at,cs,WPS?null:a))}
  LEGS.forEach(function(g){var at=Math.min(g.t1,T1-0.1);O_RA.push(mk('leg',oYM(at)[0],at,lcNoEng(OC.filter(function(c){return c.t>=g.t0-1e-6&&c.t<=g.t1+1e-6})),g.t0))});   // the end of each leg
  if(!LEGS.length){var AH=OC.filter(function(c){return c.raw.ahead&&c.t>=T1-0.5});if(AH.length)O_RA.push(mk('month',oYM(T1-0.1)[0],T1-0.1,AH,null))}   // SR-60 (C-2): a page without legs stops at its end to show the battle ahead's box
  if(O_FL&&(!O_RV||O_FL.t>O_RV.t1)&&O_FL.t<T1-1e-3)O_RA.push(mk('flags',oYM(O_FL.t)[0],O_FL.t,[]));   // after the month's or the leg's own stop
  O_RA.sort(function(p,q){return p.t-q.t||(p.kind==='flags')-(q.kind==='flags')})})()}
/* The closing stop of a page that leads to a battle (SR-64, 5 Dec 2026, C-3, Morgan's TT6: "Symbols disappear at the end and the lines stay";
   Morgan: "Fade lines, keep forces"; the Punic Wars). At the end the forces stood at 70 per cent with the dashed frame
   of a last recorded place, small at an orientation's scale, while the lines they had just marched stayed at full strength (a line fades over
   seconds of play after its force arrives, and the clock stops at the end). Now, from the page's last stop (the first stop on its last day):
   every route line finishes fading over flags.fade_seconds, and the forces whose last row is one of the battle ahead's rows (the battle the
   next page tells, SR-60) come up to full strength with the frame their row's confidence gives. Setting lifecycle.close_clear. */
var O_CLOSE=ORI&&LC&&LC.close_clear?{rows:{},sec:+((OR.flags&&OR.flags.fade_seconds)||2),t:null}:null;
if(O_CLOSE)OC.forEach(function(c){if(c.raw.ahead){var e=OEVR[c.raw.event||c.id];((e&&e.steps)||[]).forEach(function(sid){O_CLOSE.rows[sid]=1})}});
function oCloseT(){if(O_CLOSE.t!=null)return O_CLOSE.t;var ct=T1-1e-3;O_RA.forEach(function(a){if(a.kind!=='calm'&&a.t>=T1-1&&a.t<ct)ct=a.t});return (O_CLOSE.t=ct)}
function oCloseF(){if(!O_CLOSE||landing)return 0;var ct=oCloseT();if(t<ct-1e-6)return 0;if(oRev&&Math.abs(oRev.t-ct)<1e-6)return Math.min(1,(Date.now()-oRev.at)/1000/Math.max(0.1,O_CLOSE.sec));return 1}
function oEmptyRate(v){var y=oYM(v)[0],yr=function(y){return O_RA.some(function(a){return a.kind==='year'&&a.y===y})||oYearMoves(y)};if(O_RV.empty==null||yr(y))return null;   // years with no clash, crossed together and steadily in empty_seconds (Morgan, 26 Nov 2026: "at the end of 1776, move steadily over 2 secs to 1779")
  var y0=y,y1=y;while(y0-1>=oYM(T0)[0]&&!yr(y0-1))y0--;while(y1+1<=oYM(O_RV.t1)[0]&&!yr(y1+1))y1++;
  return (B.time((y1+1)+'-01-01')-B.time(y0+'-01-01'))/Math.max(0.1,O_RV.empty)}
function oMonth(v){var i=0;while(i+1<O_MS_T.length&&O_MS_T[i+1]<=v+1e-6)i++;return i}
function oEventsIn(i){var a=O_MS_T[i],b=O_MS_T[i+1];return B.events.filter(function(e){return e.t>=a-1e-6&&e.t<b-1e-6})}
var O_N=[];if(ORI)for(var oi=0;oi+1<O_MS_T.length;oi++)O_N.push(oEventsIn(oi).length);
function oRate(v){var r=oRate0(v);if(!O_MK||!O_MV.length||oInMove(v))return r;   // running by the month towards a force about to move: slow into its days, so the first of its march is not stepped over
  for(var i=0;i<O_MV.length;i++)if(O_MV[i][0]>v){r=Math.min(r,Math.max(1/Math.max(0.02,O_MD*O_SP[stepI]/O_MS),(O_MV[i][0]-v)/0.08));break}return r}
function oRate0(v){var k0=O_SP[stepI]/O_MS;
  var inMv=O_MV.length&&oInMove(v);   // a force on the move: a day at a time (Morgan, 27 Nov 2026: 0.3 s a day); a leg of a campaign: a day at a time (0.5 s a day)
  if(inMv||(LEGS.length&&oLeg(v))){var r=1/Math.max(0.02,(inMv?O_MD:O_LD)*k0),sd=O_ST?oStand(v):0;   // both keep to the pace on the screen (30 Nov 2026)
    if(sd)r=Math.min(r,sd/(O_ST*k0));   // a short stand: long enough to be seen
    else if(O_ST)O_SD.forEach(function(w){if(w[0]>v)r=Math.min(r,Math.max((w[1]-w[0])/(O_ST*k0),(w[0]-v)/0.08))});   // slowing into the next one, so its start is not stepped over
    if(O_MK){var pc=oPace(v);pc=Math.min(pc,oPace(v+Math.min(r,pc/k0)*0.03),oPace(v+Math.min(r,pc/k0)*0.08));r=Math.min(r,pc/k0);
      if(PM&&!sd&&pc<1e8)r*=pmUp(v,(pc/k0)/r)}   // N-3: a march slower than the pace is brought up to it, at most pace.move.most times (ramped; never while a box is up)   // no faster across the map than the pace (looking a frame or two ahead, so a start is not overshot)
    return Math.max(0.01,r)}
  if(oInRev(v)&&v<O_RV.t1-1e-6&&!oYearMoves(oYM(v)[0])){var er=oEmptyRate(v);return er!=null?er:365/0.3}   // the year reveal: the clock passes through a year in a moment (not a year with a force on the move: that one plays its months)
  var ph=oPhase(v);if(ph){var ab=oAround(oMarks(ph),v);return (ab[1]-ab[0])/Math.max(0.05,(O_SP[stepI]/O_MS)*ph.sec)}   // event by event: each step takes the same time
  var i=oMonth(v),days=(O_MS_T[i+1]||T1+30)-O_MS_T[i],k=O_SP[stepI]/O_MS;return days/Math.max(0.05,k*(O_MS+O_ES*(O_N[i]||0)))}   // days a second
function oStep(dir,v){if(LEGS.length&&!O_RV){var M=[T0].concat(LEGS.map(function(g){return Math.min(g.t1,T1-0.1)})).concat([T1]),i;   // legs: back and forward move a leg
    if(dir>0){for(i=0;i<M.length;i++)if(M[i]>v+1e-6)return M[i];return T1}for(i=M.length-1;i>=0;i--)if(M[i]<v-1e-6)return M[i];return T0}
  if(O_RV){var A=O_RA.filter(function(a){return a.kind!=='month'&&a.kind!=='flags'}).map(function(a){return a.t}),i;   // the year reveal: back and forward move a year
    if(dir>0&&v<O_RV.t1-1e-6){for(i=0;i<A.length;i++)if(A[i]>v+1e-6)return A[i]}
    if(dir<0&&v<=O_RV.t1+1e-6){for(i=A.length-1;i>=0;i--)if(A[i]<v-1e-6)return A[i];return T0}
    if(dir<0&&v>O_RV.t1+1e-6&&v<=O_MS_T[oMonth(O_RV.t1)+1]+0.5+1e-6)return O_RV.t1}
  var ph=oPhase(v)||(dir<0?oPhase(v-1e-3):null);if(ph){var m=oMarks(ph),ab=oAround(m,v);return dir>0?ab[1]:(ab[0]<v-1e-6?ab[0]:Math.max(T0,m[Math.max(0,m.indexOf(ab[0])-1)]))}   // event by event: back and forward move an event
  var i=oMonth(v),a=O_MS_T[i];if(dir>0)return Math.min(T1,O_MS_T[i+1]!=null?O_MS_T[i+1]:T1);return Math.max(T0,v>a+0.5?a:O_MS_T[Math.max(0,i-1)])}
/* the sides as an orientation draws them: colour from the side's frame colour, shape from the colour unless the playback names one */
var O_COL={red:'var(--m-red)',blue:'var(--m-blue)',black:'var(--m-black)',purple:'var(--m-purple)'},O_SHP={red:'square',blue:'circle',black:'triangle',purple:'circle'};
function oSide(code){if(code==='ahead')return {col:'#5b6470',shape:'circle',name:'Battle ahead',ui:'var(--muted)'};   // SR-60 (C-2, 5 Dec 2026): the next page's battle, no winner shown
  if(code==='none')return {col:'var(--m-grey)',shape:'diamond',name:'No one (razed or left)',ui:'var(--muted)'};   // a place no side holds (1 Dec 2026, the Punic Wars: Selinus razed, Hercte left)
  if(!code||code==='indecisive'||code==='contested')return {col:'var(--m-grey)',shape:'diamond',name:code==='contested'?'Contested':'Indecisive',ui:'var(--muted)'};
  var s=SIDES[code]||{},f=String(s.colour||'blue').toLowerCase();return {col:O_COL[f]||O_COL.blue,shape:(OR.shapes&&OR.shapes[code])||O_SHP[f]||'circle',name:s.short||code,ui:f==='red'?'var(--ui-red)':f==='black'?'var(--fg)':f==='purple'?'var(--ui-purple)':'var(--ui-blue)'}}
function oShapeWords(){var w='',SH={square:'Square',circle:'Circle',triangle:'Triangle'};['square','circle','triangle'].forEach(function(sh){raw.sides.forEach(function(sd){var o=oSide(sd.code);if(o.shape===sh)w+=SH[sh]+': '+o.name+'. '})});return w}   // "Square: British. Circle: American. ..." from the sides (30 Nov 2026)
function oShape(shape,r,fill,stroke,sw,extra){var a=' fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+sw+'" stroke-linejoin="round"'+(extra||'');
  if(shape==='square')return '<rect x="'+f1(-r)+'" y="'+f1(-r)+'" width="'+f1(2*r)+'" height="'+f1(2*r)+'" rx="'+f1(r*0.18)+'"'+a+'/>';
  if(shape==='triangle')return '<path d="M0 '+f1(-r*1.3)+'L'+f1(r*1.25)+' '+f1(r*0.85)+'H'+f1(-r*1.25)+'Z"'+a+'/>';
  if(shape==='diamond')return '<path d="M0 '+f1(-r*1.3)+'L'+f1(r*1.3)+' 0L0 '+f1(r*1.3)+'L'+f1(-r*1.3)+' 0Z"'+a+'/>';
  return '<circle r="'+f1(r*1.08)+'"'+a+'/>'}
function oSwords(r,dy){var a=r*0.56,g=r*0.3,y=dy||0,q=function(x,yy){return f1(x)+' '+f1(yy+y)};   // two crossed swords: blade, guard, grip
  return '<path d="M'+q(-a,-a)+'L'+q(a,a)+'M'+q(a,-a)+'L'+q(-a,a)+'M'+q(a*0.45-g,a*0.45+g)+'L'+q(a*0.45+g,a*0.45-g)+'M'+q(-a*0.45+g,a*0.45+g)+'L'+q(-a*0.45-g,a*0.45-g)+'" stroke="#fff" stroke-width="'+f1(Math.max(1.3,r*0.2))+'" stroke-linecap="round" fill="none"/>'}
/* a storm (1 Dec 2026, the Punic Wars only; Morgan, 30 Nov 2026: "show a storm icon for approximately where the ships were lost"): a dark
   cloud with a bolt, in no side's colour, since no side won it; the ship mark beside it is the fleet that was lost */
function oStorm(r){var k=r/8,c=function(x,y,R){return '<circle cx="'+f1(x*k)+'" cy="'+f1(y*k)+'" r="'+f1(R*k)+'"/>'},cl=c(-4.2,1,4.2)+c(0,-2.2,5.4)+c(4.6,0.6,4.2)+'<rect x="'+f1(-6*k)+'" y="'+f1(0.4*k)+'" width="'+f1(11*k)+'" height="'+f1(4.4*k)+'" rx="'+f1(2*k)+'"/>';
  return '<g fill="var(--u-halo)" stroke="var(--u-halo)" stroke-width="'+f1(3.6*k)+'">'+cl+'</g><g fill="#4b5563">'+cl+'</g>'+
    '<path d="M'+f1(0.8*k)+' '+f1(3.2*k)+'L'+f1(-2.4*k)+' '+f1(8.4*k)+'H'+f1(0.2*k)+'L'+f1(-1.4*k)+' '+f1(12.6*k)+'L'+f1(3.6*k)+' '+f1(6.6*k)+'H'+f1(1*k)+'L'+f1(2.6*k)+' '+f1(3.2*k)+'Z" fill="#f2c230" stroke="var(--u-halo)" stroke-width="'+f1(1.1*k)+'" paint-order="stroke" stroke-linejoin="round"/>'}
/* aground (2 Dec 2026, the Punic Wars only; Morgan, D-21 option A, "aground"): a ship heeled over on a shoal line, in no side's colour,
   since no side won it; ships ran aground there and got off. A clash may also carry line_to: a thin line from the mark to that point */
function oAground(r){var k=r/8;return '<path d="M'+f1(-8*k)+' '+f1(6*k)+'Q'+f1(-4*k)+' '+f1(4*k)+' 0 '+f1(6*k)+'T'+f1(8*k)+' '+f1(6*k)+'" fill="none" stroke="var(--u-halo)" stroke-width="'+f1(4*k)+'" stroke-linecap="round"/>'+
  '<path d="M'+f1(-8*k)+' '+f1(6*k)+'Q'+f1(-4*k)+' '+f1(4*k)+' 0 '+f1(6*k)+'T'+f1(8*k)+' '+f1(6*k)+'" fill="none" stroke="#a07a3c" stroke-width="'+f1(1.8*k)+'" stroke-linecap="round"/>'+
  '<g transform="rotate(-24 0 '+f1(4*k)+')"><path d="M'+f1(-7*k)+' '+f1(1*k)+'H'+f1(7*k)+'L'+f1(4.5*k)+' '+f1(4.6*k)+'H'+f1(-4.5*k)+'ZM'+f1(-0.6*k)+' '+f1(1*k)+'V'+f1(-8*k)+'H'+f1(0.6*k)+'V'+f1(1*k)+'Z" fill="#4b5563" stroke="var(--u-halo)" stroke-width="'+f1(2.2*k)+'" paint-order="stroke" stroke-linejoin="round"/></g>'}
function oNoWin(R){return R.kind==='storm'||R.kind==='aground'||!!R.ahead}
function oWin(R){return oSide(R&&R.ahead?'ahead':R&&R.won_by)}   // the colour and shape a clash is drawn in: its winner's, or none for a battle ahead (SR-60)
var O_NEXT=((raw.links||[]).filter(function(x){return x.kind==='next'})[0]||{});
function oShip(col){return '<path d="M-7 0H7L4.5 3.6H-4.5ZM-0.6 0V-10H0.6V0ZM0.6 -9.4L6 -2.2H0.6Z" fill="'+col+'" stroke="var(--u-halo)" stroke-width="2.4" paint-order="stroke" stroke-linejoin="round"/>'}
function oMark(c,s){   // a clash's symbol, at the origin, scale s
  var R=c.raw,sd=oWin(R),r=8*s,h='';
  if(R.kind==='capture'){var fs=oSide(R.won_by),st='M0 '+f1(r*1.2)+'V'+f1(-r*1.6);
    h+='<path d="'+st+'" stroke="var(--u-halo)" stroke-width="4" fill="none"/><path d="'+st+'" stroke="var(--u-ink)" stroke-width="1.5" fill="none"/>';
    h+='<path d="M0 '+f1(-r*1.6)+'L'+f1(r*1.55)+' '+f1(-r*1.05)+'L0 '+f1(-r*0.5)+'Z" fill="'+fs.col+'" stroke="var(--u-halo)" stroke-width="1.6" stroke-linejoin="round"/>';
    h+='<g transform="translate(0 '+f1(r*1.2)+')">'+oShape(fs.shape,r*0.42,fs.col,'var(--u-halo)',1.4)+'</g>'}
  else if(R.kind==='storm')h+=oStorm(r);
  else if(R.kind==='aground')h+=oAground(r);
  else{h+=oShape(sd.shape,r,'none','var(--u-halo)',4.5)+oShape(sd.shape,r,sd.col,sd.col,1.2)+oSwords(r,sd.shape==='triangle'?r*0.22:0)}
  if(R.ships)h+='<g transform="translate('+f1(r*1.45)+' '+f1(r*0.95)+')">'+oShip(oSide(R.ships).col)+'</g>';
  if(R.ahead)h+='<circle r="'+f1(r*1.7)+'" fill="none" stroke="var(--u-halo)" stroke-width="3.6"/><circle r="'+f1(r*1.7)+'" fill="none" stroke="#5b6470" stroke-width="1.4" stroke-dasharray="3 2.4"/>';   // SR-60: a dashed ring, the battle not yet fought
  if(R.disputed)h+='<text class="odag" x="'+f1(r*1.05)+'" y="'+f1(-r*0.75)+'">†</text>';
  return h}
function oIcon(c){var R=c&&c.raw;if(!R)return '<svg class="oic" width="16" height="16" viewBox="-8 -8 16 16" aria-hidden="true"><circle r="2.2" fill="var(--muted)"/></svg>';
  return '<svg class="oic" width="18" height="18" viewBox="-10 -11 20 21" aria-hidden="true">'+oMark(c,0.72)+'</svg>'}
function oHeld(p,v){var cur=null;p.ctl.forEach(function(h){if(h.t<=v+1e-6)cur=h});return cur}
function oClashOf(evid){for(var i=0;i<OC.length;i++)if(OC[i].raw.event===evid)return OC[i];return null}
function oEase(f){return f<=0?0:f>=1?1:f*f*(3-2*f)}
function oriSvg(L){ if(!ORI) return ''; O_RT=oRate(t); var later=[],h='',hp='',z=mv.size(),v=t,mi=oMonth(v),m0=O_MS_T[mi],m1=O_MS_T[mi+1]!=null?O_MS_T[mi+1]:T1+31,run=!!(clk&&clk.playing),K=landing?null:oRevK(),bubs=[],chits=[],FL=(landing||vwOn)?0:oFlagF(v,K),hf='';CL_AT={};   // a page in views draws its flags by the view (vwFlag), never the closing stop's   // run: while playing a new clash fades in; stopped, it is shown whole
  // the clashes claim their room first, so the names of places give way to them; the places are drawn under them. On the opening view only the places, unclaimed.
  if(ocOn&&!landing){var put=[],OFA=[[15,-2],[-15,-2],[0,-17],[0,17],[15,15],[-15,15],[15,-17],[-15,-17],[30,0],[-30,0]],OFF=[[0,0],[19,0],[-19,0],[0,-19],[0,19],[14,14],[-14,14],[14,-14],[-14,-14],[30,0],[-30,0]];
    OC.forEach(function(c){ var gx=vwOn?vwGrpOf(c):null; if(gx?v<gx.m-1e-6:v<c.t-1e-6) return; if(vwOn&&!vwClashOk(c)) return; var ap=vwOn?vwAtPlace(c):null,q=S(ap?ap.p:c.p); if(q[0]<-60||q[1]<-60||q[0]>z.w+60||q[1]>z.h+60) return;
      var rv=oInRev(c.t)?oRevOf(c.t):null; if(rv&&run&&v<rv.t-1e-6&&!(c.ev&&c.ev.steps&&c.ev.steps.length)) return;   // a year to be revealed: its clashes wait for the reveal (not one a force on the map marches to: 27 Nov 2026)
      var mine=!!(K&&oRev&&oRev.ids.indexOf(c.id)>=0),s=mine?K.s:1,o=mine?K.o:1,cur=false,born=1,gp=false;
      if(!rv||oYearMoves(oYM(c.t)[0])){var ph=oPhase(v);cur=ph?(c.t>=oAround(oMarks(ph),v)[0]-1e-6):(c.t>=m0-1e-6&&c.t<m1-1e-6);born=run?oEase((v-c.t)/Math.max(2.5,O_RT*0.35)):1;o=Math.min(1,0.2+born)}   // month by month: a new clash fades in at its own size, and a ring marks its month (no swelling: Morgan, 26 Nov 2026)
      if(vwOn){cur=false;o=1;if(gx){s=vwScale(gx.key,Date.now());gp=s>1.02}}   // a page in views: each clash whole, no ring for its month (the view's numbers do that work)
      if(FL>0&&c.t<=O_FL.t+1e-6)o*=1-(1-O_FL.dim)*FL;   // from the flags on, the clashes before them at event_dim
      var cx=q[0],cy=q[1],ok=null,OF=ap?OFA:OFF;for(var j=0;j<OF.length&&!ok;j++){var x=cx+OF[j][0],y=cy+OF[j][1];if(!put.some(function(u){return Math.hypot(u[0]-x,u[1]-y)<17}))ok=[x,y]}if(!ok)ok=[cx,cy];
      put.push(ok); CL_AT[c.id]=ok; var moved=!ap&&(ok[0]!==cx||ok[1]!==cy),sel=orSel==='C:'+c.id,sd=oWin(c.raw);
      h+='<g opacity="'+o.toFixed(2)+'">';
      if(c.raw.line_to){var lq=S(B.fromLL(c.raw.line_to));h+='<line x1="'+f1(cx)+'" y1="'+f1(cy)+'" x2="'+f1(lq[0])+'" y2="'+f1(lq[1])+'" stroke="var(--u-halo)" stroke-width="3.2" opacity=".8"/><line x1="'+f1(cx)+'" y1="'+f1(cy)+'" x2="'+f1(lq[0])+'" y2="'+f1(lq[1])+'" stroke="var(--u-ink)" stroke-width="1.1" stroke-dasharray="3 2.5"/><circle cx="'+f1(lq[0])+'" cy="'+f1(lq[1])+'" r="2.4" fill="var(--u-ink)"/>'}   // a thin line to the inferred place (2 Dec 2026, D-21)
      if(moved) h+='<line x1="'+f1(cx)+'" y1="'+f1(cy)+'" x2="'+f1(ok[0])+'" y2="'+f1(ok[1])+'" stroke="var(--u-ink)" stroke-width="1" opacity=".7"/><circle cx="'+f1(cx)+'" cy="'+f1(cy)+'" r="2.2" fill="var(--u-ink)"/>';
      h+='<g transform="translate('+f1(ok[0])+' '+f1(ok[1])+')">';
      if((mine||gp)&&s>1.02){var ro=Math.min(1,(s-1)/Math.max(0.01,O_SC.scale-1));h+='<circle r="'+f1(8*s*1.7)+'" fill="'+sd.col+'" fill-opacity="'+(0.16*ro).toFixed(3)+'" stroke="var(--u-halo)" stroke-width="4" stroke-opacity="'+(0.8*ro).toFixed(2)+'"/><circle r="'+f1(8*s*1.7)+'" fill="none" stroke="'+sd.col+'" stroke-width="1.8" stroke-opacity="'+ro.toFixed(2)+'"/>'}
      if(cur){var ra=Math.min(born,1);h+='<g opacity="'+ra.toFixed(2)+'"><circle r="14" fill="none" stroke="var(--u-halo)" stroke-width="4" opacity=".8"/><circle r="14" fill="none" stroke="'+sd.col+'" stroke-width="1.6"/></g>'}
      if(sel) h+='<circle r="'+f1(Math.max(16,8*s*2.05))+'" fill="none" stroke="var(--m-sel)" stroke-width="4"/>';
      h+=oMark(c,s)+'</g></g>'; if(c.raw.ahead){var an=(OEVR[c.raw.event]||{}).name||c.raw.place||'',aw=an.length*6.6+6,ar=[ok[0]+17,ok[1]-8,ok[0]+17+aw,ok[1]+8];if(an&&!L.hit(ar)){L.keep(ar);if(vwOn&&vwSkipName({t:c.id}))later.push({n:an,x:ok[0]+17,y:ok[1]+4,o:o});else h+='<text class="opl" style="font-weight:700" x="'+f1(ok[0]+17)+'" y="'+f1(ok[1]+4)+'" opacity="'+o.toFixed(2)+'">'+esc(an)+'</text>'}}   // SR-60: the battle ahead carries its name
      if(vwOn&&vwNamed(c)&&!c.raw.ahead){var cn=(OEVR[c.raw.event]||{}).name||c.raw.place||'',cw=cn.length*7.3+6,cr1=[ok[0]+15,ok[1]-9,ok[0]+15+cw,ok[1]+9],cr2=[ok[0]-15-cw,ok[1]-9,ok[0]-15,ok[1]+9];
        var cs=!L.hit(cr1)?cr1:!L.hit(cr2)?cr2:null;if(cn&&cs){L.keep(cs);h+='<text class="opl" style="font-weight:700" text-anchor="'+(cs===cr1?'start':'end')+'" x="'+f1(cs===cr1?cs[0]:cs[2])+'" y="'+f1(ok[1]+4)+'" opacity="'+o.toFixed(2)+'">'+esc(cn)+'</text>'}}
      var rr=8*Math.max(s,1)*1.6; L.keep([ok[0]-rr,ok[1]-rr,ok[0]+rr,ok[1]+rr]); chits.push({id:'C:'+c.id,r:[ok[0]-rr-2,ok[1]-rr-2,ok[0]+rr+2,ok[1]+rr+2]});
      if(mine&&K.b>0) bubs.push({c:c,at:ok,r:8*s*1.7})})}
  var named={};if(octlOn) OPL.forEach(function(p){if(vwOn&&!vwPlaceOk(p))return;var c=landing?null:oHeld(p,v),town=!/^(fort|post)$/.test(String(p.raw.kind||''));if(!c&&!(town||(landing&&oHeld(p,v))))return;   // a town shows from the start, a fort or post once it is on record (Morgan, 26 Nov 2026)
    var q=S(p.p);if(q[0]<-40||q[1]<-40||q[0]>z.w+40||q[1]>z.h+40)return;
    var sel=orSel==='P:'+p.id;
    var fk=c&&FL>0?O_FL.sides[c.by]:null,FLp=FL;
    if(vwOn){fk=(c&&O_FL&&vwFlagOk(p))?O_FL.sides[c.by]||null:null;FLp=fk?1:0}   // a page in views: a flag where the view asks for one, the side's square or circle elsewhere
    if(c&&c.by!=='none'){var sd=oSide(c.by),r=4.6,hol=c.by==='contested',so=fk?1-FLp:1;hp+='<g transform="translate('+f1(q[0])+' '+f1(q[1])+')">'+(sel?'<circle r="11" fill="none" stroke="var(--m-sel)" stroke-width="3.5"/>':'')+
      (so>0.01?'<g opacity="'+so.toFixed(2)+'">'+oShape(sd.shape,r,'none','var(--u-halo)',3.6)+oShape(sd.shape,r,hol?'var(--u-halo)':sd.col,sd.col,hol?1.8:1)+'</g>':'')+'</g>';
      if(fk)hf+='<g transform="translate('+f1(q[0])+' '+f1(q[1])+')"><circle r="2.2" fill="var(--u-ink)"/>'+oFlag(fk,O_FL.scale,FLp)+'</g>';
      if(fk){var fs=O_FL.scale;L.keep([q[0]-3,q[1]-22*fs,q[0]+18*fs,q[1]+3]);mv.hits.push({id:'P:'+p.id,r:[q[0]-4,q[1]-23*fs,q[0]+19*fs,q[1]+4]})}}   // a town's flag on a staff, its foot on the town, drawn over the clashes
    else hp+='<g transform="translate('+f1(q[0])+' '+f1(q[1])+')">'+(sel?'<circle r="10" fill="none" stroke="var(--m-sel)" stroke-width="3.5"/>':'')+oTown()+'</g>';   // no side on record: a plain town mark
    L.keep([q[0]-7,q[1]-7,q[0]+7,q[1]+7]); mv.hits.push({id:'P:'+p.id,r:[q[0]-9,q[1]-9,q[0]+9,q[1]+9]});
    if(placeNames){var npp=NMS&&p.raw.place?nmPair(p.raw.place,p.raw.name,v):[p.raw.name,''],nm=npp[0],w=nm.length*6.1+4,tries=[[q[0]+8,q[1]-7,'start'],[q[0]-8-w,q[1]-7,'end'],[q[0]-w/2,q[1]-22,'middle'],[q[0]-w/2,q[1]+8,'middle'],[q[0]+24,q[1]-7,'start'],[q[0]-24-w,q[1]-7,'end'],[q[0]-w/2,q[1]-34,'middle'],[q[0]-w/2,q[1]+22,'middle']];   // right of the marker, else left, above, below, then clear of a clash drawn on the place
      for(var ti=0;ti<tries.length;ti++){var T=tries[ti],rr=[T[0],T[1],T[0]+w,T[1]+14];if(L.hit(rr))continue;L.keep(rr);named[nm]=1;
        hp+='<text class="opl" text-anchor="'+T[2]+'" x="'+f1(T[2]==='start'?T[0]:T[2]==='end'?T[0]+w:T[0]+w/2)+'" y="'+f1(T[1]+11)+'">'+esc(nm)+'</text>';mv.hits.push({id:'P:'+p.id,r:rr});
        if(npp[1]&&sNow>=(Z.full_names||0)){var x2=T[2]==='start'?T[0]:T[2]==='end'?T[0]+w:T[0]+w/2,r2=[T[0],T[1]+15,T[0]+w,T[1]+27];if(!L.hit(r2)){L.keep(r2);hp+='<text class="lm nmsub" text-anchor="'+T[2]+'" x="'+f1(x2)+'" y="'+f1(T[1]+25)+'">'+esc(npp[1])+'</text>'}}break}}});
  later.forEach(function(q){if(!named[q.n])hp+='<text class="opl" style="font-weight:700" x="'+f1(q.x)+'" y="'+f1(q.y)+'" opacity="'+q.o.toFixed(2)+'">'+esc(q.n)+'</text>'});   // D-496: a battle ahead a view lists in skip_names carries its name only where its town could not
  if(K&&oRev&&K.b>0&&oRev.trk&&oRev.trk.length)L.forEach(function(u){var tid=u.o&&u.o.tr&&u.o.tr.id,m=oRev.trk.filter(function(x){return x.id===tid})[0];if(!m||(BXR&&m.k&&m.k._bxShown))return;   // N-2: not again, where the move had its own box   // a force's callout at a stop (27 Nov 2026)
    if(u.x<0||u.y<0||u.x>z.w||u.y>z.h)return;bubs.push({c:{id:'U:'+tid,unit:{tr:u.o.tr,k:m.k}},at:[u.x,u.y],r:16})});
  if(!landing&&unitsOn)hf+=oEdges(L,z);
  chits.forEach(function(x){mv.hits.push(x)});   // a clash is picked before the place under it: the last hit listed wins (26 Nov 2026)
  var lead=(K&&oRev&&oRev.kind==='calm')?oCalm(K.b):oBubbles(bubs,K?K.b:0,L);
  return (hp+h+hf+lead).replace(/<circle /g,'<circle class="os" ')}   // .os: the orientation's own circles keep their colours on a reconstructed map
function oCalm(op){var box=$('obub');if(!box)return '';if(bxOff()){if(box.innerHTML){box.innerHTML='';oBubKey=''}return ''}   // N-2b: Off: the gap note on the map speaks for those years instead
  var z=mv.size(),key='calm|'+oRev.y+'|'+z.w+'x'+z.h+'|'+BXM;   // one box in the middle of the map for a run of years with no clash (reveal.empty_text)
  if(key!==oBubKey){oBubKey=key;var W=Math.min(z.w-40,z.w<560?260:380);box.innerHTML='<div class="obb calm" id="obb0" style="width:'+W+'px;left:'+f1((z.w-W)/2)+'px;top:'+f1(z.h*0.34)+'px">'+esc(O_RV.etext)+'</div>'}
  var el=$('obb0');if(el)el.style.opacity=op.toFixed(2);return ''}
/* a force beyond the screen (27 Nov 2026, Morgan: "from the edge, with a far-place label"): a small symbol at the edge of the map on the line
   from the middle towards it, with its name and where it set out from (the first waypoint's place, up to its first comma or colon) */
function oEdges(L,z){var h='',m=34,cx=z.w/2,cy=z.h/2,kept=[];L.forEach(function(u){var tr=u.o&&u.o.tr;if(!tr||!tr.id)return;if(u.x>=-6&&u.y>=-6&&u.x<=z.w+6&&u.y<=z.h+6)return;
    var dx=u.x-cx,dy=u.y-cy,f=Math.min(Math.abs((cx-m)/(dx||1e-9)),Math.abs((cy-m)/(dy||1e-9))),x=cx+dx*f,y=cy+dy*f,lk=look(tr);
    if(kept.some(function(q){return Math.hypot(q[0]-x,q[1]-y)<40}))return;kept.push([x,y]);
    var org=String((tr.k[0]&&tr.k[0].place)||'').split(/[,:;(]/)[0].trim();if(/^[a-z0-9_-]+$/.test(org))org='';   // a place id, not a name: say nothing rather than "from turkeycreek"
    var nm=tr.label+(org?' · from '+org:''),an=Math.atan2(dy,dx),ax=x+Math.cos(an)*16,ay=y+Math.sin(an)*16,right=x<cx;
    var tw=nm.length*6.6,tx=right?x+12:x-12-tw,ty=y<40?y+22:y+4;tx=Math.max(4,Math.min(z.w-4-tw,tx));   // the name kept on the screen
    h+='<g class="oedge" opacity=".95"><line x1="'+f1(x)+'" y1="'+f1(y)+'" x2="'+f1(ax)+'" y2="'+f1(ay)+'" stroke="'+lk.col+'" stroke-width="2"/><path d="M0 0L-7 -4L-7 4Z" fill="'+lk.col+'" transform="translate('+f1(ax)+' '+f1(ay)+') rotate('+f1(an*180/Math.PI)+')"/>'+
      ((GALLEY&&tr.branch==='nav')?'<path transform="translate('+f1(x)+' '+f1(y)+')" d="'+galleyPath(7,6)+'" fill="'+lk.col+'" stroke="var(--u-halo)" stroke-width="1"/>':   // SR-53: a fleet at the edge is the galley too
      '<rect x="'+f1(x-8)+'" y="'+f1(y-5.5)+'" width="16" height="11" fill="'+lk.fill+'" stroke="'+lk.col+'" stroke-width="1.5"/>')+
      '<text class="ulab" text-anchor="start" x="'+f1(tx)+'" y="'+f1(ty)+'">'+esc(nm)+'</text></g>';
    mv.hits.push({id:tr.id,r:[x-10,y-8,x+10,y+8]})});return h}
function oTown(){return '<circle r="4.4" fill="var(--u-halo)"/><circle r="3" fill="var(--surface)" stroke="var(--u-ink)" stroke-width="1.5"/>'}
/* the reveal's bubbles: what happened and when, one beside each clash, set out once a reveal (and again if the view changes), clear of the
   other bubbles, the symbols and the map's own buttons; a thin line runs from the symbol to its bubble. HTML, so the words wrap. */
function oBubText(c,short){if(c.unit){var tr=c.unit.tr,k=c.unit.k,lk=look(tr);   // a force's callout: its date, its name, one sentence from its waypoint's row
    return '<div class="obd">'+esc(oDayP(B.isoOf(Math.floor(k.t0+1e-6))))+'</div><div class="obn"><b style="color:'+lk.ui+'">'+esc(tr.name)+'</b></div>'+(short?'':'<div class="obr">'+esc(k.co)+'</div>')}
  var R=c.raw,e=OEVR[R.event]||{},w=oWin(R);   // short, on a phone: the date, the name and who won; the pane has the rest
  return '<div class="obd">'+esc(oWhen(e))+'</div><div class="obn">'+(short?'':oIcon(c))+'<b>'+esc(e.name||R.place||R.id)+'</b></div><div class="obr"><b style="color:'+w.ui+'">'+esc(oResult(R))+(R.disputed&&!R.ahead?' †':'')+'.</b>'+(R.ahead&&O_NEXT.title?' Next: '+esc(O_NEXT.title)+'.':short?'':' '+esc(R.result||''))+'</div>'}
function oBubbles(bubs,op,L){var box=$('obub');if(!box)return '';
  if(bxOff()){if(box.innerHTML){box.innerHTML='';oBubKey=''}return ''}   // N-2b: Off: no bubble, and the stop is not lengthened for one
  if(!bubs.length||op<=0){if(box.innerHTML){box.innerHTML='';oBubKey=''}return ''}
  var z=mv.size(),key=(oRev?oRev.y+'@'+oRev.at:'')+'|'+bubs.map(function(b){return b.c.id}).join(';')+'|'+z.w+'x'+z.h+'|'+BXM;   // set out once a reveal: after that each bubble keeps its place beside its symbol as the camera eases
  if(key!==oBubKey){oBubKey=key;var narrow=z.w<560,W=narrow?128:220;
    box.innerHTML=bubs.map(function(b,i){return '<div class="obb'+(narrow?' sm':'')+'" id="obb'+i+'" style="width:'+W+'px;left:-9999px;top:0">'+oBubText(b.c,bxShortOf(narrow))+'</div>'}).join('');
    var wr=wrap.getBoundingClientRect(),avoid=[];
    ['ctl','orkey','when','scale','hint','offnote','cont','narr'].forEach(function(id){var el=$(id);if(!el||el.hidden||!el.offsetParent)return;var r=el.getBoundingClientRect();if(r.width&&r.height)avoid.push([r.left-wr.left-6,r.top-wr.top-6,r.right-wr.left+6,r.bottom-wr.top+6])});
    var cr=wrap.querySelector('.c-r');if(cr){var r2=cr.getBoundingClientRect();avoid.push([r2.left-wr.left-6,r2.top-wr.top-6,r2.right-wr.left+6,r2.bottom-wr.top+6])}optRoom(6).forEach(function(r){avoid.push(r)});
    bubs.forEach(function(b){avoid.push([b.at[0]-b.r,b.at[1]-b.r,b.at[0]+b.r,b.at[1]+b.r])});
    /* boxes keep off units and towns, and go out to sea where the sea is near (29 Nov 2026, Morgan: "make sure info boxes do not overlap units
       or towns. Put Prevost, Moultrie and Clinton info boxes over the ocean") */
    (L||[]).forEach(function(u){if(u.noSym)return;avoid.push([u.x-16,u.y-21,u.x+16,u.y+12]);if(u.lab)avoid.push([u.lab[0]-2,u.lab[1]-2,u.lab[0]+u.w+2,u.lab[1]+18])});
    var twn=function(q,name){avoid.push([q[0]-8,q[1]-8,q[0]+8,q[1]+8]);var tw=String(name).length*6.4+10;avoid.push([q[0]-tw,q[1]-16,q[0]+tw,q[1]+12])};
    if(octlOn)OPL.forEach(function(p){if(vwOn&&!vwPlaceOk(p))return;var q=S(p.p);if(q[0]>-40&&q[1]>-40&&q[0]<z.w+40&&q[1]<z.h+40)twn(q,p.raw.name)});   // in a page in views, only the places the view draws (Fix 7b)
    B.labels.forEach(function(l){if(l.k!=='town')return;var q=S(l.p);if(q[0]>-40&&q[1]>-40&&q[0]<z.w+40&&q[1]<z.h+40)twn(q,l.t)});
    var seaL=(mv.map.getStyle().layers||[]).filter(function(x){return /-sea$/.test(x.id)&&mv.map.getLayoutProperty(x.id,'visibility')!=='none'}).map(function(x){return x.id}),
        land=function(R){if(!seaL.length)return 0;var n=0;[[R[0],R[1]],[R[2],R[1]],[R[0],R[3]],[R[2],R[3]],[(R[0]+R[2])/2,(R[1]+R[3])/2]].forEach(function(p){if(!mv.map.queryRenderedFeatures(p,{layers:seaL}).length)n++});return n};
    var ov=function(a,c){return Math.max(0,Math.min(a[2],c[2])-Math.max(a[0],c[0]))*Math.max(0,Math.min(a[3],c[3])-Math.max(a[1],c[1]))};
    if(BXR){var E=bxEnv(L,z,'ob'),sl=bxSeaL(),tw=0;bubs.forEach(function(b){E.sym.push([b.at[0]-b.r,b.at[1]-b.r,b.at[0]+b.r,b.at[1]+b.r])});   // N-2 (SR-66): a stop's bubbles are placed by the same rules as the boxes, and the stop lasts until they can be read
      oBubs=bubs.map(function(b,i){var el=$('obb'+i),bb=bxPlace(el.offsetWidth,el.offsetHeight,b.at,b.r,E,z,null,b.c.unit?1:0,sl);E.box.push(bb.R);tw+=bxWords(el.textContent);
        el.style.borderColor=b.c.unit?look(b.c.unit.tr).col:oWin(b.c.raw).col;return {id:b.c.id,dx:bb.R[0]-b.at[0],dy:bb.R[1]-b.at[1],w:bb.R[2]-bb.R[0],h:bb.R[3]-bb.R[1]}});
      if(oRev&&oRev.kind!=='flags'&&oRev.kind!=='calm'){var ex=Math.max(BXR.floor,BXM==='short'?0:tw/BXR.wps)-oRev.H;if(ex>0){oRev.H+=ex;oRev.bxEx=(oRev.bxEx||0)+ex;holdUntil=Math.max(holdUntil,oRev.at+((oRev.kind==='year'?O_SC.grow+O_SC.shrink:0)+2*O_SC.fade+oRev.H)*1000)}}}
    else oBubs=bubs.map(function(b,i){var el=$('obb'+i),w=el.offsetWidth,hh=el.offsetHeight,best=null,bs=1e18;
      [1,1.7,2.6,3.8,5.2].forEach(function(k){[[1,-1],[1,1],[-1,-1],[-1,1],[1,0],[-1,0],[0,-1],[0,1]].forEach(function(d){
        var gap=b.r+12*k+(k>1?30*(k-1):0),x=b.at[0]+d[0]*gap+(d[0]>0?0:d[0]<0?-w:-w/2),y=b.at[1]+d[1]*gap+(d[1]>0?0:d[1]<0?-hh:-hh/2),R=[x,y,x+w,y+hh];
        var sc=0;avoid.forEach(function(a){sc+=ov(R,a)*4});if(x<4||y<4||x+w>z.w-4||y+hh>z.h-4)sc+=1e7;sc+=gap*2;if(b.c.unit)sc+=land(R)*3000;   // a force's box: out to sea where it can be
        if(sc<bs){bs=sc;best=R}})});
      avoid.push(best);el.style.borderColor=b.c.unit?look(b.c.unit.tr).col:oWin(b.c.raw).col;return {id:b.c.id,dx:best[0]-b.at[0],dy:best[1]-b.at[1],w:best[2]-best[0],h:best[3]-best[1]}})}
  var now=bubs.map(function(b){var o=oBubs.filter(function(x){return x.id===b.c.id})[0]||{dx:b.r,dy:-b.r,w:0,h:0},x=b.at[0]+o.dx,y=b.at[1]+o.dy;return {at:b.at,r:b.r,R:[x,y,x+o.w,y+o.h]}});
  for(var i=0;i<now.length;i++){var el=$('obb'+i);if(el){el.style.left=f1(now[i].R[0])+'px';el.style.top=f1(now[i].R[1])+'px';el.style.opacity=op.toFixed(2)}}
  return now.map(function(b){var R=b.R,x=Math.max(R[0],Math.min(R[2],b.at[0])),y=Math.max(R[1],Math.min(R[3],b.at[1])),dx=x-b.at[0],dy=y-b.at[1],d=Math.hypot(dx,dy)||1;
    return '<line x1="'+f1(b.at[0]+dx/d*b.r)+'" y1="'+f1(b.at[1]+dy/d*b.r)+'" x2="'+f1(x)+'" y2="'+f1(y)+'" stroke="var(--u-ink)" stroke-width="1.3" opacity="'+(0.75*op).toFixed(2)+'"/>'}).join('')}
function oGapAt(v){for(var i=0;i<O_GAPS.length;i++)if(v>=O_GAPS[i].t0-1e-6&&v<=O_GAPS[i].t1+1e-6)return O_GAPS[i];return null}
function oNote(off){var g=!landing&&oGapAt(t);if(g&&O_RV&&O_RV.etext&&oInRev(t)&&!bxOff())g=null;   // the calm box speaks for those years; the pane keeps the gap note
  if(g){off.hidden=false;off.textContent=g.text}else off.hidden=true}
/* the side pane of an orientation */
function oSumOf(kind,y){var hit=null;SUMS.forEach(function(x){if(x.kind===kind&&(kind==='end'||(WM.ymd(WM.dpart(x.from))[0]<=y&&WM.ymd(WM.dpart(x.to))[0]>=y)))hit=x});return hit}
function oResult(R){var w=oSide(R.won_by);if(R.ahead)return 'Battle ahead';if(R.kind==='storm')return 'Ships lost in a storm';if(R.kind==='aground')return 'Ships ran aground and got off';if(R.kind==='capture')return 'Captured by the '+w.name;return R.won_by==='indecisive'?'Indecisive':w.name+' victory'}
function oSrc(ids){if(smallScreen())return '';var sl=WM.srcList(B.sources,(ids||[]).join('; '));return sl?'<ul class="srcs">'+sl+'</ul>':''}
function oLoc(L){L=L||{};var g=L.precision_m?'good to about '+(L.precision_m>=1000?(L.precision_m/1000)+' km':L.precision_m+' m'):'';
  return (L.confidence?chip(L.confidence)+' ':'')+esc(L.basis||cap(found[L.source]||L.source||'Not recorded'))+(g?' ('+esc(g)+')':'')}
function oKey(){return 'ori|'+base.id+'|'+(orSel||'')+'|'+(oHalt!=null?'H'+oHalt:'')+'|'+(landing?'L':'')+'|'+oMonth(t)+'|'+(t>=T1-1e-6?'E':'')+'|'+((curEvent()||{}).id||'')+'|'+LINKS.filter(linkNow).map(function(x){return x.id}).join(',')}
function oClashHtml(c){var R=c.raw,e=OEVR[R.event]||{},w=oWin(R),h='<button class="back" id="back">&larr; All events</button>';
  h+='<div class="eyebrow">'+esc(oWhen(e))+'</div><h2>'+esc(e.name||R.place||R.id)+'</h2>';
  h+='<div class="ores">'+oIcon(c)+'<b style="color:'+w.ui+'">'+esc(oResult(R))+'</b>'+(R.method==='inferred'?' <span class="meta">(inferred)</span>':'')+'</div>';
  if(R.ahead) h+='<p class="meta">This battle is the next page'+(O_NEXT.title?' ('+esc(O_NEXT.title)+')':'')+'. It is not fought here, so no winner is shown.</p>';   // SR-60
  if(R.result) h+='<p>'+esc(R.result)+'</p>';
  if(e.text&&e.text!==R.result) h+='<p class="meta">'+esc(e.text)+'</p>';
  if(R.captured) h+='<h3>Captured</h3><p>'+esc(R.captured)+(R.captured_by?' <span class="meta">(by the '+esc(oSide(R.captured_by).name)+')</span>':'')+'</p>';
  if(R.ships) h+='<p class="meta">'+(R.kind==='storm'?'Ships of the '+esc(oSide(R.ships).name)+' side were lost here, at about the place the sources name.':R.kind==='aground'?'Ships of the '+esc(oSide(R.ships).name)+' side ran aground here and got off.'+(R.line_to?' The thin line runs to where they probably grounded.':''):'Ships of the '+esc(oSide(R.ships).name)+' side fought here.')+'</p>';
  if(R.disputed&&!R.ahead){var o=R.other||{};h+='<div class="state inferred"><b>† The sources disagree</b>This map shows the reading the sources settle on. The other reading is kept on record.</div>';
    h+='<h3>The reading shown</h3><p><b>'+esc(oResult(R))+'</b></p>'+oSrc(R.sources);
    h+='<h3>The other reading</h3><p>'+(o.won_by?'<b>'+esc(oResult({kind:R.kind,won_by:o.won_by}))+'.</b> ':'')+esc(o.text||'')+'</p>'+oSrc(o.sources)}
  h+='<h3>How sure</h3><dl><dt>Place</dt><dd>'+esc(R.place||'')+(R.place?'. ':'')+oLoc(R.location)+'</dd><dt>Overall</dt><dd>'+chip(R.confidence)+'</dd>'+(R.review?'<dt>Review</dt><dd>'+esc(R.review)+'</dd>':'')+'</dl>';
  if(R.notes) h+='<h3>Notes</h3><p>'+esc(R.notes)+'</p>';
  if(!R.disputed){var s=oSrc(R.sources);if(s)h+='<h3>Sources</h3>'+s}
  var ll=R.at;h+='<p style="margin-top:10px"><a href="https://www.openstreetmap.org/?mlat='+ll[1]+'&mlon='+ll[0]+'#map=12/'+ll[1]+'/'+ll[0]+'" target="_blank" rel="noopener">Open this spot on OpenStreetMap</a></p>';
  return h}
function oPlaceHtml(p){var R=p.raw,c=oHeld(p,t),h='<button class="back" id="back">&larr; All events</button><div class="eyebrow">'+esc(cap(R.kind||'place'))+'</div><h2>'+esc(R.name)+'</h2>';
  h+=c?'<div class="ores">'+oPlaceIcon(c.by)+'<b style="color:'+oSide(c.by).ui+'">'+esc(c.by==='contested'?'Contested':c.by==='none'?'Held by no one (razed or left)':'Held by the '+oSide(c.by).name)+'</b> <span class="meta">from '+esc(oDayP(c.raw.from))+'</span></div>':'<p class="meta">Not yet on the map at this date.</p>';
  h+='<h3>Who held it</h3><ul class="evl">';p.ctl.forEach(function(x){var X=x.raw;h+='<li><button data-ort="'+x.t+'"><span class="tm">'+esc(oDayP(X.from))+'</span><span>'+oPlaceIcon(x.by)+' '+esc(x.by==='contested'?'Contested':oSide(x.by).name)+(X.basis?': '+esc(X.basis):'')+' '+chip(X.confidence)+'</span></button></li>'});h+='</ul>';
  var srcs=[];p.ctl.forEach(function(x){(x.raw.sources||[]).forEach(function(s){if(srcs.indexOf(s)<0)srcs.push(s)})});(R.sources||[]).forEach(function(s){if(srcs.indexOf(s)<0)srcs.push(s)});
  h+='<h3>How sure</h3><dl><dt>Place</dt><dd>'+oLoc(R.location)+'</dd></dl>';if(R.notes)h+='<h3>Notes</h3><p>'+esc(R.notes)+'</p>';
  var s=oSrc(srcs);if(s)h+='<h3>Sources</h3>'+s;return h}
function oPlaceIcon(by,v){if(v!=null&&oFlagF(v)>0&&O_FL.sides[by])return '<svg class="oic" width="16" height="16" viewBox="-2 -21 20 23" aria-hidden="true">'+oFlag(O_FL.sides[by],1,1)+'</svg>';var sd=oSide(by);return '<svg class="oic" width="14" height="14" viewBox="-7 -7 14 14" aria-hidden="true">'+oShape(sd.shape,4.6,by==='contested'?'var(--surface)':sd.col,sd.col,by==='contested'?1.6:1)+'</svg>'}
function oEvItem(e,cur){var c=oClashOf(e.id),R=OEVR[e.id]||{};return '<li><button data-orev="'+esc(e.id)+'"'+(cur?' class="cur"':'')+'><span class="tm">'+esc(oWhen(R).replace(/ (\d{4}|\d+ BCE)$/,''))+'</span><span class="oev">'+oIcon(c)+'<span>'+esc(e.full)+(c&&c.raw.disputed?' †':'')+'</span></span></button></li>'}
function oHoldings(v){var by={},h='';OPL.forEach(function(p){var c=oHeld(p,v);if(c)(by[c.by]=by[c.by]||[]).push(p)});
  Object.keys(by).forEach(function(k){h+='<p>'+oPlaceIcon(k,v)+' <b>'+esc(k==='contested'?'Contested':oSide(k).name)+'</b>: '+by[k].map(function(p){return '<button class="linkish" data-pick="P:'+esc(p.id)+'">'+esc(p.raw.name)+'</button>'}).join(', ')+'</p>'});return h}
function oHaltHtml(){var p=O_PH.filter(function(x){return Math.abs(x.t1-oHalt)<1e-6})[0]||(O_RV&&Math.abs(O_RV.t1-oHalt)<1e-6?{t0:T0,t1:O_RV.t1,title:O_RV.title}:null)||{t0:T0,t1:oHalt},y0=oYM(p.t0)[0],y1=oYM(p.t1)[0],h='<div class="eyebrow">A stop: '+(y0===y1?WM.yr(y0):WM.yr(y0)+' to '+WM.yr(y1))+'</div><h2>'+esc(p.title||('Where things stood at the end of '+WM.yr(y1)))+'</h2>';
  for(var y=y0;y<=y1;y++){var x=oSumOf('year',String(y));h+='<h3>'+WM.yr(y)+(x?': '+esc(x.title.replace(new RegExp('^'+WM.yr(y)+':\\s*'),'')):'')+'</h3>'+(x?'<p>'+esc(x.text)+'</p>':'<p class="meta">No summary written for this year yet.</p>')}
  O_GAPS.forEach(function(g){if(g.t1>=p.t0&&g.t0<=p.t1)h+='<div class="state unplaced"><b>A gap in the list</b>'+esc(g.text)+'</div>'});
  var hd=oHoldings(p.t1);if(hd)h+='<h3>Who held what on '+esc(oDayP(B.isoOf(p.t1)))+'</h3>'+hd;
  return h+'<p style="margin-top:12px"><button class="lnk" id="sumgo">&#9654; Continue</button></p><p class="meta">From here the map runs month by month.</p>'}
function oEndHtml(){var y0=oYM(T0)[0],y1=oYM(T1)[0],codes=[],has={},x=oSumOf('end'),h='<div class="eyebrow">The end of this orientation</div><h2>'+esc(x?x.title:'Where things stood on '+oDayP(B.isoOf(T1)))+'</h2>';
  if(x) h+='<p class="phase">'+esc(x.text)+'</p>'+oBridge(x)+oSrc(x.sources);
  OC.forEach(function(c){if(c.t<=T1+1e-6&&!oNoWin(c.raw)){var k=c.raw.won_by||'indecisive';if(!has[k]){has[k]=1;codes.push(k)}}});
  codes.sort(function(a,b){return (a==='indecisive')-(b==='indecisive')});
  if(codes.length){h+='<h3>Wins, year by year</h3><table class="otab"><tr><th></th>'+codes.map(function(k){return '<th>'+oPlaceIcon(k)+' '+esc(k==='indecisive'?'Indecisive':oSide(k).name)+'</th>'}).join('')+'</tr>';
    for(var y=y0;y<=y1;y++){var row='<tr><th>'+WM.yr(y)+'</th>';codes.forEach(function(k){var n=OC.filter(function(c){return c.t<=T1+1e-6&&!oNoWin(c.raw)&&oYM(c.t)[0]===y&&(c.raw.won_by||'indecisive')===k}).length;row+='<td>'+(n||'')+'</td>'});h+=row+'</tr>'}
    h+='</table><p class="meta">Clashes and captures in this list, by the side that won. A capture with no fight counts for the side that took the place.</p>'}
  var hd=oHoldings(T1);if(hd)h+='<h3>Who held what on '+esc(oDayP(B.isoOf(T1)))+'</h3>'+hd;
  return h}
function oBridge(x){return x&&x.bridge?'<div class="bridge"><b>What came next.</b> '+esc(x.bridge)+'</div>':''}   // the last paragraph of a closing summary, leading on to Next (27 Nov 2026)
function oriPanel(){
  if(orSel&&orSel.indexOf('C:')===0){var c=OC.filter(function(x){return 'C:'+x.id===orSel})[0];if(c)return oClashHtml(c)}
  if(orSel&&orSel.indexOf('P:')===0){var p=OPL.filter(function(x){return 'P:'+x.id===orSel})[0];if(p)return oPlaceHtml(p)}
  var h=linksHtml(),mi=oMonth(t),ym=oYM(O_MS_T[mi]),ev=curEvent();
  if(oHalt!=null) return h+oHaltHtml()+about();
  if(landing){h+='<div class="eyebrow">'+esc(B.opening.label||'')+'</div><p class="phase">'+esc(B.opening.text||'')+'</p><p class="meta start">Press play to begin. '+(O_RV?'Each year to '+WM.yr(oYM(O_RV.t1)[0])+' comes onto the map at once, with a note on each event; '+(O_RV.stop?'then the map stops for a recap and runs month by month.':'then the map runs month by month.'):O_PH.length?'The first years play event by event, then the map stops for a recap and runs month by month.':LEGS.length?'It plays in '+LEGS.length+' legs, a day at a time; each leg ends with a short stop and a note on each force and clash, then goes on by itself.':'The clashes come onto the map month by month.')+'</p>'}
  else if(t>=T1-1e-6) h+=oEndHtml();
  else if(LEGS.length&&oLeg(t)){var lg=oLeg(t),lr=lg.raw,les=B.events.filter(function(e){return e.t>=lg.t0-1e-6&&e.t<=lg.t1+1e-6});   // a leg of a campaign: its summary and its events
    h+='<div class="eyebrow">Leg '+(lg.i+1)+' of '+LEGS.length+' &middot; '+esc(B.cal.precision==='year'?oYears(lr.from,lr.to):B.cal.precision==='month'?oMonths(lr.from,lr.to):oSpan(lr.from,lr.to))+'</div><h2>'+esc(lr.title)+'</h2><p class="phase">'+esc(lr.text)+'</p>'+oSrc(lr.sources);
    h+='<h3>In this leg</h3>'+(les.length?'<ul class="evl">'+les.map(function(e){return oEvItem(e,ev&&ev.id===e.id)}).join('')+'</ul>':'<p class="meta">No events in this leg.</p>')}
  else{var ys=oSumOf('year',String(ym[0]));
    h+='<div class="eyebrow">'+WM.yr(ym[0])+'</div>'+(ys?'<h2>'+esc(ys.title)+'</h2><p class="phase">'+esc(ys.text)+'</p>':'<p class="meta">No summary written for this year yet.</p>');
    var g=oGapAt(t);if(g)h+='<div class="state unplaced"><b>A gap in the list</b>'+esc(g.text)+'</div>';
    var yr=oInRev(t),es=yr?B.events.filter(function(e){return oYM(e.t)[0]===ym[0]}):oEventsIn(mi);h+='<h3>'+esc(yr?'The events of '+WM.yr(ym[0]):WM.MONTHS[ym[1]-1]+' '+WM.yr(ym[0]))+'</h3>';   // the year reveal lists the whole year
    h+=es.length?'<ul class="evl">'+es.map(function(e){return oEvItem(e,ev&&ev.id===e.id)}).join('')+'</ul>':'<p class="meta">No events in this list '+(yr?'this year':'this month')+'.</p>'}
  if(B.events.length){h+='<details class="evs"'+(evOpen?' open':'')+'><summary>All events: jump to one</summary>';var yy=null;
    B.events.forEach(function(e){var y=oYM(e.t)[0];if(y!==yy){if(yy!==null)h+='</ul>';h+='<div class="eyebrow oyr">'+WM.yr(y)+'</div><ul class="evl">';yy=y}h+=oEvItem(e,ev&&ev.id===e.id)});h+='</ul></details>'}
  var yl=SUMS.filter(function(x){return x.kind==='year'});
  if(yl.length){h+='<details class="evs sums"'+(sumsOpen?' open':'')+'><summary>Year by year: summaries</summary><ul class="evl">';yl.forEach(function(x){h+='<li><button data-ory="'+esc(String(WM.ymd(WM.dpart(x.from))[0]))+'"><span class="tm">'+esc(WM.yr(WM.ymd(WM.dpart(x.from))[0]))+'</span><span>'+esc(x.title)+'</span></button></li>'});h+='</ul></details>'}
  h+=altHtml();
  var dg=OC.some(function(c){return c.raw.disputed});
  return h+'<p class="meta" style="margin-top:14px">'+(smallScreen()?'Tap a symbol on the map for its result and how sure it is. The sources are under the i button.':'Tap a symbol on the map for its result, its sources and how sure it is.')+(dg?' A dagger (†) beside a symbol means the sources disagree on its result or date; its pane gives both readings.':'')+'</p>'+about()}
function oFrame(c){if(!c||base.own)return;if(vwOn)vwMoved();var p=c.p,d=25000,cam=mv.cameraFor([p[0]-d,p[1]-d,p[0]+d,p[1]+d],{t:48,b:22,l:14,r:14});goal=null;setPreset(null);
  mv.map.easeTo({center:cam.center,zoom:Math.max(mv.map.getZoom(),cam.zoom),duration:800})}
function oPick(evid){if(vwOn){vwPick(evid);return}var e=B.events.filter(function(x){return x.id===evid})[0];if(!e)return;clk.setPlaying(false);clk.setTime(e.t);var c=oClashOf(evid);
  if(c){orSel='C:'+c.id;sel=null;info=false;panelKey='';oFrame(c)}mv.kick()}
/* the key to the symbols, folded away on a phone */
function oKeyHtml(){if(KEYS)return stdKeyHtml();var used={},caps=false,ship=false,dag=false,ind=false,cont=false,storm=false,agr=false,rows='';
  var ahd=false;OC.forEach(function(c){var R=c.raw;if(R.ahead){ahd=true;return}if(R.kind==='storm'){storm=true;return}if(R.kind==='aground'){agr=true;return}if(R.won_by&&R.won_by!=='indecisive')used[R.won_by]=1;if(R.won_by==='indecisive')ind=true;if(R.kind==='capture')caps=true;if(R.ships)ship=true;if(R.disputed)dag=true});
  OPL.forEach(function(p){p.ctl.forEach(function(h){if(h.by==='contested')cont=true;else used[h.by]=1})});
  var sv=function(inner,vb){return '<svg width="18" height="18" viewBox="'+(vb||'-10 -10 20 20')+'" aria-hidden="true">'+inner+'</svg>'};
  raw.sides.forEach(function(sd){if(!used[sd.code])return;var o=oSide(sd.code);rows+=sv(oShape(o.shape,6.5,o.col,o.col,1)+oSwords(6.5,o.shape==='triangle'?1.4:0))+'<span>'+esc(o.name)+'</span>'});   // no "(circle)": the symbol says it (Morgan, 29 Nov 2026)
  if(ind) rows+=sv(oShape('diamond',6,'var(--m-grey)','var(--m-grey)',1))+'<span>Indecisive</span>';
  if(caps) rows+=sv('<path d="M-2 8V-9" stroke="var(--u-ink)" stroke-width="1.4"/><path d="M-2 -9L8 -5L-2 -1Z" fill="var(--muted)"/>')+'<span>A post taken, no fight</span>';
  // ships and the dagger stay on the map but out of the key; the side pane explains the dagger (Morgan, 26 Nov 2026)
  // the small "who holds a place" marks and the held-town flags stay on the map but out of the key (Morgan, 29 Nov 2026)
  if(cont) rows+=sv(oShape('diamond',4.6,'var(--surface)','var(--m-grey)',1.6))+'<span>Contested place</span>';
  if(ahd) rows+=sv(oShape('circle',5.6,'#5b6470','#5b6470',1)+oSwords(5.6)+'<circle r="8.6" fill="none" stroke="#5b6470" stroke-width="1.2" stroke-dasharray="2.6 2"/>')+'<span>Battle ahead: the next page</span>';   // SR-60
  if(storm) rows+=sv(oStorm(6.5),'-10 -8 20 22')+'<span>Ships lost in a storm</span>';
  if(agr) rows+=sv(oAground(6.5),'-10 -10 20 20')+'<span>Ships aground, got off</span>';
  if(B.tracks.some(function(tr){return tr.k.some(function(k){return k.ret})})) rows+=sv('<path d="M-9 0H4" stroke="var(--u-ink)" stroke-width="2" stroke-dasharray="3.5 2.5"/><path d="M9 0L3 -4L3 4Z" fill="var(--u-ink)"/>')+'<span>A retreat</span>';   // R-2 (Morgan, M3: one style for every retreat, in the key)
  if((P.symbols||{}).ship==='galley'){var nv=false,ab=false;B.tracks.forEach(function(tr){if(tr.branch==='nav')nv=true;else if(tr.k.some(function(k){return k.vb==='voyage'}))ab=true});   // SR-53 (4 Dec 2026): what each ship mark is for (Morgan: "tell me what each one is for")
    if(nv) rows+=sv('<path d="'+galleyPath(5.5,5)+'" fill="var(--u-ink)" stroke="var(--u-halo)" stroke-width="1"/>','-10 -8 20 16')+'<span>A fleet (galleys)</span>';
    if(ab) rows+=sv('<g transform="translate(0 3) scale(1.1)">'+oShip('var(--u-ink)')+'</g>','-10 -10 20 18')+'<span>Aboard ship, at sea</span>'}

  return '<button class="okb" id="okb" aria-expanded="true">Key</button><div class="okl">'+rows+'</div>'}
/* The key to the lines on a battle on the phase clock (R-6, 4 Dec 2026; Morgan, Mylae M3: "Explain the solid and dashed lines on the page and in
   the key"; TR-07, every mark on the map is in the key or a box, the Punic Wars). How unitSvg draws a body's line: solid where it stands in
   its place for the phase, dashed while it moves or after its last record, dotted where it is strung out in no order (a loose track); a
   retreat (R-2) is dashed with an arrowhead; the arrow ahead (SR-06) is dashed until the body sets off. Only the rows a page uses. */
var BKEY=!ORI&&(!!PHS||!!(P.key&&P.key.standard));   // D-114 (24 Dec 2026): a battle followed by the clock takes the standard key too, where key.standard is set (preset `all`); from a chapter it starts shut, as every page in views does
function bKeyHtml(){if(KEYS)return stdKeyHtml();var sv=function(inner,vb){return '<svg width="18" height="18" viewBox="'+(vb||'-10 -10 20 20')+'" aria-hidden="true">'+inner+'</svg>'},rows='',ln=function(da,cap){return '<path d="M-9 0H9" stroke="var(--u-ink)" stroke-width="3"'+(cap?' stroke-linecap="round"':'')+(da?' stroke-dasharray="'+da+'"':'')+'/>'};
  var lines=B.tracks.some(function(tr){return tr.k.some(function(k){return k.g&&k.g.length>1})}),loose=B.tracks.some(function(tr){return tr.loose}),ret=B.tracks.some(function(tr){return tr.k.some(function(k){return k.ret})});
  if(lines){rows+=sv(ln(''))+'<span>A line in its place this phase</span>';rows+=sv(ln('4 3'))+'<span>On the move, or after its last record</span>'}
  if(loose) rows+=sv(ln('0.5 4.5',1))+'<span>Strung out, in no order</span>';
  if(arrowsAny()) rows+=sv('<path d="M-9 0H3" stroke="var(--u-ink)" stroke-width="2.4" stroke-dasharray="4 3"/><path d="M9 0L2 -4.5L2 4.5Z" fill="var(--u-ink)"/>')+'<span>Where it goes next: dashed until it sets off, solid as it moves</span>';
  if(ret) rows+=sv('<path d="M-9 0H4" stroke="var(--u-ink)" stroke-width="2" stroke-dasharray="3.5 2.5"/><path d="M9 0L3 -4L3 4Z" fill="var(--u-ink)"/>')+'<span>A retreat</span>';
  if((P.symbols||{}).ship==='galley'&&B.tracks.some(function(tr){return tr.branch==='nav'})) rows+=sv('<path d="'+galleyPath(5.5,5)+'" fill="var(--u-ink)" stroke="var(--u-halo)" stroke-width="1"/>','-10 -8 20 16')+'<span>A fleet (galleys)</span>';
  return '<button class="okb" id="okb" aria-expanded="true">Key</button><div class="okl">'+rows+'</div>'}
/* One key in the shared player (N-1, 9 Dec 2026; Morgan's second map review, "WarMapper Wide": a standard legend, expandable and collapsible,
   that names every symbol and line the page draws; SR-70). Where playback.key.standard is set (preset punic-wars) both the chapter maps and
   the phase-clock battles take this key instead of oKeyHtml and bKeyHtml: a small picture and a word for each thing the page draws, in five
   groups (battles, towns, forces, lines, other), only the rows the page uses. Morgan's answers (Step 0, 9 Dec 2026): Punic pages first; the
   simpler NATO set (side frame, type glyph, size mark); "War galleys"; the third side stays the black triangle; town holders back in the key
   (reversing 29 Nov); the front line worked out (flot); the "Comes in" line kept and named; unit marks, route lines, the exceptions, the dagger
   and the boxes all keyed. "Battle ahead" is not keyed (Morgan: "Don't worry about Battle Ahead"). Open or shut is remembered for the visit
   only (no browser storage). */
var KEYS=!!(P.key&&P.key.standard),KEYW=!!(KEYS&&P.key.side_words),KEYC=KEYS&&!ORI&&!PHS;var KEY_OPEN={};   // KEYC (D-114): a battle followed by the clock, which had no key before; its rows are in the words of the wars since gunpowder (infantry, cavalry, artillery)   // which groups of the standard key the reader has opened or shut, this visit only
function sideAdj(code){var s=SIDES[code]||{},n=NAT[s.short];if(n&&n.short)return n.short;return KEYW?(s.short||null):null}   // key.side_words (the Greene preview, 10 Dec 2026): a war with no nation adjectives names the side itself   // "Roman", "Carthaginian", "Syracusan"; none for the peoples acting for themselves
/* Size marks in this war's key (Fix 13, 16 Dec 2026; Morgan: "XXXX = Army, XXX = Corps, XX = Division, X = Brigade, II = Battalion ... For all
   Revolutionary War maps use this hierarchy"): they are ranks of command, not numbers of men, and the key says so; only the marks the page draws. */
/* The size marks as a list (Morgan, 24 Dec 2026, on the Gettysburg trial: "instead of writing all the text explaining unit size, show: XXXX Army,
   XXX Corps, XX Division, X Brigade, III Regiment, II Battalion, I Company / Battery"). The whole ladder, on every page that names its sides in
   words (key.side_words: every war but the Punic Wars, which keep their own line); the marks under a company only where the page draws them. */
var RANKS=[['XXXX','Army'],['XXX','Corps'],['XX','Division'],['X','Brigade'],['III','Regiment'],['II','Battalion'],['I','Company / Battery']];
function rankList(land){var has={};land.forEach(function(tr){has[tr.ech]=1});var R=RANKS.slice();
  if(has.section||has.squadrons)R.push([ECH.section,'Section']);if(has.detachment)R.push([ECH.detachment,'Detachment']);
  return '<div class="okr">'+R.map(function(x){return '<b>'+x[0]+'</b><span>'+x[1]+'</span>'}).join('')+'</div>'}
function stdKeyHtml(){var rows='',grp='',G=[],sv=function(inner,vb){return '<svg width="18" height="18" viewBox="'+(vb||'-10 -10 20 20')+'" aria-hidden="true">'+inner+'</svg>'},
    row=function(pic,word){grp+=pic+'<span>'+word+'</span>'},head=function(h){if(grp)G.push(grp);grp='';G.push('<b class="okh">'+h+'</b>')},
    ink='var(--u-ink)',ln=function(da,w,cap,col){return '<path d="M-9 0H9" stroke="'+(col||ink)+'" stroke-width="'+(w||3)+'"'+(cap?' stroke-linecap="round"':'')+(da?' stroke-dasharray="'+da+'"':'')+'/>'},
    frame=function(col,fill,inner,da,top){return (top?'<text x="0" y="-6.6" text-anchor="middle" font-size="5.2" font-weight="700" fill="'+ink+'">'+top+'</text>':'')+'<rect x="-8" y="-5" width="16" height="10" fill="'+(fill||'var(--surface)')+'" stroke="'+col+'" stroke-width="1.4"'+(da?' stroke-dasharray="'+da+'"':'')+'/>'+(inner||'')},
    X='<path d="M-8 -5L8 5M-8 5L8 -5" stroke="'+ink+'" stroke-width="1.1"/>',DG='<path d="M-8 5L8 -5" stroke="'+ink+'" stroke-width="1.1"/>';
  var land=B.tracks.filter(function(tr){return tr.branch!=='nav'&&!(TUSKS&&tr.branch==='ele')}),sides={},br={},ech=false,low=false;
  land.forEach(function(tr){sides[tr.side]=1;br[tr.branch]=1;if(ECH[tr.ech])ech=true;if(tr.k.some(function(k){return k.method==='inferred'||k.oc==='low'}))low=true});
  /* battles: the chapter maps' clashes, by who won (SR-28) */
  if(ORI){var used={},ind=false,caps=false,storm=false,agr=false,ships=false,cont=false,none=false,held={};
    OC.forEach(function(c){var R=c.raw;if(R.ahead)return;if(R.kind==='storm'){storm=true;return}if(R.kind==='aground'){agr=true;return}if(R.won_by&&R.won_by!=='indecisive')used[R.won_by]=1;if(R.won_by==='indecisive')ind=true;if(R.kind==='capture')caps=true;if(R.ships)ships=true});
    OPL.forEach(function(p){p.ctl.forEach(function(h){if(h.by==='contested')cont=true;else if(h.by==='none')none=true;else held[h.by]=1})});
    if(Object.keys(used).length||ind||caps||storm||agr){head('Battles');
      raw.sides.forEach(function(sd){if(!used[sd.code])return;var o=oSide(sd.code),a=sideAdj(sd.code);row(sv(oShape(o.shape,6.5,o.col,o.col,1)+oSwords(6.5,o.shape==='triangle'?1.4:0)),a?esc(a)+' victory':'Won by a people acting for itself')});
      if(ind) row(sv(oShape('diamond',6,'var(--m-grey)','var(--m-grey)',1)),'Indecisive');
      if(caps) row(sv('<path d="M-2 8V-9" stroke="'+ink+'" stroke-width="1.4"/><path d="M-2 -9L8 -5L-2 -1Z" fill="var(--muted)"/>'),'A post taken, no fight');
      if(ships) row(sv('<g transform="translate(0 2) scale(1.15)">'+oShip(ink)+'</g>'),'Beside a battle: a fleet fought there');
      if(storm) row(sv(oStorm(6.5),'-10 -8 20 22'),'Ships lost in a storm');
      if(agr) row(sv(oAground(6.5),'-10 -10 20 20'),'Ships aground, got off')}
    if(Object.keys(held).length||cont||none){head('Towns');
      raw.sides.forEach(function(sd){if(!held[sd.code])return;var o=oSide(sd.code);row(sv(oShape(o.shape,4.4,o.col,'var(--u-halo)',1.2)),'Town held by '+esc(sd.short))});
      if(cont) row(sv(oShape('diamond',4.6,'var(--surface)','var(--m-grey)',1.6)),'Contested');
      if(none) row(sv(oShape('diamond',4.6,'var(--m-grey)','var(--m-grey)',1)),'Razed or left');
      if(KEYW&&O_FL&&O_FL.sides&&Object.keys(O_FL.sides).length)raw.sides.forEach(function(sd){var fk=O_FL.sides[sd.code];if(fk)row(sv('<g transform="translate(-3 8)">'+oFlag(fk,0.85,1)+'</g>','-10 -12 20 22'),'Flag: held by '+esc(sd.short)+' at the end')});
      else if(O_FL) row(sv('<g transform="translate(-3 8)">'+oFlag('pennant-red',0.85,1)+'</g>','-10 -12 20 22'),'Pennant: who holds it at the end')}}
  /* forces: the simpler NATO set (Morgan, 9 Dec: side frame, type glyph, size mark) and the pictures that are not NATO symbols */
  if(B.tracks.length){head('Forces');
    raw.sides.forEach(function(sd){if(!sides[sd.code])return;var o=oSide(sd.code),a=sideAdj(sd.code);row(sv(frame(o.col,'var(--m-'+String((SIDES[sd.code]||{}).colour||'blue').toLowerCase()+'-fill)')),(a?esc(a):'Independent')+' force')});
    if(KEYC&&byNation)raw.sides.forEach(function(sd){if(!sides[sd.code])return;var ns=[];land.forEach(function(tr){var n=NAT[tr.nation];if(tr.side===sd.code&&n&&n.colour&&ns.indexOf(n)<0)ns.push(n)});
      if(ns.length>1)ns.forEach(function(n){row(sv(frame('var(--n-'+n.code+')','var(--m-'+String((SIDES[sd.code]||{}).colour||'blue').toLowerCase()+'-fill)')),esc(n.short||n.name))})});   // D-114, an extra for a war whose side is drawn in its nations' colours
    if(br.inf) row(sv(frame(ink,null,X)),KEYW?'Infantry':'Foot (light troops too)');
    if(br.mil) row('<svg width="22" height="18" viewBox="-14.2 -11 28.4 22" aria-hidden="true"><rect x="-13.5" y="-6" width="27" height="12" fill="var(--surface)" stroke="'+ink+'" stroke-width="1.4"/><text text-anchor="middle" y="2.5" font-size="7.2" font-weight="700" fill="'+ink+'">Militia</text></svg>','Militia: no size mark unless one is known');   // Fix 13
    if(br.cav) row(sv(frame(ink,null,DG)),KEYW?'Cavalry':'Horse');
    if(br.drg) row('<svg width="26" height="18" viewBox="-17 -11 34 22" aria-hidden="true"><rect x="-16.2" y="-6" width="32.4" height="12" fill="var(--surface)" stroke="'+ink+'" stroke-width="1.4"/><path d="M-16.2 6L16.2 -6" stroke="'+ink+'" stroke-width="1.1"/><text text-anchor="middle" y="2.5" font-size="7.2" font-weight="700" fill="'+ink+'" stroke="var(--surface)" stroke-width="1.1" paint-order="stroke">Dragoon</text></svg>','Dragoons: horse the sources call dragoons');   // D-452
    if(KEYC&&br.art) row(sv(frame(ink,null,'<circle r="2.6" fill="'+ink+'"/>')),'Artillery');   // D-114: what a battle followed by the clock draws and the Punic pages do not
    if(KEYC&&land.some(function(tr){return tr.ech==='headquarters'})) row(sv('<path d="M-8 -5V9" stroke="'+ink+'" stroke-width="1.4"/>'+frame(ink,null,'<text text-anchor="middle" y="2.4" font-size="6.4" font-weight="700" fill="'+ink+'">HQ</text>')),'Headquarters');
    if(ech&&KEYW);   // the size marks have a group of their own, below (Morgan, 24 Dec 2026)   // Fix 13 (16 Dec 2026, Morgan's hierarchy for the Revolutionary War maps)
    else if(ech) row(sv(frame(ink,null,'','','XX'),'-10 -13 20 20'),'Size by rank: XXXX the army, XX a main body, X a wing, • a detachment');
    if(low) row(sv(frame(ink,null,'','2.4 2')),'Dashed: place inferred or uncertain (? after the name)');
    if(P.levels&&!ORI&&PHS) row(sv(frame(ink,null,X,'','XXXX'),'-10 -13 20 20'),'Several bodies drawn as one: zoom in to part them');
    if(KEYC&&(LVL||(P.groups||[]).length||(P.fold&&P.fold.label))) row(sv(frame(ink,null,X,'','XX'),'-10 -13 20 20'),'Several units drawn as the unit above them: zoom in to part them');
    if(KEYC&&EVH_OK&&EVDIM<1) row('<svg width="18" height="18" viewBox="-10 -10 20 20" aria-hidden="true" opacity="'+Math.max(0.35,EVDIM*0.6)+'">'+frame(ink,null,X)+'</svg>','Faded: not in the event being told');
    if(KEYC&&!GALLEY&&B.tracks.some(function(tr){return tr.branch==='nav'&&tr.k.some(function(k){return k.port})})) row(sv('<path d="M-8 6L5 -3" stroke="'+ink+'" stroke-width="1"/><circle cx="-8" cy="6" r="2.2" fill="'+ink+'"/><path d="M1 -4H9L7.6 -1H2.4Z" fill="'+ink+'"/>'),'Line from a ship to the place it stands off');
    if(KEYC&&!GALLEY&&B.tracks.some(function(tr){return tr.branch==='nav'})) row(sv('<path d="M-9 1H9L6.5 6H-6.5ZM-4 1V-2.5H3.5V1ZM-1.3 -2.5V-6.5H1.3V-2.5Z" fill="'+ink+'" stroke="var(--u-halo)" stroke-width=".8"/>'),'Ships');
    if(TUSKS&&B.tracks.some(function(tr){return tr.branch==='ele'})) row(sv('<g transform="scale(0.62)"><path d="'+TUSKER+'" fill="'+ink+'"/></g>'),'War elephants');
    if(GALLEY&&B.tracks.some(function(tr){return tr.branch==='nav'})) row(sv('<path d="'+galleyPath(5.5,5)+'" fill="'+ink+'" stroke="var(--u-halo)" stroke-width="1"/>','-10 -8 20 16'),'War galleys');
    if(ORI&&GALLEY&&B.tracks.some(function(tr){return tr.branch!=='nav'&&tr.k.some(function(k){return k.vb==='voyage'})})) row(sv('<g transform="translate(0 3) scale(1.1)">'+oShip(ink)+'</g>','-10 -10 20 18'),'Armies aboard ship')}
  if(B.tracks.length&&ech&&KEYW){head('Unit sizes');grp+=rankList(land)}
  /* lines */
  var vb={},ret=false,from=false;B.tracks.forEach(function(tr){if(tr.origin&&tr.origin.kind==='edge'&&tr.origin.at)from=true;tr.k.forEach(function(k,i){if(k.ret)ret=true;if(i&&k.via&&k.via.length>1)vb[k.vb==='voyage'?(P.routes&&P.routes.voyage_dots?'v':'d'):k.vb==='straight'?'d':'r']=1})});
  var lines=!ORI&&B.tracks.some(function(tr){return tr.k.some(function(k){return k.g&&k.g.length>1})}),loose=!ORI&&B.tracks.some(function(tr){return tr.loose});
  head('Lines');
  if(lines&&KEYC){row(sv(ln('')),'A unit\u2019s line, where it stands');row(sv(ln('4 3')),'Dashed: on the move, or after its last record')}
  else if(lines){row(sv(ln('')),'A body in its place this phase');row(sv(ln('4 3')),'A body on the move, or after its last record')}
  if(loose) row(sv(ln('0.5 4.5',3,1)),'Strung out, in no order');
  if(TRL&&vb.r) row(sv(ln('',2.6)),'Route taken, by the ground or a road');
  if(TRL&&vb.d) row(sv(ln('4.5 3.5',2.6)),'Route taken, straight: no road on record');
  if(TRL&&vb.v) row(sv(ln('0.1 4.6',2.6,1)),'Voyage by sea');
  if(arrowsAny()) row(sv('<path d="M-9 0H3" stroke="'+ink+'" stroke-width="2.4" stroke-dasharray="4 3"/><path d="M9 0L2 -4.5L2 4.5Z" fill="'+ink+'"/>'),'Where it goes next: dashed until it sets off');
  if(ret) row(sv('<path d="M-9 0H4" stroke="'+ink+'" stroke-width="2" stroke-dasharray="3.5 2.5"/><path d="M9 0L3 -4L3 4Z" fill="'+ink+'"/>'),'Retreat');
  if(KEYC&&AF) row(sv('<path d="M-9 0H3" stroke="'+ink+'" stroke-width="2.6" stroke-dasharray="5 3.5" stroke-linecap="round"/><path d="M9 0L2 -4.5L4 0L2 4.5Z" fill="'+ink+'"/>'),'After the battle: the way each army went, with its dates');   // D-114, an extra for a page with playback.after
  if(ORI&&LC&&from) row(sv(ln('3.5 3',1.6)),'Came from (not the route)');
  var fl2={};if(KEYC)B.tracks.forEach(function(tr){if(!tr.loose&&tr.k.some(function(k){return k.g&&k.g.length>1}))fl2[tr.side]=1});   // D-114: named only where two sides have lines to draw it between
  if(FLOT&&(!KEYC||Object.keys(fl2).length>1)) row(sv(flotPic(KEYC?Object.keys(fl2):null)),'Front line (FLOT), worked out midway between the lines');
  /* other */
  var dag=OC.some(function(c){return c.raw.disputed})||(raw.alternatives||[]).length>0;
  if(dag||LC){head('Other');
    if(dag) row('<span class="okd">†</span>','Sources disagree: the pane gives each reading');
    if(LC) row(sv('<rect x="-8" y="-7" width="13" height="10" rx="1.5" fill="var(--surface)" stroke="'+ink+'" stroke-width="1.1"/><path d="M-6 -4H2M-6 -1.5H3M-6 1H0" stroke="'+ink+'" stroke-width=".9"/><path d="M5 3L9 8" stroke="'+ink+'" stroke-width="1"/>'),'Box: what happens there, and its sources')}
  if(grp)G.push(grp);
  /* each group folds (N-1: the whole key open at once stood over the action in the corner, as at Utica on pw2-africa): one group open at
     first, the battles on a chapter map and the lines on a battle; the others open with a tap, remembered for the visit only */
  var out='',open=false,first=null,want=ORI?'Battles':'Lines';G.forEach(function(x){var m=/^<b class="okh">([^<]*)<\/b>$/.exec(x);if(m&&first==null)first=m[1];});
  if(!G.some(function(x){return x==='<b class="okh">'+want+'</b>'}))want=first;
  G.forEach(function(x){var m=/^<b class="okh">([^<]*)<\/b>$/.exec(x);if(m){if(open)out+='</div></details>';var on=KEY_OPEN[m[1]]!=null?KEY_OPEN[m[1]]:m[1]===want;out+='<details class="okx" data-g="'+esc(m[1])+'"'+(on?' open':'')+'><summary class="okh">'+m[1]+'</summary><div class="okg">';open=true}else out+=x});if(open)out+='</div></details>';
  return '<button class="okb" id="okb" aria-expanded="true">Key</button><div class="okl">'+out+'</div>'}
/* The front line (FLOT; N-1, 9 Dec 2026, Morgan: "A forward line of troops (FLOT)"; his answer: worked out, not drawn by hand). On a battle
   on the phase clock, where two sides' lines face each other within flot.gap_m metres, a line is drawn midway between the edges that face:
   the two sides' lines are cut into strips across the way from one army to the other; in each strip the nearer edge of each side is taken
   and the middle point kept; runs of three strips or more are drawn, smoothed. It comes from the drawn positions (most of them inferred),
   not from a source, and the key says so. Drawn in the two sides' colours, alternating. */
var FLOT=(!ORI&&P.flot&&P.flot.on)?{gap:+(P.flot.gap_m||1200),strips:+(P.flot.strips||14)}:null,FLOT_SEEN=[];   // D-114 (24 Dec 2026): on a battle followed by the clock too, where flot.on is set (every battle that had it was on the phase clock)
function flotPic(sd){var a='var(--m-red)',b='var(--m-purple)';if(sd&&sd.length>1){a=look({side:sd[0]}).col;b=look({side:sd[1]}).col}   // D-114: on another war's page, in that page's two colours
  return '<path d="M-9 0H9" stroke="var(--u-halo)" stroke-width="5"/><path d="M-9 0H9" style="stroke:'+a+'" stroke-width="2.6" stroke-dasharray="4 4"/><path d="M-5 0H9" style="stroke:'+b+'" stroke-width="2.6" stroke-dasharray="4 4"/>'}
function flotLines(sc){var by={};sc.forEach(function(o){var s=o.s,g=s&&s.g;if(!g||g.length<2||o.hidden||o.tr.loose||/^(lost|offmap|unplaced|early)$/.test(s.kind||''))return;(by[o.tr.side]=by[o.tr.side]||[]).push(g)});
  var sd=Object.keys(by).sort(function(a,b){return by[b].length-by[a].length});if(sd.length<2)return [];var A=by[sd[0]],Bq=by[sd[1]];
  var dens=function(L){var o=[];L.forEach(function(g){for(var i=1;i<g.length;i++){var a=g[i-1],b=g[i],d=Math.hypot(b[0]-a[0],b[1]-a[1]),n=Math.max(1,Math.ceil(d/(FLOT.gap/8)));for(var j=0;j<=n;j++)o.push([a[0]+(b[0]-a[0])*j/n,a[1]+(b[1]-a[1])*j/n])}});return o};
  var pa=dens(A),pb=dens(Bq),ca=cen(pa),cb=cen(pb),ax=[cb[0]-ca[0],cb[1]-ca[1]],al=Math.hypot(ax[0],ax[1]);if(al<1)return [];ax=[ax[0]/al,ax[1]/al];var px=[-ax[1],ax[0]];
  var uv=function(p){var d=[p[0]-ca[0],p[1]-ca[1]];return [d[0]*px[0]+d[1]*px[1],d[0]*ax[0]+d[1]*ax[1]]},UA=pa.map(uv),UB=pb.map(uv);
  var lo=Math.max(Math.min.apply(null,UA.map(function(q){return q[0]})),Math.min.apply(null,UB.map(function(q){return q[0]}))),hi=Math.min(Math.max.apply(null,UA.map(function(q){return q[0]})),Math.max.apply(null,UB.map(function(q){return q[0]})));
  if(!(hi>lo))return [];var N=FLOT.strips,w=(hi-lo)/N,run=[],runs=[];
  for(var i=0;i<N;i++){var u0=lo+i*w,u1=u0+w,fa=-1e18,fb=1e18;UA.forEach(function(q){if(q[0]>=u0-w*0.25&&q[0]<=u1+w*0.25&&q[1]>fa)fa=q[1]});UB.forEach(function(q){if(q[0]>=u0-w*0.25&&q[0]<=u1+w*0.25&&q[1]<fb)fb=q[1]});
    if(fa>-1e17&&fb<1e17&&fb-fa<=FLOT.gap&&fb-fa>=-FLOT.gap/2){var u=(u0+u1)/2,v=(fa+fb)/2;run.push([ca[0]+px[0]*u+ax[0]*v,ca[1]+px[1]*u+ax[1]*v])}else{if(run.length>=3)runs.push(run);run=[]}}
  if(run.length>=3)runs.push(run);
  var ext=function(r){var n=r.length,a=r[0],b=r[1],c=r[n-1],d=r[n-2],k=0.12*(n-1);return [[a[0]+(a[0]-b[0])*k,a[1]+(a[1]-b[1])*k]].concat(r,[[c[0]+(c[0]-d[0])*k,c[1]+(c[1]-d[1])*k]])};   // a little past each flank, so its ends show beyond the lines
  return runs.map(ext).map(function(r){return r.map(function(p,i){if(!i||i===r.length-1)return p;var a=r[i-1],b=r[i+1];return [(a[0]+2*p[0]+b[0])/4,(a[1]+2*p[1]+b[1])/4]})}).map(function(r){return {sides:[sd[0],sd[1]],pts:r}})}
/* On a battle followed by the clock the lines move all the time, so the front line would come and go from one frame to the next as a strip
   passes the gap (measured on the Gettysburg trial: 19 stretches in one play-through, 15 of them under a second). There it comes in only
   once it has held for half a second, stays through a break of under 0.6 s, and fades in over 0.4 s and out over 1.2 s of the wall clock
   (D-114, 24 Dec 2026; Morgan's rule of 24 Nov 2026: no popping in and out). A pause, a jump or a link shows it at once. A battle on the
   phase clock draws it as before: its lines stand through a phase. */
var FL_ST={op:0,ts:0,since:0,gone:0,last:[]};
function flotNow(sc){var cur=flotLines(sc).filter(function(f){return plen(f.pts.map(S))>=30});if(PHS)return {lines:cur,op:1};
  var st=FL_ST,now=Date.now(),dt=st.ts?now-st.ts:1e9;st.ts=now;var jump=dt>300||!clk||!clk.playing;
  if(cur.length){st.last=cur;st.gone=0;if(!st.since)st.since=now}else{st.since=0;if(!st.gone)st.gone=now}
  if(jump){st.op=cur.length?1:0;if(!cur.length)st.last=[];if(cur.length)st.since=now-500;return {lines:st.last,op:st.op}}
  var want=cur.length?(st.op>0||now-st.since>=500):(st.op>0&&now-st.gone<600);
  st.op=want?Math.min(1,st.op+dt/400):Math.max(0,st.op-dt/1200);if(st.op<=0&&!cur.length)st.last=[];if(st.op>0&&st.op<1)mv.kick();
  return {lines:st.op>0?st.last:[],op:st.op}}
function flotSvg(sc){FLOT_SEEN=[];if(!FLOT||landing||!unitsOn)return '';var h='',FN=flotNow(sc),fop=0.9*(FN.op>=1?1:ease(FN.op));FN.lines.forEach(function(f){var pts=f.pts.map(S),d=pts.map(function(p,i){return (i?'L':'M')+f1(p[0])+' '+f1(p[1])}).join('');
    var len=plen(pts);if(len<30)return;FLOT_SEEN.push({sides:f.sides,px:Math.round(len),n:pts.length,a:pts[0].map(Math.round),b:pts[pts.length-1].map(Math.round)});
    var ca=look({side:f.sides[0]}).col,cb=look({side:f.sides[1]}).col;
    h+='<g class="flot" style="pointer-events:none" fill="none" stroke-linecap="butt" stroke-linejoin="round" opacity="'+(fop>=0.9?'.9':fop.toFixed(2))+'"><path d="'+d+'" stroke="var(--u-halo)" stroke-width="5" opacity=".7"/><path d="'+d+'" style="stroke:'+ca+'" stroke-width="2.6" stroke-dasharray="8 8"/><path d="'+d+'" style="stroke:'+cb+'" stroke-width="2.6" stroke-dasharray="8 8" stroke-dashoffset="8"/></g>'});
  return h}
function setOKey(v){okeyOn=v;tick('cKey',v);var k=$('orkey');if(k){k.classList.toggle('shut',!v);var b=$('okb');if(b)b.setAttribute('aria-expanded',v?'true':'false')}}
var BLEND=RU.blend||4,NEAR=RU.near||15,LEAD_IN=RU.lead||0.35,LINGER=RU.linger||2,PACE=RU.pace||null;
/* R-6 (4 Dec 2026, Morgan's review of Mylae, M4; Ecnomus E2): on the phase clock a unit moves into a phase's row in the first `blend` minutes
   of that phase, after the phase's box, so what moves plays under its own phase's title (rules.phase_moves "start"; the Punic Wars). Before,
   it moved in the last minutes of the phase before, so the last phase had nothing left to show. */
var PSTART=!!(PHS&&RU.phase_moves==='start');
function phaseIn(ks,i){var k=ks[i],pv=i>0?ks[i-1]:null;if(!PSTART||!pv||pv.virtual||k.t0-pv.t1>=0.01)return 0;return Math.min(BLEND,(k.t1-k.t0)/2)}   // minutes over which step i is moved into at its phase's start (0: not so)
/* Lines keep their order (R-6, 4 Dec 2026; Morgan, M2: "show the straight line, then the smooth extension of the Carthaginian line on the
   Roman flanks"; SR-57, every war, rules.unfold). Two lines with the same points in the same order blend point by point, as before. Where
   the number of points differs, or the next line runs the other way, pairing point by point folds the line (the shorter was padded with
   its last point) or flips it: instead both are spaced evenly along their length, their ends matched, and the line unfolds: its middle
   settles while its wings run out along the line drawn for the next row (a line that grows shorter draws its wings in the same way). */
function subArc(g,a,b,n){var o=[];for(var i=0;i<n;i++)o.push(WM.along(g,a+(b-a)*i/(n-1)).p);return o}
function blendG(a,b,f){
  if(!RU.unfold||!a||!b||a.length<2||b.length<2) return lerpG(a,b,f);
  var n1=a.length-1,m1=b.length-1,same=Math.hypot(a[0][0]-b[0][0],a[0][1]-b[0][1])+Math.hypot(a[n1][0]-b[m1][0],a[n1][1]-b[m1][1]),
      flip=Math.hypot(a[0][0]-b[m1][0],a[0][1]-b[m1][1])+Math.hypot(a[n1][0]-b[0][0],a[n1][1]-b[0][1]);
  if(a.length===b.length&&same<=flip) return lerpG(a,b,f);
  var La=plen(a),Lb=plen(b); if(La>Lb) return blendG(b,a,1-f);   // drawing in: the same unfolding, run backwards
  var N=25,A=resample(a,N),Bm=flip<same?b.slice().reverse():b,r=Lb>0?Math.min(1,La/Lb):1,s=r+(1-r)*f;
  return lerpG(A,subArc(Bm,0.5-s/2,0.5+s/2,N),f)}
/* march pace in metres a minute (rules.pace: one number, or one per branch). A unit moving to a step marked "march", with nothing on record
   between, leaves when the earlier record ends and moves at that pace, rather than drifting across the whole gap; it then waits there. */
function paceOf(tr){if(!PACE)return 0;if(typeof PACE==='number')return PACE;return PACE[{inf:'infantry',cav:'cavalry',drg:'cavalry',art:'artillery'}[tr.branch]]||PACE.infantry||0}
var wrap=$('mapwrap'),ov=$('ov'),panel=$('panel');
/* D-382 (Morgan, 1 Jan 2027: "Do not show historian names or references in info boxes on the maps themselves"): the text pane keeps them. The build
   gives each page WM_BOX, [[bracket, words], ...] and [[sentence, words], ...] (tools/reader_words.py); what is written over the map, in a box, a
   label or a note, is rewritten as it arrives. The pane, the buttons and the map credits are not touched. */
(function(T){if(!T||!window.MutationObserver)return;
  var P2=T.filter(function(x){return x.length}).map(function(x){var m={};x.forEach(function(p){m[p[0]]=p[1]});return [new RegExp(x.map(function(p){return p[0].replace(/[.*+?^${}()|[\]\\]/g,'\\$&')}).join('|'),'g'),m]});
  var OVER='#ov,.obub,#narr,#opb,.vwbox,.vwcard,#offnote,.toast';
  function fix(n){if(n.nodeType===3){var s=n.nodeValue;P2.forEach(function(r){s=s.replace(r[0],function(k){return r[1][k]})});if(s!==n.nodeValue)n.nodeValue=s}else for(var c=n.firstChild;c;c=c.nextSibling)fix(c)}
  new MutationObserver(function(L){L.forEach(function(r){Array.prototype.forEach.call(r.addedNodes,function(n){var e=n.nodeType===1?n:n.parentNode;if(e&&e.closest&&e.closest(OVER))fix(n)})})}).observe(wrap,{childList:true,subtree:true})})(window.WM_BOX);
var kinds={},found={},k0; for(k0 in KIND)kinds[k0]=[KIND[k0][0],(P.texts&&P.texts[k0])||KIND[k0][1]]; for(k0 in FOUND)found[k0]=(P.found&&P.found[k0])||FOUND[k0];

/* ---------- bases: the maps the reader can put under the units ---------- */
/* a base is the current map ({current:true}), one period map ({map:id}), the period map for the date on the timeline ({series:true})
   or aerial or satellite imagery from a tile service ({imagery:{tiles, credit, ...}}).
   A period map lies on plain paper (backdrop "paper") or over the current map (backdrop "current"). A map that is not to scale has a frame of its own. */
var bases=(P.bases&&P.bases.length)?P.bases:[{id:'now',label:'Current map',short:'Today',current:true}];
var series=B.mapList.filter(function(m){return m.t0!=null});
/* A reconstructed base ({recon:id}) is not a picture: the page draws it from the traced lines of one of the battle file's `reconstructions`,
   in the manner of a map of the time. It is always labelled a reconstruction: the map details (the i button) open by saying so, and every line can be
   tapped for its source, how it was read and how sure it is. It carries no banner on the map (Morgan, 22 Nov 2026). */
var RECON={};(raw.reconstructions||[]).forEach(function(r){RECON[r.id]=r});
bases.forEach(function(b){b.m=b.map?B.maps[b.map]:null;b.own=!!(b.m&&b.m.own);b.sat=!!(b.imagery&&b.imagery.tiles);b.rc=(b.recon&&RECON[b.recon])||null});
bases.forEach(function(b){var r=b.region&&b.rc?bases.filter(function(x){return x.id===b.region&&x.rc&&x.terrain&&x.terrain.extent})[0]:null;b.rg=r||null});   // a battlefield map with a regional map under it (since 27 Nov 2026): zoomed out, the region; zoomed in, the field fades in over it
var SKK=1e-5; function ownLL(p){return [p[0]*SKK,-p[1]*SKK]}   // a not-to-scale map: its pixels laid out as a small patch of pretend ground
var bm=P.bounds&&B.maps[P.bounds],EXT=bm?bm.box:B.ext;
var WORLDS={ground:{toLL:B.toLL,ext:EXT,mPerUnit:1,maxScale:Z.max||2,minFactor:Z.min_factor||0.9}};
bases.forEach(function(b){if(b.own)WORLDS['own:'+b.map]={toLL:ownLL,ext:[0,0,b.m.size[0],b.m.size[1]],mPerUnit:SKK*EARTH/360,maxScale:3,minFactor:0.9}});
bases.forEach(function(b){ if(!(b.terrain&&b.terrain.extent&&b.rc)) return; var e=b.terrain.extent,p=B.fromLL([e[0],e[1]]),q=B.fromLL([e[2],e[3]]);   // a terrain base that runs past its sheet: the reader stays inside its extent, so the screen is always full
  WORLDS['terrain:'+b.id]={toLL:B.toLL,ext:[Math.min(p[0],q[0]),Math.min(p[1],q[1]),Math.max(p[0],q[0]),Math.max(p[1],q[1])],mPerUnit:1,maxScale:Z.max||2,cover:true}});
/* The modern map: today's topographic map from a tile service. It is the current map, it shows through a period map that is turned down,
   and it lies around a period map where that ends, so the reader can zoom out past the sheet. The battle's own drawing of today's roads
   and water (the base data) is the fall-back, shown only if the service cannot be reached. */
var MOD=(function(){var m=P.modern||P.surround;return m&&m.tiles?m:null})(),modOn=null,modFail=0,modOff=false;
function topo(){return !!MOD&&!modOff}
/* Terrain shading: shadows drawn from elevation tiles, laid over today's map and under the period maps, kept out of the muting so the
   lie of the land stays plain. Every battle gets it unless its file says hillshade:false; hillshade:{exaggeration, tiles, ...} tunes it. */
var HS=(function(){if(P.hillshade===false)return null;var h={tiles:'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',encoding:'terrarium',max_zoom:15,exaggeration:0.8,
  credit:'Terrain Tiles (Mapzen, AWS Open Data)',link:'https://github.com/tilezen/joerd/blob/master/docs/attribution.md'},o=P.hillshade||{};for(var k in o)h[k]=o[k];return h})(),hsOn=true,hsVis=null,hsRc=null,hsFail=0;
/* The middle zooms of a battle over a regional map (30 Nov 2026, the Punic Wars prototype: between the whole sea and the field the regional
   relief was too coarse and the screen went plain). playback.region_relief {from_zoom}: from that zoom until the field has faded in, the
   reconstruction's own relief shading (elevation tiles, fetched only for what is on screen) is drawn over the region: a ring of finer relief
   round wherever the camera is. playback.opening_ease_gap {factor, from?, to?}: the camera eases through that band this many times faster. */
var RRL=P.region_relief||null;
function gapK(r){var G=P.opening_ease_gap;if(!G||!base.rg||!RGZ)return r;var z=mv.map.getZoom(),a=G.from!=null?+G.from:((base.rg.terrain&&base.rg.terrain.zoom)||7)+1,b=G.to!=null?+G.to:RGZ[0];return (z>a&&z<b)?Math.min(0.35,r*(+G.factor||4)):r}
/* The same shading, drawn once (23 Dec 2026): playback.shade_pictures [{file, level, box}] are pictures of it over the ground a page opens on, one for
   each level of the elevation tiles an opening view uses. While one holds all of the screen it stands in for the live shading and no tile is asked
   for; past its edge, or at another level, the live shading comes on, and the picture stays until the tiles are there. (tools/make_relief.py) */
var SHP=(P.shade_pictures||[]).map(function(q,i){return {q:q,id:'rc-shade-'+i,st:0,on:false}}),shLive=null,shAt=0,rcTop=11;   // rcTop: the deepest level the live shading reads (set with its source)
function shadeFor(){ var z=mv.map.getZoom(),lv=Math.min(rcTop,Math.round(z+1)),b=mv.map.getBounds();
  return SHP.filter(function(s){var x=s.q.box;return s.st>=0&&s.q.level===lv&&b.getWest()>=x[0]&&b.getSouth()>=x[1]&&b.getEast()<=x[2]&&b.getNorth()<=x[3]})[0]||null}
function shadeAsk(s){ s.st=1; relPic(s.q.file,function(url){ var x=s.q.box;
    mv.map.addSource(s.id,{type:'image',url:url,coordinates:[[x[0],x[3]],[x[2],x[3]],[x[2],x[1]],[x[0],x[1]]]});
    mv.layer({id:s.id,type:'raster',source:s.id,layout:{visibility:'none'},paint:{'raster-fade-duration':0,'raster-resampling':'linear'}},'rc-hill'); s.st=2; mv.kick()},
  function(){s.st=-1; mv.kick()}) }
function paintShade(onr){ if(!mv.map.getLayer('rc-hill')) return; var r=(RRL&&base.rg&&RGZ)?[+(RRL.from_zoom||8),RGZ[1]+0.5]:null,z=mv.map.getZoom(),inr=!r||(z>=r[0]&&z<r[1]),s=onr&&inr&&SHP.length?shadeFor():null,live=onr&&!s;
  if(s&&!s.st) shadeAsk(s);
  if(live!==shLive){shLive=live;shAt=Date.now();mv.show('rc-hill',live);if(live&&SHP.length)setTimeout(mv.kick,400)}
  SHP.forEach(function(q){ if(q.st!==2) return; var on=q===s||(q.on&&live&&(Date.now()-shAt<350||!mv.map.isSourceLoaded('dem-rc')));   // the last picture stays till the tiles have come
    if(on!==q.on){q.on=on;mv.show(q.id,on)}
    if(on&&r&&q.r!==r[1]){q.r=r[1];mv.map.setLayerZoomRange(q.id,r[0],r[1])} }) }
/* What arrives while the map cannot take it waits. A browser can take a page's graphics away and give them back a moment later (a phone short of memory, a
   machine under load); in between the map has no layers to add to, and what was added then would be lost for good. */
function whenMap(fn){ if(mv.map.style&&mv.map.getLayer('bg')) fn(); else setTimeout(function(){whenMap(fn)},200) }
/* a picture fetched once: its address to hand the map, or `no` if it cannot be had or this browser cannot read it */
function relPic(file,yes,no){ fetch(WM.asset(file)).then(function(r){if(!r.ok)throw new Error(r.status);return r.blob()}).then(function(b){ var u=URL.createObjectURL(b.type==='image/avif'?b:new Blob([b],{type:'image/avif'})),im=new Image();
    im.onload=function(){whenMap(function(){yes(u)})}; im.onerror=function(){URL.revokeObjectURL(u);no()}; im.src=u }).catch(no) }
function paintHill(){ if(!HS) return; var ok=hsOn&&hsFail<4,on=ok&&!base.rc&&!base.sat&&!!(modOn||base.current),onr=ok&&!!base.rc&&((!trnOf()&&!picWait())||!!(RRL&&base.rg));
  if(onr&&RRL&&base.rg&&RGZ&&mv.map.getLayer('rc-hill')){mv.map.setLayerZoomRange('rc-hill',+(RRL.from_zoom||8),RGZ[1]+0.5);var rq='rt-'+base.rg.rc.id+'-c3';if(mv.map.getLayer(rq)&&!RRL._up){RRL._up=1;mv.map.moveLayer('rc-hill',rq);SHP.forEach(function(q){if(q.st===2)mv.map.moveLayer(q.id,'rc-hill')})}}   // over the region's coarse relief, under its contours   // on a reconstructed map the relief is drawn in the map's own ink
  if(on!==hsVis||onr!==hsRc){hsVis=on;hsRc=onr;mv.show('hill',on);lastCredit=''}
  paintShade(onr) }
if(MOD){(function(){var f=(+MOD.reach||(bm?4:2))/2,cx=(EXT[0]+EXT[2])/2,cy=(EXT[1]+EXT[3])/2,hw=Math.abs(EXT[2]-EXT[0])*f,hh=Math.abs(EXT[3]-EXT[1])*f;var r=[cx-hw,cy-hh,cx+hw,cy+hh];
  B.mapList.forEach(function(m){if(m.own)return;m.images.forEach(function(im){var b=im.box;if(!b)return;b=[Math.min(b[0],b[2]),Math.min(b[1],b[3]),Math.max(b[0],b[2]),Math.max(b[1],b[3])];var mx=(b[2]-b[0])*0.3,my=(b[3]-b[1])*0.3;   // room to zoom out past every period map, so the modern map is seen around it
    r=[Math.min(r[0],b[0]-mx),Math.min(r[1],b[1]-my),Math.max(r[2],b[2]+mx),Math.max(r[3],b[3]+my)]})});
  WORLDS.ground.reach=r})()}
if(KB)(function(){var f=KB.opening.fit,a=B.fromLL([f[0],f[3]]),c=B.fromLL([f[2],f[1]]);for(var k in WORLDS){var w=WORLDS[k];if(/^own:/.test(k))continue;var r=w.reach||w.ext;   // the wide opening: room to zoom out to its window, beside the box, past the edge of the period map (as the lead-up's views, past_edge)
  w.reach=[Math.min(r[0],a[0]),Math.min(r[1],a[1]),Math.max(r[2],c[0]),Math.max(r[3],c[1])];w.cover=false;w.minFactor=0.9}})();
function inQuad(p,Q){var s=0,i,a,b,c;for(i=0;i<4;i++){a=Q[i];b=Q[(i+1)%4];c=(b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]);if(c){if(s&&(c>0)!==(s>0))return false;s=c}}return true}
/* Under a period map at full strength the modern map is asked for only while some of the screen lies beyond the picture, so nothing is fetched until the reader zooms or pans out past it. */
function paintModern(H){ if(!MOD) return; var on=false;
  if(!modOff&&!base.own&&!base.sat&&!base.rc){var m=base.series?H:base.m,Q=m&&!m.own?m.ll:null,z=mv.size();
    on=!!(base.current||base.backdrop==='current'||through()||!Q||[[0,0],[z.w,0],[z.w,z.h],[0,z.h]].some(function(q){var l=mv.map.unproject(q);return !inQuad([l.lng,l.lat],Q)}))}
  if(on!==modOn){modOn=on;mv.show('sur',on);panelKey=''} }
/* The map a battle opens on: a period map if it covers all of the opening view, otherwise the current map. `start_base` overrides. */
function startBase(){ var byId=P.start_base&&bases.filter(function(b){return b.id===P.start_base})[0]; if(byId) return byId;
  var V=raw.view,bx=(P.views&&V.presets&&V.presets[P.views[0].preset])||V.extent,dx=(bx[2]-bx[0])*0.04,dy=(bx[3]-bx[1])*0.04,C=[[bx[0]+dx,bx[1]+dy],[bx[2]-dx,bx[1]+dy],[bx[2]-dx,bx[3]-dy],[bx[0]+dx,bx[3]-dy]];
  var per=bases.filter(function(b){return b.m&&!b.own&&!b.series&&C.every(function(c){return inQuad(c,b.m.ll)})})[0];
  return per||bases.filter(function(b){return b.current})[0]||bases[0]}
function worldOf(b){return b.own?'own:'+b.map:(b.rg&&WORLDS['terrain:'+b.rg.id])?'terrain:'+b.rg.id:(WORLDS['terrain:'+b.id]?'terrain:'+b.id:'ground')}

/* ---------- state ---------- */
var base=bases[0],landing=true,t=T0,sel=null,follow=!!(P.follow||(P.camera&&P.camera.keyframes&&P.camera.keyframes.length)),names=true,unitsOn=true,foldOn=true,sNow=0.1,preset=null,goal=null,S,mv,clk;
/* Disputed ground (30 Nov 2026, the Punic Wars; Morgan, the same afternoon: "Do not draw alternate routes on the map. Reference alternate routes
   on the table. Can use small cross on map like in other instances to represent other options"). raw.alternatives comes from the Hypotheses rows
   that carry other readings. The adopted reading is the track or clash itself. The map draws no line for another reading: each other option is a
   small dagger (†, as on a disputed clash) at its key point (a site's place; a route's marked point, else its middle), named; the side pane lists
   every reading in a table, with its sources. Map options > Disputed ground turns the daggers off. They show while from/to cover the clock. */
var ALTS=raw.alternatives||[],altOn=true;try{if(localStorage.getItem('wm.'+B.id+'.alt')==='0')altOn=false}catch(_){ }
function altNow(a){return !(a.from&&t<B.time(a.from)-1e-6)&&!(a.to&&t>B.time(a.to)+1e-6)}
function altSvg(){if(!ALTS.length||!altOn||landing||base.own)return '';var h='<g class="alts" style="pointer-events:none">',z=mv.size();
  ALTS.forEach(function(a){if(!altNow(a))return;(a.readings||[]).forEach(function(r){var k=r.mark||(r.at&&r.at.length?r.at[r.at.length>>1]:null);if(!k)return;
    var q=S(B.fromLL(k));if(q[0]<-20||q[1]<-20||q[0]>z.w+20||q[1]>z.h+20)return;
    h+='<text class="altx" text-anchor="middle" x="'+f1(q[0])+'" y="'+f1(q[1]+5)+'" style="font:700 15px Georgia,serif;fill:var(--u-ink);paint-order:stroke;stroke:var(--u-halo);stroke-width:3px">†</text>';
    if(r.label)h+='<text class="lm" x="'+f1(q[0]+8)+'" y="'+f1(q[1]+4)+'" opacity=".85">'+esc(r.label)+'</text>'})});
  return h+'</g>'}
function altHtml(){if(!ALTS.length)return '';var h='<details class="evs"><summary>Disputed ground: other readings</summary>';
  ALTS.forEach(function(a){h+='<h3 style="margin:10px 0 4px">'+esc(a.question||a.id)+'</h3><table class="alt" style="width:100%;border-collapse:collapse;font-size:13px"><tr><th style="text-align:left">Reading</th><th style="text-align:left">On the map</th></tr>';
    if(a.adopted)h+='<tr><td>'+esc(a.adopted)+'</td><td>Drawn (adopted)</td></tr>';
    (a.readings||[]).forEach(function(r){h+='<tr><td>'+esc(r.label||'Another reading')+'</td><td>'+(r.mark||(r.at&&r.at.length)?'† only':'Not on the map')+'</td></tr>'});
    h+='</table>'+(a.sources&&a.sources.length&&!smallScreen()?'<p class="meta">Sources: '+a.sources.map(function(id){var x=B.sources[id];return esc(x?(x.author?x.author.split(',')[0]+', ':'')+x.title:id)}).join('; ')+'.</p>':'')});
  return h+'</details>'}
var placeNames=true,lineNames=true,narrOn=false,symbols='standard',seenFrom='',opac=1,info=false,stepI=0,wheelAcc=0;   // the Layers menu's choices, the map-details view, the time step
function gkey(){return base.own?base.map:'g'}
function geo(k,key){return key==='g'?k.g:((k.on&&k.on[key])||null)}

/* ---------- sides and nations ---------- */
var NAT={},byNation=false; (raw.nations||[]).forEach(function(n){NAT[n.name]=n;if(n.colour)byNation=true});
var SIDES={}; raw.sides.forEach(function(s){SIDES[s.code]=s});
(function(){ // a nation with a colour of its own (First Ypres has four) gets style variables made from the battle file
  var l='',d='',p=''; (raw.nations||[]).forEach(function(n){if(!n.colour)return;l+='--n-'+n.code+':'+n.colour+';';if(n.dark)d+='--n-'+n.code+':'+n.dark+';';p+='--n-'+n.code+':'+(n.paper||n.colour)+';'});
  if(!l)return; var st=document.createElement('style');
  st.textContent=':root{'+l+'}@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){'+d+'}}:root[data-theme="dark"]{'+d+'}:root[data-theme="dark"] .mapwrap:not(.paper){'+l+'}.mapwrap.paper{'+p+'}';document.head.appendChild(st)})();
function look(tr){var s=SIDES[tr.side]||{colour:'blue',short:''},n=NAT[tr.nation],c=s.colour==='red'||s.colour==='purple'||s.colour==='black'?s.colour:'blue';   // purple: Carthage (30 Nov 2026); black: a people acting for itself (2 Dec 2026, the Punic Wars; units on a black side were drawn blue before)
  return {col:(n&&n.colour)?'var(--n-'+n.code+')':'var(--m-'+c+')',fill:'var(--m-'+c+'-fill)',ui:(n&&n.colour)?'var(--n-'+n.code+')':'var(--ui-'+c+')',
          name:(n&&n.short)||s.short,group:byNation?(n?n.name:tr.side):tr.side}}

/* ---------- where is a unit at time t ---------- */
function alongP(path,f){return WM.along(path,f).p}
function prevGeo(ks,i,key){for(var j=i-1;j>=0;j--){var g=geo(ks[j],key);if(g)return g}return null}
function noPlace(k,key){return (key!=='g'&&k.g)?'offthis':'unplaced'}   // on a map of its own, a unit placed on the ground but not on that map
function placed(k){return k.method==='inferred'?'inferred':'stated'}
function move(a,b,f,key){ // from step a to step b: along the route the record gives (via) if it has one, else straight
  var V=key==='g'?b.via:(b.vo&&b.vo[key]),G=geo(b,key),ga=geo(a,key);   // a picture not to scale may carry the route in its own pixels (vo)
  if(V&&V.length>1&&G){
    if(ga){var c0=cen(ga);if(Math.hypot(c0[0]-V[0][0],c0[1]-V[0][1])>1)V=[c0].concat(V)}   // the route may begin a little way off: the unit walks to it, it does not jump
    if(f>0.92&&G.length>1){return lerpG([alongP(V,1)],G,(f-0.92)/0.08)}   // at the route's end it opens out into its line (from the end, not back along the route)
    return [alongP(V,Math.min(f/0.92,1))]; }
  return blendG(geo(a,key),geo(b,key),f)}
/* A battle followed by the clock. A unit stands at a step's place for the step's time; between two steps it moves; where one step
   ends as the next begins it shifts over the last few minutes; after its last step it stays, faded, unless the record says it left. */
function stateClock(tr,tt,key){
  var ks=tr.k,n=ks.length; if(tt<ks[0].t0) return null;
  if(tr.offmap) return (tt<=ks[n-1].t1)?{k:ks[0],g:null,kind:'offmap'}:null;
  for(var i=0;i<n;i++){
    var k=ks[i],nx=ks[i+1],end=k.t1,g=geo(k,key),gn=nx?geo(nx,key):null; if(i===n-1&&tr.hold) end=Math.max(end,tr.hold);
    if(tt>=k.t0&&tt<=end){
      if(k.virtual) return nx?{k:k,g:g,kind:'moving',from:k,hid:true}:null;   // a stand-in start: nothing is drawn until the unit sets off
      if(!g){var u=noPlace(k,key);return {k:k,g:u==='unplaced'?prevGeo(ks,i,key):null,kind:u}}
      if(k.along) return {k:k,g:[alongP(g,(tt-k.t0)/Math.max(1,k.t1-k.t0))],kind:'stated'};   // the step's line is the path the unit takes during it
      if(PSTART){var Mi=phaseIn(ks,i),pv=ks[i-1],gp=pv?geo(pv,key):null;   // R-6: it moves into this row at its phase's start
        if(Mi>0&&gp&&tt<k.t0+Mi){var fi=ease((tt-k.t0)/Mi),Vk=key==='g'?k.via:(k.vo&&k.vo[key]);
          return {k:k,from:pv,g:(Vk&&Vk.length>1&&!(gp.length>1&&g.length>1))?move(pv,k,fi,key):blendG(gp,g,fi),kind:'moving'}}   // a line to a line keeps its shape; its route is drawn beside it
        return {k:k,g:g,kind:placed(k)}}
      if(nx&&gn&&nx.t0-end<0.01&&!nx.via){var M=Math.min(BLEND,(end-k.t0)/2); if(M>0&&tt>end-M) return {k:nx,from:k,g:blendG(g,gn,(tt-(end-M))/M),kind:'moving'}}
      return {k:k,g:g,kind:placed(k)};
    }
    if(nx&&tt>end&&tt<nx.t0){
      if(g&&gn){ var ca=cen(g),cb=cen(gn),dd=Math.hypot(ca[0]-cb[0],ca[1]-cb[1]),arr=nx.t0,pc=(key==='g'&&!nx.via&&nx.march)?paceOf(tr):0;
        if(!nx.via&&dd<(key==='g'?NEAR:8)) return {k:nx,g:gn,kind:placed(nx)};   // hardly any distance: no march is drawn
        if(pc&&end+Math.max(3,dd/pc)<arr){arr=end+Math.max(3,dd/pc);if(tt>=arr)return {k:nx,from:k,g:gn,kind:'early'}}   // there at march pace, then waits
        return {k:nx,from:k,g:move(k,nx,(tt-end)/(arr-end),key),kind:'moving'}; }
      if(g) return {k:nx,g:noPlace(nx,key)==='unplaced'?g:null,kind:noPlace(nx,key)};
      return {k:k,g:null,kind:noPlace(k,key)};
    }
  }
  var last=ks[n-1],gl=geo(last,key);
  if(LC&&tr.end&&gl) return {k:last,g:gl,kind:'after'};   // R-2: stays, or leaves by its end state (lcAdjust)
  if(tr.hideAfter){ if(!tr.parent&&gl&&tt<=last.t1+LINGER) return {k:last,g:gl,kind:'after',fade:1-0.85*(tt-last.t1)/LINGER}; return null}   // taken off the map: a unit with no higher unit to slide into fades over the hold
  if(gl) return {k:last,g:gl,kind:'after'};
  var un=noPlace(last,key); return {k:last,g:un==='unplaced'?prevGeo(ks,n-1,key):null,kind:un};
}
/* A battle followed by the day. The sources give a position at nightfall, so a step runs from the evening of its first date to the evening
   of its last, and the move to the next takes the day before it. Where the record gives the route between two steps (a march of several
   days, a voyage), the move takes the whole time between them and follows the route. A unit the sources stop following stays, faded, for two days, then leaves the map. */
function ease(f){return f<0?0:f>1?1:f*f*(3-2*f)}
function resample(g,n){if(g.length===1){var o=[];for(var i=0;i<n;i++)o.push(g[0]);return o}
  var L=plen(g),out=[g[0]],seg=1,acc=0;if(L<1){for(var j=1;j<n;j++)out.push(g[0]);return out}
  for(var k=1;k<n-1;k++){var want=L*k/(n-1);
    while(seg<g.length){var d=Math.hypot(g[seg][0]-g[seg-1][0],g[seg][1]-g[seg-1][1]);if(acc+d>=want){var f=d?(want-acc)/d:0;out.push([g[seg-1][0]+(g[seg][0]-g[seg-1][0])*f,g[seg-1][1]+(g[seg][1]-g[seg-1][1])*f]);break}acc+=d;seg++}}
  out.push(g[g.length-1]);return out}
function morph(a,b,f){ if(a.length===1&&b.length===1) return [[a[0][0]+(b[0][0]-a[0][0])*f,a[0][1]+(b[0][1]-a[0][1])*f]];
  var n=9,A=resample(a,n),C=resample(b,n);
  var d1=Math.hypot(A[0][0]-C[0][0],A[0][1]-C[0][1])+Math.hypot(A[n-1][0]-C[n-1][0],A[n-1][1]-C[n-1][1]),d2=Math.hypot(A[0][0]-C[n-1][0],A[0][1]-C[n-1][1])+Math.hypot(A[n-1][0]-C[0][0],A[n-1][1]-C[0][1]);
  if(d2<d1) C.reverse(); var o=[];for(var i=0;i<n;i++)o.push([A[i][0]+(C[i][0]-A[i][0])*f,A[i][1]+(C[i][1]-A[i][1])*f]);return o}
/* An orientation's force (29 Nov 2026, Morgan: "In Oct and Nov there are still units that flash briefly"): it fades in over the day before it is
   placed, and once its last row is past it stays on the map until the stop at the end of its month (or leg), fading out with that stop's
   boxes; with no stop within 40 days, LINGER days. So a force is never on the map for less than its month's stop. */
var O_FADE=5;   // days an orientation's force takes to fade off the map when no stop comes soon after its last row (played a day at a time)
function oStayTo(k){if(k._st!=null)return k._st;var s=null;for(var i=0;i<O_RA.length;i++){var a=O_RA[i];if(a.kind!=='flags'&&a.kind!=='calm'&&a.t>=k.t1-1e-6&&a.t<=k.t1+10){s=Math.max(k.t1,a.t);break}}k._stop=s!=null;return (k._st=s!=null?s:k.t1+O_FADE)}   // a stop within 10 days: stay for it; else fade over O_FADE days
function oStopFade(){if(!oRev||!clk||!clk.playing)return 1;var e=(Date.now()-oRev.at)/1000-(oRev.kind==='year'?O_SC.grow:0),F=O_SC.fade,H=oRev.H;return e<F+H?1:Math.max(0.05,1-(e-F-H)/F)}
function stateDaily(tr,tt,key){
  var ks=tr.k,n=ks.length; if(ORI&&!tr.takes&&tt<ks[0].t0-LEAD_IN&&tt>=ks[0].t0-1.35){var g0=geo(ks[0],key);return g0?{k:ks[0],g:g0,kind:placed(ks[0]),fade:Math.max(0.05,(tt-(ks[0].t0-1.35))/1)}:null}   // fading in
  if(tt<ks[0].t0-LEAD_IN) return null;
  for(var i=0;i<n;i++){
    var k=ks[i],nx=ks[i+1],s=k._la!=null?k._la:k.t0-LEAD_IN,e=(nx&&nx._ls!=null)?Math.min(k.t1,nx._ls):k.t1,ar=nx?(nx._la!=null?nx._la:nx.t0-LEAD_IN):0,g=geo(k,key),gn=nx?geo(nx,key):null;   // an orientation's legs have their own setting-out and arrival (_ls, _la)
    if(tt>=s&&tt<=e) return {k:k,g:g,kind:!g?noPlace(k,key):k.virtual?'moving':placed(k)};   // a stand-in start (an approach not recorded) is drawn dashed
    if(nx&&tt>e&&tt<ar){
      var V=key==='g'?nx.via:(nx.vo&&nx.vo[key]);
      if(V&&V.length>1&&g&&gn){var s0=key==='g'?legStart(k,nx,V):e;if(tt<s0)return {k:k,g:g,kind:'after'};   // waiting to set out (a march at a pace)
        var fr=(tt-s0)/Math.max(0.01,ar-s0);   // the record gives the route (a march of days, a voyage): the move takes the time a march would, along it
        return {k:nx,from:k,g:(g.length===1&&gn.length===1)?[alongP(V,fr)]:morph(g,gn,fr),kind:'moving'}}
      var ms=Math.max(e,ar-1),me=ar;   // no route: the move takes a whole day, ending as the next record comes in
      if(tt<ms) return (g&&(LC||tt<=e+LINGER))?{k:k,g:g,kind:'after'}:{k:k,g:null,kind:g?'lost':noPlace(k,key)};   // LC: it stands where its row put it until it sets out (R-2)
      if(g&&gn) return {k:nx,from:k,g:morph(g,gn,ease((tt-ms)/Math.max(0.01,me-ms))),kind:'moving'};
      if(g) return {k:k,g:g,kind:'after'};
      return {k:nx,g:null,kind:noPlace(nx,key)};
    }
  }
  var last=ks[n-1],gl=geo(last,key); if(!gl) return {k:last,g:null,kind:noPlace(last,key)};
  if(tr.handed!=null)return tt<tr.handed-LEAD_IN?{k:last,g:gl,kind:placed(last)}:null;   // Fix 18: handed over to another commander's symbol (playback.symbols.split): no fading copy stays behind
  if(ORI&&O_CLOSE&&O_CLOSE.rows[last.id]&&!lcExits(tr)){var cf=oCloseF();if(cf>0)return cf>=1?{k:last,g:gl,kind:placed(last)}:{k:last,g:gl,kind:'after',fade:(LC?LC_DIM:0.8)/0.8+(1/0.8-(LC?LC_DIM:0.8)/0.8)*cf}}   // SR-64: the forces at the battle ahead come up to full strength at the closing stop
  if(ORI&&LC) return {k:last,g:gl,kind:'after',fade:lcExits(tr)?1:LC_DIM/0.8};   // R-2: it stays, faded to 70 per cent ('after' is drawn at 0.8), unless its end state takes it off (lcAdjust)
  if(ORI){var ss=oStayTo(last);if(tt<=ss+1e-6)return {k:last,g:gl,kind:'after',fade:last._stop?(Math.abs(tt-ss)<1e-6?oStopFade():1):Math.max(0.05,1-(tt-last.t1)/O_FADE)};return {k:last,g:null,kind:'lost'}}   // an orientation's force stays until its month's stop, and fades with its boxes
  return tt<=last.t1+LINGER?{k:last,g:gl,kind:'after',fade:1-0.85*(tt-last.t1)/LINGER}:{k:last,g:null,kind:'lost'};   // it fades over the hold, then leaves the map
}
/* Smooth marches on an orientation (29 Nov 2026, Morgan: "show Prevost and Moultrie movements more smoothly, not jerky"): a force's whole
   record is one line through its waypoints, and how far along it the force is at each moment is a smooth curve through the moments it
   arrives at and leaves each waypoint (monotone cubic: it never runs back, it rests where the record has it rest, and it eases into and
   out of each stop instead of starting and stopping dead). Only where a force is at one point; the record's places and times are kept. */
function smoothOf(tr){if(tr._sm!==undefined)return tr._sm;tr._sm=null;var ks=tr.k;if(ks.length<2)return null;
  var P=[],kn=[],D=0,li=RU.lead||0.35,g0=geo(ks[0],'g'),AT=[0],VY=[];if(!g0||g0.length!==1)return null;P.push(g0[0]);kn.push([ks[0].t0-li,0]);
  for(var i=0;i+1<ks.length;i++){var a=ks[i],b=ks[i+1],ga=geo(a,'g'),gb=geo(b,'g');if(!ga||!gb||ga.length!==1||gb.length!==1)return null;
    var V=(b.via&&b.via.length>1)?b.via:[ga[0],gb[0]],dep=b._ls!=null?b._ls:((b.via&&b.via.length>1)?legStart(a,b,V):Math.max(a.t1,b.t0-1-li)),arr=b._la!=null?b._la:b.t0-li;
    if(dep>kn[kn.length-1][0]+1e-6)kn.push([dep,D]);
    for(var j=1;j<V.length;j++){D+=Math.hypot(V[j][0]-V[j-1][0],V[j][1]-V[j-1][1]);P.push(V[j])}
    if(arr>kn[kn.length-1][0]+1e-6){kn.push([arr,D]);VY[kn.length-2]=b.vb==='voyage'}else kn[kn.length-1][1]=D;AT.push(D)}
  var last=ks[ks.length-1];if(last.t1>kn[kn.length-1][0]+1e-6)kn.push([last.t1,D]);if(kn.length<2)return null;
  var n=kn.length,dl=[],m=[];for(var i=0;i+1<n;i++)dl.push((kn[i+1][1]-kn[i][1])/(kn[i+1][0]-kn[i][0]));   // Fritsch-Carlson slopes
  m[0]=dl[0];m[n-1]=dl[n-2];for(var i=1;i+1<n;i++)m[i]=(dl[i-1]*dl[i]<=0)?0:(dl[i-1]+dl[i])/2;
  for(var i=0;i+1<n;i++){if(dl[i]===0){m[i]=0;m[i+1]=0;continue}var a2=m[i]/dl[i],b2=m[i+1]/dl[i],h=a2*a2+b2*b2;if(h>9){var tt=3/Math.sqrt(h);m[i]=tt*a2*dl[i];m[i+1]=tt*b2*dl[i]}}
  m[0]=0;m[n-1]=0;   // it sets out and arrives at rest
  return (tr._sm={P:P,kn:kn,m:m,at:AT,vy:VY})}
function smoothD(S,tt){var kn=S.kn,n=kn.length;if(tt<=kn[0][0])return kn[0][1];if(tt>=kn[n-1][0])return kn[n-1][1];var i=0;while(i+2<n&&tt>kn[i+1][0])i++;
  var h=kn[i+1][0]-kn[i][0],u=(tt-kn[i][0])/h,u2=u*u,u3=u2*u;return (2*u3-3*u2+1)*kn[i][1]+(u3-2*u2+u)*h*S.m[i]+(-2*u3+3*u2)*kn[i+1][1]+(u3-u2)*h*S.m[i+1]}
function smoothAt(S,tt){var d=smoothD(S,tt),L=0,P=S.P;for(var j=1;j<P.length;j++){var s=Math.hypot(P[j][0]-P[j-1][0],P[j][1]-P[j-1][1]);if(L+s>=d){var f=s?(d-L)/s:0;return [P[j-1][0]+(P[j][0]-P[j-1][0])*f,P[j-1][1]+(P[j][1]-P[j-1][1])*f]}L+=s}return P[P.length-1]}
function stateDailyS(tr,tt,key){var st=stateDaily(tr,tt,key);if(!ORI||key!=='g'||!st||!st.g||st.g.length!==1)return st;var S=smoothOf(tr);if(!S)return st;
  if(tt<S.kn[0][0]||tt>S.kn[S.kn.length-1][0])return st;return {k:st.k,from:st.from,g:[smoothAt(S,tt)],kind:st.kind,fade:st.fade}}
var stateAt0=byDay?stateDailyS:stateClock,stateAt=function(tr,tt,key){var s=stateAt0(tr,tt,key);return LC?lcAdjust(tr,tt,key,s):s};
/* ---------- R-2: end states, origins and the boxes that explain them (4 Dec 2026, the Punic Wars; SR-55) ----------
   A moment is something the map stops to say: a clash (an engagement box: who fought, the result), a retreat setting out, a force arriving
   from elsewhere, one joining another, one leaving the map (destroyed, broken in a battle, or an exit Morgan approved). Each comes on when the
   clock passes it while playing, shows a box beside its symbol for boxes.<kind>.seconds (fading in and out), and holds the clock if
   boxes.<kind>.hold; a force that leaves fades out with its box. Passed over without playing (a jump, a link), the box is not shown and a force
   that leaves is simply gone. */
/* BP-50 (11 Dec 2026; the Greene preview, Session 5b; Morgan, 10 Dec: "Do not deviate from standard symbols"): plans and hopes. A
   track's `intents` (Positions rows with `intent` plan or hope) are never steps: no force moves along them, no route line is left, and no
   check of marches sees them. While the clock is inside an intent's days, the standard arrow ahead (dashed, in its side's colour) runs from
   its force's symbol to the place the plan or hope names, with a short word at its head ("plan" or "hope"), and, where the page has the
   boxes of SR-55, a box gives its words and the letter or order they rest on. A battle file with no intents draws nothing here. */
var ITS=[],INT_SEEN=[];B.tracks.forEach(function(tr){(tr.it||[]).forEach(function(x){ITS.push({tr:tr,it:x,w0:0})})});
function intentOn(x){return !landing&&unitsOn&&!base.own&&t>=x.it.t0-1e-6&&t<=x.it.t1+1e-6}
function intentFrom(x,sc){var o=null;(sc||[]).forEach(function(q){if(q.tr===x.tr&&q.drawn&&!q.hidden&&q.s&&q.s.g)o=q});return o?cen(o.s.g):null}
function intentsSvg(sc){INT_SEEN=[];if(!ITS.length)return '';var h='',now=Date.now(),grow=false;
  ITS.forEach(function(x){delete INT_PTS[x.it.id];var vb=vwOn?vwItBeat(x):0;if(!intentOn(x)||(vwOn&&!vwTrackOk(x.tr))||vb<0){x.w0=0;return}var a=intentFrom(x,sc);if(!a)return;if(!x.w0)x.w0=now;
    var V=[a].concat(x.it.via).concat([x.it.p]),gF=vb>0?1:Math.min(1,(now-x.w0)/1200);   // a view in beats (Fix 5): a plan whose line has a number comes on whole with its beat, and its number's grow and shrink is its reveal
    if(gF<1){grow=true;V=subPath(V,Math.max(0.02,gF))}   // SR-67: drawn into place, from the force to its head (D-482: this line had run on to the comment above, so it never ran)
    var pts=V.map(S),n=pts.length,L=plen(pts);INT_PTS[x.it.id]={pts:pts,full:gF>=1};INT_SEEN.push({id:x.tr.id,intent:x.it.id,kind:x.it.kind,px:Math.round(L),grow:+gF.toFixed(2)});if(L<24)return;
    var e=WM.along(pts,1-9/L),s0=WM.along(pts,Math.min(0.4,18/L)),d='M'+f1(s0.p[0])+' '+f1(s0.p[1]),acc=0,i;
    for(i=1;i<n;i++){acc+=Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]);if(acc>18&&acc<L-9)d+='L'+f1(pts[i][0])+' '+f1(pts[i][1])}
    d+='L'+f1(e.p[0])+' '+f1(e.p[1]);
    var tip=pts[n-1],vx=tip[0]-e.p[0],vy=tip[1]-e.p[1],vl=Math.hypot(vx,vy)||1;vx/=vl;vy/=vl;
    var hd='M'+f1(tip[0])+' '+f1(tip[1])+'L'+f1(e.p[0]-vx*4-vy*6)+' '+f1(e.p[1]-vy*4+vx*6)+'L'+f1(e.p[0]-vx*4+vy*6)+' '+f1(e.p[1]-vy*4-vx*6)+'Z',col=look(x.tr).col,w=compact?2.4:3,
        word=(x.it.label?x.it.label+': ':'')+x.it.kind;
    h+='<g class="ahead intent" style="pointer-events:none" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0.8"><path d="'+d+'" stroke="var(--u-halo)" stroke-width="'+(w+3)+'"/><path d="'+hd+'" fill="var(--u-halo)" stroke="var(--u-halo)" stroke-width="4"/>'
      +'<path d="'+d+'" style="stroke:'+col+'" stroke-width="'+w+'" stroke-dasharray="7 6"/><path d="'+hd+'" style="fill:'+col+';stroke:'+col+'" stroke-width="1"/></g>'
      +(gF>=1&&!vwPlanMarks()?'<text class="lm" style="pointer-events:none;font-style:italic" x="'+f1(tip[0]+9)+'" y="'+f1(tip[1]-8)+'">'+esc(word)+'</text>':'')});
  if(grow)mv.kick();return h}
var LC_ACT=[],LC_A=[],LC_BF=0.4,LC_BO=0.5,LC_MOM=[],lcKey='',lcPl={},LC_EXIT={destroyed:'leave',leaves:'leave',merges:'merge',broken:'broken'};
function bxSec(k,d){return BXS[k]&&BXS[k].seconds!=null?+BXS[k].seconds:d}
function lcEnd(tr){return (tr.end&&tr.end.state)||'stays'}
function lcExits(tr){var s=lcEnd(tr);return !!LC_EXIT[s]||(s==='retreats'&&!!(tr.end&&tr.end.edge))}
function lcDur(m){return LC_BF+m.sec+LC_BO}
function lcOp(m){if(!m.on)return 0;var now=Date.now(),e=(now-m.on)/1000;
  if(bxN()&&m.kind!=='mark'){var fi=e<LC_BF?e/LC_BF:1;if(!m.off)return fi;var f=(now-m.off)/1000;return f<LC_BO?fi*(1-f/LC_BO):0}   // N-2: up until what it tells is over and it has been read
  return e<LC_BF?e/LC_BF:e<LC_BF+m.sec?1:e<lcDur(m)?1-(e-LC_BF-m.sec)/LC_BO:0}
/* N-2 (SR-66): a box's reading time (words at boxes.read.words_second, never under floor_seconds), whether it has had it, and the cap it puts
   on the clock: while a box is up and not yet read, the clock runs no faster than lets what it tells end as the reader finishes (Morgan:
   "Slow the clock"); a moment with no span (a clash on an orientation, an arrival, a merge, an exit) holds the clock until it is read; a
   box waiting for room holds the clock at its own start ("queue if no room"), so no box comes up after its event has begun. */
function bxWords(h){return String(h||'').replace(/<[^>]+>/g,' ').trim().split(/\s+/).filter(Boolean).length}
function bxNeed(m){if(m.need==null){var el=null;for(var i=0;i<LC_ACT.length;i++)if(LC_ACT[i]===m)el=$('lcb'+i);m.need=bxNeedOf(el?el.textContent:lcText(m,bxShortOf(mv.size().w<560)))}return m.need}
function bxNeedOf(txt){return Math.max(BXR.floor,BXM==='short'?0:bxWords(txt)/BXR.wps)}   // N-2b: Headlines: the floor alone
function bxRead(m){return !!m.on&&(Date.now()-m.on)/1000-LC_BF>=bxNeed(m)}
function bxCap(v){if(!bxN()||landing||!LC_MOM.length)return Infinity;var c=Infinity,now=Date.now();
  LC_MOM.forEach(function(m){if(!m.due||m.off||m.kind==='mark')return;if(!m.on){c=0;return}var rem=bxNeed(m)-((now-m.on)/1000-LC_BF);if(rem<=0)return;
    var left=m.b-v;c=Math.min(c,left>1e-9?left/rem:0)});return c}
function bxTick(){if(!bxN())return;var now=Date.now(),wait=LC_MOM.some(function(m){return m.due&&!m.on&&!m.off&&now-m.due>1200});   // a box fading out frees its room first
  LC_MOM.forEach(function(m){if(m.kind==='mark'||!m.due||m.off)return;
    if(!m.on){if((now-m.due)/1000>BXR.wait){m.on=now;m.forced=true}return}   // never wait for ever: after wait_seconds it comes up where it can
    if(!bxRead(m))return;if(t>=m.b-1e-6||(wait&&!m.forced))m.off=now})}   // what it tells is over (or another box waits for its room), and it has been read
function lcMom(kind,t,o){var m={kind:kind,t:Math.max(T0,Math.min(T1,t)),sec:bxSec(kind,kind==='engagement'?4:3),hold:!!(BXS[kind]&&BXS[kind].hold),on:null,id:kind+LC_MOM.length};for(var k in o)m[k]=o[k];LC_MOM.push(m);return m}
function bxLong(tr,i){var a=tr.k[i-1],b=tr.k[i],ga=geo(a,'g'),gb=geo(b,'g');if(!ga||!gb)return false;var V=b.via,ca=cen(ga),cb=cen(gb),d=(V&&V.length>1)?vlen(V):Math.hypot(ca[0]-cb[0],ca[1]-cb[1]);   // N-2: a long move (Morgan: "Over 1 phase or 100 km")
  if(d<1)return false;if(ORI)return d>=BXL.km*1000;var ph=(raw.time.phases||[]),pl=Infinity;ph.forEach(function(p){pl=Math.min(pl,B.time(p.to)-B.time(p.from))});return b.t0-a.t1>BXL.ph*pl+1e-6}
if(LC){
  if(ORI)OC.forEach(function(c){if(!c.raw.ahead)lcMom('engagement',c.t,{clash:c})});
  else if(BXS.engagement)B.events.forEach(function(e){if(e.steps&&e.steps.length)lcMom('engagement',e.t,{ev:e})});   // a battle on the phase clock: a box for each event that names its rows
  /* R-10 (4 Dec 2026, Morgan: "Show as it arrives"; the Punic Wars, a page that sets boxes.callout): on a campaign played in legs a waypoint's
     callout shows only at its leg's end, and only the latest of each force (TR-30). With boxes.callout set, each one also shows as its force
     arrives at that waypoint, for boxes.callout.seconds (3), without stopping the clock. */
  /* C-8 (6 Dec 2026, Morgan's IT1 (a) on 2c-2: "a box each" for the short visits to Spain): boxes.callout.tracks, a list of track ids, limits
     the arrival boxes to those forces; every other callout shows at its leg's end as before. Without it, every force's callout shows. */
  var BCT=BXS.callout&&BXS.callout.tracks;
  if(ORI&&LEGS.length&&BXS.callout)B.tracks.forEach(function(tr){if(BCT&&BCT.indexOf(tr.id)<0)return;tr.k.forEach(function(k){if(k.co&&k.t0>T0+1e-6)lcMom('callout',k.t0,{tr:tr,k:k})})});
  /* N-2 (SR-66; Morgan: "Any long movement, in distance or in time, gets a box"): a move over boxes.long.km on the ground (an orientation) or
     longer than boxes.long.phases phases (a battle) shows its own words (its callout, else its row's activity) from setting out to arriving */
  if(BXL)B.tracks.forEach(function(tr){tr.k.forEach(function(k,i){if(!i||k.ret||!bxLong(tr,i)||!(k.co||(!ORI&&k.act)))return;if(LC_MOM.some(function(m){return m.k===k&&m.kind==='callout'}))return;lcMom('callout',k.t0,{tr:tr,k:k,long:true})})});
  /* R-11 (5 Dec 2026, Morgan on the Aegates: "show a dagger for 3 seconds" where the ships reach the find ground; the Punic Wars, a page that sets
     playback.marks): a small dagger (†) with a short name at a place, on for `seconds` (3) of play when the clock passes `at`, fading in and out
     like a box. No box, no ring, and it never holds the clock; what it stands for is explained in the pane. */
  (P.marks||[]).forEach(function(k){if(k&&k.center&&k.at!=null)lcMom('mark',B.time(k.at),{mk:k,sec:k.seconds!=null?+k.seconds:3})});
  ITS.forEach(function(x){if(x.it.co)lcMom('intent',x.it.t0,{tr:x.tr,itn:x.it})});   // BP-50: a plan's or a hope's own words, up for as long as its arrow is
  B.tracks.forEach(function(tr){var ks=tr.k,n=ks.length,last=ks[n-1],og=tr.origin;
    if(lcExits(tr))tr._xm=lcMom(LC_EXIT[lcEnd(tr)]||'leave',Math.min(last.t1,T1-0.02),{tr:tr});
    for(var i=1;i<n;i++)if(ks[i].ret){var V=ks[i].via;lcMom('retreat',(ORI&&V&&V.length>1)?legStart(ks[i-1],ks[i],V):ks[i-1].t1,{tr:tr,k:ks[i],last:i===n-1})}
    var hand=og&&og.kind==='continues'&&og.track&&(function(){var T=B.track(og.track);return T&&T.end&&T.end.state==='merges'&&T.end.into===tr.id})();   // C-4 (6 Dec 2026): a command handed over (the force before merges into this one, and this one continues from it) gets one box, the merge's
    if(og&&og.kind&&og.kind!=='start'&&ks[0].t0>T0+1e-6&&!hand)tr._om=lcMom('origin',ks[0].t0,{tr:tr})});
  if(BXR)LC_MOM.forEach(function(m){var sp=bxSpan(m);m.a=sp[0];m.b=sp[1];if(m.kind!=='mark')m.t=Math.max(T0,Math.min(T1,m.a))});   // a box comes up when what it tells begins
  LC_MOM.sort(function(a,b){return a.t-b.t})}
/* the clock passed from a to b: moments in between come on (only while playing); going back clears them.
   C-9 (6 Dec 2026, Cannae's camp guard, "Captured"): the clock stops itself (playing false) in the same frame that takes it to the end, so a
   force's exit at the very end (its moment is T1-0.02) was passed while not playing and its box never showed. The frame that ends play
   (it starts where the last playing frame stopped and reaches T1) counts as playing; a jump or a drag to the end still does not. */
var LC_PLAYED=null;
function lcCross(a,b){var pl=clk&&clk.playing,ended=!pl&&LC_PLAYED!=null&&Math.abs(a-LC_PLAYED)<1e-9&&b>=T1-1e-9;LC_PLAYED=pl?b:null;if(!LC_MOM.length)return;var now=Date.now();pl=pl||ended;
  LC_MOM.forEach(function(m){if(m.t>b+1e-6){m.on=null;m.due=null;m.off=null;m.forced=false;delete lcPl[m.id];if(m.k)m.k._bxShown=false;return}   // not reached (or gone back before it): it can come on again
    if(!pl||b<a-1e-9||m.on||m.due||m.t<a-1e-9)return;   // only while playing forward, once, and only if the clock passed it now
    if(bxN()&&m.kind!=='mark'){m.due=now;return}   // N-2: due; it comes up once it has room (lcSvg)
    m.on=now;if(m.hold&&!bxOff())holdUntil=Math.max(holdUntil,now+lcDur(m)*1000)})}
/* a force that leaves fades with its box; one that merges slides into the other force first; one that comes out of another, or in from the
   edge, slides from there to its first place while its box shows */
function lcAdjust(tr,tt,key,s){if(!s||!s.g)return s;var ks=tr.k,last=ks[ks.length-1],m=tr._xm;
  if(m&&tt>last.t1+1e-6){if(!m.on)return (tt<=m.t+1e-6||(bxN()&&m.due&&!m.off))?s:null;var e=(Date.now()-m.on)/1000,op,g=s.g;
    if(bxN()){op=m.off?lcOp(m):1;if(m.off&&op<=0)return null}else{if(e>=lcDur(m))return null;op=e<LC_BF+m.sec?1:1-(e-LC_BF-m.sec)/LC_BO}
    if(key==='g'&&lcEnd(tr)==='merges'&&tr.end.into){var T=B.track(tr.end.into),st=T&&stateAt0(T,tt,key);if(st&&st.g)g=lerpG(g,[cen(st.g)],ease(Math.min(1,e/Math.min(2.5,LC_BF+(bxN()?bxNeed(m):m.sec)))))}
    return {k:s.k,from:s.from,g:g,kind:s.kind,fade:(s.fade==null?1:s.fade)*op}}
  m=tr._om;if(key==='g'&&m&&m.on&&tr.origin&&(tr.origin.kind==='continues'||tr.origin.kind==='edge')&&tt<=ks[0].t1+1e-6){var e2=(Date.now()-m.on)/1000,f=Math.min(1,e2/2.5);
    if(f<1){var src=null;if(tr.origin.kind==='edge'&&tr.origin.at)src=B.fromLL(tr.origin.at);else{var T2=B.track(tr.origin.track),s2=T2&&stateAt0(T2,tt,key);if(s2&&s2.g)src=cen(s2.g)}
      if(src)return {k:s.k,from:s.from,g:lerpG([src],s.g,ease(f)),kind:s.kind,fade:s.fade}}}
  return s}
function lcWho(m){if(m.clash){var R=m.clash.raw,ids=(OEVR[R.event]||{}).steps||[],tk={};B.tracks.forEach(function(tr){tr.k.forEach(function(k){if(ids.indexOf(k.id)>=0)tk[tr.id]=tr})});return Object.keys(tk).map(function(i){return tk[i]})}
  if(m.ev){var tk2={};B.tracks.forEach(function(tr){tr.k.forEach(function(k){if(m.ev.steps.indexOf(k.id)>=0)tk2[tr.id]=tr})});return Object.keys(tk2).map(function(i){return tk2[i]})}return m.tr?[m.tr]:[]}
function lcText(m,short){var tr=m.tr,en=(tr&&tr.end)||{},og=(tr&&tr.origin)||{},lk=tr?look(tr):null,last=tr?tr.k[tr.k.length-1]:null,head='',line='';
  if(m.kind==='engagement'){if(m.clash)return oBubText(m.clash,short);var e=m.ev,ph=(raw.time.phases||[]),pi=0;ph.forEach(function(p,i){if(B.time(p.from)<=e.t+1e-6)pi=i});
    var who=lcWho(m).map(function(x){return x.name});
    return '<div class="obd">'+(ph.length?'Phase '+(ph[pi].n||pi+1):'')+'</div><div class="obn"><b>'+esc(e.full||e.name)+'</b></div>'+(short?'':'<div class="obr">'+esc(e.text||who.join(', '))+'</div>')}
  if(m.kind==='callout'&&!ORI){var ph2=(raw.time.phases||[]),pj=0;ph2.forEach(function(p,i){if(B.time(p.from)<=m.a+1e-6)pj=i});   // N-2: a long move in a battle, in its row's own words
    return '<div class="obd">'+(ph2.length?'Phase '+(ph2[pj].n||pj+1):'')+'</div><div class="obn"><b style="color:'+look(m.tr).ui+'">'+esc(m.tr.name)+'</b></div>'+(short?'':'<div class="obr">'+esc(m.k.co||m.k.act)+'</div>')}
  if(m.kind==='callout')return oBubText({unit:{tr:m.tr,k:m.k}},short);   // R-10: a move's own sentence, as at a leg's end
  if(m.kind==='intent')return '<div class="obd">'+(m.itn.kind==='hope'?'A hope, not a move':'A plan, not a move')+'</div><div class="obn"><b style="color:'+lk.ui+'">'+esc(m.itn.label||tr.name)+'</b></div>'+(short?'':'<div class="obr">'+esc(m.itn.co)+'</div>'+(m.itn.basis?'<div class="obd" style="font-weight:400">'+esc(m.itn.basis)+'</div>':''));   // BP-50
  if(m.kind==='retreat'){head='Retreats';line=(m.last&&en.text)||m.k.co||'Falls back.'}
  else if(m.kind==='origin'){head=og.kind==='continues'?'Sent off':og.kind==='edge'?'Comes in':og.kind==='raised'?'Raised':'Arrives';line=og.text||'Where this force came from is not recorded.'}
  else if(m.kind==='merge'){var T=B.track(en.into);head='Joins '+(T?T.name:'another force');line=en.text||''}
  else if(m.kind==='broken'){head='Leaves the field';line=en.text||(last&&last.act)||''}
  else{var xc=lcEnd(tr)==='destroyed'?(raw.clashes||[]).filter(function(x){return x.id===en.event||x.event===en.event})[0]:null;   // F-1 (6 Dec 2026, Punic Wars: the lifecycle is on there only): a force taken rather than sunk or killed, where its clash row names what was captured
    head=lcEnd(tr)==='destroyed'?(xc&&xc.captured?'Captured':'Destroyed'):'Leaves the map';line=en.text||(function(){var c=OC.filter(function(x){return x.raw.event===en.event||x.id===en.event})[0];return c?(c.raw.result||''):''})()}
  return '<div class="obd">'+esc(head)+'</div><div class="obn"><b style="color:'+lk.ui+'">'+esc(tr.name)+'</b></div>'+(short||!line?'':'<div class="obr">'+esc(line)+'</div>')}
function lcAnchor(m,L){var key='g',pts=[];if(m.clash)return S(m.clash.p);
  if(m.itn){var u0=null;L.forEach(function(x){if(x.o&&x.o.tr===m.tr&&!x.noSym)u0=x});var hq=S(m.itn.p);return u0?[u0.x+(hq[0]-u0.x)*0.55,u0.y+(hq[1]-u0.y)*0.55]:hq}   // BP-50: beside its arrow
  lcWho(m).forEach(function(tr){var u=null;L.forEach(function(x){if(x.o&&x.o.tr===tr)u=x});if(u&&!u.noSym)pts.push([u.x,u.y]);else{var st=stateAt0(tr,t,key);if(st&&st.g)pts.push(S(cen(st.g)))}});
  if(!pts.length)return null;return [pts.reduce(function(a,p){return a+p[0]},0)/pts.length,pts.reduce(function(a,p){return a+p[1]},0)/pts.length]}
/* SR-59 (C-2, 5 Dec 2026; Morgan, ME5: "Hasdrubal falls" should sit on the Carthaginian side): a box about one side is set on that side's side
   of the line between the two sides' forces near it. The side: a force's own box (retreat, leaves, broken, joins, arrives, its callout) is its
   side's; a phase's box is the side of the rows it names when they are all one side's, else the event's box_side if set; a clash's box is about
   both. Where no force of the other side is near (within 420 px), or none of its own, the box is placed as before. Only where boxes.side is on. */
function bxSideOf(m){if(!BXS.side)return null;if(m.clash)return null;
  if(m.ev){var s={};lcWho(m).forEach(function(tr){s[tr.side]=1});var k=Object.keys(s);return k.length===1?k[0]:(m.ev.side||null)}
  return m.tr?m.tr.side:null}
function bxHalf(m,at,L){var sd=bxSideOf(m);if(!sd||!at)return null;var z=mv.size(),A=[0,0,0],F=[0,0,0];
  (L||[]).forEach(function(u){if(u.noSym||!u.o||!u.o.tr)return;if(u.x<0||u.y<0||u.x>z.w||u.y>z.h)return;if(Math.hypot(u.x-at[0],u.y-at[1])>420)return;
    var q=u.o.tr.side===sd?A:F;q[0]+=u.x;q[1]+=u.y;q[2]++});
  if(!A[2]||!F[2])return null;var a=[A[0]/A[2],A[1]/A[2]],f=[F[0]/F[2],F[1]/F[2]],v=[a[0]-f[0],a[1]-f[1]],mid=[(a[0]+f[0])/2,(a[1]+f[1])/2],n=Math.hypot(v[0],v[1])||1;
  return function(R){var c=[(R[0]+R[2])/2,(R[1]+R[3])/2],d=((c[0]-mid[0])*v[0]+(c[1]-mid[1])*v[1])/n;return d<0?4e6+(-d)*2000:0}}   // on the wrong side: dearer the further over
/* N-2 (9 Dec 2026): the clock span of what a box tells. A phase's event in a battle: from its moment to the next event's moment in the same
   phase, else the phase's end. A clash on an orientation: from its moment to the end of its event's last day. A move's callout: from the
   moment its force sets out on the leg to that waypoint until it arrives. A retreat: from setting out until the force arrives. Anything else
   (an arrival, a merge, an exit) happens at one moment. */
function bxSpan(m){var a=m.t,b=m.t,i,ph=(raw.time&&raw.time.phases)||[];
  if(m.ev&&!ORI){b=T1;ph.forEach(function(p){var p0=B.time(p.from),p1=B.time(p.to);if(a>=p0-1e-6&&a<p1-1e-6)b=p1});
    B.events.forEach(function(x){if(x!==m.ev&&x.steps&&x.steps.length&&x.t>a+1e-6&&x.t<b)b=x.t});return [a,b]}
  if(m.itn)return [m.itn.t0,m.itn.t1];   // BP-50: a plan or a hope is up for the days its arrow is
  if(m.clash)return [a,a];   // an orientation's clash: its event's dates give the sources' precision (often the whole year), not how long it lasted
  if((m.kind==='callout'||m.kind==='retreat')&&m.tr&&m.k){var ks=m.tr.k;i=ks.indexOf(m.k);if(i>0){var V=m.k.via,pv=ks[i-1];
      a=(ORI&&V&&V.length>1)?legStart(pv,m.k,V):pv.t1;b=m.k.t0}return [Math.min(a,m.t),Math.max(b,m.t)]}
  return [a,b]}
/* N-2 (9 Dec 2026, SR-66): where a box may go. It keeps clear, most of all, of the other boxes (a stop's bubbles and the boxes that explain), then
   of the map's own buttons and panels, the units' symbols, the objectives (a clash's mark; a camp or field by name), the side it is not
   about (SR-59), and the movement lines (routes taken, arrows ahead, a battle's formation lines); then of names and towns; then, where no
   fleet is fighting, it goes over water (Morgan: "over water where nothing is happening on that water"); then as near its subject as it can. */
function bxOv(a,c){return Math.max(0,Math.min(a[2],c[2])-Math.max(a[0],c[0]))*Math.max(0,Math.min(a[3],c[3])-Math.max(a[1],c[1]))}
function bxFrac(a,c){var o=bxOv(a,c);if(!o)return 0;return o/Math.max(1,Math.min((a[2]-a[0])*(a[3]-a[1]),(c[2]-c[0])*(c[3]-c[1])))}
function bxEnv(L,z,me){var wr=wrap.getBoundingClientRect(),E={ui:[],box:[],sym:[],soft:[],pts:[],obj:[],name:[]},rc=function(el,m){var r=el.getBoundingClientRect();return [r.left-wr.left-m,r.top-wr.top-m,r.right-wr.left+m,r.bottom-wr.top+m]};
  ['ctl','orkey','when','scale','hint','offnote','cont','narr'].forEach(function(id){var el=$(id);if(!el||el.hidden||!el.offsetParent)return;var r=el.getBoundingClientRect();if(r.width&&r.height)E.ui.push(rc(el,6))});
  Array.prototype.forEach.call(wrap.querySelectorAll('.c-r,.bl,.optb'),function(el){var r=el.getBoundingClientRect();if(r.width&&r.height)E.ui.push(rc(el,6))});
  optRoom(6).forEach(function(r){E.ui.push(r)});
  [['obub','ob'],['lcbox','lc']].forEach(function(x){var el=$(x[0]);if(!el||x[1]===me)return;Array.prototype.forEach.call(el.children,function(c){if(+c.style.opacity>0.02)E.box.push(rc(c,4))})});
  (L||[]).forEach(function(u){if(u.noSym)return;E.sym.push([u.x-15,u.y-12,u.x+15,u.y+12]);if(u.lab)E.soft.push([u.lab[0]-2,u.lab[1]-2,u.lab[0]+u.w+2,u.lab[1]+18]);
    if(u.line&&u.pts&&(u.op==null||u.op>0.3))for(var i=1;i<u.pts.length;i++){var a=u.pts[i-1],b=u.pts[i],d=Math.hypot(b[0]-a[0],b[1]-a[1]);for(var q=0;q<=d;q+=8){var f=d?q/d:0;E.pts.push([a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f])}}});
  var town=function(q,name){if(q[0]>-40&&q[1]>-40&&q[0]<z.w+40&&q[1]<z.h+40){E.obj.push([q[0],q[1],5]);var tw=String(name).length*6.4+10;E.name.push([q[0]-tw,q[1]-16,q[0]+tw,q[1]+12])}};   // a town's mark is an objective (where a force is bound); its name a lesser cost
  B.labels.forEach(function(l){var q=S(l.p);if(l.k==='town')town(q,l.t);else if(l.k==='place'&&q[0]>0&&q[1]>0&&q[0]<z.w&&q[1]<z.h)E.obj.push([q[0],q[1],8])});
  if(ORI&&octlOn)OPL.forEach(function(p){if(vwOn&&!vwPlaceOk(p))return;town(S(p.p),p.raw.name)});   // in a page in views, only the places the view draws (Fix 7b)
  if(ORI&&ocOn&&!landing)OC.forEach(function(c){if(t<c.t-1e-6)return;var q=S(c.p);if(q[0]>-20&&q[1]>-20&&q[0]<z.w+20&&q[1]<z.h+20)E.obj.push([q[0],q[1],12])});
  var orr=ov.getBoundingClientRect(),dx=orr.left-wr.left,dy=orr.top-wr.top;
  Array.prototype.forEach.call(ov.querySelectorAll('g.trail path, g.ahead path'),function(pa){var st=(pa.getAttribute('style')||'')+(pa.getAttribute('stroke')||'');if(/halo/.test(st))return;
    var g=pa.parentNode,op=+((g&&g.getAttribute&&g.getAttribute('opacity'))||1)*+(pa.getAttribute('opacity')||1);if(op<0.15)return;var n=0;try{n=pa.getTotalLength()}catch(e){return}
    for(var q=0;q<=n;q+=8){var pt=pa.getPointAtLength(q);E.pts.push([pt.x+dx,pt.y+dy])}});
  return E}
function bxScore(R,E,z){var s=0;if(R[0]<4||R[1]<4||R[2]>z.w-4||R[3]>z.h-4)s+=1e10;
  E.box.forEach(function(a){var o=bxOv(R,a);if(o>0)s+=1e8+o*1e3});
  E.ui.forEach(function(a){var o=bxOv(R,a);if(o>0)s+=5e7+o*1e3});
  E.sym.forEach(function(a){var o=bxOv(R,a);if(o>0)s+=2e7+o*2e3});
  E.obj.forEach(function(o){if(o[0]>R[0]-o[2]&&o[0]<R[2]+o[2]&&o[1]>R[1]-o[2]&&o[1]<R[3]+o[2])s+=5e6});
  var n=0;E.pts.forEach(function(p){if(p[0]>R[0]&&p[0]<R[2]&&p[1]>R[1]&&p[1]<R[3])n++});s+=n*1.5e5;
  E.soft.forEach(function(a){s+=bxOv(R,a)*4});(E.name||[]).forEach(function(a){s+=bxOv(R,a)*40});return s}
function bxSeaL(){return (mv.map.getStyle().layers||[]).filter(function(x){return /-sea$/.test(x.id)&&mv.map.getLayoutProperty(x.id,'visibility')!=='none'}).map(function(x){return x.id})}
function bxLand(R,seaL){if(!seaL.length)return 0;var n=0;[0.08,0.5,0.92].forEach(function(fx){[0.1,0.5,0.9].forEach(function(fy){var p=[R[0]+(R[2]-R[0])*fx,R[1]+(R[3]-R[1])*fy];if(!mv.map.queryRenderedFeatures(p,{layers:seaL}).length)n++})});return n}
function bxWet(m){return lcWho(m).some(function(tr){return tr.branch==='nav'})&&(m.kind==='engagement')?0:1}   // a fight at sea: the water is busy, so no pull to it
var BX_DIRS=[[1,-1],[1,1],[-1,-1],[-1,1],[1,0],[-1,0],[0,-1],[0,1]];
function bxPlace(w,hh,at,r,E,z,hs,wet,seaL){var C=[];
  [1,1.7,2.6,3.8,5.2,7,9].forEach(function(k){BX_DIRS.forEach(function(d){var gap=r+12*k+(k>1?30*(k-1):0),x=at[0]+d[0]*gap+(d[0]>0?0:d[0]<0?-w:-w/2),y=at[1]+d[1]*gap+(d[1]>0?0:d[1]<0?-hh:-hh/2);C.push([x,y,x+w,y+hh])})});
  for(var y=10;y+hh<z.h-8;y+=48)for(var x=10;x+w<z.w-8;x+=56)C.push([x,y,x+w,y+hh]);
  var own=[at[0]-r-2,at[1]-r-2,at[0]+r+2,at[1]+r+2];
  var sc=C.map(function(R){var gx=Math.max(R[0]-at[0],0,at[0]-R[2]),gy=Math.max(R[1]-at[1],0,at[1]-R[3]),g=Math.hypot(gx,gy);
    return {R:R,s:bxScore(R,E,z)+(bxOv(R,own)>0?2e7:0)+g*2+Math.max(0,g-220)*25+(hs?hs(R):0)}});
  sc.sort(function(a,b){return a.s-b.s});
  if(wet&&seaL.length){sc.slice(0,30).forEach(function(c){c.s+=bxLand(c.R,seaL)*900});sc.sort(function(a,b){return a.s-b.s})}
  var best=sc[0];best.hit=E.box.some(function(a){return bxFrac(best.R,a)>0.05});return best}
function lcSvg(L){if(!LC_MOM.length)return '';var box=$('lcbox');
  if(!box){box=document.createElement('div');box.id='lcbox';box.className='obub';box.setAttribute('aria-hidden','true');wrap.insertBefore(box,$('ov').nextSibling)}
  bxTick();
  var act=landing?[]:LC_MOM.filter(function(m){return m.kind!=='mark'&&(bxOff()?false:bxN()?(m.due&&(!m.off||lcOp(m)>0)):(m.on&&lcOp(m)>0))}),z=mv.size(),narrow=z.w<560,h='',
      dg=(landing?[]:LC_MOM.filter(function(m){return m.on&&lcOp(m)>0&&m.kind==='mark'})).map(function(m){var q=S(B.fromLL(m.mk.center)),op=lcOp(m).toFixed(2);   // R-11: the daggers on now
        return '<text class="altx" text-anchor="middle" x="'+f1(q[0])+'" y="'+f1(q[1]+5)+'" opacity="'+op+'" style="font:700 15px Georgia,serif;fill:var(--u-ink);paint-order:stroke;stroke:var(--u-halo);stroke-width:3px">†</text>'+
          (m.mk.label?'<text class="lm" x="'+f1(q[0]+9)+'" y="'+f1(q[1]-14)+'" opacity="'+op+'">'+esc(m.mk.label)+'</text>':'')}).join('');
  if(dg)mv.kick();
  if(!act.length){LC_ACT=[];LC_A=[];if(box.innerHTML){box.innerHTML='';lcKey=''}return dg?'<g class="lcb" style="pointer-events:none">'+dg+'</g>':''}
  var A=act.map(function(m){return lcAnchor(m,L)});LC_ACT=act;LC_A=A;var key=act.map(function(m){return m.id+(m.on?'+':'-')}).join(';')+'|'+z.w+'x'+z.h+'|'+BXM+(bxN()&&act.some(function(m){return !m.on})?'|'+Math.floor(Date.now()/500):'');   // N-2: one waiting looks again for room twice a second
  if(key!==lcKey&&bxN()){lcKey=key;var W2=narrow?140:230;box.innerHTML=act.map(function(m,i){return '<div class="obb'+(narrow?' sm':'')+'" id="lcb'+i+'" style="width:'+W2+'px;left:-9999px;top:0;opacity:0">'+lcText(m,bxShortOf(narrow))+'</div>'}).join('');
    /* N-2 (SR-66): a box already up keeps its place beside its subject; a new one takes the best place left; one that would overlap a box
       already up waits (the clock holds at its start) until that box has been read and goes (Morgan: "Side by side; queue if no room") */
    var E=bxEnv(L,z,'lc'),seaL=bxSeaL(),now=Date.now();act.forEach(function(m,i){var o=lcPl[m.id],at=A[i];if(o&&at&&m.on)E.box.push([at[0]+o[0],at[1]+o[1],at[0]+o[0]+o[2],at[1]+o[1]+o[3]])});
    act.forEach(function(m,i){if(lcPl[m.id]&&m.on)return;var el=$('lcb'+i),at=A[i];if(!el)return;
      if(!at){if(!m.on){m.on=now;m.need=0}return}   // nothing on the screen to point at: not shown, and it holds nothing
      var best=bxPlace(el.offsetWidth,el.offsetHeight,at,18,E,z,bxHalf(m,at,L),bxWet(m),seaL);
      if(best.hit&&!m.on&&(now-m.due)/1000<BXR.wait)return;   // no room yet: it waits
      E.box.push(best.R);el.style.borderColor=m.clash?oWin(m.clash.raw).col:m.tr?look(m.tr).col:'var(--u-ink)';lcPl[m.id]=[best.R[0]-at[0],best.R[1]-at[1],best.R[2]-best.R[0],best.R[3]-best.R[1]];
      if(!m.on)m.on=now;m.need=bxNeedOf(el.textContent);if(m.kind==='callout'&&m.k)m.k._bxShown=true});
    act.forEach(function(m,i){var el=$('lcb'+i);if(el&&lcPl[m.id])el.style.borderColor=m.clash?oWin(m.clash.raw).col:m.tr?look(m.tr).col:'var(--u-ink)'})}
  else if(key!==lcKey){lcKey=key;var W=narrow?140:230;box.innerHTML=act.map(function(m,i){return '<div class="obb'+(narrow?' sm':'')+'" id="lcb'+i+'" style="width:'+W+'px;left:-9999px;top:0">'+lcText(m,bxShortOf(narrow))+'</div>'}).join('');
    /* placed as the orientation's bubbles are: off the units and their names, off the towns, off the map's own buttons, out to sea where it can be */
    var wr=wrap.getBoundingClientRect(),avoid=[];
    ['ctl','orkey','when','scale','hint','offnote','cont','narr','obub'].forEach(function(id){var el=$(id);if(!el||el.hidden||!el.offsetParent||id==='obub')return;var r=el.getBoundingClientRect();if(r.width&&r.height)avoid.push([r.left-wr.left-6,r.top-wr.top-6,r.right-wr.left+6,r.bottom-wr.top+6])});
    var cr=wrap.querySelector('.c-r');if(cr){var r2=cr.getBoundingClientRect();avoid.push([r2.left-wr.left-6,r2.top-wr.top-6,r2.right-wr.left+6,r2.bottom-wr.top+6])}optRoom(6).forEach(function(r){avoid.push(r)});
    (L||[]).forEach(function(u){if(u.noSym)return;avoid.push([u.x-16,u.y-21,u.x+16,u.y+12]);if(u.lab)avoid.push([u.lab[0]-2,u.lab[1]-2,u.lab[0]+u.w+2,u.lab[1]+18])});
    B.labels.forEach(function(l){if(l.k!=='town')return;var q=S(l.p);if(q[0]>-40&&q[1]>-40&&q[0]<z.w+40&&q[1]<z.h+40){avoid.push([q[0]-8,q[1]-8,q[0]+8,q[1]+8]);var tw=String(l.t).length*6.4+10;avoid.push([q[0]-tw,q[1]-16,q[0]+tw,q[1]+12])}});
    if(ORI&&octlOn)OPL.forEach(function(p){var q=S(p.p);if(q[0]>-40&&q[1]>-40&&q[0]<z.w+40&&q[1]<z.h+40){avoid.push([q[0]-8,q[1]-8,q[0]+8,q[1]+8]);var tw=String(p.raw.name).length*6.4+10;avoid.push([q[0]-tw,q[1]-16,q[0]+tw,q[1]+12])}});
    $('obub')&&Array.prototype.forEach.call($('obub').children,function(el){if(el.style.opacity>0){var r=el.getBoundingClientRect();avoid.push([r.left-wr.left,r.top-wr.top,r.right-wr.left,r.bottom-wr.top])}});
    var seaL=(mv.map.getStyle().layers||[]).filter(function(x){return /-sea$/.test(x.id)&&mv.map.getLayoutProperty(x.id,'visibility')!=='none'}).map(function(x){return x.id}),
        land=function(R){if(!seaL.length)return 0;var n=0;[[R[0],R[1]],[R[2],R[1]],[R[0],R[3]],[R[2],R[3]],[(R[0]+R[2])/2,(R[1]+R[3])/2]].forEach(function(p){if(!mv.map.queryRenderedFeatures(p,{layers:seaL}).length)n++});return n},
        ov=function(a,c){return Math.max(0,Math.min(a[2],c[2])-Math.max(a[0],c[0]))*Math.max(0,Math.min(a[3],c[3])-Math.max(a[1],c[1]))};
    lcPl={};act.forEach(function(m,i){var el=$('lcb'+i),at=A[i];if(!el||!at)return;var w=el.offsetWidth,hh=el.offsetHeight,best=null,bs=1e18,r=18,hs=bxHalf(m,at,L);
      [1,1.7,2.6,3.8,5.2].forEach(function(k){[[1,-1],[1,1],[-1,-1],[-1,1],[1,0],[-1,0],[0,-1],[0,1]].forEach(function(d){
        var gap=r+12*k+(k>1?30*(k-1):0),x=at[0]+d[0]*gap+(d[0]>0?0:d[0]<0?-w:-w/2),y=at[1]+d[1]*gap+(d[1]>0?0:d[1]<0?-hh:-hh/2),R=[x,y,x+w,y+hh];
        var sc=0;avoid.forEach(function(a){sc+=ov(R,a)*4});if(x<4||y<4||x+w>z.w-4||y+hh>z.h-4)sc+=1e7;sc+=gap*2+land(R)*3000;if(hs)sc+=hs(R);if(sc<bs){bs=sc;best=R}})});
      avoid.push(best);el.style.borderColor=m.clash?oWin(m.clash.raw).col:m.tr?look(m.tr).col:'var(--u-ink)';lcPl[m.id]=[best[0]-at[0],best[1]-at[1],best[2]-best[0],best[3]-best[1]]})}
  /* N-2 (SR-66): a box keeps its place beside its subject as the subject moves; every 0.35 s each box up is looked at again, and one that has
     come to lie over a unit, an objective, a button or another box glides (0.5 s) to a better place beside it */
  if(bxN()&&Date.now()-(lcSvg._chk||0)>350){lcSvg._chk=Date.now();var up=act.filter(function(m,i){return m.on&&!m.off&&A[i]&&lcPl[m.id]&&!lcPl[m.id].glide&&Date.now()-(m.moved||m.on)>900});
    if(up.length){var E2=bxEnv(L,z,'lc'),sl2=bxSeaL(),rr={};act.forEach(function(m,i){var o=lcPl[m.id],at=A[i];if(o&&at&&m.on)rr[m.id]=[at[0]+o[0],at[1]+o[1],at[0]+o[0]+o[2],at[1]+o[1]+o[3]]});
      up.forEach(function(m){var i=act.indexOf(m),at=A[i],o=lcPl[m.id],mine=rr[m.id],E3={ui:E2.ui,sym:E2.sym,soft:E2.soft,name:E2.name,pts:E2.pts,obj:E2.obj,box:E2.box.concat(Object.keys(rr).filter(function(k){return k!==m.id}).map(function(k){return rr[k]}))};
        var cur=bxScore(mine,E3,z);if(cur<6e5)return;var best=bxPlace(o[2],o[3],at,18,E3,z,bxHalf(m,at,L),bxWet(m),sl2);if(best.s*4>cur)return;
        lcPl[m.id]=[best.R[0]-at[0],best.R[1]-at[1],o[2],o[3]];lcPl[m.id].glide={from:[o[0],o[1]],t0:Date.now()};m.moved=Date.now();rr[m.id]=best.R})}}
  act.forEach(function(m,i){var el=$('lcb'+i),at=A[i],o=lcPl[m.id],op=lcOp(m);if(!el)return;if(!at||!o||!m.on){el.style.opacity=0;return}
    if(o.glide){var gf=(Date.now()-o.glide.t0)/500;if(gf>=1)delete o.glide;else{var ge=ease(gf);o=[o.glide.from[0]+(o[0]-o.glide.from[0])*ge,o.glide.from[1]+(o[1]-o.glide.from[1])*ge,o[2],o[3]];mv.kick()}}
    var R=[at[0]+o[0],at[1]+o[1],at[0]+o[0]+o[2],at[1]+o[1]+o[3]];el.style.left=f1(R[0])+'px';el.style.top=f1(R[1])+'px';el.style.opacity=op.toFixed(2);
    var x=Math.max(R[0],Math.min(R[2],at[0])),y=Math.max(R[1],Math.min(R[3],at[1])),dx=x-at[0],dy=y-at[1],d=Math.hypot(dx,dy)||1;
    h+='<line x1="'+f1(at[0]+dx/d*18)+'" y1="'+f1(at[1]+dy/d*18)+'" x2="'+f1(x)+'" y2="'+f1(y)+'" stroke="var(--u-ink)" stroke-width="1.3" opacity="'+(0.75*op).toFixed(2)+'"/>';
    if(m.kind==='engagement')h+='<circle class="os" cx="'+f1(at[0])+'" cy="'+f1(at[1])+'" r="18" fill="none" stroke="var(--u-ink)" stroke-width="1.6" opacity="'+(0.8*op).toFixed(2)+'"/>';   // the box's own ring: it goes with the box
    if(m.kind==='origin'&&m.tr.origin.kind==='edge'&&m.tr.origin.at){var q=S(B.fromLL(m.tr.origin.at));h+='<line x1="'+f1(q[0])+'" y1="'+f1(q[1])+'" x2="'+f1(at[0])+'" y2="'+f1(at[1])+'" style="stroke:'+look(m.tr).col+'" stroke-width="2" stroke-dasharray="6 5" opacity="'+(0.7*op).toFixed(2)+'"/>'}});
  mv.kick();return '<g class="lcb" style="pointer-events:none">'+h+dg+'</g>'}
function stamp(tt){return byDay?Math.ceil(tt-1e-6):tt}   // the day a moment belongs to
function parentAt(tr,tt){var p=null,d=stamp(tt);tr.par.forEach(function(a){if(d>=a[0]&&d<=a[1])p=a});return p||tr.par[tr.par.length-1]||null}   // who the unit answered to then: [from, to, parent, commander, strength]
/* Everything on the map at this moment. Two ways a unit folds into its parent when the reader zooms out:
   a track that is part of another (a regiment's stretch of its brigade's line) is drawn in its place when zoomed in, and not at all otherwise;
   where the battle asks for it (playback.fold.formation), a unit whose parent formation has a line of its own on the map is hidden while zoomed out. */
function scene(){
  var key=gkey(),out=[],by={},kids=foldOn&&Z.fold&&sNow>=Z.fold,F=P.fold||{};
  B.tracks.forEach(function(tr){if(vwOn&&(!vwTrackOk(tr)||vwEasing()))return;var s=vwMoving(tr,stateAt(tr,vwStill(t,tr),key));if(s&&!s.hid){var o={tr:tr,s:s,drawn:!!s.g,hidden:false};out.push(o);by[tr.id]=o}});   // a page in views: only the view's forces; a view that stands still (still_at, 13 Dec 2026) shows them as on that day; none while the camera eases to the view (Fix 5, 13 Dec 2026: the forces and their plan arrows come on once the map stops)
  out.forEach(function(o){var tr=o.tr; if(!tr.parent) return;
    if(!kids||!o.s.g){o.drawn=false;o.hidden=true} else if(by[tr.parent]){by[tr.parent].drawn=false;by[tr.parent].hidden=true}});
  if(F.formation&&Z.fold&&sNow<Z.fold) out.forEach(function(o){var tr=o.tr; if(!o.drawn||tr.parent||tr.id===sel||(F.sides&&F.sides.indexOf(tr.side)<0)) return;
    var p=parentAt(tr,t),q=p&&by[p[2]]; if(q&&q.s.g&&!q.hidden){o.drawn=false;o.folded=p[2]}});
  if(KS)out=kbScene(out);
  return out;
}

/* ---------- view ---------- */
/* What the Follow camera frames: every unit on the map now, and every unit that will be on it within the look-ahead
   (playback.follow.lookahead, minutes), so a column still far off is in view before it arrives and the camera closes in as the forces meet. */
function actionBox(){var key=gkey(),F=P.follow||{},ex=F.exclude||[],b=[1e9,1e9,-1e9,-1e9],any=false,la=byDay?0:(F.lookahead!=null?F.lookahead:30),when=la?[0,0.2,0.4,0.6,0.8,1].map(function(f){return Math.min(T1,t+la*f)}):[t];
  var su=F.side_from||{};   // a side left out of the frame until a time (Trenton: the garrison sits still all night while the army crosses)
  var wt=F.wait||[];   // tracks left out of the frame until a time (Guilford, 29 Nov 2026: Greene's camp waits while the morning fights are framed close)
  // 2 Dec 2026 (the siege of Carthage): an entry may also give `from`, a time from which its tracks are left out (the army in its lines for a year while the fight is at the harbour); with both, between the two
  B.tracks.forEach(function(tr){if(tr.parent||tr.loose||ex.indexOf(tr.id)>=0)return;if(su[tr.side]&&t<B.time(su[tr.side]))return;if(wt.some(function(w){return (w.until==null||t<B.time(w.until))&&(w.from==null||t>=B.time(w.from))&&w.tracks.indexOf(tr.id)>=0}))return;when.forEach(function(tt){if(tt>=leaveAt(tr))return;var s=stateAt(tr,tt,key);if(!s||!s.g||s.hid)return;any=true;
    s.g.forEach(function(p){b[0]=Math.min(b[0],p[0]);b[1]=Math.min(b[1],p[1]);b[2]=Math.max(b[2],p[0]);b[3]=Math.max(b[3],p[1])})})});
  if(!any) return base.own?[0,0,base.m.size[0]*0.75,base.m.size[1]]:((F.empty&&B.presets[F.empty])||EXT);
  var mn=base.own?[520,400]:(F.min||[1400,900]),mg=base.own?70:(F.margin||140);
  var mx=Math.max(mg,(mn[0]-(b[2]-b[0]))/2),my=Math.max(mg,(mn[1]-(b[3]-b[1]))/2);
  return [b[0]-mx,b[1]-my,b[2]+mx,b[3]+my]}
/* A unit that gets away (a route of kind escape) leaves the Follow frame when it sets off, so the camera stays on the fight
   and lets it go off the screen. */
function leaveAt(tr){if(tr._leave===undefined){tr._leave=1e12;for(var i=1;i<tr.k.length;i++)if(tr.k[i].leaving){tr._leave=tr.k[i-1].t1;break}}return tr._leave}
/* Where the action is. If two opposing units are close enough to be in contact, it is where they meet (the closest pairs, averaged);
   otherwise it is where units are on the move; otherwise the middle of everything on the map. */
function focusPoint(){var key=gkey(),F=P.follow||{},ex=F.exclude||[],U=[],mov=[];
  B.tracks.forEach(function(tr){if(tr.parent||ex.indexOf(tr.id)>=0||t>=leaveAt(tr))return;var s=stateAt(tr,t,key);if(!s||!s.g||s.hid)return;
    var c=cen(s.g);U.push({side:tr.side,c:c,pts:s.g.length>1?s.g.concat([c]):[c]});if(s.kind==='moving')mov.push(c)});
  if(!U.length) return null;
  var lim=base.own?260:(F.contact||(compact?5000:800)),best=1e18,pairs=[];   // how close counts as contact: metres on the ground
  for(var i=0;i<U.length;i++)for(var j=i+1;j<U.length;j++){if(U[i].side===U[j].side)continue;var d=1e18,m=null;
    U[i].pts.forEach(function(a){U[j].pts.forEach(function(b){var q=Math.hypot(a[0]-b[0],a[1]-b[1]);if(q<d){d=q;m=[(a[0]+b[0])/2,(a[1]+b[1])/2]}})});
    pairs.push([d,m]);if(d<best)best=d}
  if(best<=lim) return cen(pairs.filter(function(q){return q[0]<=Math.max(best*1.5,best+lim*0.2)}).map(function(q){return q[1]}));
  return cen(mov.length?mov:U.map(function(u){return u.c}))}
/* The Follow camera. At its widest it frames every unit. Zoomed in from there with + (followK above 1) it cannot show them all,
   so it centres on where the action is and keeps doing so as time moves. */
var FOL={rate:(P.follow&&P.follow.ease)||0.035,zoom_rate:0.02,pause_ms:((P.follow&&P.follow.pause_seconds!=null)?P.follow.pause_seconds:4)*1000,glide_rate:(P.follow&&P.follow.glide_rate)||0.03,glide_ms:(P.follow&&P.follow.glide_seconds!=null?P.follow.glide_seconds:6)*1000};
var followK=1,glide=0;   // glide: until when (ms) the camera eases in slowly, after play is first pressed
/* follow.hold_until: Follow leaves the camera on the wide opening view until this moment (at Cowpens, until Morgan's lines are on the
   map), then eases in over glide_seconds, so the camera does not zoom in on the first unit and back out as the rest appear. */
var FHOLD=(P.follow&&P.follow.hold_until)?B.time(P.follow.hold_until):null,fHeld=false;
/* The Follow camera must not pulse. It zooms out as soon as the units need more room, but zooms in only when a view at least
   ZIN_MIN closer has been wanted for ZIN_WAIT ms; small wishes to come closer are ignored. Pans and zooms ease over about a second. */
var ZIN_MIN=0.3,ZIN_WAIT=1500,zinSince=0;
function calmTarget(){var tg=target(),z=mv.map.getZoom(),now=Date.now();
  if(tg.zoom>z){if(tg.zoom-z<ZIN_MIN){zinSince=0;tg.zoom=z}else{if(!zinSince)zinSince=now;if(now-zinSince<ZIN_WAIT)tg.zoom=z}}else zinSince=0;
  return tg}
function target(){if(CAM&&!base.own)return camTarget();if(calmOn())return calmTarget();var n=mv.size().w<520?36:56,W=WORLDS[worldOf(base)],cam=mv.cameraFor(actionBox(),{t:n+34,b:n+26,l:n,r:n},followMax());
  if(followK!==1){cam.zoom=Math.min(cam.zoom+Math.log2(followK),mv.zoomFor(W.maxScale));
    if(followK>1){var f=focusPoint();if(f)cam.center=W.toLL(f)}}
  return cam}
/* Dragging or zooming the map by hand no longer switches Follow off for good: Follow waits while the reader moves the map
   (FOL.pause_ms after the last touch), then carries on from there, keeping the reader's zoom as a tighter or wider Follow view.
   Only the Follow button, Fit, 1:1 or a link to a view switch it off. */
var fpause=0;
/* Skips (playback.skip): a long stretch where little happens is shown for a moment, then the clock jumps to its end
   (Trenton: the crossing begins at 18:00; two seconds later the army is over the river). Moving the clock by hand is not affected. */
var SKIP=(function(x){x=x?(Array.isArray(x)?x:Object.keys(x).sort().map(function(k){return x[k]})):[];return x.map(function(s){return {a:B.time(s.from),b:B.time(s.to),ms:(s.after_seconds!=null?s.after_seconds:2)*1000,note:s.note||''}})})(P.skip),skipAcc=0,skipTs=0;
function doSkip(ts){if(!clk.playing||!SKIP.length||(KS&&KS.ff)){skipTs=0;return}var dt=skipTs?Math.min(100,ts-skipTs):0;skipTs=ts;
  var s=SKIP.filter(function(x){return t>=x.a&&t<x.b})[0];if(!s){skipAcc=0;return}skipAcc+=dt;if(skipAcc>=s.ms){skipAcc=0;lastW=null;clk.setTime(s.b);if(s.note)toast(s.note)}}
function toast(msg){var e=document.createElement('div');e.className='toast';e.textContent=msg;wrap.appendChild(e);setTimeout(function(){e.classList.add('off')},3200);setTimeout(function(){e.remove()},3800)}
/* How close Follow may come: on a fitted period map with no detail to stream, no closer than about 2.5 screen pixels to a pixel of the picture,
   so the 1777 map is not blown up into a blur. */
function followMax(){if(base.own)return 1.3;var mx=Z.follow_max||Z.max||2,m=base.m&&!base.current&&!base.sat?base.m:null,f=m&&m.raw&&m.raw.fit,mpp=f&&(f.m_per_px||f.metres_per_pixel);
  if(mpp&&!(m.raw.iiif))mx=Math.min(mx,2.5/mpp);return mx}
function pauseFollow(){fpause=Date.now()+FOL.pause_ms;mv.kick()}
function resumeFollow(){var W=WORLDS[worldOf(base)],n=mv.size().w<520?36:56,fit=(CAM&&!base.own)?camSpanView(camIdx(t)):(calmOn()?calmFit():mv.cameraFor(actionBox(),{t:n+34,b:n+26,l:n,r:n},followMax()));
  followK=Math.max(0.35,Math.min(Math.pow(2,mv.map.getZoom()-fit.zoom),Math.pow(2,mv.zoomFor(W.maxScale)-fit.zoom)));if(Math.abs(followK-1)<0.15)followK=1}
function zoomStep(f){ // the + and - buttons: while Follow is on they tighten or widen the Follow camera, which stays on the action
  if(follow&&(P.follow||CAM)){var W=WORLDS[worldOf(base)],n=mv.size().w<520?36:56,fit=(CAM&&!base.own)?camSpanView(camIdx(t)):(calmOn()?calmFit():mv.cameraFor(actionBox(),{t:n+34,b:n+26,l:n,r:n},followMax()));
    followK=Math.max(0.35,Math.min(followK*f,Math.pow(2,mv.zoomFor(W.maxScale)-fit.zoom)));if(Math.abs(followK-1)<0.05)followK=1;mv.kick();return}
  if(vwOn)vwMoved();setPreset(null);mv.zoomBy(f)}
/* The calm camera (SR-58, 5 Dec 2026; Morgan, for every map: "Maps should not pulse in and out over short periods of time. These small zoom
   changes are distracting. In general, maps should start centered on where the events and actions will occur zoomed out far enough to see all
   the units, where units might be coming from during the action, and where units might retreat to at the conclusion of the time covered ...
   Before actions begin and before units deploy into formations to fight, the map should slowly zoom in on the area ... it's more important to
   see other units moving or retreating as part of the battle than to zoom in too close ... The map can zoom back out from a battle to show a
   longer line of retreat, to show reinforcements approaching"). It replaces the Follow camera's frame-by-frame fit on every battle that has
   Follow and no camera plan (playback.camera.calm: {on: false} keeps the old one):
   - the page opens on the whole action: every unit, wherever it stands at any time in the playback (follow.exclude and units that get away
     left out), in place of the first view one zoom level wide (SR-04) or the region (SR-36);
   - once play is pressed it holds that view open_seconds (2.5), then closes in slowly (in_seconds, 9) as far as holds everything that happens
     in the next hold_seconds (25) of play, so it closes in as the forces come together and is in place as they form up;
   - it then stands still. It moves again only when a unit would leave the screen within ahead_seconds (5) of play: it then frames the next
     hold_seconds, wider (by at least step, 0.3 of a zoom level, so the change is made once) or, where the same scale still holds it all, by a
     pan alone. It comes closer again only when a view at least band (0.4 of a zoom level) closer holds the next hold_seconds, and never within
     dwell_seconds (15) of having widened. So after closing in it cannot widen for about hold less ahead seconds of play, and after widening
     it cannot close in for dwell seconds: no pulse. follow.hold_until, follow.wait, follow.side_from, follow.min and follow.margin keep
     their meaning. The camera eases with a smooth start and stop, panning before it closes in where its goal is off the screen. */
var CALM=(function(c){c=c||{};if(c.on===false)return null;var n=function(k,d){return c[k]!=null?+c[k]:d};
  return {ahead:n('ahead_seconds',5),hold:n('hold_seconds',25),dwell:n('dwell_seconds',15),band:n('band',0.4),step:n('step',0.3),open:n('open_seconds',2.5),inS:n('in_seconds',9),outS:n('out_seconds',4),panS:n('pan_seconds',3)}})(P.camera&&P.camera.calm);
function calmOn(){return !!(CALM&&P.follow&&!CAM)}
var envC={},cv=null,cvOut=0,cvVel=[0,0,0],cvAt=0,cvLog=[],hoWait=false;
function envGrid(){var key=gkey();if(envC[key])return envC[key];var F=P.follow||{},ex=F.exclude||[],su=F.side_from||{},wt=F.wait||[],N=240,dt=(T1-T0)/N||1,grid=[],i,all=[],fr=[];
  for(i=0;i<=N;i++)grid.push(T0+dt*i);for(i=0;i<N;i++){all.push(null);fr.push(null)}
  var put=function(A,j,p){if(j<0||j>=N)return;var b=A[j];if(!b)A[j]=[p[0],p[1],p[0],p[1]];else{if(p[0]<b[0])b[0]=p[0];if(p[1]<b[1])b[1]=p[1];if(p[0]>b[2])b[2]=p[0];if(p[1]>b[3])b[3]=p[1]}};
  B.tracks.forEach(function(tr){if(tr.parent||tr.loose||ex.indexOf(tr.id)>=0)return;var ts=grid.slice(),lv=leaveAt(tr);tr.k.forEach(function(k){ts.push(k.t0,k.t1)});
    ts.forEach(function(tt){if(tt<T0-1e-9||tt>T1+1e-9||tt>=lv)return;var s=stateAt(tr,tt,key);if(!s||!s.g||s.hid||s.kind==='offmap')return;
      var w=!(su[tr.side]&&tt<B.time(su[tr.side]))&&!wt.some(function(q){return (q.until==null||tt<B.time(q.until))&&(q.from==null||tt>=B.time(q.from))&&q.tracks.indexOf(tr.id)>=0});
      var x=(tt-T0)/dt,j=Math.floor(x),js=(Math.abs(x-Math.round(x))<1e-6)?[Math.round(x)-1,Math.round(x)]:[j];   // a moment on the line between two stretches counts in both
      s.g.forEach(function(p){js.forEach(function(q){put(all,q,p);if(w)put(fr,q,p)})})})});
  return (envC[key]={n:N,dt:dt,all:all,fr:fr})}
/* Everything drawn between two moments, as one box in the map's own measure. framed: only what Follow frames then (follow.wait, follow.side_from). */
function envBox(a,b,framed){var G=envGrid(),A=framed?G.fr:G.all,i0=Math.max(0,Math.min(G.n-1,Math.floor((a-T0)/G.dt))),i1=Math.max(0,Math.min(G.n-1,Math.floor((b-T0)/G.dt))),bx=null;
  for(var i=i0;i<=i1;i++){var q=A[i];if(!q)continue;if(!bx)bx=q.slice();else{bx[0]=Math.min(bx[0],q[0]);bx[1]=Math.min(bx[1],q[1]);bx[2]=Math.max(bx[2],q[2]);bx[3]=Math.max(bx[3],q[3])}}
  return bx}
function followCam(b){var F=P.follow||{},mn=base.own?[520,400]:(F.min||[1400,900]),mg=base.own?70:(F.margin||140),mx=Math.max(mg,(mn[0]-(b[2]-b[0]))/2),my=Math.max(mg,(mn[1]-(b[3]-b[1]))/2),n=mv.size().w<520?36:56;
  return mv.cameraFor([b[0]-mx,b[1]-my,b[2]+mx,b[3]+my],{t:n+34,b:n+26,l:n,r:n},followMax())}
function calmWhole(){var b=envBox(T0,T1,false);return b?followCam(b):mv.cameraFor(base.own?WORLDS[worldOf(base)].ext:EXT,{t:48,b:22,l:14,r:14})}   // the whole action: where every unit stands at any time
function playAhead(v,sec){if(QP&&!QS)quietMark();var F=QP?+QP.factor:1,n=10;for(var i=0;i<n;i++){var q=1;if(QS)for(var j=0;j<QS.length;j++)if(v>=QS[j][0]&&v<QS[j][1]){q=QS[j][2]||F;break}SKIP.forEach(function(x){if(v>=x.a&&v<x.b)v=x.b});v=Math.min(T1,v+Math.max(0,quietBase(Math.min(T1,v)))*q*sec/n)}return v}   // the clock, this many seconds of play on (a quiet stretch runs faster, SR-54; a skip is jumped)
function mercLL(p){var q=Array.isArray(p)?p:[p.lng,p.lat],s=Math.sin(q[1]*Math.PI/180);return [(q[0]+180)/360,0.5-Math.log((1+s)/(1-s))/(4*Math.PI)]}
function camHas(cam,box,pad){var sz=mv.size(),W=WORLDS[worldOf(base)],ws=512*Math.pow(2,cam.zoom),c=mercLL(cam.center),ok=true;   // is the box on the screen, clear of its edges, at this camera
  [[box[0],box[1]],[box[2],box[1]],[box[2],box[3]],[box[0],box[3]]].forEach(function(p){var q=mercLL(W.toLL(p)),x=(q[0]-c[0])*ws+sz.w/2,y=(q[1]-c[1])*ws+sz.h/2;if(x<pad.l||x>sz.w-pad.r||y<pad.t||y>sz.h-pad.b)ok=false});return ok}
function calmFit(){return KS?kbView():(cv||calmWhole())}
function calmView(){if(KS)return kbView();var now=performance.now(),held=FHOLD!=null&&t<FHOLD;
  var hEnd=playAhead(t,CALM.hold),must=envBox(t,playAhead(t,CALM.ahead),true),hold=envBox(t,hEnd,true);
  if(!cv){var mid=t>T0+1e-6&&!held&&hold;cv=mid?followCam(hold):calmWhole();cvOut=mid?now:now-(CALM.dwell-CALM.open)*1000}   // from the start: the whole action; opened on a later moment (a link, Follow switched on again): that moment's own view
  if(held){cvOut=now-(CALM.dwell-CALM.open)*1000;return cv}   // follow.hold_until: the whole action until then
  if(!hold)return cv;
  var want=followCam(hold),n=mv.size().w<520?18:28,pad={t:n+34,b:n+26,l:n,r:n},free=now-cvOut>=CALM.dwell*1000&&t<T1-0.15*(T1-T0)&&playAhead(t,2*CALM.ahead)<T1-1e-6,was=cv.zoom;   // it does not close in at the end of the playback (its last 15 per cent, or its last few seconds of play): a closer look at the field as the last units leave it tells nothing
  if(must&&!camHas(cv,must,pad)){   // a unit is about to leave the screen: frame the next stretch
    if(want.zoom<cv.zoom-1e-3){cv={center:want.center,zoom:Math.max(mv.map.getMinZoom(),Math.min(want.zoom,cv.zoom-CALM.step))};cvOut=now}   // wider, and by enough that it is done once
    else cv={center:want.center,zoom:(free&&want.zoom>=cv.zoom+CALM.band)?want.zoom:cv.zoom}}   // the same scale still holds it: a pan alone
  else if(free&&want.zoom>=cv.zoom+CALM.band)cv=want;   // everything in the next stretch fits a closer view: ease in
  if(cv.zoom!==was&&cvLog.length<400)cvLog.push([Math.round(now),+t.toFixed(3),+was.toFixed(3),+cv.zoom.toFixed(3)]);
  return cv}
function calmTarget(){var v=calmView(),cm={center:Array.isArray(v.center)?v.center.slice():[v.center.lng,v.center.lat],zoom:v.zoom};
  if(followK!==1){var W=WORLDS[worldOf(base)];cm.zoom=Math.min(cm.zoom+Math.log2(followK),mv.zoomFor(W.maxScale));if(followK>1){var f=focusPoint();if(f)cm.center=W.toLL(f)}}   // + and -: closer, on where the action is; or wider
  return cm}
/* The calm camera's ease: a smooth start and stop (critically damped), slower closing in than widening; while its goal is off the screen it
   pans first. */
function sdamp(c,g,v,st,dt){var o=2/Math.max(0.05,st),x=o*dt,e=1/(1+x+0.48*x*x+0.235*x*x*x),ch=c-g,tmp=(v+o*ch)*dt;return [g+(ch+tmp)*e,(v-o*tmp)*e]}
function calmStep(){var tg=calmTarget(),now=performance.now(),dt=cvAt?Math.max(0.008,Math.min(0.25,(now-cvAt)/1000)):1/60;if(!cvAt||now-cvAt>600)cvVel=[0,0,0];cvAt=now;
  var c=mv.map.getCenter(),z=mv.map.getZoom(),A=mercLL(c),G=mercLL(tg.center),sz=mv.size(),d=Math.hypot(G[0]-A[0],G[1]-A[1])*512;
  var zKeep=d>1e-9?Math.log2(0.35*Math.min(sz.w,sz.h)/d):99,zt=tg.zoom>z?Math.max(z,Math.min(tg.zoom,zKeep)):tg.zoom,far=zKeep<tg.zoom;   // closing in waits until the goal is within the middle of the screen; never a dip out and back
  var k=2.37,sz_=(zt>z?CALM.inS:CALM.outS)/k,sp=(far?CALM.outS:(tg.zoom>z+0.02?CALM.inS:CALM.panS))/k;   // 95 per cent of the way in in_seconds, out_seconds or pan_seconds
  var px=d*Math.pow(2,z);if(Math.abs(tg.zoom-z)<0.003&&px<0.5&&Math.abs(cvVel[2])<0.002){if(px>0||tg.zoom!==z)mv.map.jumpTo(tg);cvVel=[0,0,0];return false}
  var rx=sdamp(A[0],G[0],cvVel[0],sp,dt),ry=sdamp(A[1],G[1],cvVel[1],sp,dt),rz=sdamp(z,zt,cvVel[2],sz_,dt);cvVel=[rx[1],ry[1],rz[1]];
  var lat=Math.atan(Math.sinh(Math.PI*(1-2*ry[0])))*180/Math.PI;mv.map.jumpTo({center:[rx[0]*360-180,lat],zoom:rz[0]});return true}
function calmReset(){cv=null;cvVel=[0,0,0];cvAt=0}
/* The camera plan (SR-54; 4 Dec 2026, R-3 of Morgan's map review; the Punic Wars). playback.camera.keyframes: [{at, center [lon, lat], keep?
   [[lon, lat], ...], scale_km, ease_seconds?}], laid out by the exporter from the Playback settings rows camera.keyframes.N.* (at: a phase, a leg,
   an event, a clash or a date; centre: a names-index place, a control place or "lat, lon", or two of them "A; B" to keep both in view).
   scale_km is what the scale bar reads at a 1440 by 900 window (Morgan, 4 Dec 2026), where the map is camera.ref_px (1068 by 740) wide and the
   bar about camera.bar_px (90) long; a narrower window keeps the same ground in view, so its bar reads less. The page opens on the first keyframe
   with no glide from a wide view (in place of SR-04's wide opening, where a plan is set). From one keyframe to the next the camera eases over
   ease_seconds (3), panning before it closes in, so the place it is going to is never off the screen. camera.fit (true): between keyframes, when
   what is happening at the same time does not fit, the camera widens slowly (one bar step in camera.fit_seconds, 4), at most one bar step past
   the keyframe's, and never closer than the keyframe. A playback without a plan is unchanged. */
var CAM=(P.camera&&P.camera.keyframes&&P.camera.keyframes.length)?P.camera:null,CAM_STEPS=[1,2,5,10,20,50,100,200,500,1000,2000],camAt=null,camHeld=0;
if(CAM){CAM.k=CAM.keyframes.map(function(k){return {t:B.time(k.at),c:k.center,keep:k.keep||null,km:+k.scale_km,ease:k.ease_seconds!=null?+k.ease_seconds:3}}).sort(function(a,b){return a.t-b.t});
  CAM.ref=CAM.ref_px||[1068,740];CAM.clear=!!CAM.clear_boxes;CAM.bar=+(CAM.bar_px||90);CAM.fitOn=CAM.fit!==false;CAM.fitS=+(CAM.fit_seconds||4)}
function camKf(v){var k=CAM.k[0];for(var i=0;i<CAM.k.length;i++)if(CAM.k[i].t<=v+1e-6)k=CAM.k[i];return k}
function camMpp(km){var w=mv.size().w;return km*1000/CAM.bar*Math.max(1,CAM.ref[0]/Math.max(200,w))}   // metres a screen pixel for a bar reading km at 1440 by 900; the same ground on a narrower window
function camZoom(mpp,lat){return Math.log2(EARTH*Math.cos(lat*Math.PI/180)/(512*mpp))}
function camNext(km){for(var i=0;i<CAM_STEPS.length;i++)if(CAM_STEPS[i]>km*1.001)return CAM_STEPS[i];return km*2}
function camOf(k){var c=k.c,z=camZoom(camMpp(k.km),c[1]);
  if(k.keep){var f=mv.cameraFor(k.keep,{t:80,b:60,l:60,r:60});if(f.zoom<z)z=f.zoom}   // two places to keep in view: wider if the scale cannot hold both
  return {center:c.slice(),zoom:Math.max(mv.map.getMinZoom(),Math.min(mv.map.getMaxZoom(),z))}}
/* SR-58 (5 Dec 2026; Morgan: "Maps should not pulse in and out over short periods of time. These small zoom changes are distracting."):
   between two keyframes the plan's camera stands still. Until then the fit was worked out afresh each frame from what was happening in the
   next few seconds, so the camera widened for each march and came back after it (1a: 38 changes of scale in 262 s of play, 30 of them a reversal within 12 s). Now each keyframe's
   view is worked out once, for its whole stretch (to the next keyframe): the keyframe's ground with the screen's margins round it, which is
   the view the page showed before whenever a force was moving (the bar reads the same), widened if need be to hold every unit drawn in that
   stretch (on an orientation: every force on the move and every clash coming on), at most one bar step past the keyframe's scale, as before.
   The scale changes only at a keyframe, and the page opens on its first keyframe's view for the stretch. */
var camSpanC={};
function camSpanPts(a,b){var key=gkey(),pts=[],N=80,i,grid=[];b=Math.min(b,T1);if(!(b>a))return null;for(i=0;i<=N;i++)grid.push(a+(b-a)*i/N);
  B.tracks.forEach(function(tr){if(tr.parent||tr.loose)return;var ts=grid.slice();
    tr.k.forEach(function(k){[k.t0,k.t1,(k.t0+k.t1)/2,k._ls,k._la,(k._ls!=null&&k._la!=null)?(k._ls+k._la)/2:null].forEach(function(v){if(v!=null&&v>a&&v<b)ts.push(v)})});
    ts.forEach(function(tt){var s=stateAt(tr,tt,key);if(!s||!s.g||s.hid||s.kind==='offmap')return;if(ORI&&s.kind!=='moving')return;s.g.forEach(function(p){pts.push(p)})})});
  if(ORI)OC.forEach(function(c){if(c.t>=a-1e-6&&c.t<b)pts.push(c.p)});
  return pts.length?pts.map(B.toLL):null}
/* Clear of the boxes (SR-54, 5 Dec 2026, C-3 of Morgan's review of Chapter 2, HM3 and HM4: Hannibal at New Carthage under the Key, at Saguntum at
   the map's edge; the Punic Wars, as the plan itself; camera.clear_boxes). The boxes over the map (the Key, the clock, the scale, the map's
   menus) hide what is under them. Once a keyframe's view is worked out, every force drawn in its stretch (moving or standing) and every clash
   coming on is tried against them; where one would stand under a box, the view pans (right, or up or down, whichever is less) just far enough
   to clear it, if every other one it showed stays on the screen; if no pan does, it widens a quarter of a zoom level at a time, no further than the
   one bar step the plan already allows. */
var CAM_BOX_IDS=['orkey','when','scale','ctl'];
function camBoxes(){var c=mv.map.getContainer().getBoundingClientRect(),out=[];CAM_BOX_IDS.forEach(function(id){var e=document.getElementById(id);if(!e||e.hidden)return;var r=e.getBoundingClientRect(),cs=getComputedStyle(e);
    if(r.width<2||r.height<2||cs.display==='none'||cs.visibility==='hidden'||+cs.opacity<0.05)return;out.push([r.left-c.left,r.top-c.top,r.right-c.left,r.bottom-c.top,id])});optRoom(0).forEach(function(r){out.push(r.concat('ctl'))});return out}   // Fix 17: the room the row of menus took   // Fix 17: the plan keeps clear the room the row of menus took, so every keyframe's view is as it was
function camSpanAll(a,b){var key=gkey(),pts=[],N=16,i;b=Math.min(b,T1);if(!(b>a))return null;
  B.tracks.forEach(function(tr){if(tr.parent||tr.loose)return;var ts=[];for(i=0;i<=N;i++)ts.push(a+(b-a)*i/N);tr.k.forEach(function(k){if(k.t0>a&&k.t0<b)ts.push(k.t0)});
    ts.forEach(function(tt){var s=stateAt(tr,tt,key);if(!s||!s.g||s.hid||s.kind==='offmap'||s.kind==='lost')return;pts.push(cen(s.g))})});
  if(ORI)OC.forEach(function(c){if(c.t>=a-1e-6&&c.t<b)pts.push(c.p)});
  return pts.length?pts.map(B.toLL):null}
function camClear(cm,i){if(!CAM.clear)return cm;var bx=camBoxes();if(!bx.length)return cm;var k=CAM.k[i],PT=camSpanAll(k.t,CAM.k[i+1]?CAM.k[i+1].t:T1+1e-3);if(!PT)return cm;
  var sz=mv.size(),pd=10,ns=sz.w<520?20:30,c=cm.center.slice(),z=cm.zoom,zmin=camZoom(camMpp(camNext(k.km))*0.999,c[1]),
      scr=function(c,z){var ws=512*Math.pow(2,z),C=mercLL(c);return PT.map(function(p){var m=mercLL(p);return [(m[0]-C[0])*ws+sz.w/2,(m[1]-C[1])*ws+sz.h/2]})},
      under=function(q){for(var j=0;j<bx.length;j++){var b=bx[j];if(q[0]>b[0]-pd-40&&q[0]<b[2]+pd+40&&q[1]>b[1]-pd-36&&q[1]<b[3]+pd+30)return b}return null},   // a symbol is about 32 by 33 px and may be set out on a ring (SR-39) up to about 30 px from its place
      onS=function(q){return q[0]>=ns&&q[0]<=sz.w-ns&&q[1]>=ns&&q[1]<=sz.h-ns},keep=scr(c,z).map(function(q){return onS(q)}),   // the ones the keyframe shows: they must stay on the screen
      inside=function(Q){return Q.every(function(q,j){return !keep[j]||(onS(q)&&!under(q))})};
  for(var it=0;it<8;it++){var Q=scr(c,z),hid=Q.filter(function(q,j){return keep[j]&&under(q)});if(!hid.length)return {center:c,zoom:z,fit:cm.fit};
    var rx=0,up=0,dn=0;hid.forEach(function(q){var b=under(q);rx=Math.max(rx,b[2]+pd+42-q[0]);if(b[1]>sz.h/2)up=Math.max(up,q[1]-(b[1]-pd-38));else dn=Math.max(dn,b[3]+pd+32-q[1])});
    var ws=512*Math.pow(2,z),C=mercLL(c),tries=[[rx,0]];if(!(up&&dn))tries.push([0,dn-up]);tries.sort(function(p,q){return Math.hypot(p[0],p[1])-Math.hypot(q[0],q[1])});
    var done=null;tries.forEach(function(d){if(done)return;var c2=[C[0]-d[0]/ws,C[1]-d[1]/ws],ll=[c2[0]*360-180,Math.atan(Math.sinh(Math.PI*(1-2*c2[1])))*180/Math.PI],Q2=scr(ll,z);if(inside(Q2))done=ll});
    if(done)return {center:done,zoom:z,fit:cm.fit};
    if(z-0.25<zmin)break;z-=0.25}
  return cm}
function camIdx(v){var j=0;for(var i=0;i<CAM.k.length;i++)if(CAM.k[i].t<=v+1e-6)j=i;return j}
function camSpanView(i){var sz=mv.size(),ok=CAM.clear&&document.getElementById('orkey'),key=i+'|'+sz.w+'x'+sz.h+'|'+gkey()+(ok?'|'+(ok.classList.contains('shut')?'s':'o'):'');if(camSpanC[key])return camSpanC[key];
  var k=CAM.k[i],cm=camOf(k);
  if(CAM.fitOn){   // the keyframe's ground with the screen's margins round it (about a third of a zoom level: the bar still reads the plan's scale), so what stands at its edge is clear of the buttons and boxes; and the stretch's action, where that reaches further
    var A=camSpanPts(k.t,CAM.k[i+1]?CAM.k[i+1].t:T1+1e-3)||[],n=sz.w<520?30:50,f=mv.cameraFor(A.concat(camCorners(cm)),{t:n+30,b:n+20,l:n,r:n}),zmin=camZoom(camMpp(camNext(k.km))*0.999,cm.center[1]);   // at most one bar step wider than the keyframe
    if(f.zoom<cm.zoom-0.02)cm={center:f.center,zoom:Math.max(zmin,f.zoom),fit:true}}
  cm=camClear(cm,i);return (camSpanC[key]=cm)}
function camTarget(){var v=camSpanView(camIdx(t)),cm={center:v.center.slice(),zoom:v.zoom,fit:v.fit};
  if(followK!==1)cm.zoom=Math.min(mv.map.getMaxZoom(),cm.zoom+Math.log2(followK));   // + and - while the plan drives the camera
  return cm}
function camCorners(cm){var s=mv.size(),mpp=EARTH*Math.cos(cm.center[1]*Math.PI/180)/(512*Math.pow(2,cm.zoom)),dx=s.w/2*mpp/(111320*Math.cos(cm.center[1]*Math.PI/180)),dy=s.h/2*mpp/110540;
  return [[cm.center[0]-dx,cm.center[1]-dy],[cm.center[0]+dx,cm.center[1]+dy]]}   // the ground the camera shows, as two corners
/* The plan's camera eases toward its target by time: ease_seconds to arrive, the zoom no faster than one bar step in fit_seconds while it only
   widens to fit. While where it is going is off the screen it pans first: it may not close in further than keeps that place inside the middle
   of the screen. */
function camStep(){var tg=camTarget(),k=camKf(t),now=performance.now(),dt=camAt?Math.max(0.008,Math.min(0.25,(now-camAt)/1000)):1/60;camAt=now;
  var c=mv.map.getCenter(),z=mv.map.getZoom(),a=[c.lng,c.lat],sz=mv.size(),m=function(p){var s=Math.sin(p[1]*Math.PI/180);return [(p[0]+180)/360,0.5-Math.log((1+s)/(1-s))/(4*Math.PI)]},
      A=m(a),Bm=m(tg.center),d=Math.hypot(Bm[0]-A[0],Bm[1]-A[1])*512;   // how far to pan, in world pixels at zoom 0
  var zKeep=d>1e-9?Math.log2(0.35*Math.min(sz.w,sz.h)/d):99,zt=tg.zoom>z?Math.max(z,Math.min(tg.zoom,zKeep)):tg.zoom;
  if(camHeld>=6&&zt<tg.zoom)zt=tg.zoom;   // C-4 (6 Dec 2026): held at the edge of the map's world, the pan cannot go on, so it closes in (the world's edge loosens as it does); before, the camera waited there for good (2a: the straits, beyond the edge at 100 km)   // pan first, while closing in: it does not close in until its goal is within the middle of the screen. It never widens on the way to a view no wider than its own (SR-58: no dip out and back between two keyframes)
  var r=1-Math.pow(0.05,dt/Math.max(0.3,k.ease)),dz=(zt-z)*r,cap=Math.log2(2.5)/CAM.fitS*dt;   // about 95 per cent of the way in ease_seconds
  if(dz<0&&tg.fit&&zKeep>=tg.zoom)dz=Math.max(dz,-cap);   // only widening to fit: slowly
  var px=Math.hypot(Bm[0]-A[0],Bm[1]-A[1])*512*Math.pow(2,z);
  if(Math.abs(zt-z)<0.004&&px<0.6){if(px>0||zt!==z)mv.map.jumpTo(tg);return false}
  var want=[a[0]+(tg.center[0]-a[0])*r,a[1]+(tg.center[1]-a[1])*r];mv.map.jumpTo({center:want,zoom:z+dz});var got=mv.map.getCenter();
  camHeld=(Math.abs(got.lng-a[0])+Math.abs(got.lat-a[1])<1e-6&&Math.abs(want[0]-a[0])+Math.abs(want[1]-a[1])>1e-6)?camHeld+1:0;return true}
function cameraOf(p){return mv.cameraFor(B.presets[p],{t:48,b:22,l:14,r:14})}
/* The opening view (Morgan, 24 Nov 2026: every battle opens zoomed out, so the reader sees the ground around it): before play, the
   page stands playback.opening_zoom_out zoom levels wider than the battle's first view (1 by default: twice as wide), then eases in. */
var OPEN_OUT=P.opening_zoom_out!=null?+P.opening_zoom_out:1,goalK=0.2;
/* The hand-off (29 Nov 2026, Morgan): a map of a chapter opens where the one before it ended, at that map's zoom, with the symbols it ended
   on (playback.handoff: from, center, zoom, units placed by the exporter from the other playback's last rows). Play holds them a moment
   (hold_seconds), fades them (fade_seconds), then this map's own symbols fade in (settle_seconds) while the camera goes to its own view. */
var HO=(!KB&&P.handoff&&P.handoff.units&&P.handoff.units.length)?P.handoff:null,hoT0=0,hoGoalAt=0;
function hoMs(k,d){return 1000*(HO[k]!=null?+HO[k]:d)}
function hoPhase(){if(!HO||!hoT0)return null;var e=Date.now()-hoT0,a=hoMs('hold_seconds',2.5),f=hoMs('fade_seconds',1.5),st=hoMs('settle_seconds',2);
  if(e<a)return {old:1,own:0};if(e<a+f)return {old:1-(e-a)/f,own:0};if(e<a+f+st)return {old:0,own:(e-a-f)/st};hoT0=0;return null}
function hoCamera(){return {center:HO.center.slice(),zoom:Math.max(mv.map.getMinZoom(),Math.min(mv.map.getMaxZoom(),+HO.zoom))}}
function hoSvg(op){if(op<=0.01)return '';var HL=HO.units.map(function(x){var c=S(B.fromLL(x.at)),txt=x.label,w=txt.length*7.1+6;
    var sd=raw.sides.filter(function(q){return q.id===x.side||q.code===x.side})[0];
    return {o:{tr:{id:'',label:txt,side:sd?sd.code:x.side,nation:x.nation||'',ech:String(x.echelon||'brigade').toLowerCase(),branch:{infantry:'inf',cavalry:'cav',dragoons:'drg',artillery:'art',militia:'mil'}[x.branch]||'inf',parent:''},s:{kind:'stated',k:{oc:'high'}}},
      pts:[c],len:0,c:c,x:c[0],y:c[1],low:false,txt:txt,w:w,pr:1,nudged:false,line:false,fade:op}});
  lastSpreadL=HL;oriSpread(HL);lastSpreadL=null;   // set out on a ring, each with a line to its place, clear of the town there
  return HL.map(function(u){var lf=u.x<u.c[0]-1;var e=symHW(u.o.tr)-13;u.lab=lf?[u.x-16-e-u.w,u.y-8,u.x-16-e,u.y+8,'end',u.x-17-e,u.y+4.5]:[u.x+16+e,u.y-8,u.x+16+e+u.w,u.y+8,'start',u.x+17+e,u.y+4.5];return unitSvg(u,'sym')}).join('')}   // a name on the side away from the place
function wide(c){return (landing&&OPEN_OUT&&!base.own)?{center:c.center,zoom:Math.max(mv.map.getMinZoom(),c.zoom-OPEN_OUT)}:c}   // not on a picture not drawn to scale: there is no ground around it
function home(){if(KS&&!preset&&!base.own)return kbView();if(HO&&landing&&!preset&&!base.own)return hoCamera();if(calmOn()&&!preset)return (follow&&!landing)?calmTarget():calmWhole();if(CAM&&!preset&&!base.own)return (follow&&!landing)?camTarget():camSpanView(0);return wide(preset?cameraOf(preset):((follow&&!landing)?target():mv.cameraFor(base.own?WORLDS[worldOf(base)].ext:EXT,{t:48,b:22,l:14,r:14})))}
function press(id,v){var e=$(id);if(e)e.setAttribute('aria-pressed',v?'true':'false')}
function setFollow(v){if(v&&!follow){followK=1;calmReset();if(KS)KS.sec=-1}fpause=0;follow=v;press('bFollow',v);if(v)mv.kick()}   // switched on again, Follow starts from its widest view
function setPreset(p,jump){preset=p;(P.views||[]).forEach(function(v){press('v-'+v.preset,p===v.preset)});
  if(!p){goal=null;return} goal=cameraOf(p); if(jump){mv.jump(goal);goal=null} mv.kick()}
function remember(k,v){try{localStorage.setItem('wm.'+B.id+'.'+k,v?'1':'0')}catch(_){ }}
function tick(id,v){var e=$(id);if(e)e.checked=v}
function setNames(v){names=v;tick('cNames',v);remember('names',v);mv.kick()}
function setUnits(v){unitsOn=v;tick('cUnits',v);mv.kick()}
/* N-2b (SR-68): the reader's switch for the info boxes. It takes effect at once: the boxes up are drawn again in the new form; for Off they fade out, a box waiting
   for room is let go, a force that leaves fades on its pre-N-2 timing, and a stop's extra time for its bubbles is given back; from Off, what is over stays over. */
function setBoxes(v){if(!BXSW||(v!=='full'&&v!=='short'&&v!=='off'))return;['full','short','off'].forEach(function(k){press('bx-'+k,v===k)});if(v===BXM)return;
  var was=BXM,wasN=!!BXR&&was!=='off',now=Date.now();BXM=v;
  LC_MOM.forEach(function(m){m.need=null;if(m.kind==='mark')return;
    if(v==='off'){if(wasN&&m.due){if(m.off){m.on=now-(LC_BF+m.sec+(now-m.off)/1000)*1000}else m.on=now-(LC_BF+m.sec)*1000}}
    else if(was==='off'&&BXR){if(m.on&&!m.due)m.due=m.on;if(m.due&&!m.off&&t>=m.b-1e-6)m.off=now-(LC_BO+1)*1000}});   // fired while Off: over if what it tells is over; one still going comes up now
  if(v==='off'&&oRev&&oRev.bxEx){oRev.H-=oRev.bxEx;holdUntil=Math.max(now,holdUntil-oRev.bxEx*1000);oRev.bxEx=0}
  lcKey='';lcPl={};oBubKey='';noteView();mv.kick()}
function setFold(v){foldOn=v;tick('cFold',v);mv.kick()}
function setNarr(v){narrOn=v;tick('cNarr',v);remember('narr',v);wrap.classList.toggle('narr-on',v);paintNarr()}
function setSymbols(v){symbols=v;press('sy-standard',v==='standard');press('sy-period',v==='period');mv.kick()}
function setSeenFrom(c){seenFrom=c||'';press('fr-none',!seenFrom);raw.sides.forEach(function(sd){press('fr-'+sd.code,seenFrom===sd.code)});mv.kick()}

/* ---------- drawing ---------- */
function rank(tr){ // which names are kept when the map is crowded: 1 first
  if(tr.id===sel) return 0;
  if(tr.loose||tr.ech==='detachment'||tr.ech==='section') return 4;
  if(tr.parent||tr.branch==='art') return 3;
  if(compact) return (tr.ech==='corps'||tr.ech==='army')?1:tr.ech==='division'?2:3;
  return (tr.ech==='regiment'||tr.ech==='brigade')?1:2}
/* Breakouts: when, during play, a higher unit divides into the units under it (the army into its divisions, a division into its
   brigades at the end of formations.until, a corps unfolding when zoomed in), the new symbols spread out from where the higher unit
   stood over BRK_MS, and the clock waits for them. Two or more new units from the same parent make a breakout; a seek does not.
   Merges are the reverse: when, during play, units come to the end of their records while a higher unit of theirs is on the map
   (regiments whose positions stop, their brigade going on), they slide into that unit's symbol over BRK_MS instead of vanishing. */
var BRK_MS=2500,brk={},mrg={},lastW=null,lastT=null,holdUntil=0;
function parentsOf(uid){var out=[],d=stamp(t),seen=0;while(uid&&seen++<6){var u=B.units[uid];if(!u)break;var as=u.assignments||[],a=null;
    as.forEach(function(x){var f=x.from?B.time(x.from):-1e9,e=x.to?B.time(x.to)+((!byDay&&x.to.length===10)?1439:0):1e9;if(d>=f&&d<=e)a=x});
    a=a||as[as.length-1];if(!a||!a.parent)break;out.push(a.parent);uid=a.parent}return out}
/* where a higher unit stands now even while its own symbol is not drawn (its other regiments are still shown in its place) */
function hiddenAt(uid){var tr=null;B.tracks.forEach(function(x){if(x.unit===uid&&!tr)tr=x});if(!tr)return null;var st=stateAt(tr,t,gkey());if(!st||!st.g||!st.g.length)return null;
  var x=0,y=0;st.g.forEach(function(p){var q=S(p);x+=q[0];y+=q[1]});var ll=mv.map.unproject([x/st.g.length,y/st.g.length]);return [ll.lng,ll.lat]}
function zoomSig(){return [FM&&(fmForced()||(fmOn&&!base.own&&sNow<FM.below)),sNow<(Z.fold||0)].concat((P.groups||[]).map(function(G){return sNow<G.below})).join()}
function breakouts(L){var now=Date.now(),W={},inv=function(q){return mv.map.unproject(q)},sig=zoomSig(),ok=clk&&clk.playing&&lastW&&lastT!=null&&t>=lastT&&t-lastT<(byDay?2:30)&&lastW.sig===sig&&!(KS&&(kbDeploys()||kbOpens())),born={};
  L.forEach(function(u){var tr=u.o.tr;if(!tr.id||(u.noSym&&!u.lvIn)||tr.lv)return;var ll=inv([u.c[0],u.c[1]]);W[tr.unit]=W[tr.unit]||[ll.lng,ll.lat];   // D-111 (levels.to "nearest"): a mark folded into the unit above it has not left the map; with higher units that have marks of their own (Trenton's divisions), SR-40 took each fold for units ending their records and held the clock 2.5 s
    if(ok&&!lastW.ids[tr.id]&&!brk[tr.id]){var ps=parentsOf(tr.unit);for(var i=0;i<ps.length;i++){if(lastW.pos[ps[i]]){(born[ps[i]]=born[ps[i]]||[]).push(tr.id);break}}}});
  Object.keys(born).forEach(function(p){if(born[p].length<2)return;born[p].forEach(function(id){brk[id]={from:lastW.pos[p],t0:now}});if(!(KS&&KB.glide))holdUntil=now+BRK_MS});   // Fix 19: with views.all glide, they come out of it while the clock runs on
  L.forEach(function(u){var tr=u.o.tr,b=tr.id&&brk[tr.id];if(!b)return;var f=(now-b.t0)/BRK_MS;if(f>=1){delete brk[tr.id];return}
    var e=KS&&KB.glide?ease(f):1-Math.pow(1-f,3),q=mv.map.project(b.from),dx=(q.x-u.c[0])*(1-e),dy=(q.y-u.c[1])*(1-e);u.x+=dx;u.y+=dy;u.pts=u.pts.map(function(p){return [p[0]+dx,p[1]+dy]});mv.kick()});
  var ids={},items={};L.forEach(function(u){if(u.o.tr.id&&(!u.noSym||u.lvIn)&&!u.ghost&&!u.o.tr.lv){ids[u.o.tr.id]=1;items[u.o.tr.id]={u:u,c:inv([u.c[0],u.c[1]]),pts:u.pts.map(function(q){return inv(q)})}}});
  if(ok&&!(KS&&KS.C))Object.keys(lastW.ids).forEach(function(id){if(ids[id]||mrg[id]||!lastW.items[id])return;var it=lastW.items[id],ps=parentsOf(it.u.o.tr.unit);
    for(var i=0;i<ps.length;i++){var at=W[ps[i]]||hiddenAt(ps[i]);if(at){mrg[id]={it:it,to:ps[i],at:at,t0:now};if(!(KS&&KB.glide))holdUntil=now+BRK_MS;break}}});   // Fix 23: with views.all glide, units join a higher unit while the clock runs on too
  Object.keys(mrg).forEach(function(id){var m=mrg[id],f=(now-m.t0)/BRK_MS;if(f>=1||ids[id]){delete mrg[id];return}
    var e=f*f*(3-2*f),to=mv.map.project(W[m.to]||m.at||m.it.c),a=mv.map.project(m.it.c),cx=a.x+(to.x-a.x)*e,cy=a.y+(to.y-a.y)*e,u=m.it.u,g={};
    for(var k in u)g[k]=u[k];g.ghost=true;g.fade=1-0.7*e;g.lab=null;g.c=[cx,cy];g.x=cx+(u.x-u.c[0]);g.y=cy+(u.y-u.c[1]);
    g.pts=m.it.pts.map(function(q){var p=mv.map.project(q);return [p.x+cx-a.x,p.y+cy-a.y]});L.push(g);mv.kick()});
  lastW={pos:W,ids:ids,items:items,sig:sig};lastT=t}
/* An orientation's crowded places (Morgan, 29 Nov 2026: "At Charleston and other cities where there are a number of units in the same area,
   offset the unit symbols and point to the location with a thin line"): units whose symbols would touch one another, or sit on a town or a
   clash, are set out on a ring around the spot, each with a thin line back to where it is. */
/* SR-53 (4 Dec 2026): where the sea is, from the reconstruction's sea areas, so that a fleet set out on a ring (SR-39) keeps to the water.
   Asked by screen point; answers are kept on a grid of about 500 m, as the ring asks again every frame. */
var SEAP=null,SEAC={};
function seaPolys(){if(SEAP)return SEAP;SEAP=[];var un=function(t){var o=[],x=0,y=0;String(t).split(';').forEach(function(q,i){var v=q.split(','),a=+v[0],c=+v[1];if(i){x+=a;y+=c}else{x=a;y=c}o.push([x/1e5,y/1e5])});return o};
  var put=function(R){var bb=[1e9,1e9,-1e9,-1e9];R[0].forEach(function(q){bb[0]=Math.min(bb[0],q[0]);bb[1]=Math.min(bb[1],q[1]);bb[2]=Math.max(bb[2],q[0]);bb[3]=Math.max(bb[3],q[1])});SEAP.push({r:R,bb:bb})};
  /* SR-53 for every war (12 Dec 2026, Morgan: "Naval units must either be in the ocean or a fresh body of water like a river or lake"): outside the
     Punic Wars the water is all the map draws as areas (sea, lakes, wide rivers), and today's water where the battle has no reconstruction of its
     own (pipeline/seamask.py water_of, which the exporter and the check use). The Punic Wars keep the sea alone, as built on 4 Dec. */
  (raw.reconstructions||[]).forEach(function(rc){(rc.features||[]).forEach(function(f){if(f.kind!=='sea'&&(GALLEY||(f.kind!=='water'&&f.kind!=='river')))return;if(f.shape!=='area'&&f.shape!=='areas')return;(f.shape==='areas'?f.at:[f.at]).forEach(function(a){put((Array.isArray(a)?a:[a]).map(un))})})});
  if(!SEAP.length&&!GALLEY)((raw.base||{}).areas||[]).forEach(function(a){if(a[0]==='water'&&a[2])put([un(a[2])])});return SEAP}
function inRing(p,r){var x=p[0],y=p[1],c=false;for(var i=0,j=r.length-1;i<r.length;j=i++){var a=r[i],b=r[j];if((a[1]>y)!==(b[1]>y)&&x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])c=!c}return c}
function atSeaLL(p){var k=Math.round(p[0]*200)+','+Math.round(p[1]*200);if(k in SEAC)return SEAC[k];
  var v=seaPolys().some(function(P){var b=P.bb;return p[0]>=b[0]&&p[0]<=b[2]&&p[1]>=b[1]&&p[1]<=b[3]&&inRing(p,P.r[0])&&!P.r.slice(1).some(function(h){return inRing(p,h)})});return (SEAC[k]=v)}
function wetXY(x,y){if(!seaPolys().length)return true;var q=mv.map.unproject([x,y]);return atSeaLL([q.lng,q.lat])}
function oriSpread(L){var z=mv.size(),obs=[],U=L.filter(function(u){return !u.noSym&&!u.ghost&&!u.line});if(!U.length)return;
  if(octlOn)OPL.forEach(function(p){if(vwOn&&!vwPlaceOk(p))return;var q=S(p.p);if(q[0]>-40&&q[1]>-40&&q[0]<z.w+40&&q[1]<z.h+40)obs.push(q)});   // in a page in views, only the places the view draws (Fix 7b)
  if(ocOn)OC.forEach(function(c){if(c.t>t+1e-6)return;var q=S(c.p);if(q[0]>-40&&q[1]>-40&&q[0]<z.w+40&&q[1]<z.h+40)obs.push(q)});
  /* A force on the march passes towns and clashes without stepping aside (30 Nov 2026, Morgan: "less jerky": a column swerved out and back
     at every town on its road); within 40 px of where it will halt it makes for its place there, so it arrives on the ring. */
  var key=gkey();U.forEach(function(u){var st=u.o.s||{},mov=st.kind==='moving';u._q=[u.c[0],u.c[1]];u._still=!mov;u._x0=u.x;u._y0=u.y;u._n0=u.nudged;
    if(mov&&st.k){var gd=geo(st.k,key);if(gd&&gd.length===1){var d=S(gd[0]);if(Math.hypot(d[0]-u.c[0],d[1]-u.c[1])<40){u._q=d;u._still=true}}}});
  var G=[],near=function(a,b,w){return Math.abs(a[0]-b[0])<(w||26)&&Math.abs(a[1]-b[1])<20},at=function(R,k,cx,cy){var a=-Math.PI*0.75+k*Math.PI/6;return [cx+Math.cos(a)*R,cy+Math.sin(a)*R*0.8]};
  U.forEach(function(u){var g=null;for(var i=0;i<G.length&&!g;i++)if(G[i].u.some(function(v){return near(u._q,v._q,symHW(u.o.tr)+symHW(v.o.tr))}))g=G[i];if(g)g.u.push(u);else G.push({u:[u]})});
  function setOut(g){var n=g.u.length,cx=0,cy=0,A=g.u.filter(function(u){return u._still});g.ring=false;g.u.forEach(function(u){u.x=u._x0;u.y=u._y0;u.nudged=u._n0});if(!A.length&&n<2)return;
    if(!A.length)A=g.u;A.forEach(function(u){cx+=u._q[0];cy+=u._q[1]});cx/=A.length;cy/=A.length;   // the ring stands round the forces at rest, so one marching up does not shift them
    var hitObs=obs.some(function(q){return Math.abs(q[0]-cx)<20&&Math.abs(q[1]-cy)<18});if(n<2&&!hitObs)return;
    var placed=[],free=function(x,y){return !obs.some(function(q){return Math.abs(q[0]-x)<20&&Math.abs(q[1]-y)<17})&&!placed.some(function(q){return Math.abs(q[0]-x)<36&&Math.abs(q[1]-y)<27})};
    g.ring=true;g.u.sort(function(a,b){return (SLOT[b.o.tr.id]?1:0)-(SLOT[a.o.tr.id]?1:0)||a.pr-b.pr}).forEach(function(u){var id=u.o.tr.id,pick=null,sl=id?SLOT[id]:null;
      var us=u.o.s||{},wet=GALLEY?(u.o.tr.branch==='nav'||!!(us.k&&us.k.ab&&us.kind!=='moving')):(u.o.tr.branch==='nav'||(!!u.o.tr.k&&afloat(u.o.tr,us)&&!ashore(u.o.tr,us,u.c))),ok=function(x,y){return free(x,y)&&(!wet||wetXY(x,y))};   // SR-53: a fleet's place on the ring is over the water; R-7: so is a force standing aboard at sea
      /* SR-39 amended (6 Dec 2026, C-6, Morgan: "Every war"): a force takes the free place on the ring nearest its own side of the spot, so
         the thin lines do not cross (at the end of 2c-1 Hannibal's camp lies on the battle-ahead mark, and the ring set him west of the lake
         and Flaminius east, the wrong way round). A force at the ring's own centre takes the places from above left, clockwise, as before. */
      var bx=u._q[0]-cx,by=(u._q[1]-cy)/0.8,brg=Math.hypot(bx,by)>3?Math.atan2(by,bx):null,off=function(k){var d=Math.abs(-Math.PI*0.75+k*Math.PI/6-brg)%(2*Math.PI);return d>Math.PI?2*Math.PI-d:d},ord=[0,1,2,3,4,5,6,7,8,9,10,11];
      if(brg!=null){ord.sort(function(a,b){return off(a)-off(b)||a-b});if(sl&&off(sl[1])>Math.PI/2)sl=null}   // a place kept from before on the far side is given up
      if(sl){var q=at(sl[0],sl[1],cx,cy);if(ok(q[0],q[1]))pick=q}   // a force keeps its place on the ring while it can: places changing hands made the symbols jump
      for(var R=44;R<=(wet?140:92)&&!pick;R+=16)for(var j=0;j<12&&!pick;j++){var k=ord[j],q2=at(R,k,cx,cy);if(ok(q2[0],q2[1])){pick=q2;if(id)SLOT[id]=[R,k]}}   // nearest its own side first (else from above left, round clockwise), then a wider ring
      if(!pick&&wet){pick=[u._x0,u._y0];if(id)delete SLOT[id]}   // no free water on the ring: the fleet stays at its berth
      if(!pick){pick=[cx,cy-44-placed.length*24];if(id)delete SLOT[id]}placed.push(pick);u.x=pick[0];u.y=pick[1];u.nudged=true})}
  G.forEach(setOut);
  for(var pass=0;pass<3;pass++){var again=false;   // a force whose symbol would lie on one already set out joins that ring (one marching past a force that stands beside a town)
    G.forEach(function(g){if(g.ring||g.gone)return;var h=null;G.forEach(function(r){if(h||!r.ring||r.gone)return;if(r.u.some(function(v){return g.u.some(function(u){return Math.abs(u.x-v.x)<27&&Math.abs(u.y-v.y)<21})}))h=r});
      if(h){g.gone=true;h.u=h.u.concat(g.u);setOut(h);again=true}});if(!again)break}
  G.forEach(function(g){if(!g.gone&&!g.ring)g.u.forEach(function(u){delete SLOT[u.o.tr.id]})});
  /* the offsets ease in and out (29 Nov 2026, Morgan: "more smoothly, not jerky"): a force set aside slides to its place and back instead of
     jumping, on a damped spring held to 50 px a second (25 while the force itself is marching) (30 Nov 2026: the slide had taken a third of a second, up to 500 px a second).
     Only on the map in play; a symbol drawn once (a hand-off, a still frame) takes its place at once. */
  if(L===lastSpreadL)return;var now=performance.now(),gap=sprT?now-sprT:1e9,dt=Math.min(100,gap)/1000,snap=gap>300,W=4.5,VM=50,live={},moving=false;sprT=now;
  U.forEach(function(u){var id=u.o.tr.id;if(!id)return;live[id]=1;var tx=u.x-u.c[0],ty=u.y-u.c[1],q=SPR[id];if(!q||snap)q=SPR[id]={o:[tx,ty],v:[0,0]};
    else{q.v[0]+=(W*W*(tx-q.o[0])-2*W*q.v[0])*dt;q.v[1]+=(W*W*(ty-q.o[1])-2*W*q.v[1])*dt;var sp=Math.hypot(q.v[0],q.v[1]),vm=(u.o.s&&u.o.s.kind==='moving')?VM/2:VM;if(sp>vm){q.v[0]*=vm/sp;q.v[1]*=vm/sp}
      q.o[0]+=q.v[0]*dt;q.o[1]+=q.v[1]*dt;if(Math.abs(tx-q.o[0])<0.3&&Math.abs(ty-q.o[1])<0.3&&sp<2){q.o=[tx,ty];q.v=[0,0]}else moving=true}
    u.x=u.c[0]+q.o[0];u.y=u.c[1]+q.o[1];u.nudged=Math.hypot(q.o[0],q.o[1])>4});
  Object.keys(SPR).forEach(function(id){if(!live[id]){delete SPR[id];delete SLOT[id]}});if(moving)mv.kick()}
var SPR={},SLOT={},sprT=0,lastSpreadL=null,LABS={};
/* Units standing on one spot together (Morgan, 29 Nov 2026, Guilford: "Greene's unit expands to a number of his smaller units all at once.
   This should be done smoothly"): two or more units on the same point under one higher unit are drawn as that unit, one symbol, until they
   move apart; each then comes out of it as it marches off, instead of the whole pile being stacked on the map at once. */
/* What came next (29 Nov 2026, Morgan, Guilford: "continue to show Greene's route of retreat going off the map. Zoom out to Speedwell Iron
   Works ... And show Cornwallis retreating back towards Wilmington"): playback.after draws dated routes after the battle, from `from` on the
   clock: dashed, in the side's colour, each stop with its date, growing over grow_seconds; the camera widens to `view` once. Each route
   carries its sources, method and confidence (inferred and low unless a source describes the road). */
var AF=P.after&&P.after.routes&&P.after.routes.length?P.after:null,afT0=0,afCam=false;
function afterSvg(L){if(!AF||landing)return '';var t0=B.time(AF.from);if(t<t0-1e-6){afT0=0;afCam=false;return ''}
  var run=clk&&clk.playing;if(KS&&run&&!afT0&&follow&&(KS.mv||KS.sec!==kbSec(t)))return '';   // Fix 19: the routes grow once the camera stands
  if(run&&!afT0)afT0=Date.now();var f=afT0?Math.min(1,(Date.now()-afT0)/(1000*(AF.grow_seconds||5))):1;if(f<1)mv.kick();
  if(run&&!afCam&&AF.view&&!KS){afCam=true;fpause=Date.now()+1e9;goal=mv.cameraFor(B.box(AF.view),{t:60,b:40,l:30,r:30});goalK=0.025}   // 5 Dec 2026 (SR-58): `view` is [west, south, east, north], as a preset is; read as a box in the frame's own metres it sent the camera to its closest zoom on the frame's corner (Guilford Courthouse: a 10-yard bar at 16:05) instead of widening to the routes
  var h='',z=mv.size();AF.routes.forEach(function(r){var V=r.path.map(function(q){return B.fromLL(q)}),pts=subPath(V,f).map(S),lk=look({side:(raw.sides.filter(function(q){return q.id===r.side||q.code===r.side})[0]||{}).code});
    if(pts.length<2)return;var d=pts.map(function(p,i){return (i?'L':'M')+f1(p[0])+' '+f1(p[1])}).join(''),e=pts[pts.length-1],e0=pts[pts.length-2],an=Math.atan2(e[1]-e0[1],e[0]-e0[0])*180/Math.PI;
    h+='<g class="after" style="pointer-events:none"><path d="'+d+'" fill="none" stroke="var(--u-halo)" stroke-width="6" stroke-linecap="round"/><path d="'+d+'" fill="none" style="stroke:'+lk.col+'" stroke-width="3.2" stroke-dasharray="9 6" stroke-linecap="round"/>'+
      '<path transform="translate('+f1(e[0])+' '+f1(e[1])+') rotate('+f1(an)+')" d="M2 0L-11 -7L-8 0L-11 7Z" style="fill:'+lk.col+'" stroke="var(--u-halo)" stroke-width="1.5"/></g>';
    var done=vlen(subPath(V,f));
    (r.stops||[]).forEach(function(st){var at=B.fromLL(st.at),q=S(at),k=0,bd=1e18;V.forEach(function(v,i){var dd=Math.hypot(v[0]-at[0],v[1]-at[1]);if(dd<bd){bd=dd;k=i}});
      var on=q[0]>-20&&q[1]>-20&&q[0]<z.w+20&&q[1]<z.h+20,reached=f>=1||done+1>=vlen(V.slice(0,k+1));   // a stop shows once the line has reached it
      if(!reached)return;
      if(on){h+='<circle cx="'+f1(q[0])+'" cy="'+f1(q[1])+'" r="3.6" style="fill:'+lk.col+'" stroke="var(--u-halo)" stroke-width="1.5"/>';var w=st.text.length*6.4,rr=[q[0]+7,q[1]-6,q[0]+9+w,q[1]+10];if(!L.hit(rr)){L.keep(rr);h+='<text class="opl" x="'+f1(q[0]+8)+'" y="'+f1(q[1]+5)+'">'+esc(st.text)+'</text>'}}
      else if(st.far&&f>=1)h+=farName({t:st.text,p:at},L,z)});
    if(f>=1&&r.label){var m=pts[Math.floor(pts.length*0.35)]||pts[0],w2=r.label.length*6.6,r2=[m[0]+10,m[1]-22,m[0]+12+w2,m[1]-6];if(!L.hit(r2)){L.keep(r2);h+='<text class="ulab" x="'+f1(m[0]+10)+'" y="'+f1(m[1]-9)+'">'+esc(r.label)+'</text>'}}});
  return h}
function stackFold(L){if(base.own)return;var P2=L.filter(function(u){return u.o.tr.id&&!u.noSym&&!u.line&&!u.ghost&&!u.o.tr.formation&&!(KS&&kbDeploys()&&KS.A.col[u.o.tr.id])&&!u.o.kb}),done={};
  var key=function(x){var st=x.o.s,k=st.kind==='moving'&&st.from?st.from:st.k;return k&&k.id};   // the row they stand on, or set out from, together
  P2.forEach(function(u,i){if(done[i]||!key(u))return;var g=[u];P2.forEach(function(v,j){if(j>i&&!done[j]&&key(v)===key(u)&&g.some(function(w){return Math.hypot(v.c[0]-w.c[0],v.c[1]-w.c[1])<12})){g.push(v);done[j]=1}});if(g.length<2)return;   // on one row, within a symbol's width of one another
    var chains=g.map(function(x){return [x.o.tr.unit].concat(parentsOf(x.o.tr.unit))}),top=null;   // a unit counts as under itself
    for(var k=0;k<chains[0].length&&!top;k++){var a=chains[0][k];if(chains.every(function(c){return c.indexOf(a)>=0})&&B.units[a])top=a}
    if(!top)return;var tu=B.units[top],lab=tu.label||tu.name,tr0=g[0].o.tr,own=g.filter(function(x){return x.o.tr.unit===top})[0]||L.filter(function(x){return x.o.tr.unit===top&&!x.noSym&&Math.hypot(x.c[0]-u.c[0],x.c[1]-u.c[1])<40})[0];
    g.forEach(function(x){if(x!==own)x.noSym=true});if(own)return;   // the higher unit's own symbol is there still: they fold into it
    L.push({o:{tr:{id:'',unit:top,label:lab,side:tr0.side,nation:tr0.nation,ech:String(tu.echelon||'brigade').toLowerCase(),branch:tr0.branch,parent:''},s:{kind:g[0].o.s.kind,k:g[0].o.s.k}},
      pts:[u.c],len:0,c:u.c,x:u.x,y:u.y,low:g[0].low,txt:lab+(g[0].low?' ?':''),w:(lab.length+2)*7.1+6,pr:0,nudged:false,line:false})})}
/* SR-69 (N-5, 9 Dec 2026; Morgan, second map review: "For all Punic Wars, echelon level-of-detail by zoom: overlapping same-side units show as
   the higher unit when zoomed out and as deployed constituents when zoomed in"; Step 0: "Overlap over a third"; all Punic battle pages). On a
   battle page with playback.levels.overlap set (preset punic-wars), units of one side whose marks overlap by more than that share of a mark
   (the footprint the spread test below uses, 28 by 21 px) are drawn as the highest unit they share, the army: one mark where theirs would
   sit, with its name when all its parts on the map are in the group, else named by its parts (D-110). Their lines stay as its front; their own marks and
   names go. As the reader zooms in, or the parts move apart (a deployment), they come out of it again. The swap slides over
   levels.swap_seconds (0.7) of the wall clock and never holds the clock. A pair once folded parts again only when it overlaps by less than
   half the share, so a mark at the edge does not flicker. A part that a box is about (its own box: a retreat, a merge, an exit, a callout),
   and the part picked, stay out while that box shows (a phase's box points at its rows' places, folded or not). Tapping the mark zooms in
   on it until it opens. Before this a battle folded only by groups (a whole side, below a fixed zoom) and SR-40 (parts on one row). */
/* D-111 (24 Dec 2026; Morgan: "Build out for all wars"): levels.to "nearest". The Punic armies are one level deep (an army and its bodies), so
   "their army's mark" was also the nearest unit above them. A war with corps, divisions and brigades folds marks into the nearest unit above
   them all (two brigades of one division into that division, not into the army), and only marks that share their highest unit fold together
   (a unit counts as under itself, so a brigade's own mark takes in its regiments'). Unset: the highest unit, as built. */
var LVL=(!ORI&&!KB&&P.levels&&+P.levels.overlap>0)?P.levels:null;   // not on a battle with the box of key events (D-111, 24 Dec 2026): from a chapter such a page sets out its own column, deployment and close (views.deploy, views.close), and the fold fought with them at Guilford
var LV_SW=LVL?(+LVL.swap_seconds||0.7)*1000:700,LV_NEAR=!!(LVL&&LVL.to==='nearest'),LV_F={},LV_K={},LV_M={},LV_TS=0;
function lvShare(a,b){var ox=Math.max(0,28-Math.abs(a.x-b.x)),oy=Math.max(0,21-Math.abs(a.y-b.y));return ox*oy/(28*21)}
function lvBoxed(){var o={};LC_MOM.forEach(function(m){if(!m.on||m.ev||m.clash||!m.tr||m.kind==='mark'||lcOp(m)<=0)return;o[m.tr.id]=1});return o}
function lvEvOp(u){var v=0;(u.lvKids||[]).forEach(function(id){v=Math.max(v,evOp(id))});return v||1}
function lvParts(g){   // D-110 (Morgan, 9 Dec 2026: "Name each group by its parts"): a group that is part of an army is named by its parts, in the battle
  // file's order, each name once ("Hastati, Principes"); past three names, the first two and how many more
  var ord={};B.tracks.forEach(function(tr,i){ord[tr.id]=i});var nm=[];g.slice().sort(function(a,b){return ord[a.o.tr.id]-ord[b.o.tr.id]}).forEach(function(u){var l=u.o.tr.label;if(nm.indexOf(l)<0)nm.push(l)});
  return nm.length<=3?nm.join(', '):nm.slice(0,2).join(', ')+' and '+(nm.length-2)+' more'}
function levelFold(L){if(!LVL||base.own)return;var now=Date.now(),dt=LV_TS?Math.min(250,now-LV_TS):0;LV_TS=now;
  var bx=lvBoxed(),C=L.filter(function(u){var tr=u.o.tr;return tr.id&&tr.unit&&!u.noSym&&!u.ghost&&!tr.formation&&!tr.loose&&!tr.lv&&tr.id!==sel&&!bx[tr.id]&&!u.port}),top={};
  C.forEach(function(u){var ps=parentsOf(u.o.tr.unit);top[u.o.tr.id]=ps.length?ps[ps.length-1]:(LV_NEAR?u.o.tr.unit:null)});
  // the marks as nodes: a part, or a group already folded; two nodes of one army whose marks overlap by more than the share become one,
  // at the middle of their parts, until no two do (so a folded group also takes in a part its own mark now covers). Nodes holding parts that
  // were folded together in the frame before join at half the share (no flicker at the edge). A folded group's mark takes in any mark of its
  // own army it touches at all, and two folded marks of one army within half a mark (about two marks' height) of touching become one: two marks of one army side by
  // side read as two armies (seen at the Trebia's camps at 2 km).
  var S0=+LVL.overlap,was={},N=C.map(function(u){var id=u.o.tr.id;if(LV_F[id]&&LV_K[id])was[id]=LV_K[id];return {g:[u],x:u.x,y:u.y,tp:top[id],sd:u.o.tr.side}});
  var tied=function(a,b){for(var i=0;i<a.g.length;i++){var ka=was[a.g[i].o.tr.id];if(!ka)continue;for(var j=0;j<b.g.length;j++)if(was[b.g[j].o.tr.id]===ka)return true}return false};
  for(var go=true;go;){go=false;var bi=-1,bj=-1,bs=0;
    for(var i=0;i<N.length;i++)for(var j=i+1;j<N.length;j++){var a=N[i],b=N[j];if(a.sd!==b.sd||!a.tp||a.tp!==b.tp)continue;var both=a.g.length>1&&b.g.length>1,sh=both?(Math.abs(a.x-b.x)<42&&Math.abs(a.y-b.y)<40?1:0):lvShare(a,b),need=both?0.5:(a.g.length>1||b.g.length>1)?0.02:tied(a,b)?S0*0.5:S0;if(sh>need&&sh-need>bs){bs=sh-need;bi=i;bj=j}}
    if(bi>=0){var A=N[bi],Bn=N[bj],g=A.g.concat(Bn.g),x=0,y=0;g.forEach(function(u){x+=u.x;y+=u.y});N[bi]={g:g,x:x/g.length,y:y/g.length,tp:A.tp,sd:A.sd};N.splice(bj,1);go=true}}
  var G={},want={},inL={};N.forEach(function(n,i){G[i]=n.g});
  Object.keys(G).forEach(function(r){var g=G[r];if(g.length<2)return;var tp=top[g[0].o.tr.id],own=false;
    if(LV_NEAR){var chains=g.map(function(u){return [u.o.tr.unit].concat(parentsOf(u.o.tr.unit))});for(var ci=0;ci<chains[0].length;ci++){var ca=chains[0][ci];if(B.units[ca]&&chains.every(function(c){return c.indexOf(ca)>=0})){tp=ca;break}}
      own=g.some(function(u){return u.o.tr.unit===tp})}   // the nearest unit above them all; `own`: its own mark is one of them, so the group takes its name
    var ids=g.map(function(u){return u.o.tr.id}).sort(),key='LV:'+tp+':'+ids[0],x=0,y=0;
    g.forEach(function(u){x+=u.x;y+=u.y;want[u.o.tr.id]=key});x/=g.length;y/=g.length;var ll=mv.map.unproject([x,y]),tu=B.units[tp]||{},all=0;
    B.tracks.forEach(function(tr){if(tr.side===g[0].o.tr.side&&!tr.loose){var p=parentsOf(tr.unit);if((LV_NEAR?[tr.unit].concat(p).indexOf(tp)>=0:(p.length&&p[p.length-1]===tp))&&stateAt(tr,t,gkey()))all++}});   // the army's parts on the map now
    var nm=tu.label||tu.name||tp,lab=(own||g.length>=all)?nm:lvParts(g),mov=g.filter(function(u){return u.o.s.kind==='moving'}).length,br={};g.forEach(function(u){br[u.o.tr.branch]=1});
    LV_M[key]={ll:[ll.lng,ll.lat],top:tp,lab:lab,low:g.every(function(u){return u.low}),kind:mov===g.length?'moving':'stated',side:g[0].o.tr.side,nation:g[0].o.tr.nation,
      ech:String(tu.echelon||'army').toLowerCase(),branch:Object.keys(br).length===1?Object.keys(br)[0]:'inf',kids:ids}});
  L.forEach(function(u){var id=u.o.tr.id;if(!id||u.o.tr.lv)return;inL[id]=1;if(want[id])LV_K[id]=want[id];if(!want[id]&&!LV_F[id])return;
    var f=LV_F[id]||0,goal=want[id]?1:0,st=dt/LV_SW;f=goal>f?Math.min(goal,f+st):Math.max(goal,f-st);if(dt===0&&goal===1&&!f)f=1;   // the first frame drawn (a link, a jump) opens on the fold, not on a slide
    LV_F[id]=f;if(f>0&&f<1)mv.kick();if(f<=0){delete LV_F[id];return}
    var m=LV_M[LV_K[id]];if(!m)return;var q=mv.map.project(m.ll),e=ease(f);u.x+=(q.x-u.x)*e;u.y+=(q.y-u.y)*e;u.lvFade=1-e;u.lvF=f;if(f>=1){u.noSym=true;u.lvIn=LV_NEAR}});   // lvIn (D-111): folded by its level, so still on the map for SR-40's breakouts and merges   // N-6 (9 Dec 2026): the mark fades into the army's, its line stays (SR-69 rule 1: "Their lines stay drawn, as the army's front"); before, the line faded with the mark, so at Ecnomus the wedge's base and rear vanished once folded
  Object.keys(LV_F).forEach(function(id){if(!inL[id])delete LV_F[id]});
  var op={};Object.keys(LV_F).forEach(function(id){var k=LV_K[id];if(k)op[k]=Math.max(op[k]||0,ease(LV_F[id]))});
  Object.keys(op).forEach(function(key){var m=LV_M[key];if(!m||op[key]<=0.01)return;var q=mv.map.project(m.ll),tx=m.lab+(m.low&&!compact?' ?':'');
    L.push({o:{tr:{id:key,unit:m.top,label:m.lab,side:m.side,nation:m.nation,ech:m.ech,branch:m.branch,parent:'',lv:true},s:{kind:m.kind,k:{oc:m.low?'low':'high'}}},
      pts:[[q.x,q.y]],len:0,c:[q.x,q.y],x:q.x,y:q.y,low:m.low,txt:tx,w:tx.length*(compact?6.7:7.1)+6,pr:2,nudged:false,line:false,fade:op[key],lvKids:m.kids})})}
/* SR-62 (5 Dec 2026, C-3 of Morgan's review of Chapter 2, TB6: "Why do the Carthaginian symbols flip sides in phase 7?"): which side of its
   line a unit's frame sits on. Until now it was worked out afresh in every frame, away from the nearest enemy then on the map, so a frame jumped
   to the other side of its line whenever the enemy moved, broke or left (the Trebia at 06:00: the Roman wings go and six Carthaginian frames turn
   to their front). rules.frame_side "row": the side is the line's rear, set once for each row: at the unit's first row drawn as a line, away
   from the nearest enemy in the middle of that row's own time (when the moves into it are made) (else the battle's rear, else the east, as before); at each later row, the side nearest the
   rear it had at the row before, so it turns with the line and never jumps; on a row that turns the line through about a right angle (no
   side is nearer), the nearest enemy at that row's time decides again. A row that says the body faced about (Positions column faced_about,
   step field `about`) puts it on the other side. Between two rows whose rears differ, the frame goes round from the one rear to the other as the body moves (it is not held square to the
   line on the way), so it never crosses the line. */
var SIDE_ROW=RU.frame_side==='row';
function rowIdx(tr,k){if(k._i==null)tr.k.forEach(function(x,i){x._i=i});return k._i}
function rowRear(tr,i,key){var k=tr.k[i];if(!k)return null;var R=k._rear||(k._rear={});if(R[key]!==undefined)return R[key];R[key]=null;
  var g=geo(k,key);if(!g||g.length<2||plen(g)<1)return null;var m=WM.along(g,0.5),n=[-m.v[1],m.v[0]],pv=null;
  for(var j=i-1;j>=0&&!pv;j--)pv=rowRear(tr,j,key);
  var away=function(){var b=null,bd=1e18;B.tracks.forEach(function(o){if(o.side===tr.side||o.parent)return;var s=stateAt(o,(k.t0+Math.max(k.t0,k.t1))/2,key);if(!s||!s.g||s.hid)return;
      s.g.forEach(function(p){var d=Math.hypot(p[0]-m.p[0],p[1]-m.p[1]);if(d<bd){bd=d;b=p}})});
    if(b)return (n[0]*(b[0]-m.p[0])+n[1]*(b[1]-m.p[1])>0)?-1:1;
    if(P.rear&&key==='g'){var r=B.fromLL(P.rear.at),dot=n[0]*(r[0]-m.p[0])+n[1]*(r[1]-m.p[1]);return ((dot<0)===(tr.side===P.rear.side))?-1:1}
    return n[0]<0?-1:1},
    sg;
  if(pv){var d=n[0]*pv[0]+n[1]*pv[1];sg=Math.abs(d)<0.25?away():(d<0?-1:1);if(k.about)sg=-(d<0?-1:1)}else sg=away();
  return (R[key]=[n[0]*sg,n[1]*sg])}
function rearOn(tr,s){var key=gkey(),r=rowRear(tr,rowIdx(tr,s.k),key),f=s.from&&s.from!==s.k?rowRear(tr,rowIdx(tr,s.from),key):null,c=cen(s.g),a=S(c),scr=function(v){var b=S([c[0]+v[0]*50,c[1]+v[1]*50]),dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy);return l>1e-9?[dx/l,dy/l]:null};
  if(!r)r=f;if(!r)return null;
  if(f&&f!==r&&r[0]*f[0]+r[1]*f[1]<0.7){   // on the way from one row to the next, and the two rears differ: the frame goes round from the one to the other as the body moves, never across the line
    var ga=geo(s.from,key),gb=geo(s.k,key),u=0.5;if(ga&&gb){var A=cen(ga),Bq=cen(gb),dx=Bq[0]-A[0],dy=Bq[1]-A[1],d2=dx*dx+dy*dy;if(d2>1)u=Math.max(0,Math.min(1,((c[0]-A[0])*dx+(c[1]-A[1])*dy)/d2))}
    var bx=(1-u)*f[0]+u*r[0],by=(1-u)*f[1]+u*r[1],bl=Math.hypot(bx,by);if(bl<0.25)return {v:scr(u<0.5?f:r),free:true};return {v:scr([bx/bl,by/bl]),free:true}}
  return {v:scr(r),free:false}}
/* A symbol set aside to make room slides there and back, on a battle opened alone (27 Dec 2026, D-453, D-540; Morgan: "Fix now", and his rule of 24 Nov: symbols move
   smoothly, with no jumping). rules.set_aside "slide", off unless set. From a chapter the box of key events does this itself (views.all glide, kbGlide), and an
   orientation has its own (oriSpread); all this does is ease how far a box is set aside from where the layout first puts it, on the same spring as kbGlide. The
   unit's place, its line and its dot stay where the record puts them, and the slides of a fold (levels) and of a break-out run as they did. After a seek, or a
   gap in the drawing, a box is put straight in its place. */
var ASIDE=!ORI&&!KB&&RU.set_aside==='slide',AS_Q={},AS_T=0,AS_t=null,AS_DT=0;
/* one step of the damped spring, held to 60 px a second: q {o: offset, v: speed} makes for (tx, ty); true while it is on its way */
function glideStep(q,tx,ty,dt){var W=5,VM=60;q.v[0]+=(W*W*(tx-q.o[0])-2*W*q.v[0])*dt;q.v[1]+=(W*W*(ty-q.o[1])-2*W*q.v[1])*dt;var sp=Math.hypot(q.v[0],q.v[1]);if(sp>VM){q.v[0]*=VM/sp;q.v[1]*=VM/sp}
  q.o[0]+=q.v[0]*dt;q.o[1]+=q.v[1]*dt;if(Math.abs(tx-q.o[0])<0.3&&Math.abs(ty-q.o[1])<0.3&&sp<2){q.o=[tx,ty];q.v=[0,0];return false}return true}
function asideStart(L){var now=Date.now(),gap=now-AS_T;AS_DT=Math.min(100,gap)/1000;if(gap>400||(AS_t!=null&&t!==AS_t&&!(clk&&clk.playing&&t>AS_t&&t-AS_t<30)))AS_Q={};AS_T=now;AS_t=t;
  var on={};L.forEach(function(u){u.at=[u.x,u.y];if(!u.seat)u.seat=[0,0];if(u.o.tr.id)on[u.o.tr.id]=1});
  groupCarry(L,AS_Q,on)}
/* a group's mark is named by its parts, so it takes a new name as one joins or leaves: it goes on from where the mark it replaces was drawn */
function groupCarry(L,Q,on){L.forEach(function(u){var id=u.o.tr.id;if(!u.lvKids||Q[id])return;
    Object.keys(Q).some(function(k){var q=Q[k];if(on[k]||!q.kids||!q.kids.some(function(x){return u.lvKids.indexOf(x)>=0}))return false;Q[id]=q;delete Q[k];return true})})}
/* the i-th symbol steps aside for those placed before it (the layout's own rule, for every battle) */
function makeRoom(L,i){var a=L[i];for(var pass=0;pass<4;pass++){var moved=false;for(var j=0;j<i;j++){var b=L[j];if(a.noSym||b.noSym||a.ghost||b.ghost||a.o.kb||b.o.kb)continue;var ww=symHW(a.o.tr)+symHW(b.o.tr);if(Math.abs(a.x-b.x)<ww+1&&Math.abs(a.y-b.y)<21){var sx=a.x>=b.x?1:-1,sy=a.y>=b.y?1:-1;if(Math.abs(a.x-b.x)>Math.abs(a.y-b.y))a.x=b.x+sx*(ww+2);else a.y=b.y+sy*22;a.nudged=true;moved=true}}if(!moved)break}}
/* a box keeps the side it stepped aside to: the same rule is asked again from where it was sent in the frame before, a little nearer its own place (so it comes
   home as room opens), and that answer stands unless the fresh one leaves it AS_KEEP px nearer its place, or the kept side has no room and the fresh one has.
   Without it two boxes passing one another change sides every few frames, and the slide hangs between the two, over its neighbour. */
var AS_KEEP=14;
function asideHold(L,i){var a=L[i],id=a.o.tr.id,q=id&&AS_Q[id],h=q&&q.h;if(!h||a.noSym||a.ghost||Math.hypot(h[0],h[1])<1)return;
  var x=a.x,y=a.y,n=a.nudged,far=function(){return Math.hypot(a.x-a.at[0],a.y-a.at[1])},d=far(),tight=!roomFor(L,i);a.x=a.at[0]+h[0]*0.85;a.y=a.at[1]+h[1]*0.85;makeRoom(L,i);
  if(far()<=d+AS_KEEP&&(roomFor(L,i)||tight))a.nudged=n||far()>4;else{a.x=x;a.y=y;a.nudged=n}}
function roomFor(L,i){var a=L[i];for(var j=0;j<i;j++){var b=L[j];if(b.noSym||b.ghost)continue;if(Math.abs(a.x-b.x)<symHW(a.o.tr)+symHW(b.o.tr)+1&&Math.abs(a.y-b.y)<21)return false}return true}
/* the slide: `seat`, where the box sits beside its own line, and the room it makes are one offset from the unit's true place, and that offset eases (so a box that
   swings round as a column opens into line slides too). `away`: it was set aside, so the thin line to its place stays until it is home. */
function asideGlide(L){var live={},mov=false;
  L.forEach(function(u){var id=u.o.tr.id;if(!id||u.noSym||u.ghost)return;live[id]=1;var h=[u.x-u.at[0],u.y-u.at[1]],tx=u.seat[0]+h[0],ty=u.seat[1]+h[1],q=AS_Q[id];if(!q)q=AS_Q[id]={o:[tx,ty],v:[0,0]};
    q.h=h;q.kids=u.lvKids;if(Math.hypot(h[0],h[1])>4)q.away=true;if(glideStep(q,tx,ty,AS_DT))mov=true;var ax=q.o[0]-u.seat[0],ay=q.o[1]-u.seat[1];u.x=u.at[0]+ax;u.y=u.at[1]+ay;
    if(q.away){if(Math.hypot(ax,ay)>4)u.nudged=true;else q.away=false}});
  Object.keys(AS_Q).forEach(function(id){if(!live[id])delete AS_Q[id]});if(mov)mv.kick()}
/* A name keeps the side of its symbol it stands on, and when it must change it fades out and in (31 Dec 2026, D-542; Morgan: "Fix it", and his rule of 24 Nov: nothing
   pops or jumps). rules.name_side "hold", off unless set; for a battle opened alone, as set_aside above. The layout gives every name four places (C, in layout: right, left,
   under, over). Without this a name left its place in the frame anything touched it, and was drawn at another in the same frame. With it:
     - a name stands where it is until something has lain more than `touch` px over it for `hold` seconds on end;
     - it then fades out, and in again, `fade` seconds each, at a place that has been clear for `free` seconds, with `clear` px round it if there is one such. The side it
       has just left counts only once it has been clear for `back` seconds;
     - with nowhere to go it stays `drop` seconds, then fades out until a place is clear. A name that is always drawn (names forced close in) stays instead; after `stuck`
       seconds it goes to the right, where it is drawn without this, if it is covered there `less` times less.
   It fades and does not slide: the straight way between any two of the four places runs over the name's own symbol. A name comes onto the map with its symbol, and fades as
   its symbol folds into a group's mark. After a jump in time names are put straight in their places. Ships' names, and names a view places (label_side), keep the old rule.
   The figures are measured (Cowpens and Guilford Courthouse, claude/names-hold-d542-outcome.md). */
var NAMES=!ORI&&!KB&&RU.name_side==='hold',NM={hold:0.8,drop:1.2,touch:3,clear:3,free:0.2,back:1,fade:0.24,stuck:2.5,less:2},NM_Q={},NM_T=0,NM_t=null,NM_DT=0,NM_GO=false;
function namesStart(L){var now=Date.now();NM_DT=Math.min(100,now-NM_T)/1000;if(NM_t!=null&&t!==NM_t&&!(clk&&clk.playing&&t>NM_t&&t-NM_t<30))NM_Q={};NM_T=now;NM_t=t;NM_GO=false;
  var on={};L.forEach(function(u){if(!u.ghost)on[nmKey(u)]=1});groupCarry(L,NM_Q,on);
  Object.keys(NM_Q).forEach(function(id){if(!on[id])delete NM_Q[id]})}
/* what a name is remembered by: its symbol's id, or, for the one symbol of units standing on one spot (stackFold), which has none, its unit */
function nmKey(u){return u.o.tr.id||'S:'+(u.o.tr.unit||u.o.tr.label)}
/* one name: its place (u.lab) and strength (u.labOp). `ok(k, g)`: place k is on the map and nothing lies within g px of it (g under 0: nothing lies that far into it); `lap(k)`: how much of
   place k is covered, in square px; `must`: the name is always drawn. q: s the side it stands on (-1 off), op its strength, blk how long it has been covered, to where it goes,
   from the side it left, fr and cl how long each place has been free, and clear */
function nameHold(u,C,ok,lap,must){var id=nmKey(u),q=NM_Q[id],dt=NM_DT,go=-1,fold=u.lvF>0;u.labOp=null;
  var first=function(gs){gs.some(function(g){return [LABS[id],0,1,2,3].some(function(i){if(i>=0&&i<4&&ok(i,g)){go=i;return true}return false})});return go};
  if(!q){q=NM_Q[id]={s:-1,op:0,blk:0,out:false,from:-1,cl:[0,0,0,0],fr:[0,0,0,0]};if(fold)return;   // its symbol is new on the map: the name comes with it, on the side it had if that is clear
    first([NM.clear,0]);if(go<0&&must)go=0;if(go>=0){q.s=go;q.op=1}}
  else{[0,1,2,3].forEach(function(k){q.fr[k]=ok(k,0)?q.fr[k]+dt:0;q.cl[k]=q.fr[k]&&ok(k,NM.clear)?q.cl[k]+dt:0});
    var best=function(){var b=-1;[q.cl,q.fr].some(function(T){[0,1,2,3].forEach(function(i){if(i===q.s||T[i]<(i===q.from?NM.back:NM.free))return;if(b<0||T[i]>T[b]+NM.back)b=i});return b>=0});return b};
    if(q.s>=0&&!q.out){q.blk=ok(q.s,-NM.touch)?0:q.blk+dt;var to=q.blk>=NM.hold?best():-1;if(to<0&&must&&q.blk>=NM.stuck&&q.s&&lap(0)<=lap(q.s)/NM.less)to=0;if(fold||to>=0||(q.blk>=NM.drop&&!must)){q.out=true;q.to=to}else{if(q.blk&&q.blk<=NM.stuck)NM_GO=true;if(q.op<1){q.op=Math.min(1,q.op+dt/NM.fade);NM_GO=true}}}
    if(q.out){q.op-=dt/NM.fade;NM_GO=true;if(q.op<=0.01){q.op=0;q.out=false;q.blk=0;q.from=q.s;q.s=-1;if(!fold){if(q.to>=0&&ok(q.to,-NM.touch))go=q.to;else if((go=best())<0&&must)go=q.to>=0?q.to:q.from}}}
    if(q.s<0){if(fold)return;if(go<0)go=best();if(go<0)first([NM.clear,0]);if(go<0&&must)first([-NM.touch]);if(go<0&&must)go=0;
      if(go>=0){q.s=go;q.op=Math.min(1,dt/NM.fade)}if(go>=0||q.fr.some(function(f){return f>0&&f<=NM.back}))NM_GO=true}}
  if(q.s<0)return;LABS[id]=q.s;var c=C[q.s],tx=c[5]-u.x,ty=c[6]-u.y,g=q.g;   // its frame grows or shrinks (a group's mark, as a part joins): the name slides after its edge
  if(!g||g.s!==q.s)g=q.g={s:q.s,o:[tx,ty],v:[0,0]};if(glideStep(g,tx,ty,dt))NM_GO=true;var dx=g.o[0]-tx,dy=g.o[1]-ty;
  u.lab=dx||dy?[c[0]+dx,c[1]+dy,c[2]+dx,c[3]+dy,c[4],c[5]+dx,c[6]+dy]:c;if(q.op<1)u.labOp=q.op}
function labOp(u){return u.labOp==null?'':' opacity="'+u.labOp.toFixed(2)+'"'}
function layout(sc){
  var L=[],Zs=mv.size(),rear=(P.rear&&!base.own)?S(B.fromLL(P.rear.at)):null,ag={},FOES=[],reach=(compact?8000:2500)*(base.own?0.5:sNow);   // how far off an enemy still decides which way a line faces (screen px)
  sc.forEach(function(o){if(o.s.g&&!o.hidden)o.s.g.forEach(function(p){FOES.push([o.tr.side,S(p)])})});
  function nearFoe(side,c){var b=null,bd=reach;FOES.forEach(function(f){if(f[0]===side)return;var d=Math.hypot(f[1][0]-c[0],f[1][1]-c[1]);if(d<bd){bd=d;b=f[1]}});return b}
  sc.forEach(function(o){ if(!o.drawn) return; var tr=o.tr;
    for(var gi=0;gi<(P.groups||[]).length;gi++){var G=P.groups[gi]; // zoomed right out, a group of units is one symbol
      if(!base.own&&sNow<G.below&&tr.side===G.side&&(G.except||[]).indexOf(tr.id)<0){(ag[gi]=ag[gi]||[]).push(S(cen(o.s.g)));return}}
    var pts=o.s.g.map(S),len=plen(pts),m=WM.along(pts,0.5),c=m.p,nx=tr.nudge?tr.nudge[0]:0,ny=tr.nudge?tr.nudge[1]:0,x=c[0]+nx,y=c[1]+ny,sn=null;
    if(len>7){var px=-m.v[1],py=m.v[0],rr=SIDE_ROW&&o.s.k?rearOn(tr,o.s):null,foe=rr?null:nearFoe(tr.side,c); // the symbol sits behind its line: on the side away from the nearest enemy,
      if(rr&&rr.v&&rr.free){px=rr.v[0];py=rr.v[1];x+=px*21;y+=py*17}   // SR-62: between two rows with different rears, round from the one to the other
      else if(rr&&rr.v){var dd=px*rr.v[0]+py*rr.v[1];if(dd<0){px=-px;py=-py;dd=-dd}
        if(dd<0.6){var ww=Math.max(0,Math.min(1,(dd-0.2)/0.4)),vx=px*ww+rr.v[0]*(1-ww),vy=py*ww+rr.v[1]*(1-ww),vl=Math.hypot(vx,vy)||1;px=vx/vl;py=vy/vl}   // the line turned nearly across its rear (on its way between rows): the frame leans to the rear, so it never swaps sides
        x+=px*21;y+=py*17}   // SR-62: on the rear its row gives it
      else if(foe){if(px*(foe[0]-c[0])+py*(foe[1]-c[1])>0){px=-px;py=-py}x+=px*21;y+=py*17}   // else where the battle says the rear lies, else to the east
      else if(rear){var dot=px*(rear[0]-c[0])+py*(rear[1]-c[1]);if((dot<0)===(tr.side===P.rear.side)){px=-px;py=-py}x+=px*21;y+=py*17}
      else{if(px<0){px=-px;py=-py}x+=px*20;y+=py*13}
      x+=px*(symHW(tr)-13);   // Fix 13: the wider Militia frame stands that much further out, clear of its own line
      sn=[px,py]}
    var conf=(P.question_mark==='location'&&o.s.k.cc)||o.s.k.oc,low=(conf==='low'&&o.s.kind!=='moving'),txt=((o.s.k&&o.s.k.lab)||tr.label)+((low&&!compact)?' ?':'');   // a row's own label (12 Dec 2026: "Southern Army (Gates)")
    var pk=o.s.k&&o.s.k.port&&o.s.kind!=='moving'?S(cen(o.s.k.port)):null;   // SR-53: a fleet at its berth, with the place it stands for
    L.push({o:o,pts:pts,len:len,c:c,x:x,y:y,low:low,txt:txt,w:txt.length*(compact?6.7:7.1)+6,pr:rank(tr),nudged:!!(nx||ny),line:len>7,port:pk,sn:sn})});
  if(FM&&(fmForced()||(fmOn&&!base.own&&sNow<FM.below))){ var F={};
    L.forEach(function(u){var tr=u.o.tr;if(!tr.id||tr.parent||tr.id===sel)return;var me=B.units[tr.unit],f=isFormation(me)?me:formationOf(tr.unit);if(!f||f.side==null)return;(F[f.id]=F[f.id]||{f:f,u:[]}).u.push(u)});
    Object.keys(F).forEach(function(id){var g=F[id],n=g.u.length,x=0,y=0,cx=0,cy=0,mov=0,tr0=g.u[0].o.tr; if(n<(FM.min_units||1)) return;
      var own=null;g.u.forEach(function(u){u.noSym=true;x+=u.x;y+=u.y;cx+=u.c[0];cy+=u.c[1];if(u.o.s.kind==='moving')mov++;if(u.o.tr.unit===id)own=u});
      if(own){x=own.x*n;y=own.y*n;cx=own.c[0]*n;cy=own.c[1]*n;tr0=own.o.tr}   // the formation's own symbol, where it has a track, places the group
      var lab=g.f.label||g.f.name,tr={id:'F:'+id,unit:id,label:lab,side:tr0.side,nation:tr0.nation,ech:String(g.f.echelon||FM.echelon||'division').toLowerCase(),branch:tr0.branch,parent:'',formation:true};
      L.push({o:{tr:tr,s:{kind:mov===n?'moving':'stated',k:{oc:'high'}}},pts:[[cx/n,cy/n]],len:0,c:[cx/n,cy/n],x:x/n,y:y/n,low:false,txt:lab,w:lab.length*7.1+6,pr:0,nudged:false,line:false,kids:g.u.map(function(u){return u.o.tr.id})})});
    L=L.filter(function(u){return !u.noSym||u.line}); }   // a gathered unit keeps only its line
  if(ASIDE)L.forEach(function(u){u.seat=[u.x-u.c[0],u.y-u.c[1]]});
  levelFold(L);   // SR-69: same-side marks that overlap fold into their army's mark
  stackFold(L);
  breakouts(L);
  Object.keys(ag).forEach(function(gi){var G=P.groups[gi],gc=cen(ag[gi]);
    L.push({o:{tr:{id:'',label:G.label,side:G.side,nation:'',ech:G.echelon||'brigade',branch:G.branch||'inf'},s:{kind:'stated',k:{oc:'high'}}},pts:[gc],len:0,c:gc,x:gc[0],y:gc[1],low:false,txt:G.label,w:G.label.length*7.1+6,pr:1,nudged:false,line:false})});
  L.sort(function(a,b){return a.pr-b.pr});
  if(ASIDE)asideStart(L);
  // spread symbols that land on the same spot
  for(var i=0;i<L.length;i++){makeRoom(L,i);if(ASIDE)asideHold(L,i)}
  if(ASIDE)asideGlide(L);if(ORI) oriSpread(L);if(KS){kbSpread(L);kbSlide(L);kbGlide(L);kbClose(L);kbEdge(L)}
  var R=[]; function hit(r){for(var i=0;i<R.length;i++){var q=R[i];if(r[0]<q[2]&&r[2]>q[0]&&r[1]<q[3]&&r[3]>q[1])return true}return false}
  L.forEach(function(u){var hw=symHW(u.o.tr)+1;if(!u.noSym)R.push([u.x-hw,u.y-19,u.x+hw,u.y+10]);
    if(!compact) for(var i=1;i<u.pts.length&&u.line;i++){var a=u.pts[i-1],b=u.pts[i],d=Math.hypot(b[0]-a[0],b[1]-a[1]),n=Math.max(1,Math.round(d/11));
      for(var j=0;j<=n;j++){var qx=a[0]+(b[0]-a[0])*j/n,qy=a[1]+(b[1]-a[1])*j/n;R.push([qx-4,qy-4,qx+4,qy+4])}}});
  if(KS)kbKeep(R);   // Fix 14: the numbers on the map keep their places; names go round them
  // names, most important units first; a crowded name is dropped (the unit stays tappable)
  if(NAMES)namesStart(L);
  var phoneW=wrap.clientWidth<=560,force=!phoneW&&!compact&&sNow>=(Z.force_names_from||0);
  var fewer=phoneW&&sNow<(Z.phone_names||(compact?(Z.full_names||1e9):0.6));   // phones, zoomed out: no names for small parts (artillery, detachments, sub-units) until zoomed in
  L.forEach(function(u){
    u.lab=null; if(KS&&kbNameless(u))return; if(u.ghost||u.noSym||(u.lvF>0&&!NAMES)||(!names&&!(sel&&u.o.tr.id===sel))) return; if(fewer&&u.pr>=3) return;
    var x=u.x,y=u.y,w=u.w,we=symHW(u.o.tr)-13,C=[[x+16+we,y-8,x+16+we+w,y+8,'start',x+17+we,y+4.5],[x-16-we-w,y-8,x-16-we,y+8,'end',x-17-we,y+4.5],[x-w/2,y+11,x+w/2,y+26,'middle',x,y+23],[x-w/2,y-35,x+w/2,y-20,'middle',x,y-23]];
    /* SR-53 for every war (12 Dec 2026): a ship that stands off its port has a thin line to it, and stands out at sea, often by the map's edge
       and beside another ship. So a ship's name has more places to go than a force's: under or over the ship it may sit a little to either
       side, and at the map's edge it is slid in instead of dropped; and it is never written across the ship's own line to its port. */
    if(!GALLEY&&u.o.tr.branch==='nav'){var RW=Zs.w-(wrap.clientWidth>560?48:3),sl=function(c){var d=c[2]>RW?RW-c[2]:c[0]<3?3-c[0]:0;return d?[c[0]+d,c[1],c[2]+d,c[3],c[4],c[5]+d,c[6]]:c},sh=function(c,d){return [c[0]+d,c[1],c[2]+d,c[3],c[4],c[5]+d,c[6]]};   // RW: clear of the map's buttons down its right edge
      if(ORI){[2,3].forEach(function(k){[18,-18,36,-36].forEach(function(d){C.push(sh(C[k],d))})});C=C.map(function(c,k){return k<2?(c[2]>RW?[-9,c[1],-8,c[3],c[4],c[5],c[6]]:c):sl(c)})}   // an orientation's ships (the squadrons off Newport); a battle's ships keep the four places every unit has
      if(u.port){var px0=u.port[0],py0=u.port[1],cut=function(c){for(var q=0;q<=12;q++){var ex=px0+(x-px0)*q/12,ey=py0+(y-py0)*q/12;if(Math.hypot(ex-x,ey-y)>12&&ex>c[0]-3&&ex<c[2]+3&&ey>c[1]-3&&ey<c[3]+3)return true}return false};C=C.map(function(c){return cut(c)?[-9,c[1],-8,c[3],c[4],c[5],c[6]]:c})}}
    var id=u.o.tr.id,pv=id?LABS[id]:null,ord=C.map(function(_,k){return k}),vs=vwLabSide(id);if(vs>=0)pv=vs;   // label_side (15 Dec 2026, Fix 9): a view may name the side of its symbol a force's name is drawn on
    if(pv!=null&&pv<C.length){ord.splice(ord.indexOf(pv),1);ord.unshift(pv)}   // a name keeps its side while it can (29 Nov 2026: names flipping from side to side made moves look jerky)
    u.labOff=false;if(vs>=0){var lo=vwLabOff(id),cv=C[vs];u.labOff=!!(lo[0]||lo[1]);C[vs]=cv=[cv[0]+lo[0],cv[1]+lo[1],cv[2]+lo[0],cv[3]+lo[1],cv[4],cv[5]+lo[0],cv[6]+lo[1]]}   // label_side may carry a small offset in pixels
    if(vs>=0&&C[vs][0]>=3&&C[vs][2]<=Zs.w-3){u.lab=C[vs];LABS[id]=vs}   // the side a view names is the side, taken by another force or not, unless it would run off the map (Fix 9)
    if(NAMES&&vs<0&&u.o.tr.branch!=='nav'){nameHold(u,C,function(k,g){var c=C[k];return c[0]>=3&&c[2]<=Zs.w-3&&!hit([k===0?c[0]:c[0]-g,k===2?c[1]:c[1]-g,k===1?c[2]:c[2]+g,k===3?c[3]:c[3]+g])},function(k){var c=C[k],a=c[0]>=3&&c[2]<=Zs.w-3?0:1e6;R.forEach(function(q){var x=Math.min(c[2],q[2])-Math.max(c[0],q[0]),y=Math.min(c[3],q[3])-Math.max(c[1],q[1]);if(x>0&&y>0)a+=x*y});return a},u.pr===0||(force&&u.pr===1));var nq=NM_Q[nmKey(u)];nq.kids=u.lvKids;if(u.lab&&!(u.lvF>0))R.push(u.lab);if(nq.out&&nq.to>=0)R.push(C[nq.to]);return}
    if(u.lvF>0)return;
    for(var oi=0;!u.lab&&oi<ord.length;oi++){var i=ord[oi]; if(C[i][0]>=3&&C[i][2]<=Zs.w-3&&!hit(C[i])){u.lab=C[i];if(id)LABS[id]=i;break} }
    if(!u.lab&&(u.pr===0||(force&&u.pr===1))) u.lab=C[0];
    if(u.lab) R.push(u.lab) });
  if(NM_GO)mv.kick();
  L.hit=hit; L.keep=function(r){R.push(r)};
  return L;
}
/* Formations (playback.formations, and the Layers menu): zoomed out below `below`, the units under one formation of the given
   echelon (a division, say) are drawn as that formation: one symbol where their symbols would sit, with their lines kept as its front.
   Zooming in past `below` breaks it out into its units again. A unit is gathered by walking up who it answered to at the moment. */
var FM=P.formations||null,fmOn=!!(FM&&FM.on);
function formationOf(uid){ var seen=0,d=stamp(t);
  while(uid&&seen++<5){var u=B.units[uid];if(!u)return null;var as=u.assignments||[],a=null;
    as.forEach(function(x){var f=x.from?B.time(x.from):-1e9,e=x.to?B.time(x.to)+((!byDay&&x.to.length===10)?1439:0):1e9;if(d>=f&&d<=e)a=x});
    a=a||as[as.length-1]; if(!a||!a.parent) return null; var p=B.units[a.parent]; if(!p) return null;
    if(isFormation(p)) return p; uid=a.parent}
  return null}
/* A unit counts as a formation if it is of the echelon, or named in formations.also (Trenton: Knox's artillery).
   Before formations.until the formations are drawn whatever the zoom: Trenton keeps Greene, Sullivan and Knox whole until the first shots. */
function isFormation(u){return !!u&&(String(u.echelon||'').toLowerCase()===(FM.echelon||'division')||[].concat(FM.also||[]).indexOf(u.id)>=0)}
function fmForced(){return !!(FM&&FM.until&&t<B.time(FM.until))}
function setFormations(v){fmOn=v;tick('cForm',v);remember('form',v);mv.kick()}
function f1(v){return v.toFixed(1)}
/* Routes taken: the road each unit has marched so far (the routes the record gives), drawn under the units and growing with the clock.
   Each side's lines are one group at reduced strength, so roads that several units took are not drawn darker. */
var TRL=P.trails||null,trlOn=!!(TRL&&TRL.on!==false);
if(TRL&&!B.tracks.some(function(tr){return tr.k.some(function(k){return k.via&&k.via.length>1})})) TRL=null;   // no route on record (First Ypres): no Routes taken switch, which would draw nothing
var muteOn=true;
function hillAbout(){return HS?'<h2 style="margin-top:18px">Terrain shading</h2><p>Shadows worked out from the height of the ground, so ridges and valleys show even where today\'s map is muted. They are drawn over today\'s map only, not over the period maps, which show the ground in their own way. Heights in the United States come from the USGS; elsewhere mostly from satellite radar. Layers turns them off.</p><dl><dt>Source</dt><dd>'+esc(HS.credit)+'</dd></dl><p style="margin-top:10px"><a href="'+esc(HS.link)+'" target="_blank" rel="noopener">Where the heights come from</a></p>':''}
function setHill(v){hsOn=v;tick('cHill',v);remember('hill',v);hsVis=null;mv.kick()}
function setMute(v){muteOn=v;tick('cMute',v);remember('mute',v);wrap.classList.toggle('vivid',!v);mv.retheme();mv.kick()}
function setTrails(v){trlOn=v;tick('cTrail',v);remember('trail',v);mv.kick()}
function subPath(V,f){if(f>=1)return V;var L=0,i,seg=[];for(i=1;i<V.length;i++)L+=Math.hypot(V[i][0]-V[i-1][0],V[i][1]-V[i-1][1]);var want=L*f,out=[V[0]];
  for(i=1;i<V.length;i++){var d=Math.hypot(V[i][0]-V[i-1][0],V[i][1]-V[i-1][1]);if(d>=want){var u=d?want/d:0;out.push([V[i-1][0]+(V[i][0]-V[i-1][0])*u,V[i-1][1]+(V[i][1]-V[i-1][1])*u]);return out}want-=d;out.push(V[i])}return out}
/* Arrows ahead (playback.arrows): shortly before a unit sets off on a long move, and while it is on it, an arrow runs from the unit to
   where the record next puts it, along the route the record gives (straight where it gives none). On in every battle for moves of
   20 km or more; a battle can set min_km (how long a move earns an arrow), lead (how long before the unit sets off the arrow
   appears, in the battle's time unit: 3 days or 45 minutes unless set) or on: false. */
function evOp(id){   // a unit's opacity under the event focus, easing towards its target so it never flicks on and off
  var want=(evf&&!evf[id])?EVDIM:1,now=Date.now(),c=evCur[id];if(!c){evCur[id]={v:want,ts:now};return want}
  var dt=Math.min(200,now-c.ts),k=Math.min(1,dt/EVEASE)*(1-EVDIM+0.0001);c.ts=now;
  if(Math.abs(want-c.v)<=k)c.v=want;else{c.v+=want>c.v?k:-k;mv.kick()}return c.v}
var ARW=P.arrows||{},ARW_GROW=ARW.grow==='speed'||ARW.grow==='wait'?ARW.grow:null,arwOn=ARW.on!==false,ARW_MIN=(ARW.min_km!=null?ARW.min_km:20)*1000,ARW_ANY=null;
function arrowsAny(){ // does any unit of this battle make a move long enough for an arrow? If none, the menu does not offer them
  if(ARW_ANY==null){ARW_ANY=false;B.tracks.forEach(function(tr){var ks=tr.k,i;for(i=1;i<ks.length&&!ARW_ANY;i++){var a=ks[i-1].g,b=ks[i].g;if(ks[i].ret&&!ORI)continue;if(a&&b&&plen((ks[i].via&&ks[i].via.length>1)?ks[i].via:[cen(a),cen(b)])>=ARW_MIN)ARW_ANY=true}})}
  return ARW_ANY}
function setArrows(v){arwOn=v;tick('cArrow',v);remember('arrow',v);mv.kick()}
function ahead(V,c){ // the route from the point on it nearest c to its end
  var best=1e18,bi=0,bq=V[0],i; for(i=1;i<V.length;i++){var ax=V[i-1][0],ay=V[i-1][1],dx=V[i][0]-ax,dy=V[i][1]-ay,L2=dx*dx+dy*dy,u=L2?Math.max(0,Math.min(1,((c[0]-ax)*dx+(c[1]-ay)*dy)/L2)):0,
      q=[ax+dx*u,ay+dy*u],d=Math.hypot(q[0]-c[0],q[1]-c[1]); if(d<best){best=d;bi=i;bq=q}}
  return [bq].concat(V.slice(bi))}
var ARW_SEEN=[],ARW_T0={};   // N-4: the clock time each arrow ahead was first shown
function arwDep(ks,a,b){var Mi0=phaseIn(ks,ks.indexOf(b));return Mi0>0?b.t0:(ORI&&b.via&&b.via.length>1?legStart(a,b,b.via):a.t1)}   // N-4: when the force sets off from a for b (a phase-clock move: at its phase's start)
function arrowsSvg(sc){ ARW_SEEN=[]; if(!arwOn||landing||!unitsOn||base.own||!arrowsAny()) return '';
  var minU=ARW_MIN,lead=ARW.lead!=null?ARW.lead:(byDay?3:45),h='',VA=vwOn&&vwCur()&&+vwCur().raw.ahead_seconds>0?vwCur():null;
  if(vwOn&&vwCur()&&vwCur().raw.still_at) return '';   // a still view (still_at) has no arrows ahead: its one move, if any, draws its own line (move_routes, Fix 7)
  sc.forEach(function(o){ if(!o.drawn||o.hidden||o.folded||!o.s.g) return; if(VA){h+=vwAheadSvg(VA,o);return} var tr=o.tr,ks=tr.k,st=o.s,a,b,moving=st.kind==='moving'&&st.from;
    if(moving){a=st.from;b=st.k} else {a=st.k;b=ks[ks.indexOf(a)+1]; if(!b||st.kind==='lost'||t<(ARW_GROW?Math.min(a.t1,arwDep(ks,a,b)):a.t1)-lead) return}   // N-4: a march that passes through its row (SR-63) leaves before the row ends
    var ga=geo(a,'g'),gb=geo(b,'g'); if(!ga||!gb) return;
    if(b.ret&&!ORI) return;   // R-6 (M3): in a battle a retreat draws its own dashed line and arrowhead from where the force is; a second arrow would start from its middle
    var V=(b.via&&b.via.length>1)?b.via:[cen(ga),cen(gb)]; if(plen(V)<minU) return;
    var Vg=moving?ahead(V,cen(st.g)):V;
    var Mb=moving?phaseIn(ks,ks.indexOf(b)):0,LV=plen(V),gF=1;   // C-12 (6 Dec 2026; Morgan, ME2): a move made at its phase's start (R-6) takes Mb minutes, not the gap between the rows (none on a phase clock)
    if(ARW.reach_minutes){var cap=plen(V)*ARW.reach_minutes/Math.max(1,Mb>0?Mb:b.t0-a.t1),lv=plen(Vg); if(lv>cap) Vg=subPath(Vg,cap/lv)}   // the arrow runs a few minutes' march ahead of the unit, not to the end of a long road
    if(ARW_GROW){   /* N-4 (SR-67): an arrow ahead is drawn into place, growing from the force to its head, not put down whole.
         "wait": it grows from the moment it is first shown to the moment the force sets off, and is whole as it goes; where that is under
         half of arrows.lead (the page's first moment, a march that reaches its row early or passes through it), it grows over half of lead
         all the same, carrying on as the force moves. "speed": its head runs out at the pace the force will march */
      var dep=arwDep(ks,a,b),ak=tr.id+'|'+b.id,s0=ARW_T0[ak];if(s0==null||t<s0-1e-9)s0=ARW_T0[ak]=t;
      var Mi0=phaseIn(ks,ks.indexOf(b)),dur=Mi0>0?Mi0:Math.max(1e-3,b.t0-dep),lg=plen(Vg);
      if(ARW_GROW==='speed')gF=lg>0?(t-s0)*LV/dur/lg:1;else gF=(t-s0)/Math.max(dep-s0,lead*0.5);
      gF=Math.max(0,gF); if(gF<1) Vg=subPath(Vg,gF)}
    var pts=Vg.map(S),n=pts.length,L=plen(pts),LF=plen(V.map(S)); ARW_SEEN.push({id:tr.id,step:b.id,moving:!!moving,px:Math.round(L),full:Math.round(LF),grow:gF<1?+gF.toFixed(3):1,dep:ARW_GROW?arwDep(ks,a,b):null,a0:a.t0,a1:a.t1});
    if(gF<1){if(L/Math.max(gF,1e-3)<46||L<24) return} else if(L<46) return;   // too short on screen to read as an arrow (N-4: a growing arrow is drawn from 24 px, if it will be long enough)
    var e=WM.along(pts,1-9/L),s0=WM.along(pts,Math.min(0.4,18/L)),d='M'+f1(s0.p[0])+' '+f1(s0.p[1]),acc=0,i;   // clear of the symbol at one end, room for the head at the other
    for(i=1;i<n;i++){acc+=Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]); if(acc>18&&acc<L-9) d+='L'+f1(pts[i][0])+' '+f1(pts[i][1])}
    d+='L'+f1(e.p[0])+' '+f1(e.p[1]);
    var tip=pts[n-1],vx=tip[0]-e.p[0],vy=tip[1]-e.p[1],vl=Math.hypot(vx,vy)||1; vx/=vl; vy/=vl;
    var hd='M'+f1(tip[0])+' '+f1(tip[1])+'L'+f1(e.p[0]-vx*4-vy*6)+' '+f1(e.p[1]-vy*4+vx*6)+'L'+f1(e.p[0]-vx*4+vy*6)+' '+f1(e.p[1]-vy*4-vx*6)+'Z',col=look(tr).col,w=compact?2.4:3;
    h+='<g class="ahead" style="pointer-events:none" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="'+((moving?0.9:0.75)*evOp(tr.id))+'"><path d="'+d+'" stroke="var(--u-halo)" stroke-width="'+(w+3)+'"/><path d="'+hd+'" fill="var(--u-halo)" stroke="var(--u-halo)" stroke-width="4"/>'
      +'<path d="'+d+'" style="stroke:'+col+'" stroke-width="'+w+'" stroke-dasharray="'+(moving?'':'7 6')+'"/><path d="'+hd+'" style="fill:'+col+';stroke:'+col+'" stroke-width="1"/></g>'});
  return h}
/* ahead_seconds (Fix 7, 13 Dec 2026; Morgan: "Greene's movement arrow appears all at once on some legs. It should consistently be appearing ahead of
   his movement, showing his route. Don't have an entire leg of his route appear at once."): in a steady view the arrow ahead of a force is a
   fixed distance on the screen, the ground it will cover in the next ahead_seconds of its ride, along its route and on across each stop into
   the next leg. It is drawn into place (SR-67): it grows out from the force over the first ahead_seconds of the ride. It shortens only at the
   end of the route, into the last stop. Off unless a view asks for it; every other page and view keeps reach_minutes. */
function vwAheadSvg(v,o){var s=vwSt||{};if(s.phase!=='play'||!s.plan||!s.plan.pxs)return '';var tr=o.tr,ks=tr.k,st=o.s,i0,pts;
  var leg=function(b){var a=ks[ks.indexOf(b)-1],ga=a&&geo(a,'g'),gb=geo(b,'g');if(!ga||!gb)return null;return ((b.via&&b.via.length>1)?b.via:[cen(ga),cen(gb)]).map(S)};
  if(st.kind==='moving'&&st.from){var V=leg(st.k);if(!V)return '';pts=ahead(V,S(cen(st.g)));i0=ks.indexOf(st.k)+1}
  else{pts=[S(cen(st.g))];i0=ks.indexOf(st.k)+1}
  for(var i=i0;i<ks.length&&ks[i].t0<=v.t1+1e-6;i++){var W=leg(ks[i]);if(W)pts=pts.concat(W.slice(1))}
  var as=+v.raw.ahead_seconds,full=Math.max(40,s.plan.pxs*as),want=full*Math.max(0,Math.min(1,(Date.now()-s.start-1000*(s.plan.read||0))/(1000*as))),L=plen(pts);if(L>want)pts=subPath(pts,want/L);L=plen(pts);
  ARW_SEEN.push({id:tr.id,step:(ks[i0]||{}).id||null,moving:true,px:Math.round(L),want:Math.round(full),ahead:true});
  if(L<12)return '';var n=pts.length,e=WM.along(pts,Math.max(0,1-9/L)),s0=WM.along(pts,Math.min(0.4,18/L)),d='M'+f1(s0.p[0])+' '+f1(s0.p[1]),acc=0,j;
  for(j=1;j<n;j++){acc+=Math.hypot(pts[j][0]-pts[j-1][0],pts[j][1]-pts[j-1][1]);if(acc>18&&acc<L-9)d+='L'+f1(pts[j][0])+' '+f1(pts[j][1])}
  d+='L'+f1(e.p[0])+' '+f1(e.p[1]);var tip=pts[n-1],vx=tip[0]-e.p[0],vy=tip[1]-e.p[1],vl=Math.hypot(vx,vy)||1;vx/=vl;vy/=vl;
  var hd='M'+f1(tip[0])+' '+f1(tip[1])+'L'+f1(e.p[0]-vx*4-vy*6)+' '+f1(e.p[1]-vy*4+vx*6)+'L'+f1(e.p[0]-vx*4+vy*6)+' '+f1(e.p[1]-vy*4-vx*6)+'Z',col=look(tr).col,w=compact?2.4:3;
  return '<g class="ahead vwahead" style="pointer-events:none" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="'+(0.9*evOp(tr.id))+'"><path d="'+d+'" stroke="var(--u-halo)" stroke-width="'+(w+3)+'"/><path d="'+hd+'" fill="var(--u-halo)" stroke="var(--u-halo)" stroke-width="4"/>'
    +'<path d="'+d+'" style="stroke:'+col+'" stroke-width="'+w+'"/><path d="'+hd+'" style="fill:'+col+';stroke:'+col+'" stroke-width="1"/></g>'}
var TRL_SEEN=[];
var TRL_AW={};
function trailsSvg(){ if(!TRL||!trlOn||landing||!unitsOn) return ''; var vwo=vwOn?vwCur():null; if(vwo&&vwo.raw.no_trails) return ''; var SOL=!!(vwo&&vwo.raw.solid),key=base.own?base.map:'g',by={};   // 13 Dec 2026 (Greene lead-up Fix 3): a view may show no route line (no_trails), or every line solid (solid)
  /* fade_after (time units): once a unit has stopped this long, the roads it took to get there fade out over fade_over */
  var FA=TRL.fade_after,FO=Math.max(0.01,TRL.fade_over||FA||1),base0=TRL.opacity||0.55,GS=+(TRL.gone_seconds||0),AFS=ORI&&key==='g'?+(GS||TRL.arrive_fade_seconds||0):0,RH=[];TRL_SEEN=[];
  B.tracks.forEach(function(tr){if(vwOn&&!vwTrackOk(tr))return;var ks=tr.k;for(var i=1;i<ks.length;i++){var a=ks[i-1],b=ks[i],V=key==='g'?b.via:(b.vo&&b.vo[key]);if(!V||V.length<2)continue;
    var end=b._ls!=null?Math.min(a.t1,b._ls):a.t1;if(t<=end)break;var op=1,kept=false;
    if(AFS){ /* an orientation (R-2, 4 Dec 2026; every orientation, Morgan: S9): a force stands from its arrival at a row until it sets out
         for the next row that has a route, however its rows are cut (Punic rows are a day each); once it stands, its line fades over about
         AFS seconds of play, whatever the page's speed. A force that only passes a waypoint on its march keeps its line until it stands. */
      var arrT=function(j){return ks[j]._la!=null?ks[j]._la:ks[j].t0},dep=function(j){for(var q=j+1;q<ks.length;q++){var Vq=ks[q].via;if(Vq&&Vq.length>1)return legStart(ks[q-1],ks[q],Vq)}return Infinity};
      var jj=i;while(jj<ks.length-1&&dep(jj)-arrT(jj)<(FA||0))jj++;var a0=arrT(jj);
      if(tr.keep&&TRL.keep_allowed&&ks[i-1].t0>=tr.keep[0]-1e-6&&ks[i-1].t0<tr.keep[1]&&a0<tr.keep[1]){a0=tr.keep[1];kept=t<a0}   // SR-61 (C-2; Morgan, HM5): a line kept from..until stands at full strength to `until`, then fades as usual
      if(BXR||GS){var ak=tr.id+'|'+i;if(t>a0){if(!TRL_AW[ak]&&clk&&clk.playing)TRL_AW[ak]=Date.now()}else delete TRL_AW[ak]}   // N-2 (SR-66): while a box holds or slows the clock, a line still fades on the wall clock
      if(t>a0){op=1-(t-a0)/(AFS*Math.max(1e-4,oRate(a0+1e-3)));if((BXR||GS)&&TRL_AW[tr.id+'|'+i])op=Math.min(op,1-(Date.now()-TRL_AW[tr.id+'|'+i])/1000/AFS);if(op<=0)continue;if(GS&&TRL_AW[tr.id+'|'+i])mv.kick()}}
    else if(GS){   /* N-4 (SR-67), a battle: once the force has finished its move (it has reached the end of this line, or of the lines it goes
         straight on along) the line fades over GS seconds of play and is gone. Counted on the clock at the opening pace and on the wall clock while
         the page plays, whichever is first, so a line does not stand while a box holds the clock or after the page's last moment */
      var arr=function(j){return ks[j].t0+phaseIn(ks,j)},jn=i;
      while(jn<ks.length-1){var nb=ks[jn+1],Vn=key==='g'?nb.via:(nb.vo&&nb.vo[key]);if(!(Vn&&Vn.length>1)||ks[jn].t1-arr(jn)>=1)break;jn++}
      var g0=arr(jn);
      if(tr.keep&&TRL.keep_allowed&&ks[i-1].t0>=tr.keep[0]-1e-6&&ks[i-1].t0<tr.keep[1]&&g0<tr.keep[1]){g0=tr.keep[1];kept=t<g0}   // SR-61
      var gk=tr.id+'|'+i+'|g';if(t>g0){if(!TRL_AW[gk]&&clk&&clk.playing)TRL_AW[gk]=Date.now()}else delete TRL_AW[gk];
      if(t>g0){op=1-(t-g0)/(GS*Math.max(1e-4,quietBase(g0)));if(TRL_AW[gk])op=Math.min(op,1-(Date.now()-TRL_AW[gk])/1000/GS);if(op<=0)continue;if(TRL_AW[gk])mv.kick()}}
    else if(FA!=null){ // when does the unit next stand still for FA or more after this leg?
      var stand=function(j){var nb=ks[j+1],Vn=nb&&(key==='g'?nb.via:(nb.vo&&nb.vo[key]));return (nb&&Vn&&Vn.length>1&&byDay&&key==='g'?legStart(ks[j],nb,Vn):ks[j].t1)-ks[j].t0};   // a wait before the next march counts as standing still
      var j=i;while(j<ks.length-1&&stand(j)<FA)j++;var gone=ks[j].t0+phaseIn(ks,j)+FA;   // R-6: a move made at a phase's start arrives Mi minutes into it
      if(t>gone){op=1-(t-gone)/FO;if(op<=0)continue}}
    /* the unit moves on from the end of this route without a route of its own (a line forming, a charge): the route would be left
       lying on the map apart from it, so it fades as the unit leaves, over a third of fade_over */
    for(var m=i+1;m<ks.length;m++){var c=ks[m],Vc=key==='g'?c.via:(c.vo&&c.vo[key]);if(Vc&&Vc.length>1)break;
      var ga=geo(ks[m-1],key),gc=geo(c,key);if(!ga||!gc)continue;var ca=cen(ga),cc=cen(gc);
      if(Math.hypot(ca[0]-cc[0],ca[1]-cc[1])>(key==='g'?30:3)){var lv=ks[m-1].t1;if(t>lv){op=Math.min(op,1-(t-lv)/(FO/3));if(op<=0)op=0}break}}
    if(AFS&&O_CLOSE){var cf=oCloseF();if(cf>0)op*=1-cf}   // SR-64: at the page's closing stop the lines finish fading
    if(KS)op*=kbTrail(tr.id,b.id);   // Fix 14: a force the box's page brings on part of the way, its road with it
    if(op<=0.01)continue;
    if(byDay&&key==='g'){end=legStart(a,b,V);if(t<=end)continue}
    var Mi=ORI?0:phaseIn(ks,i),f=Mi>0?ease((t-b.t0)/Mi):Math.min(1,(t-end)/Math.max(0.01,b.t0-end)),SM=ORI&&key==='g'?smoothOf(tr):null;   // R-6: drawn out as the force moves, at its phase's start
    if(SM){var d0=SM.at[i-1],d1=SM.at[i];f=d1>d0?Math.max(0,Math.min(1,(smoothD(SM,t)-d0)/(d1-d0))):1;if(f<=0)continue}   // the line keeps pace with its force
    var pts=subPath(V,SM?f:Math.min(f/0.92,1)).map(S);
    if(b.ret&&pts.length>1){var p1=pts[pts.length-1],p0=pts[pts.length-2],ax=p1[0]-p0[0],ay=p1[1]-p0[1],al=Math.hypot(ax,ay)||1;ax/=al;ay/=al;   // a retreat: an arrowhead at the line's head (R-2)
      RH.push({c:look(tr).col,op:op,d:'M'+f1(p1[0]+ax*3)+' '+f1(p1[1]+ay*3)+'L'+f1(p1[0]-ax*8-ay*5)+' '+f1(p1[1]-ay*8+ax*5)+'L'+f1(p1[0]-ax*8+ay*5)+' '+f1(p1[1]-ay*8-ax*5)+'Z'})}
    TRL_SEEN.push({id:tr.id,step:b.id,op:op,kept:kept,f:SM?f:Math.min(f/0.92,1),ret:!!b.ret});   // for tests: which route lines are drawn, how strongly (R-2)
    var g=(by[tr.side]=by[tr.side]||{}),k=op.toFixed(2)+(b.ret?'r':(b.vb==='voyage'&&P.routes&&P.routes.voyage_dots)?'v':SOL?'':(b.vb==='straight'||b.vb==='voyage')?'d':'');(g[k]=g[k]||[]).push(pts.map(function(p,j){return (j?'L':'M')+f1(p[0])+' '+f1(p[1])}).join(''))}});
  var h='',w=compact?3:4;Object.keys(by).forEach(function(sd){var c=look({side:sd}).col;Object.keys(by[sd]).forEach(function(k){
    var dd=by[sd][k].join(''),dsh=/r$/.test(k)?' stroke-dasharray="5 4"':/d$/.test(k)?' stroke-dasharray="7 6"':/v$/.test(k)?' stroke-dasharray="0.1 '+(w+5)+'"':'';h+='<g class="trail" opacity="'+(base0*parseFloat(k)).toFixed(3)+'" style="pointer-events:none" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="'+dd+'" stroke="var(--u-halo)" stroke-width="'+(w+3)+'"'+dsh+'/><path d="'+dd+'" style="stroke:'+c+'" stroke-width="'+w+'"'+dsh+'/></g>'})});   // a straight route, with no road on record, is dashed (27 Nov 2026)
  RH.forEach(function(r){h+='<path class="trail" d="'+r.d+'" style="fill:'+r.c+';stroke:var(--u-halo);pointer-events:none" stroke-width="1" opacity="'+(base0*1.4*r.op).toFixed(3)+'"/>'});
  return h}
/* ---------- days: pauses with a summary, and where units began and ended each day ----------
   A battle longer than two days can stop at the end of each day (or week) while it plays: the map stays as it is, and the
   text pane gives a summary; Continue goes on. Up to a week long it stops each day unless the reader turns it off; longer, it asks first.
   playback.day_pause: false (never), or "day", "week", "off" or "ask" to set the starting choice. Days end at midnight (time_zero is a
   midnight); a battle followed by the day ends each day at nightfall, when its positions are given. */
var DAYLEN=byDay?1:1440,NDAYS=(T1-T0)/DAYLEN,DAY0=byDay?T0-1:Math.floor(T0/1440)*1440;   // DAY0: when the first day began
var DE_OK=NDAYS>1.5,deOn=false;
var PZ_OK=P.day_pause!==false&&NDAYS>2,PZ_DEF=(typeof P.day_pause==='string')?P.day_pause:(NDAYS<=7?'day':'ask'),pzMode=PZ_DEF==='ask'?null:PZ_DEF;
try{var pzs=localStorage.getItem('wm.'+B.id+'.pause');if(pzs&&/^(off|day|week)$/.test(pzs))pzMode=pzs}catch(e){}
var SUMS=raw.summaries||[],sumAt=null,sumMode=null;
function dayEnds(){var out=[];for(var b=DAY0+DAYLEN;b<T1-1e-6;b+=DAYLEN)if(b>T0+1e-6)out.push(b);return out}
function weekEnds(){var d=dayEnds().filter(function(b){return Math.round((b-DAY0)/DAYLEN)%7===0});if(d.length&&(T1-d[d.length-1])/DAYLEN<=2)d.pop();return d}
function stopsFor(m){return m==='day'?dayEnds():m==='week'?weekEnds():[]}
function stopAt(a,b){if(!PZ_OK||!pzMode||pzMode==='off')return null;var st=stopsFor(pzMode);for(var i=0;i<st.length;i++)if(st[i]>a+1e-6&&st[i]<=b+1e-9)return st[i];
  if(b>=T1&&a<T1-1e-6)return T1;return null}   // and at the very end, for the last summary
function isoDay(b){return byDay?B.isoOf(Math.round(b)):B.isoOf(b-1).slice(0,10)}   // the day that has just ended at b
function dayNo(b){return Math.round((b-DAY0)/DAYLEN)}
function sumFor(b,m){var d=isoDay(b),D=WM.dk(d),hit=null;SUMS.forEach(function(x){if(x.kind===m&&WM.dk(x.from)<=D&&WM.dk(x.to)>=D&&(m==='day'||x.to===d||b>=T1-1e-6))hit=x});
  if(!hit&&m==='week')SUMS.forEach(function(x){if(x.kind==='week'&&WM.dk(x.from)<=D&&WM.dk(x.to)>=D)hit=x});return hit}
function longDate(iso){var p=WM.ymd(WM.dpart(iso)),d=WM.utc(p[0],p[1]-1,p[2]);return (p[0]>0?WM.WEEKDAYS[d.getUTCDay()]+' ':'')+p[2]+' '+WM.MONTHS[p[1]-1]+' '+WM.yr(p[0])}
function setPause(m,keep){pzMode=m;['off','day','week'].forEach(function(k){press('pz-'+k,m===k)});if(!keep)try{localStorage.setItem('wm.'+B.id+'.pause',m)}catch(e){}}
/* units whose record changes during the day that ends at b (a new step begins), for the summary's list and for the day's map view */
function dayMoves(b){var a=b-DAYLEN,out=[];B.tracks.forEach(function(tr){tr.k.forEach(function(k){if(!k.virtual&&k.t0>a+1e-6&&k.t0<=b+1e-6&&geo(k,gkey()))out.push({tr:tr,k:k})})});return out}
function openSummary(b,m){sumAt=b;sumMode=m;sel=null;info=false;panelKey='';
  var c=$('cont');if(b<T1-1e-6){var nx=stopsFor(m).filter(function(x){return x>b+1e-6})[0];$('contTx').textContent='Continue'+(m==='week'?' to the next week':' to '+(byDay?(function(){var d=B.dateOf(Math.round(b)+1);return d.day+' '+d.mon}):function(){return 'the next day'})());c.hidden=false}else c.hidden=true;
  if(sheet)sheet.open();if(pane)pane.show();mv.kick()}
function closeSummary(){if(sumAt==null)return;sumAt=null;sumMode=null;panelKey='';$('cont').hidden=true;mv.kick()}
function summaryHtml(){var b=sumAt,m=sumMode,x=sumFor(b,m),d=isoDay(b),h='',n=dayNo(b);
  if(m==='week'){var st=stopsFor('week'),i=st.indexOf(b);h+='<div class="eyebrow">'+(b>=T1-1e-6?'End of the battle':'End of week '+(i+1))+(x?' &middot; '+esc(shortRange(x.from,x.to)):'')+'</div>'}
  else h+='<div class="eyebrow">'+(b>=T1-1e-6?'End of the battle &middot; ':'End of day '+n+' &middot; ')+esc(longDate(d))+'</div>';
  h+='<h2 class="sumh">'+esc(x?x.title:(m==='week'?'This week':'This day'))+'</h2>';
  if(x)h+='<p class="sumtx">'+esc(x.text)+'</p>';else{var ev=B.events.filter(function(e){return e.t>b-DAYLEN*(m==='week'?7:1)+1e-6&&e.t<=b+1e-6});h+=ev.length?ev.map(function(e){return '<p class="sumtx">'+esc(e.text||e.full)+'</p>'}).join(''):'<p class="sumtx meta">No summary written for this '+(m==='week'?'week':'day')+' yet.</p>'}
  if(m==='week'&&x){var days=SUMS.filter(function(y){return y.kind==='day'&&WM.dk(y.from)>=WM.dk(x.from)&&WM.dk(y.from)<=WM.dk(x.to)});if(days.length){h+='<h3>Day by day</h3><ul class="evl">';days.forEach(function(y){var bb=dayEndOf(y.from);h+='<li><button data-day="'+bb+'"><span class="tm">'+esc(shortDay(y.from))+'</span><span>'+esc(y.title)+'</span></button></li>'});h+='</ul>'}}
  else{var mv0=dayMoves(b),seen={};if(mv0.length){h+='<h3>On record this day</h3><ul class="ulist">';mv0.forEach(function(o){if(seen[o.tr.id])return;seen[o.tr.id]=1;h+='<li><button data-pick="'+o.tr.id+'"><span class="sd" style="background:'+look(o.tr).ui+'"></span><span class="nm">'+esc(o.tr.name)+'</span><span class="st">'+esc(o.k.act||o.k.place||'')+'</span></button></li>'});h+='</ul>'}}
  if(x&&x.sources&&x.sources.length&&!smallScreen())h+='<p class="meta" style="margin-top:12px">Drawn from: '+x.sources.map(function(id){var s=B.sources[id];return esc(s?(s.author?s.author.split(',')[0]+', ':'')+s.title:id)}).join('; ')+'.</p>';
  h+=(b<T1-1e-6?'<p style="margin-top:14px"><button class="lnk" id="sumgo">&#9654; '+esc($('contTx').textContent)+'</button></p>':'');
  return h}
function shortDay(iso){var p=WM.ymd(WM.dpart(iso));return p[2]+' '+['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][p[1]-1]}
function shortRange(a,b){return a===b?shortDay(a):shortDay(a)+' – '+shortDay(b)}
function dayEndOf(iso){for(var b=DAY0+DAYLEN;b<=T1+1e-6;b+=DAYLEN)if(isoDay(b)===iso)return b;return T1}
function jumpToDay(b,m){clk.setPlaying(false);clk.setTime(b);openSummary(b,m||'day')}
/* where units began and ended the day now on screen: the day's first position dashed, its last thin and solid, joined by a line */
function dayEndsSvg(sc){ if(!DE_OK||!deOn||landing||!unitsOn) return ''; var key=gkey(),e=byDay?Math.max(T0,stamp(t)):Math.min(T1,DAY0+(Math.floor((t-DAY0)/DAYLEN)+1)*DAYLEN),a=Math.max(T0,e-DAYLEN),h='';
  var cen=function(P){var x=0,y=0;P.forEach(function(p){x+=p[0];y+=p[1]});return [x/P.length,y/P.length]},pth=function(P){return P.map(function(p,j){return (j?'L':'M')+f1(p[0])+' '+f1(p[1])}).join('')};
  sc.forEach(function(o){if(!o.drawn)return;var s0=stateAt(o.tr,a+1e-4,key),s1=stateAt(o.tr,e,key);if(!s0||!s1||!s0.g||!s1.g)return;
    var P0=s0.g.map(S),P1=s1.g.map(S),c0=cen(P0),c1=cen(P1);if(Math.hypot(c1[0]-c0[0],c1[1]-c0[1])<4)return;var c=look(o.tr).col;
    h+='<g class="dayend" style="pointer-events:none" fill="none" stroke-linecap="round">';
    if(P0.length>1)h+='<path d="'+pth(P0)+'" style="stroke:'+c+'" stroke-width="2" stroke-dasharray="5 4" opacity=".6"/>';else h+='<circle cx="'+f1(c0[0])+'" cy="'+f1(c0[1])+'" r="5" style="stroke:'+c+'" stroke-width="1.6" stroke-dasharray="3 2" opacity=".7"/>';
    if(P1.length>1)h+='<path d="'+pth(P1)+'" style="stroke:'+c+'" stroke-width="1.4" opacity=".85"/>';else h+='<rect x="'+f1(c1[0]-5)+'" y="'+f1(c1[1]-5)+'" width="10" height="10" style="stroke:'+c+'" stroke-width="1.6" opacity=".85"/>';
    h+='<path d="M'+f1(c0[0])+' '+f1(c0[1])+'L'+f1(c1[0])+' '+f1(c1[1])+'" style="stroke:'+c+'" stroke-width="1" stroke-dasharray="2 3" opacity=".6"/></g>'});
  return h}
function setDayEnds(v){deOn=v;tick('cDayEnds',v);remember('dayends',v);mv.kick()}
/* Words in the frame. Militia (Fix 13, 16 Dec 2026; Morgan: "Put 'Militia' inside the unit box, with no unit size symbol above unless it's known"): the
   side's frame with the word in it, wider than the others so that the word can be read (branch "militia"). Dragoons (D-452, 24 Dec 2026; Morgan: "Use the
   cavalry symbol (one diagonal line) for all cavalry and dragoons. If the unit is specified as Dragoon in the sources put 'Dragoon' inside the unit box."):
   the cavalry's one diagonal line with the word over it (branch "dragoons"); the horseshoe of 27 Nov 2026 is gone. symHW: half the width of a force's
   frame, for all that keeps clear of it. */
var MILW=20,DRGW=25;
function symHW(tr){return tr&&tr.branch==='mil'?MILW:tr&&tr.branch==='drg'?DRGW:13}
function milWord(col){return '<text class="milw" text-anchor="middle" y="3.5" style="font-size:10px;font-weight:700;fill:'+col+';stroke:none;letter-spacing:0">Militia</text>'}
function drgWord(col,fill){return '<text class="drgw" text-anchor="middle" y="3.5" style="font-size:10px;font-weight:700;fill:'+col+';stroke:'+fill+';stroke-width:1.5px;paint-order:stroke;letter-spacing:0">Dragoon</text>'}
/* afloat: moving on a voyage, or waiting at a place it will leave by sea (aboard: Clinton off Tybee) */
function afloat(tr,st){if(!st||!st.k)return false;if(st.kind==='moving')return st.k.vb==='voyage';if(st.k.ab)return true;   // R-7 (4 Dec 2026): standing at a place out at sea, aboard (the army on board for Ecnomus)
var i=tr.k.indexOf(st.k),nx=i>=0?tr.k[i+1]:null;return !!(nx&&nx.vb==='voyage')}
/* SR-53 for every war (12 Dec 2026): a ship mark is never drawn on land. A land force coming in by sea is a ship while it is over the water the
   map draws and its own frame from the shore to its place: the landing (SR-08: "then the unit landing"). Not the Punic Wars, whose armies keep
   the small ship under their frame as built on 4 Dec; not a naval unit, which stands at a berth and never comes ashore. */
function ashore(tr,st,c){return !GALLEY&&tr.branch!=='nav'&&!!st&&st.kind==='moving'&&!!c&&!wetXY(c[0],c[1])}
/* an orientation's force comes on over force_fade_seconds of play, however fast the clock is running (30 Nov 2026, Morgan: forces
   "flashing on screen too quickly"); going off, it follows the clock as before */
var OPC={},drawN=0;
function oOp(id,want){var now=performance.now(),c=OPC[id];if(!O_FS||!clk||!clk.playing){OPC[id]={v:want,ts:now,f:drawN};return want}
  if(!c||c.f<drawN-1)c=OPC[id]={v:0,ts:now,f:drawN};   // not on the map at the last drawing: it comes up from nothing
  var k=Math.min(0.1,(now-c.ts)/1000)/O_FS;c.ts=now;c.f=drawN;if(want>c.v){c.v=Math.min(want,c.v+k);if(c.v<want)mv.kick()}else c.v=want;return c.v}
/* A warship of the ancient world (30 Nov 2026, the sea battles of the First Punic War): where playback.symbols.ship is "galley" (preset ancient), a naval
   unit is a low oared hull with a ram at the waterline and a curved stern, no funnel: the steamer of 1899 stays for every other battle. */
var GALLEY=(P.symbols||{}).ship==='galley';
/* War elephants (1 Dec 2026, the land battles of the Second Punic War): a unit of branch "elephants" is drawn as an elephant in its side's
   colour, with no frame and no echelon mark, as a ship is. The first mark, an arch inside the usual frame, could not be told from the foot
   beside it (Morgan, 1 Dec 2026: "Where are the elephants?"). The shape is for the Punic Wars only (Morgan, 1 Dec 2026: "Just for punic
   wars"): it is drawn where playback.symbols.elephants is set ("right" or "left", the way the animals face), and those playbacks set it.
   Anywhere else a unit of the branch is the usual frame with no mark inside. */
var TUSKER='M-12 -1Q-12.5 -7.5 -6 -8H1Q3 -10 6.5 -9.5Q11 -8.5 11.5 -3.5Q11.8 0 12.6 3Q13.4 6 12.2 7.6Q10.8 8.4 10.2 6.4Q9.6 3.5 8.8 1.5L7.6 2.4Q7 3 6 3V8.5H2.6V3.6Q-1 4.6 -4.6 3.6V8.5H-8.2V3Q-10.2 2.4 -10.6 1L-11.4 4.5Q-12.6 3 -12 -1Z';
var TUSKS=(P.symbols||{}).elephants,TUSK_LEFT=TUSKS==='left';   // which way the animals face on this battle's map: toward the enemy as it is drawn (right unless set)
function tusker(col,faint,dsh){return '<g transform="scale('+(TUSK_LEFT?-1.45:1.45)+' 1.45)"><path d="'+TUSKER+'" fill="none" stroke="var(--u-halo)" stroke-width="3.6" stroke-linejoin="round"/><path d="'+TUSKER+'" fill="'+col+'"'+(faint?' fill-opacity=".82"':'')+' stroke="'+col+'" stroke-width=".8" stroke-linejoin="round"'+dsh+'/><path d="M8.6 .6L11.6 2.6" stroke="var(--u-halo)" stroke-width="1" stroke-linecap="round"/></g>'}
function galleyPath(W,H){var a=W+2,k=H/9;return 'M'+(-a)+' '+f1(-1*k)+'H'+f1(a-5)+'L'+f1(a+3)+' '+f1(2*k)+'L'+f1(a-4)+' '+f1(2.6*k)+'L'+f1(a-6)+' '+f1(5*k)+'H'+f1(-a+4)+'Q'+f1(-a-1)+' '+f1(5*k)+' '+f1(-a-1)+' '+f1(-1*k)+'Q'+f1(-a-2)+' '+f1(-6*k)+' '+f1(-a+3)+' '+f1(-8*k)+'L'+f1(-a+1)+' '+f1(-4*k)+'Z'+
  [-0.55,-0.25,0.05,0.35].map(function(q){var x=q*a;return 'M'+f1(x)+' '+f1(5*k)+'L'+f1(x-3)+' '+f1(9.5*k)+'L'+f1(x-1.6)+' '+f1(9.5*k)+'L'+f1(x+1.4)+' '+f1(5*k)+'Z'}).join('')}
function portLine(u,x,y,col){var p=u.port;return '<line x1="'+f1(p[0])+'" y1="'+f1(p[1])+'" x2="'+f1(x)+'" y2="'+f1(y)+'" stroke="var(--u-halo)" stroke-width="3" opacity=".8"/><line x1="'+f1(p[0])+'" y1="'+f1(p[1])+'" x2="'+f1(x)+'" y2="'+f1(y)+'" stroke="var(--u-ink)" stroke-width="1"/><circle cx="'+f1(p[0])+'" cy="'+f1(p[1])+'" r="2.5" fill="'+col+'" stroke="var(--u-halo)" stroke-width="1"/>'}   // SR-53: a fleet at its berth, the line and dot to the port it stands for
function unitSvg(u,part){   // the last position on record stays plain to see: dashed, barely faded
  var o=u.o,tr=o.tr,s=o.s,pts=u.pts,lk=look(tr),col=lk.col,k=s.kind;
  var soft=(k==='moving'||k==='early'||k==='after'||k==='unplaced'),low=u.low,op=(k==='unplaced'?0.5:k==='after'?0.8:1)*(u.fade==null?1:u.fade)*(part==='line'||u.lvFade==null?1:u.lvFade)*(u.o.s.fade==null?1:u.o.s.fade),isSel=!!tr.id&&sel===tr.id,h='',x=u.x,y=u.y,c=u.c;
  op*=tr.lv?lvEvOp(u):tr.id?evOp(tr.id):1;   // BP-32: not one of the current event's units (SR-69: a level mark, its parts')
  if(ORI&&tr.id&&tr.k&&!landing)op=oOp(tr.id,op);
  u.op=op;
  if(part==='line'){ if(!u.line) return '';
    var d=pts.map(function(p,i){return (i?'L':'M')+f1(p[0])+' '+f1(p[1])}).join('');
    var w=compact?((tr.ech==='corps'||tr.ech==='army')?5:tr.ech==='division'?4:3):((!tr.parent&&(tr.ech==='brigade'||tr.ech==='division'))?6:4.5);
    if(symbols==='period') w+=1.5;
    var dash=tr.loose?' stroke-dasharray="2 5"':((soft||(compact&&k==='inferred'))?' stroke-dasharray="'+(compact?'8 6':'7 5')+'"':'');
    h+='<g opacity="'+op+'" stroke-linecap="round" stroke-linejoin="round" fill="none">'; mv.hits.push({id:tr.id,pts:pts,tol:Math.max(7,w/2+4)});
    if(isSel) h+='<path d="'+d+'" stroke="var(--m-sel)" stroke-width="'+(w+9)+'" opacity=".8"/>';
    h+='<path d="'+d+'" stroke="var(--u-halo)" stroke-width="'+(w+(compact?3:4))+'"'+(compact?'':' stroke-linecap="butt"')+'/><path d="'+d+'" stroke="'+col+'" stroke-width="'+w+'"'+((compact||tr.loose)?'':' stroke-linecap="butt"')+dash+'/>';
    return h+'</g>'; }
  if(u.noSym) return '';
  var aboard=false;if(ORI&&tr.k&&GALLEY&&afloat(tr,s)){if(tr.branch!=='nav')aboard=true}   // SR-53 (4 Dec 2026, Morgan: "you can have more than one ship icon, but tell me what each one is for"): a fleet is the galley, sailing or not;
  // a land force carried by sea keeps its own frame, with the small sailing ship beside it while it is aboard
  else if(ORI&&tr.k&&((afloat(tr,s)&&!ashore(tr,s,c))||(SHIP_SET&&tr.branch==='nav'&&!GALLEY))){   // a page that sets symbols.ship_scale (12 Dec 2026, D-144: "French ships", "British ships") draws a fleet as the sailing ship, at that size   // by sea (29 Nov 2026, Morgan: "show a ship icon arriving"): a ship in the side's colour until the force lands
    mv.hits.push({id:tr.id,r:[x-14,y-14,x+14,y+8]});h+='<g opacity="'+op+'">'+(isSel?'<circle cx="'+f1(x)+'" cy="'+f1(y-3)+'" r="15" fill="none" stroke="var(--m-sel)" stroke-width="4"/>':'')+
      '<g transform="translate('+f1(x)+' '+f1(y+3)+') scale('+SHIP_SC+')">'+oShip(col)+'</g>';
    if(u.lab){h+=labTie(u,x,y)+'<text class="ulab" text-anchor="'+u.lab[4]+'" x="'+f1(u.lab[5])+'" y="'+f1(u.lab[6])+'"'+labOp(u)+'>'+esc(u.txt)+'</text>';mv.hits.push({id:tr.id,r:[u.lab[0],u.lab[1],u.lab[0]+u.w,u.lab[1]+16]})}
    if(u.port)h+=portLine(u,x,y,col);else if(u.nudged)h+='<line x1="'+f1(c[0])+'" y1="'+f1(c[1])+'" x2="'+f1(x)+'" y2="'+f1(y)+'" stroke="var(--u-ink)" stroke-width="1"/><circle cx="'+f1(c[0])+'" cy="'+f1(c[1])+'" r="2.5" fill="'+col+'"/>';
    return h+'</g>'}
  var MIL=tr.branch==='mil',DRG=tr.branch==='drg',W=(MIL||DRG)?symHW(tr):compact?12:13,H=compact?8:9;   // MIL (Fix 13), DRG (D-452): a frame wide enough for its word
  if(symbols==='period'){ // period style: no frame. A line is its own mark, as on the maps of the time; a unit at a point is a small block
    h+='<g opacity="'+op+'">';
    if(!u.line){mv.hits.push({id:tr.id,r:[c[0]-12,c[1]-9,c[0]+12,c[1]+9]});
      if(isSel) h+='<rect x="'+f1(c[0]-13)+'" y="'+f1(c[1]-8)+'" width="26" height="16" rx="3" fill="none" stroke="var(--m-sel)" stroke-width="4"/>';
      if(tr.branch==='nav'&&u.port&&!GALLEY) h+=portLine(u,c[0],c[1],col);   // SR-53 for every war (12 Dec 2026): the line and dot to the ship's place (the Punic Wars' period symbols are as built on 4 Dec)
      if(tr.branch==='nav') h+='<path transform="translate('+f1(c[0])+' '+f1(c[1])+')" d="'+(GALLEY?galleyPath(9,6):'M-10 0H10L7 5H-7ZM-4 0V-3H4V0ZM-1 -3V-6H2V-3Z')+'" fill="'+col+'" stroke="var(--u-halo)" stroke-width="1.2"'+((soft||low)?' fill-opacity=".55"':'')+'/>';
      else h+='<rect x="'+f1(c[0]-9)+'" y="'+f1(c[1]-4)+'" width="18" height="8" fill="'+col+'" stroke="var(--u-halo)" stroke-width="1.5"'+((soft||low)?' fill-opacity=".55"':'')+'/>'}
    if(u.lab){h+=labTie(u,x,y)+'<text class="ulab" text-anchor="'+u.lab[4]+'" x="'+f1(u.lab[5])+'" y="'+f1(u.lab[6])+'"'+labOp(u)+'>'+esc(u.txt)+'</text>';mv.hits.push({id:tr.id,r:[u.lab[0],u.lab[1],u.lab[0]+u.w,u.lab[1]+16]})}
    return h+'</g>'}
  var foe=!!seenFrom&&tr.side!==seenFrom,D=((MIL||DRG)?13:W)+1,DX=(MIL||DRG)?W+8:D;   // seen from one side, the other side's units take the diamond frame of the standard symbols
  h+='<g opacity="'+op+'">'; mv.hits.push({id:tr.id,r:[x-W-4,y-H-11,x+W+4,y+H+4]});
  if(u.port) h+=portLine(u,x,y,col);   // SR-53: the thin line and dot run to the fleet's place, not to its berth
  else{if((compact&&u.line)||u.nudged) h+='<line x1="'+f1(c[0])+'" y1="'+f1(c[1])+'" x2="'+f1(x)+'" y2="'+f1(y)+'" stroke="'+(compact?col:'var(--u-ink)')+'" stroke-width="'+(compact?1.2:1)+'"/>';
  if(u.nudged&&!(compact&&u.line)) h+='<circle cx="'+f1(c[0])+'" cy="'+f1(c[1])+'" r="2.5" fill="'+col+'"/>'}
  h+='<g transform="translate('+f1(x)+' '+f1(y)+')">';
  if(isSel) h+='<rect x="'+(-W-5)+'" y="'+(foe?-D-4:-H-5)+'" width="'+(2*W+10)+'" height="'+(foe?2*D+8:2*H+10)+'" rx="4" fill="none" stroke="var(--m-sel)" stroke-width="4"/>';
  var dsh=((soft||low)?' stroke-dasharray="3 2.5"':''),q=D/2;
  if(foe&&tr.branch!=='nav'&&!(TUSKS&&tr.branch==='ele')){h+='<path d="M0 '+(-D)+'L'+DX+' 0L0 '+D+'L'+(-DX)+' 0Z" fill="none" stroke="var(--u-halo)" stroke-width="5" stroke-linejoin="round"/>'+'<path d="M0 '+(-D)+'L'+DX+' 0L0 '+D+'L'+(-DX)+' 0Z" fill="'+lk.fill+'" stroke="'+col+'" stroke-width="1.8"'+dsh+'/>';
    if(tr.frame==='empty');   // an empty frame (12 Dec 2026, Morgan: Greene at West Point, "nothing in the middle of the rectangle")
    else if(tr.frame==='hq-cross'){h+='<path d="M'+(-q)+' '+(-q)+'L'+q+' '+q+'M'+(-q)+' '+q+'L'+q+' '+(-q)+'" stroke="'+col+'" stroke-width="1.4"/><text class="ech in" text-anchor="middle" y="3.5" style="stroke:var(--u-halo);stroke-width:3px;paint-order:stroke">HQ</text>'}   // Fix 12b (15 Dec 2026, Morgan): the infantry cross with HQ kept in the frame
    else if(tr.ech==='headquarters') h+='<text class="ech in" text-anchor="middle" y="3.5" style="stroke:none">HQ</text>';
    else if(tr.branch==='inf') h+='<path d="M'+(-q)+' '+(-q)+'L'+q+' '+q+'M'+(-q)+' '+q+'L'+q+' '+(-q)+'" stroke="'+col+'" stroke-width="1.4"/>';
    else if(MIL) h+=milWord(col);
    else if(tr.branch==='cav') h+='<path d="M'+(-q)+' '+q+'L'+q+' '+(-q)+'" stroke="'+col+'" stroke-width="1.4"/>';
    else if(DRG) h+='<path d="M'+(-DX/2)+' '+q+'L'+DX/2+' '+(-q)+'" stroke="'+col+'" stroke-width="1.4"/>'+drgWord(col,lk.fill);
    else if(tr.branch!=='ele') h+='<circle r="3.2" fill="'+col+'"/>';
    h+='<text class="ech" text-anchor="middle" y="'+(-D-3)+'">'+(ECH[tr.ech]||'')+'</text></g>';}
  else if(TUSKS&&tr.branch==='ele'){h+=tusker(col,soft||low,dsh)+'</g>'}   // elephants: the animal itself, no frame and no echelon mark
  else if(tr.branch==='nav'){   // ships: a hull, deckhouse and funnel in the side's colour, no frame and no echelon mark
    var sp=GALLEY?galleyPath(W,H):'M'+(-W-2)+' 1H'+(W+2)+'L'+(W-2)+' '+(H+1)+'H'+(-W+2)+'ZM-6 1V-3H5V1ZM-2 -3V'+(-H-1)+'H2V-3Z';
    h+='<path d="'+sp+'" fill="none" stroke="var(--u-halo)" stroke-width="5" stroke-linejoin="round"/><path d="'+sp+'" fill="'+col+'"'+((soft||low)?' fill-opacity=".6"':'')+' stroke="'+col+'" stroke-width="1.2" stroke-linejoin="round"'+dsh+'/></g>';}
  else{
  h+='<rect x="'+(-W)+'" y="'+(-H)+'" width="'+2*W+'" height="'+2*H+'" fill="none" stroke="var(--u-halo)" stroke-width="5"/>'+'<rect x="'+(-W)+'" y="'+(-H)+'" width="'+2*W+'" height="'+2*H+'" fill="'+lk.fill+'" stroke="'+col+'" stroke-width="1.8"'+dsh+'/>';
  if(tr.frame==='empty');   // an empty frame: nothing inside it, no staff (12 Dec 2026)
  else if(tr.frame==='hq-cross') h+='<path d="M'+(-W)+' '+(-H)+'L'+W+' '+H+'M'+(-W)+' '+H+'L'+W+' '+(-H)+'" stroke="'+col+'" stroke-width="1.4"/><text class="ech in" text-anchor="middle" y="4" style="stroke:var(--u-halo);stroke-width:3px;paint-order:stroke">HQ</text>';   // Fix 12b (15 Dec 2026, Morgan: Greene on View 4, "add the cross and keep the HQ in the box"): the infantry cross with the word HQ in the frame, no staff (its tail would run under View 4's number 1)
  else if(tr.ech==='headquarters') h+='<path d="M'+(-W)+' '+(-H)+'V'+(H+7)+'" stroke="'+col+'" stroke-width="1.8"/><text class="ech in" text-anchor="middle" y="4" style="stroke:none">HQ</text>';
  else if(tr.branch==='inf') h+='<path d="M'+(-W)+' '+(-H)+'L'+W+' '+H+'M'+(-W)+' '+H+'L'+W+' '+(-H)+'" stroke="'+col+'" stroke-width="1.4"/>';
  else if(MIL) h+=milWord(col);
  else if(tr.branch==='cav') h+='<path d="M'+(-W)+' '+H+'L'+W+' '+(-H)+'" stroke="'+col+'" stroke-width="1.4"/>';
  else if(DRG) h+='<path d="M'+(-W)+' '+H+'L'+W+' '+(-H)+'" stroke="'+col+'" stroke-width="1.4"/>'+drgWord(col,lk.fill);   // D-452
  else if(tr.branch!=='ele') h+='<circle r="3.4" fill="'+col+'"/>';
  h+='<text class="ech" text-anchor="middle" y="'+(-H-3)+'">'+(ECH[tr.ech]||'')+'</text></g>';}
  if(aboard) h+='<g transform="translate('+f1(x)+' '+f1(y+H+11)+') scale(1.35)">'+oShip(col)+'</g>';   // aboard ship: the small sailing ship under the frame   // aboard ship: the small sailing ship beside the frame
  if(u.lab){h+=labTie(u,x,y)+'<text class="ulab" text-anchor="'+u.lab[4]+'" x="'+f1(u.lab[5])+'" y="'+f1(u.lab[6])+'"'+labOp(u)+'>'+esc(u.txt)+'</text>';mv.hits.push({id:tr.id,r:[u.lab[0],u.lab[1],u.lab[0]+u.w,u.lab[1]+16]})}
  return h+'</g>';
}
/* Names on the map. Names from today's map are drawn where today's map shows: not on a period map, which carries its own.
   A name marked for period maps (show "period" or "both") is drawn there too. */
/* Places far off the map (show "far"): a town the reader knows the battle by, too far away to zoom out to. While it is off screen it is
   named at the edge of the map, on the line from the middle of the screen towards it, with an arrow and how far it is from the middle of
   the screen in a straight line; on screen it is a town like any other. They are named on every map, a reconstruction too. The edge is
   kept clear of the buttons over the map. */
var farKey='',farLater=0;
function farFrame(z){
  var R=wrap.getBoundingClientRect(),f={w:z.w,h:z.h,l:12,t:12,r:z.w-12,b:z.h-12};
  function rc(e){if(!e||e.classList.contains('gone'))return null;var r=e.getBoundingClientRect();return r.width&&r.height?[r.left-R.left,r.top-R.top,r.right-R.left,r.bottom-R.top]:null}
  [].forEach.call(wrap.querySelectorAll('.ctl'),function(e){var r=rc(e);if(!r)return;if(r[0]>z.w*0.6&&r[3]>z.h*0.2)f.r=Math.min(f.r,r[0]-10);else if(r[1]<z.h*0.3)f.t=Math.max(f.t,r[3]+10)});
  var bl=rc(wrap.querySelector('.bl'));f.bb=f.b;if(bl){f.b=Math.min(f.b,bl[1]-8);f.blr=bl[2]+8}   // the clock's box: the bottom edge is kept clear of it only above it
  var key=[f.l,f.t,f.r,f.b].map(Math.round).join();   // the buttons can settle after the map is first drawn: draw again once they have
  if(key!==farKey){farKey=key;clearTimeout(farLater);farLater=setTimeout(function(){mv.kick()},400)}
  return f}
/* A town off the map (show "far"): its name, its distance and an arrow, pinned to the edge of the map (Morgan, 29 Nov 2026: "fixed at the
   edges of the map so they don't distract the viewer"). The bearing and the distance are taken from the battle's own centre (view.origin),
   not the middle of the screen, so the pointer stays put while the map pans; zooming or resizing moves it along the edge to stay at it. */
var FAR_O=null;
function farName(l,L,z){
  var q=S(l.p),f=farFrame(z),cx=(f.l+f.r)/2,cy=(f.t+f.b)/2;
  if(q[0]>f.l&&q[0]<f.r&&q[1]>f.t&&q[1]<f.b) return townMark(q,l.t,L);   // on screen: a town like any other
  if(!FAR_O)FAR_O=B.fromLL(raw.view.origin);
  var wx=l.p[0]-FAR_O[0],wy=l.p[1]-FAR_O[1],o=S(FAR_O),o2=S([FAR_O[0]+wx,FAR_O[1]+wy]),dx=o2[0]-o[0],dy=o2[1]-o[1];   // the bearing on the screen from the battle's centre
  var k=Math.min(dx?((dx>0?f.r:f.l)-cx)/dx:1e9,dy?((dy>0?f.b:f.t)-cy)/dy:1e9),px=cx+dx*k,py=cy+dy*k,a=Math.atan2(dy,dx);
  var mi=Math.hypot(wx,wy)/1609.344,d=(mi<10?mi.toFixed(1):String(Math.round(mi)))+' mi',txt=l.t,tw=Math.max(txt.length*6.9,d.length*6)+6;
  var side=Math.abs(px-f.r)<1?'r':Math.abs(px-f.l)<1?'l':Math.abs(py-f.t)<1?'t':'b',ax,ay,an;   // the name sits inside the arrow, on the map side of it
  if(side==='b'&&f.blr&&dy>0){var k2=Math.min((f.bb-cy)/dy,dx?((dx>0?f.r:f.l)-cx)/dx:1e9),qx=cx+dx*k2;if(qx>f.blr+tw/2){px=qx;py=cy+dy*k2}}   // right of the clock's box: right down at the bottom edge
  if(side==='r'){ax=px-14;ay=py;an='end'} else if(side==='l'){ax=px+14;ay=py;an='start'} else if(side==='t'){ax=px;ay=py+22;an='middle'} else {ax=px;ay=py-26;an='middle'}
  var x0=an==='end'?ax-tw:an==='start'?ax:ax-tw/2,r=[x0,ay-12,x0+tw,ay+16],n=0;
  while(L.hit(r)&&n++<6){var s=side==='r'||side==='l'?[0,18]:[tw+6,0];r=[r[0]+s[0],r[1]+s[1],r[2]+s[0],r[3]+s[1]];ax+=s[0];ay+=s[1];px+=s[0];py+=s[1]}   // two places the same way: the second steps along the edge
  L.keep(r);
  var arrow='<path class="farr" transform="translate('+f1(px)+' '+f1(py)+') rotate('+f1(a*180/Math.PI)+')" d="M0 0L-11 -6L-8 0L-11 6Z"/>';
  return arrow+'<text class="opl far" text-anchor="'+an+'" x="'+f1(ax)+'" y="'+f1(ay)+'">'+esc(txt)+'</text><text class="pl far d" text-anchor="'+an+'" x="'+f1(ax)+'" y="'+f1(ay+13)+'">'+esc(d)+'</text>'}
/* One look for every town on every map (Morgan, 29 Nov 2026): the orientation's plain town mark and its name in the same type as the
   places whose holder an orientation tracks. A town an orientation already marks as a place is not drawn twice. */
function nmSub(q,m,L){if(!m||sNow<(Z.full_names||0))return '';var w=m.length*5.6+4,r=[q[0]+8,q[1]+8,q[0]+8+w,q[1]+20];if(L.hit(r))return '';L.keep(r);return '<text class="lm nmsub" x="'+f1(q[0]+8)+'" y="'+f1(q[1]+18)+'">'+esc(m)+'</text>'}   // Both: the modern name under the ancient
function townMark(q,name,L){var w=name.length*6.4+4,tries=[[q[0]+8,q[1]-7,'start'],[q[0]-8-w,q[1]-7,'end'],[q[0]-w/2,q[1]-22,'middle'],[q[0]-w/2,q[1]+8,'middle']],h='<g transform="translate('+f1(q[0])+' '+f1(q[1])+')">'+oTown().replace(/<circle /g,'<circle class="os" ')+'</g>';
  L.keep([q[0]-6,q[1]-6,q[0]+6,q[1]+6]);
  for(var i=0;i<tries.length;i++){var T=tries[i],rr=[T[0],T[1],T[0]+w,T[1]+14];if(L.hit(rr))continue;L.keep(rr);
    return h+'<text class="opl" text-anchor="'+T[2]+'" x="'+f1(T[2]==='start'?T[0]:T[2]==='end'?T[0]+w:T[0]+w/2)+'" y="'+f1(T[1]+11)+'">'+esc(name)+'</text>'}
  return h}
function placeHere(p){return OPL.some(function(x){return (!vwOn||vwPlaceOk(x))&&Math.hypot(x.p[0]-p[0],x.p[1]-p[1])<4000})}   // in a page in views, only the places the view draws (Fix 7b)
/* keep_names (D-613, 1 Jan 2027; Morgan: "Keep them"): the names a page lists are never dropped for want of room or for being zoomed out. A name stays in
   its usual place while that is free; else it goes to the nearest free spot, with a thin line back to its dot. It is never put over a unit's symbol, name or
   line. "Ieper (Ypres)" in the list shows the other name too. Only the pages that set it (First Ypres). */
var KEEPN=P.keep_names||null,KEPT={};
function keptAs(l){if(!KEEPN||(l.k!=='place'&&l.k!=='wood'))return null;var a=l.s?l.t+' ('+l.s+')':null;return a&&KEEPN.indexOf(a)>=0?a:KEEPN.indexOf(l.t)>=0?l.t:null}
/* The room the map's other names and village dots already have. A kept name goes round it, so keeping one name never costs the map another. */
function keptRoom(L,lvl){
  var dots=[],names=[];
  B.labels.forEach(function(l){if((l.k!=='place'&&l.k!=='wood')||(l.show||'current')!=='current')return;var q=S(l.p),wood=l.k==='wood';
    if(!wood)dots.push({l:l,r:[q[0]-3,q[1]-3,q[0]+3,q[1]+3]});
    if(keptAs(l)||(wood?sNow<(Z.woods_from||0):l.l>lvl))return;
    var w=l.t.length*(wood?5.9:l.l===0?6.6:5.9)+4,r=wood?[q[0]-w/2,q[1]-9,q[0]+w/2,q[1]+7]:[q[0]+5,q[1]-15,q[0]+8+w,q[1]-1];
    if(!L.hit(r))names.push({l:l,r:r})});
  return {names:names,all:dots.concat(names)}}
function keptName(l,txt,L,z,room){
  var q=S(l.p); if(q[0]<0||q[1]<0||q[0]>z.w||q[1]>z.h) return '';
  if(l.s&&sNow>=(Z.full_names||1e9)) txt=l.t+' ('+l.s+')';
  var wood=l.k==='wood',big=!wood&&l.l===0,w=txt.length*(big?7.4:6.2)+5,H=14;   // a little wide of the letters, so the name's own box really clears a symbol
  function onLine(r){return L.some(function(u){if(!u.line)return false;for(var i=1;i<u.pts.length;i++){var a=u.pts[i-1],b=u.pts[i],n=Math.max(1,Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/6));
    for(var j=0;j<=n;j++){var x=a[0]+(b[0]-a[0])*j/n,y=a[1]+(b[1]-a[1])*j/n;if(x>r[0]-3&&x<r[2]+3&&y>r[1]-3&&y<r[3]+3)return true}}return false})}
  var keepOff=room.all;
  function free(r){return r[0]>=2&&r[1]>=2&&r[2]<=z.w-2&&r[3]<=z.h-2&&!L.hit(r)&&!onLine(r)&&!keepOff.some(function(o){return o.l!==l&&r[0]<o.r[2]&&r[2]>o.r[0]&&r[1]<o.r[3]&&r[3]>o.r[1]})}
  function near(r){return [Math.min(Math.max(q[0],r[0]),r[2]),Math.min(Math.max(q[1],r[1]),r[3])]}
  function cost(r){var e=near(r),dx=e[0]-q[0],dy=e[1]-q[1],d=Math.hypot(dx,dy);if(d<=9)return d;
    for(var k=9;k<d;k+=4){var x=q[0]+dx*k/d,y=q[1]+dy*k/d;if(L.hit([x-1,y-1,x+1,y+1]))return d+20}return d}   // a line back that would run under a symbol counts as 20 px further
  var was=KEPT[txt],going=!!(clk&&clk.playing),now=Date.now(),old=null,best=null;
  var home=wood?[q[0]-w/2,q[1]-7,q[0]+w/2,q[1]+7]:[q[0]+5,q[1]-15,q[0]+5+w,q[1]-1];
  /* A move in play: prefer a spot with a little air round it (it lasts longer) and one close to where the name just was. */
  function rank(r,k){if(!going)return k;var air=free([r[0]-7,r[1]-7,r[2]+7,r[3]+7])?0:14;return k+air+(was?0.4*Math.hypot(r[0]-q[0]-was.d[0],r[1]-q[1]-was.d[1]):0)}
  function seek(){
    best=free(home)?{r:home,k:rank(home,0)}:null;
    if(going&&old) return;
    for(var g=4;g<=72&&(!best||best.k>g);g+=4) for(var deg=0;deg<360;deg+=15){   // ring by ring outwards: no spot further out can beat one already ranked nearer
      var a=deg*Math.PI/180,c=Math.cos(a),s=Math.sin(a),upright=Math.abs(c)<0.3;
      (upright?[-w/2,-w/4,-3*w/4,0,-w]:[c>0?0:-w]).forEach(function(dx){var x=q[0]+c*g+dx,y=q[1]+s*g+(s>0.3?0:s<-0.3?-H:-H/2),r=[x,y,x+w,y+H];
        if(free(r)){var k=rank(r,cost(r));if(!best||k<best.k)best={r:r,k:k}}})}}
  if(was){var p=[q[0]+was.d[0],q[1]+was.d[1],q[0]+was.d[0]+w,q[1]+was.d[1]+H],k0=keepOff;keepOff=room.names;if(free(p))old=p;keepOff=k0}   // the spot it had stays good though it passes over a dot
  seek(); if(!best&&!old){keepOff=room.names;seek()}   // a crowded phone: a village's dot may be passed over, never another name
  /* While the battle plays, a name stays where it is for as long as that spot is free: it does not hop about. Standing still, it takes the nearest spot,
     unless the one it had is all but as near. Back in its usual place, clear of everything for 3 s, it goes home. */
  var since=was&&was.since;
  if(old){ since=free(home)?since||now:0;
    if(going){best={r:since&&now-since>3000?home:old}} else if(!best||cost(old)<=cost(best.r)+4) best={r:old} }
  var h=wood?'':'<circle cx="'+f1(q[0])+'" cy="'+f1(q[1])+'" r="'+(big?3:2.2)+'" fill="var(--u-ink)" opacity="'+(big?1:.7)+'"/>';
  if(!best){delete KEPT[txt];return h}   // no room anywhere near: left off rather than laid over a unit
  var r=best.r,e=near(r); KEPT[txt]={d:[r[0]-q[0],r[1]-q[1]],since:since||0}; L.keep(r);
  if(Math.hypot(e[0]-q[0],e[1]-q[1])>9) h+='<path class="knl" d="M'+f1(q[0])+' '+f1(q[1])+'L'+f1(e[0])+' '+f1(e[1])+'" fill="none" stroke="var(--u-ink)" stroke-width=".9" opacity=".75"/>'+(wood?'<circle cx="'+f1(q[0])+'" cy="'+f1(q[1])+'" r="2" fill="var(--u-ink)" opacity=".75"/>':'');
  var an=r[2]<=q[0]?'end':r[0]>=q[0]?'start':'middle',tx=an==='end'?r[2]-2:an==='start'?r[0]+2:(r[0]+r[2])/2;   // the letters sit against the dot's side of the box
  return h+'<text class="'+(wood?'wl':'pl'+(big?' big':''))+'" text-anchor="'+an+'" x="'+f1(tx)+'" y="'+f1(r[1]+11)+'">'+esc(txt)+'</text>'}
function mapNames(L,cover){
  var z=mv.size(),lvl=sNow>=(Z.labels||0)?1:0,h='',cur=!!(base.current||base.sat||base.backdrop==='current'||through()),tp=cur&&!base.sat&&topo();
  var TER={ridge:1,hill:1},LB=B.labels.filter(function(l){return TER[l.k]}).concat(B.labels.filter(function(l){return !TER[l.k]}));   // the lie of the land is named first, so roads and woods give way to it
  var KRM=KEEPN?keptRoom(L,lvl):null;
  if(KEEPN) LB=LB.filter(keptAs).concat(LB.filter(function(l){return !keptAs(l)}));   // D-613: the names a page keeps are placed before the rest
  if(base.rc&&base.rc.sheet&&placeNames){var sh=base.rc.sheet,tq=S(B.fromLL([sh[0]+(sh[2]-sh[0])*0.03,sh[1]+(sh[3]-sh[1])*0.1])),tt=String(base.rc.title).split(': ');   // the sheet's title, where a map of the time carried it; it says what the sheet is
    if(sNow>0.04&&sNow<0.3&&tq[0]>-200&&tq[1]>20&&tq[0]<z.w&&tq[1]<z.h+40){var tr=[tq[0]-6,tq[1]-44,tq[0]+215,tq[1]+24];L.keep(tr);
      h+='<g class="rct" transform="translate('+f1(tq[0])+' '+f1(tq[1])+')"><text class="t1" y="-24">'+esc(tt[0].split(', ')[0])+'</text><text class="t2" y="-4">'+esc(tt[0].split(', ').slice(1).join(', '))+'</text><text class="t3" y="16">'+esc(cap(tt[1]||'A reconstruction'))+'</text></g>'}}
  LB.forEach(function(l0){var l=l0;if(NMS&&l0.pl){if(!nmLive(l0.pl,t))return;var np=nmPair(l0.pl,l0.t,t);l=Object.assign({},l0,{t:np[0],s:'',s2:np[1]})}   // the place-names mode (30 Nov 2026)
    if(l.show==='far'){ if(placeNames&&!rgNameOff(l)) h+=farName(l,L,z); return }
    if(vwOn&&vwSkipName(l)) return;   // a view may leave a base-map name off (skip_names, 13 Dec 2026)
    var show=l.show||'current'; if(rgNameOff(l)) return; if(base.rc?show!=='recon':(show==='recon'||(cur?show==='period':show==='current'))) return;   // a reconstructed map carries the names read for it, and only those
    if(tp&&(l.k==='road'||l.k==='water'||l.k==='town')) return;   // the modern map names its own roads, streams and towns; the battle's landmarks and high ground are still named
    if((l.k==='road'||l.k==='water')?!lineNames:!placeNames) return;
    if(TER[l.k]){ if(l.l>lvl) return; var q0=S(l.p); if(q0[0]<-200||q0[1]<-200||q0[0]>z.w+200||q0[1]>z.h+200) return;
      if(l.k==='ridge'){ // a ridge: its name spaced out along the crest, slid along it to find room clear of the units; a key ridge is named even under them
        var tw=l.t.length*9.1,ra=l.a*Math.PI/180,ux=Math.cos(ra),uy=Math.sin(ra),ca=Math.abs(ux),sa=Math.abs(uy),bw=(tw*ca+14*sa)/2,bh=(tw*sa+14*ca)/2,pick=null,rr;
        [0,45,-45,90,-90,140,-140].some(function(o){var cx=q0[0]+ux*o,cy=q0[1]+uy*o;rr=[cx-bw,cy-bh,cx+bw,cy+bh];if(rr[0]<2||rr[1]<2||rr[2]>z.w-2||rr[3]>z.h-2||L.hit(rr))return false;pick=[cx,cy,rr];return true});
        if(!pick){if(l.l>0)return;pick=[q0[0],q0[1],null]} else L.keep(pick[2]);
        h+='<text class="rl'+(pick[2]?'':' under')+'" text-anchor="middle" transform="translate('+f1(pick[0])+' '+f1(pick[1])+') rotate('+l.a+')" y="4">'+esc(l.t)+'</text>'; return}
      // a hill: a summit mark, and its name beside it
      // two hill names at one point (D-506, 31 Dec 2026, Gettysburg's 1863 map): one mark, and the second name a line under the first, on the same side of the mark
      var at1=function(x){return x.k==='hill'&&x.show===l.show&&x.rc===l.rc&&Math.abs(x.p[0]-l.p[0])<1&&Math.abs(x.p[1]-l.p[1])<1},same=LB.filter(at1);
      if(same[0]!==l0) return;   // drawn with the first of them
      var hw=l.t.length*7.3+4,hr=[q0[0]+7,q0[1]-16,q0[0]+9+hw,q0[1]],hl=[q0[0]-9-hw,q0[1]-16,q0[0]-7,q0[1]],side=!L.hit(hr)?hr:!L.hit(hl)?hl:null;
      h+='<path class="hm" d="M'+f1(q0[0])+' '+f1(q0[1]-5)+'l4.5 7.5h-9z"/>';
      if(!side&&l.l>0) return; if(side) L.keep(side);
      h+='<text class="hl'+(side?'':' under')+'"'+(side===hl?' text-anchor="end" x="'+f1(q0[0]-8)+'"':' x="'+f1(q0[0]+8)+'"')+' y="'+f1(q0[1]-4)+'">'+esc(l.t)+(l.s&&sNow>=(Z.full_names||1e9)?' <tspan class="old">('+esc(l.s)+')</tspan>':'')+'</text>';
      same.slice(1).forEach(function(x,i){var y=q0[1]-4+13*(i+1),w=x.t.length*7.3+2,left=side===hl; if(side) L.keep(left?[q0[0]-8-w,y-11,q0[0]-7,y+3]:[q0[0]+7,y-11,q0[0]+8+w,y+3]);
        h+='<text class="hl'+(side?'':' under')+'"'+(left?' text-anchor="end" x="'+f1(q0[0]-8)+'"':' x="'+f1(q0[0]+8)+'"')+' y="'+f1(y)+'">'+esc(x.t)+'</text>'}); return}
    var kn=keptAs(l);if(kn){ if(!(cover&&l.p[0]>cover[0]&&l.p[0]<cover[2]&&l.p[1]>cover[1]&&l.p[1]<cover[3])) h+=keptName(l,kn,L,z,KRM); return }
    if(l.l>lvl&&l.k!=='wood') return;
    var nl=(l.k==='area'&&vwOn)?vwLeader(l):null;if(nl&&Array.isArray(nl[0]))nl=vwLeadPick(l,nl,L,z);var na=nl?[nl[0],nl[1]]:(l.k==='area'&&vwOn)?vwNameAt(l):null;   // name_leader (Fix 7): the name at a clear spot, with a thin line to a point inside its colony   // name_at (13 Dec 2026): this view sets this name's place, and it keeps it over the map's crowding rule
    if(!na&&cover&&l.p[0]>cover[0]&&l.p[0]<cover[2]&&l.p[1]>cover[1]&&l.p[1]<cover[3]) return;
    var q=S(na?B.fromLL(na):l.p); if(q[0]<-60||q[1]<-20||q[0]>z.w+60||q[1]>z.h+20) return;
    if(l.k==='road'||l.k==='water'){ // laid along the road or stream; skipped where it would sit on a unit or another name
      var tw=(l.t.length+(l.s?l.s.length+3:0))*5.7,ca=Math.abs(Math.cos(l.a*Math.PI/180)),sa=Math.abs(Math.sin(l.a*Math.PI/180)),bw=(tw*ca+13*sa)/2,bh=(tw*sa+13*ca)/2,r=[q[0]-bw,q[1]-bh,q[0]+bw,q[1]+bh];
      if(r[0]<2||r[1]<2||r[2]>z.w-2||r[3]>z.h-2||L.hit(r)) return; L.keep(r);
      h+='<text class="sl'+(l.k==='water'?' w':'')+'" text-anchor="middle" transform="translate('+f1(q[0])+' '+f1(q[1])+') rotate('+l.a+')" y="'+(ORI&&l.k==='road'?'-4':'3.5')+'">'+esc(l.t)+(l.s?' <tspan class="old">('+esc(l.s)+')</tspan>':'')+'</text>'; return}
    if(l.k==='area'||l.k==='town'||l.k==='wood'){
      if(l.k==='area'&&!na&&inkNames(l.p)) return;   // close in, the period map's own lettering names the district
      if(l.k==='town'&&Z.towns_until&&sNow>Z.towns_until) return; if(l.k==='wood'&&sNow<(Z.woods_from||0)) return;
      if(l.k==='town'){ if((ORI&&octlOn&&placeHere(l.p))||(KS&&kbPostHere(l))) return; h+=townMark(q,l.t,L)+nmSub(q,l.s2,L); return }   // a town: the one look (29 Nov 2026); its modern name beneath in Both
      var aw=l.t.length*(l.k==='wood'?5.9:base.rc?12.8:8.2)/2,ar=[q[0]-aw,q[1]-9,q[0]+aw,q[1]+7]; if(!na&&L.hit(ar)) return; L.keep(ar);
      if(nl)h+=vwLeaderSvg(ar,S(B.fromLL([nl[2],nl[3]])));
      h+='<text class="'+(l.k==='wood'?'wl':'al'+(l.k==='town'?' town':''))+'" text-anchor="middle" x="'+f1(q[0])+'" y="'+f1(q[1]+4)+'">'+esc(l.t)+'</text>'; return}
    // a place or a landmark: a dot, and its name if there is room
    if(l.k==='landmark'&&sNow<(Z.landmarks_from||0)) return;
    var big=l.k==='place'&&l.l===0,full=l.s&&sNow>=(Z.full_names||1e9),txt=l.t+(full?' ('+l.s+')':''),w=txt.length*(big?6.6:5.9)+4,pr=[q[0]+5,q[1]-15,q[0]+8+w,q[1]-1],hid=L.hit(pr);
    h+='<circle cx="'+f1(q[0])+'" cy="'+f1(q[1])+'" r="'+(big?3:2.2)+'" fill="var(--u-ink)" opacity="'+(big?1:.7)+'"/>'; if(hid) return; L.keep(pr);
    h+='<text class="'+(l.k==='place'?'pl'+(big?' big':''):'lm')+'" x="'+f1(q[0]+7)+'" y="'+f1(q[1]-4)+'">'+esc(l.t)+(full?' <tspan class="old">('+esc(l.s)+')</tspan>':'')+'</text>'});
  if(placeNames) h+=contourNames(L);   // last, so the names of places come first
  if(global.__wmLbl)global.__wmLbl(L,z);   // test hook (13 Dec 2026): hands a test the layout, to ask where a name would fit
  return h}
function seriesAt(){var d=Math.max(T0,stamp(t));for(var i=0;i<series.length;i++)if(d>=series[i].t0&&d<=series[i].t1)return series[i];return series[series.length-1]}
var seriesShown=null,lastCredit='';
function showSeries(H){ if(H===seriesShown) return; if(H){mv.moveImage('pic-series',WM.asset(H.images[0].file),H.images[0].ll);if(!seriesShown)mv.show('pic-series',true); var nx=series[series.indexOf(H)+1]; if(nx)mv.prefetch(WM.asset(nx.images[0].file))} else mv.show('pic-series',false); seriesShown=H }
function paintCredit(H){var c,mc=MOD?(MOD.link?'<a href="'+esc(MOD.link)+'" target="_blank" rel="noopener">'+esc(MOD.credit)+'</a>':esc(MOD.credit)):'',now=topo()?mc:(raw.base&&raw.base.credit&&!/OpenStreetMap/.test(raw.base.credit)?'Map data: '+esc(raw.base.credit):WM.OSM_CREDIT);
  if(base.current) c=now;
  else if(base.sat){var im=base.imagery;c=(im.link?'<a href="'+esc(im.link)+'" target="_blank" rel="noopener">'+esc(im.credit)+'</a>':esc(im.credit))+' &middot; Names: '+WM.OSM_CREDIT}
  else if(base.rc) c=esc(base.rc.credit||'A WarMapper reconstruction');
  else{var m=H||base.m,und=base.backdrop==='current'||through(); c=(H?esc(m.short)+', '+esc(m.label)+(stamp(t)>m.t1?' (the last one)':'')+' &middot; ':'')+esc(m.credit)+(und?' &middot; '+now:(modOn?' &middot; Around it: '+mc:''))}
  if(hsVis||hsRc||trnOf()) c+=' &middot; '+(trnOf()?'Relief and contours':hsRc?'Relief':'Terrain shading')+': <a href="'+esc(HS.link)+'" target="_blank" rel="noopener">'+esc(HS.credit)+'</a>';
  if(c!==lastCredit){lastCredit=c;$('credit').innerHTML=c;if(info)panelKey=''}}   // the i panel lists the credits: redraw it if it is open
/* The credits are under the i button. They also show on the map for five seconds when the page opens and when the reader changes the
   map, then fade (OpenStreetMap's attribution guideline: show the credit first; after five seconds it may collapse behind an "i"). */
var creditTimer=0;
function flashCredit(){var e=$('credit');e.classList.remove('gone');clearTimeout(creditTimer);creditTimer=setTimeout(function(){e.classList.add('gone')},5000)}
/* Next, on the map (27 Nov 2026, Morgan: "on the map and in the pane"): once the clock reaches the end, a button over the map opens the next
   playback of the chapter, or the course page after the last; the pane offers the same. */
var NXT=LINKS.filter(function(x){return x.kind==='next'})[0]||null;
function paintNext(){var b=$('nextb');if(!NXT||vwOn){if(b)b.hidden=true;return}if(!b){b=document.createElement('button');b.id='nextb';b.className='cont nextb';b.hidden=true;wrap.appendChild(b);
    b.addEventListener('click',function(){openLink(NXT.id)})}
  var on=!landing&&t>=T1-1e-6&&!(clk&&clk.playing)&&(!ORI||oHalt==null);b.hidden=!on;var tx='Next: '+NXT.name+' \u2192';if(b.textContent!==tx)b.textContent=tx}
function draw(){ if(base.rg) rgFade();
  drawN++;
  sNow=mv.scale(); mv.hits.length=0;
  var H=base.series?seriesAt():null; if(series.length) showSeries(H); paintModern(H); paintHill(); paintCredit(H); trnTick(); inkTick(); marksTick(); rcDateTick();
  var cover=base.backdrop==='current'?(H||base.m).box:null;
  evf=evFocus();if(KS)kbDraw();
  var hp=KS?kbHand():hoPhase(); if(hoGoalAt&&Date.now()>=hoGoalAt){hoGoalAt=0;if(!follow){goal=home();goalK=(P.opening_ease!=null?+P.opening_ease:0.03)}}
  var sc=scene(),L=layout(unitsOn&&!landing&&!(hp&&hp.own<=0)?sc:[]),oh=ORI?oriSvg(L):'',kbo=(KS&&!base.own)?kbOpenSvg(L,hp?hp.old:0):'',h=mapNames(L,cover);   // an orientation's places and clashes claim their room before the names   // on landing the map is shown alone; the units come on when the battle is started
  if(vwPlanMarks()){VW_SYM={};L.forEach(function(u){if(u.o.tr.id&&!u.noSym)VW_SYM[u.o.tr.id]=[u.x,u.y]})}
  L.sort(function(a,b){return (a.o.tr.id===sel)-(b.o.tr.id===sel)});   // the selected unit last, so it sits on top
  var us=arrowsSvg(sc)+intentsSvg(sc); L.forEach(function(u){us+=unitSvg(u,'line')}); if(FLOT)us+=flotSvg(sc); L.forEach(function(u){us+=unitSvg(u,'sym')});   // N-1: the front line over the bodies' lines, under their frames
  if(hp)us='<g opacity="'+hp.own.toFixed(2)+'">'+us+'</g>'; var ho=(HO&&!base.own&&(landing&&!preset||hp))?hoSvg(landing?1:hp.old):'';
  h+=altSvg()+trailsSvg()+(KS&&!base.own?kbRoad():'')+(vwOn?vwRoutes():'')+dayEndsSvg(sc)+oh+afterSvg(L)+kbo+us+ho+(LC&&!vwOn?lcSvg(L):'')+(vwOn?vwSvg(L):'')+(KS&&!base.own?kbSvg(L):''); ov.innerHTML=h;   // a page in views: its number marks over everything, and no boxes but its own
  if(global.__wmProbe)global.__wmProbe({t:t,units:L.filter(function(u){return !u.noSym&&u.o.tr.id}).map(function(u){return {id:u.o.tr.id,x:u.x,y:u.y,cx:u.c[0],cy:u.c[1],op:u.op,kind:u.o.s.kind,lab:u.lab?LABS[u.o.tr.id]:-1,nm:u.lab?[u.lab[0],u.lab[1],u.lab[2],u.lab[3],u.lab[5],u.lab[6]]:null,no:u.labOp==null?1:u.labOp,tx:u.txt,sn:u.sn||null,about:u.o.s.k&&u.o.s.k.about?1:0,side:u.o.tr.side,nav:u.o.tr.branch==='nav'?1:0,lv:u.lvKids||null,sl:u.ghost||u.lvF>0||brk[u.o.tr.id]?1:0,hw:symHW(u.o.tr),pts:u.line&&u.pts?u.pts.map(function(p){return [Math.round(p[0]),Math.round(p[1])]}):null}}),groups:L.filter(function(u){return !u.noSym&&!u.o.tr.id&&u.o.tr.side}).map(function(u){return u.o.tr.side})});   // for tests: what was just drawn (N-6: and the sides drawn as one group mark, playback.groups, zoomed right out)
   // the units over an orientation's places and clashes (Morgan, 29 Nov 2026)
  var su=P.scale_bar||(byDay?'km':'yards'),sk=$('scale');
  if(!base.own) WM.scaleBar(sk,mv.mPerPx(),su);
  else if(base.m.raw.approx_m_per_px) WM.scaleBar(sk,base.m.raw.approx_m_per_px/sNow,su,true,base.m.raw.scale_note||'Roughly: this map is not to scale');   // a sketch: a rough scale where it is nearest to true
  else{var nt='<span class="nts">'+esc(base.m.raw.scale_note||'Not to scale')+'</span>';if(sk._h!==nt){sk._h=nt;sk.innerHTML=nt}}
  var off=$('offnote'),on=base.own&&base.m.raw.off_note; if(on&&t<B.time(on.until)){off.hidden=false;off.textContent=on.text} else off.hidden=true;
  if(ORI) oNote(off);   // a gap in an orientation's list
  paintNext();
  renderPanel(landing?[]:sc); noteView();
}

/* ---------- the base maps ---------- */
var CUR=[],PICS={};
var cssNum=function(n,d){return function(c){var v=parseFloat(c(n));return isNaN(v)?d:v}};   // a paint value read from the page's settings, so it follows the theme and the Muted switch
function buildBase(){
  var W=ROADS[ORI?'operational':style],f=[],lat=raw.view.origin[1],minor=!!Z.minor_roads_from,wide=(raw.base&&raw.base.widths)||{},mask=bases.filter(function(b){return b.clip})[0];
  if(MOD){ // the modern map, under the pictures and over the battle's own drawing of today's ground (which it replaces)
    mv.map.addSource('sur',{type:'raster',tiles:[MOD.tiles],tileSize:MOD.tile_size||256,minzoom:MOD.min_zoom||0,maxzoom:MOD.max_zoom||16});
    mv.map.on('sourcedata',function(e){if(e.sourceId==='sur'&&e.tile&&!modOff)modFail=0})}
  if(HS) mv.map.addSource('dem',{type:'raster-dem',tiles:[HS.tiles],encoding:HS.encoding,tileSize:HS.tile_size||256,maxzoom:HS.max_zoom});
  // imagery bases: tiles from the provider's own service, under everything else. MapLibre fetches tiles only while the layer is shown.
  bases.forEach(function(b){if(!b.sat)return;var im=b.imagery,id='sat-'+b.id;
    mv.map.addSource(id,{type:'raster',tiles:[im.tiles],tileSize:im.tile_size||256,minzoom:im.min_zoom||0,maxzoom:im.max_zoom||18});
    mv.layer({id:id,type:'raster',source:id,layout:{visibility:'none'},paint:{'raster-fade-duration':0,'raster-saturation':cssNum('--img-sat',0),'raster-brightness-min':cssNum('--img-lo',0),'raster-brightness-max':function(c){return +c('--raster-max')||1}}})});
  B.base.areas.forEach(function(a){f.push(WM.feat('area',a.ll,{k:a.kind==='wood'?'wood':'lake'}))});
  B.base.lines.forEach(function(l){
    if(l.kind==='water'){f.push(WM.feat('line',l.ll,wide[l.name]?{k:'river',gw:wide[l.name]}:{k:'water',w:compact?(l.cls==='river'?3.6:2.6):(l.cls==='river'?3.2:1.6)}));return}
    if(l.kind==='former-water'){f.push(WM.feat('line',l.ll,{k:'former'}));return}
    if(l.kind==='rail'){f.push(WM.feat('line',l.ll,{k:'rail'}));return}
    var w=W[l.cls]||W[W._];f.push(WM.feat('line',l.ll,{k:'road',major:(!compact&&(l.cls==='m'||l.cls==='p'))?1:0,e:w[0],w:w[1],minor:(minor&&(l.cls==='r'||l.cls==='v'))?1:0}))});
  if(mask){ // everything outside the period map is covered, so the current map ends where the period map does
    var c=B.maps[mask.clip].ll,far=[[-9,-9],[10,-9],[10,10],[-9,10],[-9,-9]].map(function(q){return B.toLL([EXT[0]+(EXT[2]-EXT[0])*q[0],EXT[1]+(EXT[3]-EXT[1])*q[1]])});
    f.push({type:'Feature',properties:{k:'mask'},geometry:{type:'Polygon',coordinates:[far,[c[0],c[3],c[2],c[1],c[0]]]}})}
  mv.geo('base',f);
  var is=function(k){return ['==',['get','k'],k]},round={'line-cap':'round','line-join':'round'},mz=minor?mv.zoomFor(Z.minor_roads_from):0;
  var px=function(zm){return 512*Math.pow(2,zm)/(EARTH*Math.cos(lat*Math.PI/180))};   // screen pixels per metre at a zoom level
  function add(spec){CUR.push(spec.id);spec.source='base';mv.layer(spec)}
  add({id:'b-wood',type:'fill',filter:is('wood'),paint:{'fill-color':'var(--wood)'}});
  add({id:'b-lake',type:'fill',filter:is('lake'),paint:{'fill-color':'var(--water)'}});
  // a river given a width on the ground is drawn that wide, so its width in pixels doubles with each zoom level
  add({id:'b-river',type:'line',filter:is('river'),layout:round,paint:{'line-color':'var(--water)','line-width':['interpolate',['exponential',2],['zoom'],6,['*',['get','gw'],px(6)],22,['*',['get','gw'],px(22)]]}});
  add({id:'b-water',type:'line',filter:is('water'),layout:round,paint:{'line-color':'var(--water)','line-width':['get','w']}});
  add({id:'b-former',type:'line',filter:is('former'),paint:{'line-color':'var(--water)','line-width':2,'line-dasharray':[2.5,2]}});
  add({id:'b-rail',type:'line',filter:is('rail'),paint:{'line-color':'var(--rail)','line-width':1.6,'line-dasharray':[4.4,2.5]}});
  // side streets and tracks are left out when zoomed right out
  var mn=function(v){return ['all',is('road'),['==',['get','minor'],v]]},col=function(c){return ['match',['get','major'],1,c('--road-major'),c('--road')]};
  add({id:'b-edge-minor',type:'line',minzoom:mz,filter:mn(1),layout:round,paint:{'line-color':'var(--road-edge)','line-width':['get','e']}});
  add({id:'b-edge',type:'line',filter:mn(0),layout:round,paint:{'line-color':'var(--road-edge)','line-width':['get','e']}});
  add({id:'b-road-minor',type:'line',minzoom:mz,filter:mn(1),layout:round,paint:{'line-color':'var(--road)','line-width':['get','w']}});
  add({id:'b-road',type:'line',filter:mn(0),layout:round,paint:{'line-color':col,'line-width':['get','w']}});
  mv.layer({id:'b-mask',type:'fill',source:'base',filter:is('mask'),paint:{'fill-color':'var(--bg)'}});
  if(MOD) mv.layer({id:'sur',type:'raster',source:'sur',layout:{visibility:'none'},paint:{'raster-fade-duration':0,'raster-saturation':cssNum('--mod-sat',-0.2),'raster-brightness-min':cssNum('--mod-lo',0),'raster-contrast':cssNum('--mod-con',0),'raster-brightness-max':function(c){return +c('--raster-max')||1}}});
  if(HS) mv.layer({id:'hill',type:'hillshade',source:'dem',layout:{visibility:'none'},paint:{'hillshade-exaggeration':HS.exaggeration,'hillshade-illumination-direction':315,
    'hillshade-shadow-color':'var(--hs-shadow)','hillshade-highlight-color':'var(--hs-light)','hillshade-accent-color':'var(--hs-shadow)'}});
  // the period maps: each base's pictures; the map of the day is one picture, re-pointed when the date calls for another
  bases.forEach(function(b){PICS[b.id]=[];
    if(b.series){ if(series.length){mv.image('pic-series',WM.asset(series[0].images[0].file),series[0].images[0].ll);mv.show('pic-series',false)} return }
    if(!b.m) return;
    b.m.images.forEach(function(im,i){var id='pic-'+b.id+'-'+i;PICS[b.id].push({id:id,url:WM.asset(im.file),detail:im.detail});
      mv.image(id,WM.asset(im.file),b.own?[0,0,b.m.size[0],b.m.size[1]]:im.ll,b.own?WORLDS[worldOf(b)]:undefined);mv.show(id,false)})});
  mv.map.addLayer({id:'iiif-slot',type:'background',layout:{visibility:'none'}});   // full-detail tiles go in here, over the pictures
  for(var rk in RECON) buildRecon(RECON[rk],px);
}
/* ---------- a reconstructed base map: drawn from data, in period dress ---------- */
/* The look is that of an Army engineer's map of about 1900: toned paper, water in a pale wash with lines drawn along the shore, roads as
   double lines, the railway with its ties, walls in a heavy line, relief shaded in the ink's own brown. All of it is drawn by the map
   library from the battle file's lines, so it stays sharp at any zoom and sits on the same ground as the units. The colours are the
   paper's, the same in the light and dark themes. */
var RCL={},rcSel=null,RCF={};
function unpackLL(s){var out=[],x=0,y=0;s.split(';').forEach(function(t,i){var a=t.split(',');x=i?x+(+a[0]):+a[0];y=i?y+(+a[1]):+a[1];out.push([x/1e5,y/1e5])});return out}
function paperGrain(){ // a small tile of toned paper (soft mottle and a little speckle), made here so the page carries no picture for it
  var n=256,d=new Uint8Array(n*n*4),s=7,r=function(){s=(s*16807)%2147483647;return s/2147483647},i,j;
  var field=function(c){var g=[],k;for(k=0;k<c*c;k++)g.push(r());var w=n/c;return function(x,y){var fx=x/w,fy=y/w,x0=Math.floor(fx)%c,y0=Math.floor(fy)%c,x1=(x0+1)%c,y1=(y0+1)%c,u=fx-Math.floor(fx),v=fy-Math.floor(fy);u=u*u*(3-2*u);v=v*v*(3-2*v);
    return g[y0*c+x0]*(1-u)*(1-v)+g[y0*c+x1]*u*(1-v)+g[y1*c+x0]*(1-u)*v+g[y1*c+x1]*u*v}},A=field(4),Bf=field(16);
  for(j=0;j<n;j++)for(i=0;i<n;i++){var k=(j*n+i)*4,v=A(i,j)*0.6+Bf(i,j)*0.28+r()*0.12-0.5,dark=v<0;d[k]=dark?104:255;d[k+1]=dark?80:249;d[k+2]=dark?46:228;d[k+3]=Math.round(Math.min(1,Math.abs(v)*2.2)*(dark?58:66))}
  return {width:n,height:n,data:d}}
function blockhouseIcon(){var n=28,cv=document.createElement('canvas');cv.width=cv.height=n;var c=cv.getContext('2d');c.fillStyle='#efe4c8';c.strokeStyle='#33291f';c.lineWidth=2.4;c.fillRect(5,5,18,18);c.strokeRect(5,5,18,18);c.lineWidth=1.6;c.strokeRect(10.5,10.5,7,7);
  return {width:n,height:n,data:new Uint8Array(c.getImageData(0,0,n,n).data.buffer)}}
/* A reconstructed map follows the clock (Morgan, 25 Nov 2026: every reconstruction): a line is drawn only on the days its `from` and `to` cover,
   so a fort comes on when it was built and a boundary goes when the land was ceded. Dates are compared by the day. */
var RCFILT={},rcDayNow=null;
function rcDayNum(v,d){return v?WM.dk(WM.dpart(v)):d}
/* On a phase clock a work can come on in its phase (2 Dec 2026, the siege of Carthage: Scipio's lines, the mole in lengths, the new channel). Such a
   feature carries `show`, [from, to] on the playback's own clock, written by the exporter from the feature's phase. RCK lists the moments at which
   anything comes on or goes; the lines are then compared by how many of those moments have passed, so the filters change only when something does.
   A feature without `show` (the regional map's dated roads and harbours) is drawn if its dates cover the playback's date, as before. Without any
   `show` in the file, RCK is null and nothing here is used. */
var RCK=null;
if(PHS){(function(){var q={};(raw.reconstructions||[]).forEach(function(R){R.features.forEach(function(x){if(x.show){q[B.time(x.show[0])]=1;q[B.time(x.show[1])]=1}})});var ks=Object.keys(q).map(Number).sort(function(a,b){return a-b});if(ks.length)RCK=ks})()}
function rcStep(v){var n=0;for(var i=0;i<RCK.length;i++)if(RCK[i]<=v+1e-6)n++;return n}
function rcToday(){return RCK?rcStep(Math.min(t,T1-0.01)):rcDayNum(B.isoOf(Math.floor(t+1e-6)),0)}
function rcSpan(x){if(!RCK)return [rcDayNum(x.from,0),rcDayNum(x.to,99999999)];if(x.show)return [rcStep(B.time(x.show[0])),rcStep(B.time(x.show[1]))-1];
  var d=rcDayNum(B.isoOf(Math.floor(T0+1e-6)),0);return rcDayNum(x.from,0)<=d&&rcDayNum(x.to,99999999)>=d?[0,99999999]:[99999999,0]}
function rcDated(f,day){var c=['all',['<=',['get','d0'],day],['>=',['get','d1'],day]];return f?['all',f,c]:c}
function rcDateTick(){if(!base.rc)return;var d=rcToday();if(d===rcDayNow)return;rcDayNow=d;for(var id in RCFILT)if(mv.map.getLayer(id))mv.map.setFilter(id,rcDated(RCFILT[id],d))}
function buildRecon(R,px){
  var src='rc-'+R.id,f=[],ids=[],sh=R.sheet,is=function(k){return ['==',['get','k'],k]},round={'line-cap':'round','line-join':'round'};
  var inks=R.features.filter(function(x){return x.kind==='ink'&&x.file}),iz=inks.length?Math.min.apply(null,inks.map(function(x){return x.from_zoom||13.5})):99;   // the zoom from which a period map's own ink comes in
  INKS[R.id]=inks.map(function(x,n){var c=unpackLL(x.at[0]).slice(0,4),z0=x.from_zoom||13.5,fl=x.files&&x.files.length?x.files:[[z0,x.file]];return {n:n,id:x.id,corners:c,lv:fl.map(function(q){return {z:q[0],file:q[1]}})}});
  MARKS[R.id]=R.features.filter(function(x){return x.kind==='marks'&&x.file}).map(function(x,n){var q=unpackLL(x.at[0]),lo=q.map(function(p){return p[0]}),la=q.map(function(p){return p[1]}),sp=rcSpan(x);
    return {n:n,id:x.id,file:x.file,z:x.from_zoom||13.7,box:[Math.min.apply(null,lo),Math.min.apply(null,la),Math.max.apply(null,lo),Math.max.apply(null,la)],d0:sp[0],d1:sp[1],next:0}});
  R.features.forEach(function(x){RCF[x.id]=x;if(x.kind==='marks')return;var pr={k:x.kind,id:x.id,cls:x['class']||'',gw:x.width_m||0,mp:x.min_px||0,lo:x.confidence==='low'?1:0,un:x.under?1:0,sd:x.side_colour||'',d0:0,d1:0},g,sp=rcSpan(x);pr.d0=sp[0];pr.d1=sp[1];
    if(x.shape==='point') g={type:'Point',coordinates:x.at};
    else if(x.shape==='areas') g={type:'MultiPolygon',coordinates:x.at.map(function(a){return a.map(unpackLL)})};   // several areas under one record (the esteros of a district)
    else{var rings=x.at.map(unpackLL);g=x.shape==='line'?{type:'LineString',coordinates:rings[0]}:x.shape==='lines'?{type:'MultiLineString',coordinates:rings}:{type:'Polygon',coordinates:rings}}
    f.push({type:'Feature',properties:pr,geometry:g})});
  if(sh){var o=[[sh[0]-3,sh[1]-3],[sh[2]+3,sh[1]-3],[sh[2]+3,sh[3]+3],[sh[0]-3,sh[3]+3],[sh[0]-3,sh[1]-3]],e=[[sh[0],sh[1]],[sh[0],sh[3]],[sh[2],sh[3]],[sh[2],sh[1]],[sh[0],sh[1]]];
    f.push({type:'Feature',properties:{k:'off',d0:0,d1:99999999},geometry:{type:'Polygon',coordinates:[o,e]}});f.push({type:'Feature',properties:{k:'frame',d0:0,d1:99999999},geometry:{type:'LineString',coordinates:e}})}
  mv.geo(src,f);
  if(!mv.map.hasImage('rc-grain')) mv.map.addImage('rc-grain',paperGrain(),{pixelRatio:1});
  if(!mv.map.hasImage('rc-bh')) mv.map.addImage('rc-bh',blockhouseIcon(),{pixelRatio:2});
  function add(spec,keep){if(!keep)ids.push(spec.id);spec.source=spec.source||src;spec.layout=spec.layout||{};spec.layout.visibility='none';if(spec.source===src&&spec.type!=='background'){RCFILT[spec.id]=spec.filter||null;spec.filter=rcDated(spec.filter,rcToday())}mv.layer(spec)}
  var zw=function(w){return ['interpolate',['linear'],['zoom'],10,w*0.45,13,w,16,w*2,19,w*4.5]},   // line widths grow with the zoom, as a map drawn at a larger scale would have them
      gw=['interpolate',['exponential',2],['zoom']].concat([4,6,8,10,12,14,16,18,20,22].reduce(function(a,z){return a.concat([z,['max',['*',['get','gw'],px(z)],['get','mp']]])},[]));   // a width on the ground, in metres, but never thinner than min_px screen pixels (since 25 Nov 2026: a state's rivers)
  add({id:src+'-paper',type:'background',paint:{'background-pattern':'rc-grain','background-opacity':0.5}});
  /* Relief on a reconstructed map comes from coarser elevation tiles than today's map uses (zoom 11, about 75 m a pixel, enlarged smoothly), so the
     shading shows the lie of the land and not today's buildings, which the fine tiles pick up as bumps on flat ground. */
  if(HS&&!mv.map.getSource('dem-rc')) mv.map.addSource('dem-rc',{type:'raster-dem',tiles:[HS.tiles],encoding:HS.encoding,tileSize:HS.tile_size||256,maxzoom:rcTop=Math.min(HS.max_zoom||11,R.relief_zoom||11)});
  if(HS&&!mv.map.getLayer('rc-hill')) add({id:'rc-hill',type:'hillshade',source:'dem-rc',paint:{'hillshade-exaggeration':1,'hillshade-illumination-direction':315,'hillshade-shadow-color':'var(--rc-shade)','hillshade-highlight-color':'var(--rc-light)','hillshade-accent-color':'var(--rc-shade)'}},true);
  addTerrainLayers(R);   // a terrain version of this map: its contours go here, under the water and the lines
  /* regions (30 Nov 2026, Morgan: "sourced lines plus shaded regions" for a war with no period map): an approximate area in a side's colour,
     shaded softly with a blurred edge and no line, dated like every feature (SR-31); the pane and key say approximate */
  var rgc=['match',['get','sd'],'red','#b02a1c','purple','#6b2c8f','black','#2b2724','blue','#124f93','#7b776f'];
  add({id:src+'-region',type:'fill',filter:is('region'),paint:{'fill-color':rgc,'fill-opacity':0.09,'fill-antialias':false}});
  add({id:src+'-regionedge',type:'line',filter:is('region'),paint:{'line-color':rgc,'line-width':['interpolate',['linear'],['zoom'],4,10,8,22],'line-blur':['interpolate',['linear'],['zoom'],4,10,8,22],'line-opacity':0.07}});
  /* woods (25 Dec 2026, Morgan, D-501: "Green tint, trees close up"): an even tint, which halves where the tree marks (kind `marks`, marksTick) come in.
     The layer is there only on a map that has woods, so every other map draws as before. */
  if(R.features.some(function(x){return x.kind==='wood'})) add({id:src+'-wood',type:'fill',filter:is('wood'),paint:{'fill-color':'var(--rc-wood)','fill-opacity':woodTint(R,false)}});
  add({id:src+'-sea',type:'fill',filter:is('sea'),paint:{'fill-color':'var(--rc-water)','fill-antialias':false}});
  [[2.6,0.9,0.5],[6,0.75,0.36],[10.5,0.6,0.24],[16,0.5,0.14]].forEach(function(q,i){   // lines drawn along the shore, fainter as they go out
    add({id:src+'-lining'+i,type:'line',filter:is('shore'),layout:{'line-join':'round'},paint:{'line-color':'var(--rc-water-ink)','line-width':zw(q[1]),'line-offset':zw(q[0]),'line-opacity':q[2]}})});
  add({id:src+'-depth',type:'line',filter:is('depth'),layout:round,paint:{'line-color':'var(--rc-water-ink)','line-width':['interpolate',['linear'],['zoom'],7,0.5,11,0.9,14,1.4],'line-opacity':0.55,'line-dasharray':[5,3]}});   // depth lines of a sea sheet (30 Nov 2026): thin, dashed, in the water's own ink
  add({id:src+'-water',type:'fill',filter:['any',is('river'),is('water')],paint:{'fill-color':'var(--rc-water)'}});
  add({id:src+'-stream',type:'line',filter:is('stream'),layout:round,paint:{'line-color':'var(--rc-water)','line-width':gw}});
  add({id:src+'-streambank',type:'line',filter:is('stream'),layout:{'line-join':'round'},paint:{'line-color':'var(--rc-water-ink)','line-width':zw(0.9),'line-gap-width':gw}});
  add({id:src+'-bank',type:'line',filter:['any',is('river'),is('water')],layout:{'line-join':'round'},paint:{'line-color':'var(--rc-water-ink)','line-width':zw(1)}});
  /* the period map's own fine lines (street and block edges, dykes, field lines, hachures): thin ink, coming in as the reader zooms in */
  var un=['==',['get','un'],1],giveWay=function(v){return ['case',un,0,v]};   // a traced line that a period map's own ink also draws gives way to it as the ink comes in
  add({id:src+'-detail',type:'line',filter:is('detail'),minzoom:11.4,layout:round,paint:{'line-color':'var(--rc-ink)','line-width':['interpolate',['linear'],['zoom'],11.4,0.3,13,0.55,15,1,17,1.7,19,3],
    'line-opacity':iz<99?['interpolate',['linear'],['zoom'],11.4,0.3,12.5,0.6,iz+0.1,0.72,iz+0.9,giveWay(0.8)]:['interpolate',['linear'],['zoom'],11.4,0.3,12.5,0.6,14,0.8]}});
  add({id:src+'-shore',type:'line',filter:is('shore'),layout:round,paint:{'line-color':'var(--rc-ink)','line-width':zw(1.5),'line-dasharray':['case',['==',['get','lo'],1],['literal',[6,2.2]],['literal',[1,0]]]}});
  var BD=P.borders||{},bw=+BD.width||0,un=Array.isArray(BD.unrun)&&BD.unrun.length?BD.unrun:null;   // playback.borders (14 Dec 2026, Fix 8 of Morgan's review of the Greene lead-up: "Show the borders of the colonies using dashed lines on all these maps"): one page's own border style; other pages keep the dot-dash
  /* borders.unrun (14 Dec 2026, Fix 8b: "Continue to draw dotted lines west"): the ids of the lines a charter, proclamation or agreement had set but
     no one had run by the page's time. They are drawn dotted (round dots, borders.dot_dash and borders.dot_width), the rest dashed. Without it, one layer as before. */
  var isUn=un?['in',['get','id'],['literal',un]]:null;
  add({id:src+'-bound',type:'line',filter:un?['all',is('boundary'),['!',isUn]]:is('boundary'),layout:{'line-cap':'butt'},paint:{'line-color':'var(--rc-ink)','line-width':bw?['interpolate',['linear'],['zoom'],5,bw,9,bw*1.45,13,bw*2.2]:['interpolate',['linear'],['zoom'],5,1.1,9,1.6,13,2.4],'line-dasharray':BD.dash||[5,2,1,2],'line-opacity':BD.opacity!=null?+BD.opacity:0.85}});   // a province or Indian boundary (since 25 Nov 2026)
  if(un){var dw=+BD.dot_width||(bw||1.1)*1.3;
    add({id:src+'-boundu',type:'line',filter:['all',is('boundary'),isUn],layout:{'line-cap':'round'},paint:{'line-color':'var(--rc-ink)','line-width':['interpolate',['linear'],['zoom'],5,dw,9,dw*1.45,13,dw*2.2],'line-dasharray':BD.dot_dash||[0,2.4],'line-opacity':BD.opacity!=null?+BD.opacity:0.85}})}
  // kind lane (a sea lane the fleets kept to) is not drawn: Morgan, 30 Nov 2026, "Keep sea lanes hidden"; routes of kind sea follow it
  add({id:src+'-break',type:'line',filter:is('breakwater'),paint:{'line-color':'var(--rc-ink)','line-width':zw(0.9),'line-gap-width':zw(1.3)}});
  var rw=function(m,o){var by=function(i){return ['match',['get','cls'],'main',m[i],o[i]]};return ['interpolate',['linear'],['zoom'],10,by(0),12,by(1),14,by(2),17,by(3)]};   // zoomed out a road is one ink line; closer in it opens into the double line of the engineer's map
  add({id:src+'-roadedge',type:'line',filter:is('road'),layout:round,paint:{'line-color':'var(--rc-ink)','line-width':rw([1,1.5,3.6,8],[0.6,1,2.6,6])}});
  add({id:src+'-road',type:'line',filter:is('road'),layout:round,paint:{'line-color':'var(--rc-road)','line-width':rw([0,0,1.9,5.2],[0,0,1.1,3.6])}});
  add({id:src+'-rail',type:'line',filter:is('rail'),paint:{'line-color':'var(--rc-ink)','line-width':zw(1.3)}});
  add({id:src+'-ties',type:'line',filter:is('rail'),paint:{'line-color':'var(--rc-ink)','line-width':zw(5.5),'line-dasharray':[0.22,1.9]}});
  add({id:src+'-wallfill',type:'fill',filter:is('wall'),paint:{'fill-color':'var(--rc-town)'}});
  var wop=iz<99?{'line-opacity':['interpolate',['linear'],['zoom'],iz+0.1,1,iz+0.9,giveWay(1)]}:{},wp=function(o){for(var k in wop)o[k]=wop[k];return o};
  add({id:src+'-wall',type:'line',filter:is('wall'),layout:{'line-join':'miter'},paint:wp({'line-color':'var(--rc-wall)','line-width':zw(3.4)})});
  add({id:src+'-wallin',type:'line',filter:is('wall'),layout:{'line-join':'miter'},paint:wp({'line-color':'var(--rc-paper)','line-width':zw(0.9)})});
  if(inks.length){ add({id:src+'-inkslot',type:'background'},true);   // the ink pictures go in here when the reader comes close enough: over the traced roads and walls, under the field works and blockhouses
    add({id:src+'-inkhit',type:'fill',filter:is('ink'),minzoom:iz,paint:{'fill-color':'#000','fill-opacity':0.001}}) }   // nothing to see: it lets a tap on the ink find its record
  add({id:src+'-works',type:'line',filter:is('entrenchment'),paint:{'line-color':'#8c2f25','line-width':zw(3),'line-dasharray':[0.9,0.7]}});   // field works, in the colour of the side that dug them
  add({id:src+'-bh',type:'symbol',filter:is('blockhouse'),layout:{'icon-image':'rc-bh','icon-allow-overlap':true,'icon-size':['interpolate',['linear'],['zoom'],10,0.6,13,0.9,16,1.4]}});
  add({id:src+'-off',type:'fill',filter:is('off'),paint:{'fill-color':'var(--bg)'}});
  add({id:src+'-frame',type:'line',filter:is('frame'),paint:{'line-color':'var(--rc-ink)','line-width':2.4,'line-offset':-5}});
  add({id:src+'-frame2',type:'line',filter:is('frame'),paint:{'line-color':'var(--rc-ink)','line-width':0.9}});
  addTerrainTop(R);
  RCL[R.id]=ids;
}
/* ---------- the terrain version of a reconstructed map ----------
   A base with `terrain` ({recon:id, terrain:{...}}) adds the lie of the land, and adds more of it the closer the reader looks.
   The page reads elevation tiles (the same service as the shading) once, over `extent` (the reconstruction's sheet if none is given), and
   hands them to a background worker. The tiles are a radar surface (SRTM, 2000) that carries the buildings of its day, so the worker
   cleans them first: every bump narrower than about `open_m` (a block, a tower, a dump) is taken off, and what is left is smoothed over
   about `smooth_m`. That leaves the broad lie of the land. It is today's ground, not 1899's, and the map details say so.
   From that surface the worker makes
     - one relief picture for the whole extent: shadow and light in the map's own inks, a faint tint that deepens with height, and,
       beyond the reconstruction's sheet, today's sea;
     - contour lines for what is on screen, afresh whenever the reader moves or zooms: the interval closes in with the zoom (`steps`:
       [zoom, interval in metres, interval of the heavier lines]) and the surface is sampled a few screen pixels apart whatever the zoom,
       so the lines stay smooth curves however close the reader comes; half-metre lines are drawn dashed, as form lines;
     - spot heights: the summits on screen, more of them the closer the reader looks.
   Where `extent` is wider than the sheet the terrain runs on past the sheet's edge and fills the screen at any shape of window; a thin
   dotted line marks where the traced maps stop, and the reader cannot move past the extent. */
/* Drawn once (23 Dec 2026, code review 2, item 3): the relief is the same for every reader, so `terrain.picture` {relief, heights} may name it ready
   made (tools/make_relief.py makes both with the functions below, so they are what the page would have worked out). `relief` is the picture. `heights`
   is the cleaned surface in one small file, from which the worker draws contours and spot heights as before, at any zoom; it is fetched only for a map
   shown in its own right (a region under a field has no contours). With them the page asks for no elevation tile. If either cannot be had, or the
   browser cannot read it, the page works the relief out from the tiles as it does without them. */
var TRN={};
function picWait(){var X=base.terrain&&base.rc&&TRN[base.rc.id];return !!(X&&X.pic&&X.state!=='ready'&&X.state!=='failed')}   // its picture is on its way: no live shading meanwhile, which would fetch tiles
function trnOf(b){b=b||base;var X=b&&b.terrain&&b.rc&&TRN[b.rc.id];return X&&X.state==='ready'?X:null}
function trnWide(b){b=b||base;return !!(b&&b.terrain&&b.terrain.extent&&b.rc)}
var TRN_STEPS=[[0,20,100],[11.2,10,50],[12.4,5,25],[13.4,2,10],[14.4,1,5],[15.6,0.5,5]];
function addTerrainLayers(R){ var T=bases.filter(function(b){return b.terrain&&b.recon===R.id})[0]; if(!T||TRN[R.id]) return;
  var tc=T.terrain,src='rt-'+R.id,X=TRN[R.id]={state:'idle',src:src,T:tc,layers:[],top:[],z:tc.zoom||12,ext:tc.extent||R.sheet,sheet:R.sheet,req:0,busy:false,dirty:false,cur:null,pic:tc.picture&&HS?tc.picture:null,
    steps:(tc.steps||TRN_STEPS).map(function(s){return [s[0],s[1],s[2]||s[1]*5]})};
  mv.geo(src,[]);
  var cls=function(c){return ['==',['get','c'],c]},add=function(spec){spec.source=src;spec.layout={visibility:'none','line-join':'round'};mv.layer(spec);X.layers.push(spec.id)};
  add({id:src+'-c3',type:'line',filter:cls(3),paint:{'line-color':'var(--rc-contour)','line-width':0.8,'line-dasharray':[0.4,2.6],'line-opacity':0.5}});                                 // doubtful: low ground where the radar most likely saw a mass of buildings
  add({id:src+'-c0',type:'line',filter:cls(0),paint:{'line-color':'var(--rc-contour)','line-width':0.6,'line-dasharray':[5,4],'line-opacity':0.6}});                                  // half-metre form lines
  add({id:src+'-c1',type:'line',filter:cls(1),paint:{'line-color':'var(--rc-contour)','line-width':['interpolate',['linear'],['zoom'],10,0.35,13,0.6,16,0.85],'line-opacity':0.8}});
  add({id:src+'-c2',type:'line',filter:cls(2),paint:{'line-color':'var(--rc-contour)','line-width':['interpolate',['linear'],['zoom'],10,0.8,13,1.2,16,1.7]}});                       // the heavier lines
  add({id:src+'-coast',type:'line',filter:cls(9),paint:{'line-color':'var(--rc-water-ink)','line-width':1.1,'line-opacity':0.85}});                                                  // today's shore, beyond the sheet
}
function addTerrainTop(R){ var X=TRN[R.id]; if(!X||!X.T.extent||!R.sheet) return; var sh=R.sheet;   // where the traced maps stop
  mv.geo(X.src+'-lim',[{type:'Feature',properties:{},geometry:{type:'LineString',coordinates:[[sh[0],sh[1]],[sh[0],sh[3]],[sh[2],sh[3]],[sh[2],sh[1]],[sh[0],sh[1]]]}}]);
  mv.layer({id:X.src+'-limit',type:'line',source:X.src+'-lim',layout:{visibility:'none'},paint:{'line-color':'var(--rc-ink)','line-width':1,'line-dasharray':[0.6,3.2],'line-opacity':0.55}}); X.top.push(X.src+'-limit')}
/* where the heights lie: `tc` is the base's terrain, `ext` the ground worked. W x H cells of tile zoom z, the first at (X0, Y0) of that zoom's n x n; px metres
   a cell; ro and rs, the reach of the cleaning and of the smoothing in cells. It stands alone: tools/make_relief.py runs it too. */
function trnGrid(tc,ext){ var z=tc.zoom||12,e=ext,n=256*Math.pow(2,z),wx=function(l){return (l+180)/360*n},wy=function(a){var r=a*Math.PI/180;return (1-Math.log(Math.tan(r)+1/Math.cos(r))/Math.PI)/2*n};
  var lat0=(e[1]+e[3])/2,px=40075016.686*Math.cos(lat0*Math.PI/180)/n,ro=Math.max(1,Math.round(((tc.open_m||230)/px-1)/2)),rs=Math.max(1,Math.round((tc.smooth_m||60)/px/1.1)),pad=ro+3*rs+3;
  var X0=Math.floor(wx(e[0]))-pad,X1=Math.ceil(wx(e[2]))+pad,Y0=Math.floor(wy(e[3]))-pad,Y1=Math.ceil(wy(e[1]))+pad;
  return {z:z,n:n,px:px,ro:ro,rs:rs,X0:X0,Y0:Y0,W:X1-X0,H:Y1-Y0} }
/* what the worker is told besides the heights themselves */
function trnInit(tc,sheet,ext,G){ return {t:'init',W:G.W,H:G.H,X0:G.X0,Y0:G.Y0,n:G.n,px:G.px,ro:G.ro,rs:G.rs,ex:tc.relief||4,sheet:sheet,ext:ext,wide:!!tc.extent,tint:tc.tint!==false,
  doubt:tc.doubt===false?null:{below:(tc.doubt&&tc.doubt.below_m)||9,rise:(tc.doubt&&tc.doubt.rise_m)||2.5,r:Math.max(1,Math.round((((tc.doubt&&tc.doubt.across_m)||600)/G.px-1)/2))}} }
/* the heights off the tiles, asked for all at once; each is asked for once more if it does not come. `tiles` is the service's address. */
function trnTiles(G,tiles,terr){ var g=new Float32Array(G.W*G.H),jobs=[],z=G.z,X0=G.X0,Y0=G.Y0,W=G.W,H=G.H;
  var cv=document.createElement('canvas');cv.width=cv.height=256;var cx=cv.getContext('2d',{willReadFrequently:true});
  for(var ty=Math.floor(Y0/256);ty<=Math.floor((Y0+H-1)/256);ty++)for(var tx=Math.floor(X0/256);tx<=Math.floor((X0+W-1)/256);tx++)(function(tx,ty){
    var u=tiles.replace('{z}',z).replace('{x}',tx).replace('{y}',ty);
    jobs.push(fetch(u).catch(function(){return fetch(u,{cache:'reload'})}).then(function(r){if(!r.ok)throw new Error(r.status);return r.blob()}).then(createImageBitmap).then(function(im){
      cx.clearRect(0,0,256,256);cx.drawImage(im,0,0);var d=cx.getImageData(0,0,256,256).data;
      for(var j=0;j<256;j++){var y=ty*256+j-Y0;if(y<0||y>=H)continue;for(var i=0;i<256;i++){var x=tx*256+i-X0;if(x<0||x>=W)continue;var k=(j*256+i)*4;
        g[y*W+x]=terr?d[k]*256+d[k+1]+d[k+2]/256-32768:-10000+(d[k]*65536+d[k+1]*256+d[k+2])*0.1}}}))})(tx,ty);
  return Promise.all(jobs).then(function(){return g}) }
function loadTerrain(R){ var X=TRN[R.id]; if(!X||X.state!=='idle'||!HS) return; X.state='loading'; X.G=trnGrid(X.T,X.ext);
  if(!X.pic){trnLive(X);return}
  relPic(X.pic.relief,function(url){trnRelief(X,url)},function(){X.pic=null;trnLive(X)});
  if(base.rc===R) trnHeights(X) }
function trnFail(X){X.state='failed';panelKey='';paintFade();mv.kick()}
/* the relief picture goes on the map, over the whole ground worked */
function trnRelief(X,url){ if(!mv.map.style||!mv.map.getLayer('bg')){whenMap(function(){trnRelief(X,url)});return}
  var G=X.G,ll=function(x,y){return [(G.X0+x)/G.n*360-180,Math.atan(Math.sinh(Math.PI*(1-2*(G.Y0+y)/G.n)))*180/Math.PI]};
  if(!mv.map.getLayer(X.src+'-relief')){
    mv.map.addSource(X.src+'-img',{type:'image',url:url,coordinates:[ll(0,0),ll(G.W,0),ll(G.W,G.H),ll(0,G.H)]});
    mv.layer({id:X.src+'-relief',type:'raster',source:X.src+'-img',layout:{visibility:'none'},paint:{'raster-fade-duration':0,'raster-resampling':'linear'}},X.src+'-c3');
    X.layers.unshift(X.src+'-relief')}
  X.state='ready'; paintHill(); paintFade(); lastCredit=''; panelKey=''; mv.kick() }
/* what comes back from the worker */
function trnGot(X){ return function(m){
    if(m.t==='fail'){ X.busy=false; if(X.state!=='ready') trnFail(X); else if(X.eng&&X.eng.file) trnLive(X); return }   // a heights file that does not fit its map: the tiles instead
    if(m.t==='ready'){
      if(m.blob) trnRelief(X,URL.createObjectURL(m.blob));
      else{var c2=document.createElement('canvas');c2.width=m.w;c2.height=m.h;c2.getContext('2d').putImageData(new ImageData(m.rgba,m.w,m.h),0,0);trnRelief(X,c2.toDataURL('image/png'))}
      return }
    if(m.t==='view'){ X.busy=false; if(m.id!==X.req) return;
      X.cur={key:m.key,box:m.box,labs:m.labs,spots:m.spots,minor:m.st<=1}; whenMap(function(){mv.map.getSource(X.src).setData({type:'FeatureCollection',features:m.lines}); mv.kick()}) } } }
/* worked out by this page from the tiles: the relief, if it is not there already, and the surface for the contours */
function trnLive(X){ if(X.live) return; X.live=true; X.eng=null;
  trnTiles(X.G,HS.tiles,HS.encoding!=='mapbox').then(function(g){ var m=trnInit(X.T,X.sheet,X.ext,X.G); m.g=g; X.busy=false; X.eng=terrainEngine(trnGot(X)); X.eng(m,[g.buffer]); mv.kick() }).catch(function(){if(X.state!=='ready')trnFail(X)}) }
/* the surface from its file: asked for once, when the map is shown in its own right */
function trnHeights(X){ if(X.eng||X.asked||X.live) return; X.asked=true; if(!X.pic.heights){trnLive(X);return}   // a region the reader chose to see alone: no file is kept for it
  fetch(WM.asset(X.pic.heights)).then(function(r){if(!r.ok)throw new Error(r.status);return r.blob()}).then(function(b){return new Response(b.stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()}).then(function(b){
    var m=trnInit(X.T,X.sheet,X.ext,X.G); m.t='heights'; m.b=b; var E=terrainEngine(trnGot(X)); E.file=true; E(m,[b]); X.eng=E; mv.kick() }).catch(function(){trnLive(X)}) }
/* asked on every drawing of the map: contours and spot heights for what is on screen, if what the worker last sent no longer covers it */
function trnTick(){ var X=trnOf(); if(!X) return; if(!X.eng){if(X.pic)trnHeights(X);return} var zm=mv.map.getZoom(),b=mv.map.getBounds(),w=b.getWest(),s=b.getSouth(),e=b.getEast(),n=b.getNorth(),st=X.steps[0];
  X.steps.forEach(function(q){if(zm>=q[0])st=q});
  var c=Math.pow(2,zm+1-X.z),cell=Math.max(1/16,Math.min(2,Math.pow(2,Math.round(Math.log2(3.5/c))))),key=st[1]+'|'+st[2]+'|'+cell,cur=X.cur;   // c: screen pixels to a cell of the heights; samples are taken 2.5 to 5 pixels apart
  if(cur&&cur.key===key&&w>=cur.box[0]&&e<=cur.box[2]&&s>=cur.box[1]&&n<=cur.box[3]) return;
  if(X.busy){X.dirty=true;return}
  var mx=(e-w)*0.3,my=(n-s)*0.3,E=X.ext,box=[Math.max(E[0],w-mx),Math.max(E[1],s-my),Math.min(E[2],e+mx),Math.min(E[3],n+my)];
  if(cur&&cur.key===key&&cur.box.join()===box.join()) return;   // already all there is (the screen reaches past the extent)
  X.busy=true; X.dirty=false; X.eng({t:'view',id:++X.req,key:key,box:box,st:st[1],ix:st[2],cell:cell,spots:zm>=(X.T.spots_from||12.6)?Math.max(2,Math.round(22*cell)):0});
}
function terrainEngine(recv){
  try{ var src='var core=('+terrainCore+')(function(m,tr){postMessage(m,tr||[])});onmessage=function(e){try{core(e.data)}catch(x){postMessage({t:"fail",why:String(x)})}}';
    var w=new Worker(URL.createObjectURL(new Blob([src],{type:'text/javascript'}))); w.onmessage=function(e){recv(e.data)}; w.onerror=function(){recv({t:'fail'})};
    return function(m,tr){w.postMessage(m,tr||[])} }
  catch(e){ var core=terrainCore(function(m){setTimeout(function(){recv(m)},0)}); return function(m){setTimeout(function(){try{core(m)}catch(x){recv({t:'fail'})}},0)} }   // no worker to be had: on the page's own thread
}
/* The worker. It stands alone (it is sent to the worker as text), so it uses nothing from the page around it. */
function terrainCore(post){
  var G=null;
  /* take off what is narrower than the opening (the lowest ground near each point, then the highest of those), then smooth (three passes of a box filter, close to a Gaussian) */
  function run(a,W,H,r,f,init){var t=new Float32Array(W*H),o=new Float32Array(W*H),x,y,i,v;
    for(y=0;y<H;y++)for(x=0;x<W;x++){v=init;for(i=-r;i<=r;i++){var xx=x+i;if(xx>=0&&xx<W)v=f(v,a[y*W+xx])}t[y*W+x]=v}
    for(y=0;y<H;y++)for(x=0;x<W;x++){v=init;for(i=-r;i<=r;i++){var yy=y+i;if(yy>=0&&yy<H)v=f(v,t[yy*W+x])}o[y*W+x]=v}return o}
  function box(a,W,H,r){var t=new Float32Array(W*H),o=new Float32Array(W*H),x,y;
    for(y=0;y<H;y++){var s=0,c=0;for(x=0;x<=r&&x<W;x++){s+=a[y*W+x];c++}for(x=0;x<W;x++){t[y*W+x]=s/c;var ad=x+r+1,rm=x-r;if(ad<W){s+=a[y*W+ad];c++}if(rm>=0){s-=a[y*W+rm];c--}}}
    for(x=0;x<W;x++){var s2=0,c2=0;for(y=0;y<=r&&y<H;y++){s2+=t[y*W+x];c2++}for(y=0;y<H;y++){o[y*W+x]=s2/c2;var ad2=y+r+1,rm2=y-r;if(ad2<H){s2+=t[ad2*W+x];c2++}if(rm2>=0){s2-=t[rm2*W+x];c2--}}}return o}
  /* the surface between the cells: a smooth (cubic B-spline) reading of the grid at cw x ch points, the first at (x0, y0) and `cell` cells apart.
     Every picture and every contour is read through this, at whatever spacing the zoom calls for, so they agree with each other. */
  function bw(f){var f2=f*f,f3=f2*f;return [(1-3*f+3*f2-f3)/6,(4-6*f2+3*f3)/6,(1+3*f+3*f2-3*f3)/6,f3/6]}
  function sample(A,x0,y0,cw,ch,cell){var W=G.W,H=G.H,out=new Float32Array(cw*ch),r0=Math.floor(y0)-1,r1=Math.floor(y0+(ch-1)*cell)+2,nr=r1-r0+1,tmp=new Float32Array(nr*cw),i,j,r,k;
    for(i=0;i<cw;i++){var gx=x0+i*cell,ix=Math.floor(gx),w=bw(gx-ix),xs=[0,0,0,0];for(k=0;k<4;k++)xs[k]=Math.max(0,Math.min(W-1,ix-1+k));
      for(r=0;r<nr;r++){var row=Math.max(0,Math.min(H-1,r0+r))*W;tmp[r*cw+i]=w[0]*A[row+xs[0]]+w[1]*A[row+xs[1]]+w[2]*A[row+xs[2]]+w[3]*A[row+xs[3]]}}
    for(j=0;j<ch;j++){var gy=y0+j*cell,iy=Math.floor(gy),v=bw(gy-iy),b=(iy-1-r0)*cw;
      for(i=0;i<cw;i++)out[j*cw+i]=v[0]*tmp[b+i]+v[1]*tmp[b+cw+i]+v[2]*tmp[b+2*cw+i]+v[3]*tmp[b+3*cw+i]}
    return out}
  function lonOf(gx){return (G.X0+gx+0.5)/G.n*360-180} function latOf(gy){return Math.atan(Math.sinh(Math.PI*(1-2*(G.Y0+gy+0.5)/G.n)))*180/Math.PI}
  function gxOf(l){return (l+180)/360*G.n-G.X0-0.5} function gyOf(a){var r=a*Math.PI/180;return (1-Math.log(Math.tan(r)+1/Math.cos(r))/Math.PI)/2*G.n-G.Y0-0.5}
  /* lines of equal value through a grid (marching squares), joined end to end. levels(mn,mx) lists the values to draw through a cell
     whose corners run from mn to mx; skip(i,j) leaves a cell out. Returns [{L:value, p:[[x,y],...]}] in grid steps. */
  function iso(F,cw,ch,levels,skip){ var lv={},order=[],x,y;
    for(y=0;y<ch-1;y++)for(x=0;x<cw-1;x++){ var o=y*cw+x,a=F[o],b=F[o+1],c=F[o+cw+1],d=F[o+cw],mn=Math.min(a,b,c,d),mx=Math.max(a,b,c,d); if(mn===mx||(skip&&skip(o))) continue;
      var Ls=levels(mn,mx); for(var q=0;q<Ls.length;q++){ var L=Ls[q],idx=(a>=L?8:0)|(b>=L?4:0)|(c>=L?2:0)|(d>=L?1:0); if(idx===0||idx===15) continue;
        var T=o*2,Bm=(o+cw)*2,Le=o*2+1,Ri=(o+1)*2+1,segs;   // the cell's edges: top, bottom, left, right
        switch(idx){case 1:case 14:segs=[[Le,Bm]];break;case 2:case 13:segs=[[Bm,Ri]];break;case 3:case 12:segs=[[Le,Ri]];break;case 4:case 11:segs=[[T,Ri]];break;
          case 6:case 9:segs=[[T,Bm]];break;case 7:case 8:segs=[[Le,T]];break;
          case 5:segs=(a+b+c+d)/4>=L?[[Le,T],[Bm,Ri]]:[[Le,Bm],[T,Ri]];break;default:segs=(a+b+c+d)/4>=L?[[Le,Bm],[T,Ri]]:[[Le,T],[Bm,Ri]]}
        var g=lv[L]; if(!g){g=lv[L]={L:L,s:[],p:{}};order.push(g)}
        for(var s=0;s<segs.length;s++){ for(var e=0;e<2;e++){var k=segs[s][e]; if(g.p[k]===undefined){var cell=k>>1,ex=cell%cw,ey=(cell/cw)|0,v0=F[cell],v1=(k&1)?F[cell+cw]:F[cell+1],f=(L-v0)/(v1-v0);g.p[k]=(k&1)?[ex,ey+f]:[ex+f,ey]}} g.s.push(segs[s]) } } }
    var out=[];
    order.forEach(function(g){var by={},used=new Uint8Array(g.s.length),i;
      for(i=0;i<g.s.length;i++){var s=g.s[i];(by[s[0]]||(by[s[0]]=[])).push(i);(by[s[1]]||(by[s[1]]=[])).push(i)}
      for(i=0;i<g.s.length;i++){ if(used[i]) continue; used[i]=1; var line=[g.s[i][0],g.s[i][1]];
        for(var end=1;end>=0;end--){ for(;;){var k=end?line[line.length-1]:line[0],c2=by[k],nx=-1;for(var j=0;j<c2.length;j++)if(!used[c2[j]]){nx=c2[j];break} if(nx<0)break; used[nx]=1;
          var o2=g.s[nx][0]===k?g.s[nx][1]:g.s[nx][0]; if(end)line.push(o2);else line.unshift(o2)} }
        if(line.length>=4) out.push({L:g.L,p:line.map(function(k){return g.p[k]})}) } });
    return out}
  function init(m){ var W=m.W,H=m.H,g=m.g,i,j,N=W*H,wet=new Float32Array(N);
    for(i=0;i<N;i++) wet[i]=g[i]<=0.01?1:0;                                                   // the radar survey sets the sea to nothing at all
    wet=run(run(wet,W,H,1,Math.min,1),W,H,1,Math.max,0);                                        // less the specks: water narrower than three cells
    var op=run(run(g,W,H,m.ro,Math.min,1e9),W,H,m.ro,Math.max,-1e9),S=box(box(box(op,W,H,m.rs),W,H,m.rs),W,H,m.rs),off=new Float32Array(N); for(i=0;i<N;i++) off[i]=g[i]-op[i];   // what the cleaning took off: much of it means buildings
    /* Doubtful ground. A rise that stands well clear of low, flat ground and is narrower than `across` is, on a delta under a modern city, almost
       always a mass of buildings the cleaning could not take off. It is marked, so its contours can be drawn as doubtful and no height given. */
    var dbt=new Float32Array(N); if(m.doubt){ var fl=run(run(g,W,H,m.doubt.r,Math.min,1e9),W,H,m.doubt.r,Math.max,-1e9); fl=box(box(box(fl,W,H,m.rs),W,H,m.rs),W,H,m.rs);
      for(i=0;i<N;i++) dbt[i]=(g[i]>0.01&&fl[i]<m.doubt.below&&S[i]-fl[i]>m.doubt.rise)?1:0; dbt=box(dbt,W,H,1) }
    G={S:S,M:wet,D:dbt,B:box(box(off,W,H,4),W,H,4),W:W,H:H,X0:m.X0,Y0:m.Y0,n:m.n,px:m.px,sheet:m.sheet,wide:m.wide};
    /* the relief picture, two points to a cell */
    var cw=W*2,ch=H*2,F=sample(S,-0.25,-0.25,cw,ch,0.5),K=sample(wet,-0.25,-0.25,cw,ch,0.5),d=new Uint8ClampedArray(cw*ch*4),p2=m.px/2,az=315*Math.PI/180,zen=45*Math.PI/180,flat=Math.cos(zen),lo=1e9,hi=-1e9;
    var sh=m.sheet,sx0=sh?(gxOf(sh[0])+0.5)*2:0,sx1=sh?(gxOf(sh[2])+0.5)*2:0,sy0=sh?(gyOf(sh[3])+0.5)*2:0,sy1=sh?(gyOf(sh[1])+0.5)*2:0;
    for(j=1;j<ch-1;j++)for(i=1;i<cw-1;i++){ var o=j*cw+i,h=F[o],k=o*4,dzx=(F[o+1]-F[o-1])/(2*p2)*m.ex,dzy=(F[o+cw]-F[o-cw])/(2*p2)*m.ex,gm=Math.sqrt(dzx*dzx+dzy*dzy),sq=1/(1+gm/1.6);   // steep ground is eased, so hills do not go black
      dzx*=sq;dzy*=sq; var sl=Math.atan(Math.sqrt(dzx*dzx+dzy*dzy)),asp=Math.atan2(dzy,-dzx),v=Math.cos(zen)*Math.cos(sl)+Math.sin(zen)*Math.sin(sl)*Math.cos(az-Math.PI/2-asp)-flat;
      if(h<lo)lo=h; if(h>hi)hi=h;
      var at=m.tint&&h>0?0.30*(1-Math.exp(-h/45)):0,as=v<0?Math.min(0.72,-v*2.2):Math.min(0.46,v*1.65),sr=v<0?84:255,sg=v<0?58:250,sb=v<0?30:232,oa=as+at*(1-as);   // tint (176,128,70), deeper with height; the shade over it
      var r=oa?(sr*as+176*at*(1-as))/oa:0,gg=oa?(sg*as+128*at*(1-as))/oa:0,bb=oa?(sb*as+70*at*(1-as))/oa:0;
      if(m.wide&&K[o]>0.35&&!(i>=sx0&&i<sx1&&j>=sy0&&j<sy1)){ var aw=Math.min(1,(K[o]-0.35)/0.3),na=aw+oa*(1-aw);   // today's sea, beyond the sheet only: inside it the 1899 water is traced
        r=(191*aw+r*oa*(1-aw))/na;gg=(208*aw+gg*oa*(1-aw))/na;bb=(204*aw+bb*oa*(1-aw))/na;oa=na }
      d[k]=r;d[k+1]=gg;d[k+2]=bb;d[k+3]=oa*255 }
    var msg={t:'ready',w:cw,h:ch,lo:lo,hi:hi};
    if(typeof OffscreenCanvas!=='undefined'&&typeof ImageData!=='undefined'){ try{ var cv=new OffscreenCanvas(cw,ch);cv.getContext('2d').putImageData(new ImageData(d,cw,ch),0,0);
        cv.convertToBlob({type:'image/png'}).then(function(b){msg.blob=b;post(msg)},function(){msg.rgba=d;post(msg,[d.buffer])}); return }catch(e){} }
    msg.rgba=d; post(msg,[d.buffer]) }
  function view(m){ var cell=m.cell,W=G.W,H=G.H,x0=Math.max(0,Math.floor(gxOf(m.box[0])/cell)*cell),x1=Math.min(W-1,Math.ceil(gxOf(m.box[2])/cell)*cell),y0=Math.max(0,Math.floor(gyOf(m.box[3])/cell)*cell),y1=Math.min(H-1,Math.ceil(gyOf(m.box[1])/cell)*cell);
    var cw=Math.round((x1-x0)/cell)+1,ch=Math.round((y1-y0)/cell)+1,out={t:'view',id:m.id,key:m.key,box:m.box,st:m.st,lines:[],labs:[],spots:[]}; if(cw<2||ch<2){post(out);return}
    var F=sample(G.S,x0,y0,cw,ch,cell),K=sample(G.M,x0,y0,cw,ch,cell),Dk=sample(G.D,x0,y0,cw,ch,cell),st=m.st,ix2=Math.round(m.ix*2),Q=96,sh=G.sheet,r6=function(v){return Math.round(v*1e6)/1e6};
    var LL=function(p){return [r6(lonOf(x0+p[0]*cell)),r6(latOf(y0+p[1]*cell))]};
    /* the grid of the labels: a height is written where a line crosses every 96th row or column of points, counted from the corner of the heights, so it stays put as the reader moves */
    var gx0=Math.round(x0/cell),gy0=Math.round(y0/cell);
    var lev=function(mn,mx){var o=[],L=Math.ceil(mn/st)*st;if(L<=0)L=st;for(;L<=mx;L+=st)o.push(L);return o},wetAt=function(o){return (K[o]+K[o+1]+K[o+cw]+K[o+cw+1])>2},dbtAt=function(o){return (Dk[o]+Dk[o+1]+Dk[o+cw]+Dk[o+cw+1])>2};
    iso(F,cw,ch,lev,function(o){return wetAt(o)||!dbtAt(o)}).forEach(function(c){ if(Math.round(c.L*2)%2===0) out.lines.push({type:'Feature',properties:{e:c.L,c:3},geometry:{type:'LineString',coordinates:c.p.map(LL)}}) });   // doubtful ground: whole metres only, drawn dotted, no heights
    iso(F,cw,ch,lev,function(o){return wetAt(o)||dbtAt(o)}).forEach(function(c){
      var L2=Math.round(c.L*2),cl=L2%ix2===0?2:(L2%2?0:1),pts=c.p.map(LL); out.lines.push({type:'Feature',properties:{e:c.L,c:cl},geometry:{type:'LineString',coordinates:pts}});
      if(cl===0) return;
      for(var i=1;i<c.p.length;i++){var a=c.p[i-1],b=c.p[i],ka=Math.floor((gx0+a[0])/Q),kb=Math.floor((gx0+b[0])/Q),hit=ka!==kb; if(!hit){ka=Math.floor((gy0+a[1])/Q);kb=Math.floor((gy0+b[1])/Q);hit=ka!==kb}
        if(hit) out.labs.push([pts[i][0],pts[i][1],pts[i-1][0],pts[i-1][1],c.L,cl])} });
    if(G.wide) iso(K,cw,ch,function(mn,mx){return mn<0.5&&mx>=0.5?[0.5]:[]}).forEach(function(c){ var runs=[[]];   // today's shore, kept only beyond the sheet
      c.p.map(LL).forEach(function(q){ if(sh&&q[0]>sh[0]&&q[0]<sh[2]&&q[1]>sh[1]&&q[1]<sh[3]){if(runs[runs.length-1].length)runs.push([])} else runs[runs.length-1].push(q) });
      runs.forEach(function(r){if(r.length>1)out.lines.push({type:'Feature',properties:{e:0,c:9},geometry:{type:'LineString',coordinates:r}})}) });
    if(m.spots){ var R=m.spots,S=G.S,M=G.M,ax=Math.max(1,Math.ceil(x0)),bx=Math.min(W-2,Math.floor(x1)),ay=Math.max(1,Math.ceil(y0)),by=Math.min(H-2,Math.floor(y1)),x,y;   // summits: the highest point for R cells around, standing well clear of the ground about it
      for(y=ay;y<=by;y++)for(x=ax;x<=bx;x++){ var o=y*W+x,v=S[o]; if(v<3||M[o]>0.5||G.D[o]>0.3||G.B[o]>(m.rough||3)) continue;   // no height is given where the radar saw mostly buildings
        if(v<S[o-1]||v<=S[o+1]||v<S[o-W]||v<=S[o+W]||v<S[o-W-1]||v<S[o-W+1]||v<=S[o+W-1]||v<=S[o+W+1]) continue;
        var top=true,low=v,yy,xx; for(yy=Math.max(0,y-R);top&&yy<=Math.min(H-1,y+R);yy++)for(xx=Math.max(0,x-R);xx<=Math.min(W-1,x+R);xx++){var u=S[yy*W+xx]; if(u>v||(u===v&&yy*W+xx<o)){top=false;break} if(u<low)low=u}
        if(top&&v-low>=Math.max(1.5,v*0.06)) out.spots.push([r6(lonOf(x)),r6(latOf(y)),Math.round(v)]) } }
    post(out) }
  /* the surface as its file holds it (tools/make_relief.py): 'WMH1', the step of a height in mm, the height of the first cell in m, W, H; then the high bytes, the low bytes and the marks, one of
     each a cell. A height is stored as its difference from what the three cells before it lead one to expect. Marks: 1 water, 2 rough, 4 to 60 the doubt in ninths. */
  function heights(m){ var W=m.W,H=m.H,N=W*H,v=new DataView(m.b),a=new Uint8Array(m.b,16),q=v.getUint16(4,true)/1000,at=v.getInt16(6,true),Q=new Int32Array(N),S=new Float32Array(N),M=new Float32Array(N),D=new Float32Array(N),R=new Float32Array(N),x,y,o=0;
    if(v.getUint32(0,false)!==0x574D4831||v.getUint32(8,true)!==W||v.getUint32(12,true)!==H||a.length!==3*N) throw new Error('not the heights of this map');
    for(y=0;y<H;y++)for(x=0;x<W;x++,o++){ var z=a[o]*256+a[N+o],f=a[2*N+o]; Q[o]=((z&1)?-((z+1)>>1):z>>1)+(x&&y?Q[o-1]+Q[o-W]-Q[o-W-1]:x?Q[o-1]:y?Q[o-W]:0); S[o]=at+Q[o]*q; M[o]=f&1; R[o]=f&2?9:0; D[o]=(f>>2)/9 }
    G={S:S,M:M,D:D,B:R,W:W,H:H,X0:m.X0,Y0:m.Y0,n:m.n,px:m.px,sheet:m.sheet,wide:m.wide} }
  return function(m){ if(m.t==='init') init(m); else if(m.t==='heights') heights(m); else if(m.t==='view'&&G) view(m); else if(m.t==='dump'&&G) post({t:'dump',S:G.S,M:G.M,D:G.D,B:G.B}) }   // dump: for the tool that writes the file
}
/* the heights written along the contour lines, and the spot heights: drawn with the names, where there is room */
function contourNames(L){ var X=trnOf(); if(!X||!X.cur) return ''; if(base.rg&&(base.region_lines==='keep'||base.region_quiet)&&RGZ&&mv.map.getZoom()<RGZ[1]) return ''; var z=mv.size(),h='',n=0,C=X.cur;   // "keep" (10 Dec 2026): the field's heights are named only once its relief has faded in
  C.spots.forEach(function(sp){ var p=S(B.fromLL(sp)); if(p[0]<8||p[1]<8||p[0]>z.w-8||p[1]>z.h-8) return; var tw=String(sp[2]).length*6+4,r=[p[0]-3,p[1]-12,p[0]+5+tw,p[1]+3]; if(L.hit(r)) return; L.keep(r);
    h+='<circle class="sh" cx="'+f1(p[0])+'" cy="'+f1(p[1])+'" r="1.6"/><text class="st" x="'+f1(p[0]+4.5)+'" y="'+f1(p[1]-2.5)+'">'+sp[2]+'</text>' });
  C.labs.forEach(function(a){ if(n>=44||(a[5]<2&&!C.minor)) return; var p=S(B.fromLL(a)); if(p[0]<22||p[1]<22||p[0]>z.w-22||p[1]>z.h-22) return;
    var p2=S(B.fromLL([a[2],a[3]])),g=Math.atan2(p2[1]-p[1],p2[0]-p[0])*180/Math.PI; if(g>90)g-=180; if(g<-90)g+=180;
    var tw=String(a[4]).length*6.2+8,r=[p[0]-tw/2,p[1]-8,p[0]+tw/2,p[1]+8]; if(L.hit(r)) return; L.keep(r); n++;
    h+='<text class="cl'+(a[5]<2?' m':'')+'" text-anchor="middle" transform="translate('+f1(p[0])+' '+f1(p[1])+') rotate('+f1(g)+')" y="3.5">'+a[4]+'</text>' });
  return h}
/* ---------- a period map's own ink, laid over a reconstruction for the closest zooms ----------
   A feature of kind `ink` is a picture, not a line: every dark mark of a period map with the paper made clear, laid on the ground by its
   four corners. It comes in from its `from_zoom`, where the reconstruction's own traced lines run out of detail, so that zooming in keeps
   showing more: blocks, public buildings, street names. `files` lists the picture at several sizes ([zoom, file], smallest first), each
   fetched only when the reader comes that close. Traced features marked `under` (the same lines, drawn more coarsely) give way to it. */
var INKS={};
/* is this place under an ink picture that is showing its own lettering (from its second size up)? */
function inkNames(p){ var R=base.rc,K=R&&INKS[R.id]; if(!K||!K.length) return false; var zm=mv.map.getZoom(),q=B.toLL(p);
  return K.some(function(k){ if(!k.lv[1]||zm<k.lv[1].z+0.3) return false; var c=k.corners,s=0;
    for(var i=0;i<4;i++){var a=c[i],b=c[(i+1)%4];s+=((b[0]-a[0])*(q[1]-a[1])-(b[1]-a[1])*(q[0]-a[0]))<0?1:-1} return Math.abs(s)===4 }) }
function inkTick(){ var R=base.rc; if(!R||!INKS[R.id]) return; var zm=mv.map.getZoom(),src='rc-'+R.id;
  INKS[R.id].forEach(function(K){ K.lv.forEach(function(v,i){ if(v.asked||zm<v.z-0.5) return; v.asked=true; var im=new Image(),id=src+'-ink-'+K.n+'-'+i,nx=K.lv[i+1];
    im.onload=function(){ var cv=document.createElement('canvas');cv.width=im.naturalWidth;cv.height=im.naturalHeight;var c2=cv.getContext('2d');c2.drawImage(im,0,0);
      try{c2.getImageData(0,0,1,1)}catch(e){return}   // a picture the browser will not let the map read (served from elsewhere without leave): left out
      mv.map.addSource(id,{type:'canvas',canvas:cv,coordinates:K.corners,animate:false});
      var full=nx?(i?0.8:0.7):0.86,op=['interpolate',['linear'],['zoom'],v.z,0,v.z+(i?0.35:0.6),full]; if(nx) op=op.concat([nx.z+0.15,full,nx.z+0.5,0]);   // the smaller pictures a little paler, as the lines crowd
      mv.layer({id:id,type:'raster',source:id,layout:{visibility:base.rc===R?'visible':'none'},paint:{'raster-fade-duration':0,'raster-resampling':'linear','raster-opacity':op}},src+'-inkslot');
      RCL[R.id].push(id); mv.kick() };
    im.onerror=function(){if(window.console)console.warn('WarMapper: could not load the picture '+v.file)};
    var u=WM.asset(v.file); if(!/^data:/.test(u)) im.crossOrigin='anonymous'; im.src=u }) });
}
/* ---------- fine marks kept in a file of their own ----------
   A feature of kind `marks` (25 Dec 2026, Gettysburg 1863; D-501) is a great many short lines, the trees of the woods, too heavy to load with the page.
   Its area `at` says where they are; `file` holds them ({"lines": [packed line, ...]}). They are fetched the first time the reader is within half a zoom
   of `from_zoom` with some of that area on the screen, and are drawn as the period map's own fine lines (`detail`), under the roads. Until they
   come, or if they cannot be had, the woods keep their full tint. */
var MARKS={};
function woodTint(R,on){var z=(MARKS[R.id]||[]).reduce(function(a,k){return Math.min(a,k.z)},23);return ['interpolate',['linear'],['zoom'],z,0.33,z+0.6,on?0.17:0.33]}
function marksTick(){ var R=base.rc,M=R&&MARKS[R.id]; if(!M||!M.length) return; var zm=mv.map.getZoom(),src='rc-'+R.id,b=null;
  M.forEach(function(k){ if(zm<k.z-0.5||Date.now()<k.next) return; b=b||mv.map.getBounds();
    if(k.box[0]>b.getEast()||k.box[2]<b.getWest()||k.box[1]>b.getNorth()||k.box[3]<b.getSouth()) return;
    k.next=Infinity;
    fetch(WM.asset(k.file)).then(function(r){if(!r.ok)throw new Error(r.status);return r.json()}).then(function(o){var id=src+'-marks-'+k.n;
      mv.geo(id,[{type:'Feature',properties:{id:k.id,d0:k.d0,d1:k.d1},geometry:{type:'MultiLineString',coordinates:o.lines.map(unpackLL)}}]);
      RCFILT[id]=null;
      mv.layer({id:id,type:'line',source:id,minzoom:k.z,filter:rcDated(null,rcToday()),layout:{'line-cap':'round','line-join':'round',visibility:base.rc===R?'visible':'none'},
        paint:{'line-color':'var(--rc-ink)','line-width':['interpolate',['linear'],['zoom'],11.4,0.3,13,0.55,15,1,17,1.7,19,3],'line-opacity':['interpolate',['linear'],['zoom'],k.z,0,k.z+0.6,0.8]}},src+'-detail');
      if(mv.map.getLayer(src+'-wood')) mv.map.setPaintProperty(src+'-wood','fill-opacity',woodTint(R,true));
      RCL[R.id].push(id); mv.kick() })
    .catch(function(e){k.next=Date.now()+15000;if(window.console)console.warn('WarMapper: could not load the marks '+k.file+' ('+e.message+')')}) });   // asked again a while later, if the reader is still there
}
/* tapping a line of a reconstructed map: its details go in the text pane */
var RC_PICK=['-bh','-works','-wall','-wallfill','-roadedge','-rail','-ties','-shore','-break','-stream','-water','-detail','-inkhit','-wood','-sea'];
function pickRecon(pt){ if(!base.rc) return null; var src='rc-'+base.rc.id,ls=RC_PICK.map(function(x){return src+x}).filter(function(id){return mv.map.getLayer(id)}),r=coarse?9:5;
  var hit=mv.map.queryRenderedFeatures([[pt.x-r,pt.y-r],[pt.x+r,pt.y+r]],{layers:ls}),best=null,rank=function(f){var i=RC_PICK.indexOf(f.layer.id.slice(src.length));return i<0?99:i};
  hit.forEach(function(f){if(RCF[f.properties.id]&&(!best||rank(f)<rank(best)))best=f});return best?best.properties.id:null}
var coarse=window.matchMedia&&matchMedia('(pointer:coarse)').matches;
function featureHtml(){var x=RCF[rcSel],R=base.rc,L=R.layers.filter(function(l){return l.id===x.layer})[0]||{},s=B.sources[x.source]||{},row=function(k,v){return v?'<dt>'+k+'</dt><dd>'+v+'</dd>':''};
  var M={traced:'Traced: read point by point from the map',  'AI-extracted':'AI-extracted: separated from the scan by a program, then checked by eye',interpolated:'Interpolated: not on any map'};
  var h='<button class="back" id="back">&larr; All units</button><div class="eyebrow">On the reconstructed map</div><h2>'+esc(x.name||x.desc||L.title||x.kind)+'</h2>';
  if(x.name&&x.desc) h+='<p>'+esc(x.desc)+'</p>';
  h+='<div class="state inferred"><b>A reconstruction</b>Drawn by WarMapper from the source '+(smallScreen()?'named in the map details (the i button)':'below')+'. It is not a line on a period map.</div>';
  h+='<h3>How sure</h3><dl>'+row('Layer',esc(L.title||x.layer))+row('How read',esc(M[x.method]||x.method))+row('Confidence',chip(x.confidence)+(x.precision_m?' good to about '+x.precision_m+' m':''))+row('As of',esc(x.phase&&PHS?(function(){var q=PHS.filter(function(p){return p.id===x.phase})[0];return q?'From phase '+q.n+': '+q.title+(q.date?' ('+B.dateTextOf(q.date)+')':''):spanText(x.from,x.to)})():spanText(x.from,x.to)))+row('Review',esc(x.review||''))+'</dl>';
  if(x.basis) h+='<h3>How it was read</h3><p>'+esc(x.basis)+'</p>';
  var sl=smallScreen()?'':WM.srcList(B.sources,[x.source]); if(sl) h+='<h3>Source</h3><ul class="srcs">'+sl+'</ul>';
  if(L.link&&!smallScreen()) h+='<p style="margin-top:10px"><a href="'+esc(L.link)+'" target="_blank" rel="noopener">Open the original map: '+esc(L.link_label||s.title||'the scan')+'</a></p>';
  return h+'<p class="meta" style="margin-top:12px">Record '+esc(x.id)+' of '+esc(R.file||R.id)+'.</p>'}
function spanText(a,b){var d=function(s,short){if(!s)return '';var p=WM.ymd(WM.dpart(s));return p[2]+(short?'':' '+WM.MONTHS[p[1]-1]+' '+WM.yr(p[0]))};if(!(a&&b&&a!==b))return d(a||b);var A=WM.ymd(WM.dpart(a)),Bq=WM.ymd(WM.dpart(b));return d(a,A[0]===Bq[0]&&A[1]===Bq[1])+' to '+d(b)}
function terrainText(b){b=b||base;var X=b.rc&&TRN[b.rc.id],T=b.terrain,st=(X&&X.steps)||[];
  if(!X||X.state==='failed') return 'The elevation service could not be reached, so this version shows no relief or contours.';
  if(X.state!=='ready') return 'Loading the heights.';
  var iv=[],half=false; st.forEach(function(q){if(q[1]<1)half=true;else if(iv.indexOf(q[1])<0)iv.push(q[1])});
  return 'Relief, contour lines and spot heights worked out by this page from today\'s elevation data ('+esc(HS.credit)+')'+(T.about?'. '+esc(T.about)+' ':   // a battle's own words on what its heights are (Cowpens); else Manila's
     ', a radar survey of 2000 that measured the tops of buildings as well as the ground. Bumps narrower than about '+(T.open_m||230)+' m (blocks, towers, the Tondo dump) are taken off and the rest smoothed over about '+(T.smooth_m||60)+' m, which leaves the broad lie of the land: today\'s ground, little changed since 1899 away from the shore. '
    +'Heights are in metres, good to a few metres at best. Where buildings stand thick the ground may read some metres too high. Dotted contours mark low ground where the radar most likely saw a mass of buildings, not a rise: old Manila stands on low, nearly flat ground, so do not read those as hills. No height is written there. ')
    +'The closer you look, the more is drawn: contours every '+iv.join(', then ')+' m'+(half?', and closest in dashed form lines every half metre':'')+'; every fifth line is heavier and carries its height; summits are marked with theirs. Read the ridges where the contours bend downhill, the valleys where they bend uphill.'
    +(trnWide(b)?' '+(T.beyond?esc(T.beyond):'Beyond the dotted line the traced maps of 1899 stop. Only relief, contours and today\'s shore are drawn there, so the map fills the window; the reclaimed land south and north of the sheet is today\'s, not 1899\'s.'):'')}
function reconDetails(b){b=b||base;var R=b.rc,row=function(k,v){return v?'<dt>'+k+'</dt><dd>'+v+'</dd>':''},used=[],h='<h2>'+esc(R.title)+'</h2>';
  h+='<div class="state inferred"><b>A reconstruction, not a period map</b>'+esc(R.about||'Drawn by WarMapper from traced lines.')+'</div>';
  if(R.note) h+='<p>'+esc(R.note)+'</p>';
  h+='<dl>'+row('Battle',esc(B.title))+row('Made',esc(spanText(R.made,R.made)))+row('Review',esc(R.review||''))+row('Relief',b.terrain?terrainText(b):(b!==base&&!b.terrain)?'':hsRc?'Shaded from today\'s elevation data ('+esc(HS.credit)+'), which also picks up today\'s buildings. The ground itself has changed little.':(HS?'Off, or the elevation service could not be reached.':'None.'))+'</dl>';
  h+='<h3>What is drawn, and where each layer came from</h3><ul class="rcl">';
  R.layers.forEach(function(l){var s=B.sources[l.source]||{};if(used.indexOf(l.source)<0)used.push(l.source);
    h+='<li><b>'+esc(l.title)+'</b><span class="meta">'+esc(l.method)+' &middot; '+chip(l.confidence)+(l.features?' &middot; '+l.features+(l.features===1?' feature':' features'):'')+'</span><span>'+esc(l.how||'')+'</span>'
      +(l.link?'<a href="'+esc(l.link)+'" target="_blank" rel="noopener">'+esc(l.link_label||'Open the original map')+'</a>':'')+'</li>'});
  h+='</ul><h3>Sources</h3><ul class="srcs">'+WM.srcList(B.sources,used)+'</ul>';
  return h+'<p class="meta" style="margin-top:12px">Tap any line on the map for '+(smallScreen()?'':'its own source, ')+'how it was read and how sure it is.'+(R.features.some(function(x){return x.kind==='shore'})?' Dashed shore lines are low confidence.':'')+' The lines are in '+esc(R.file||'the battle file')+'.</p>'}
/* The period map can be turned down to let today's map show through it. Turned down, only a map's whole-sheet picture shows, so two pictures of one map do not add up. */
/* A battlefield over its region (bases[].region, since 27 Nov 2026). The field's own lines and terrain fade in by the zoom: from nothing where
   its terrain covers a quarter of the window's width (RGZ[0]) to full where it just covers the window (RGZ[1]), the zoom at which the reader
   could go no further out before. Below that the regional map alone is drawn, and the field's names give way to the region's. */
var RGZ=null,RGK='',RGO={};
function rgMerc(ll){var s=Math.sin(ll[1]*Math.PI/180);return [(ll[0]+180)/360,0.5-Math.log((1+s)/(1-s))/(4*Math.PI)]}
function rgZooms(b){var e=(b.terrain&&b.terrain.extent)||b.rc.sheet,z=mv.size(),p=rgMerc([e[0],e[3]]),q=rgMerc([e[2],e[1]]),w=q[0]-p[0],h=q[1]-p[1];
  var z1=Math.log2(Math.max(z.w/w,z.h/h)/512),o=b.region_zooms||[-2,0];return [z1+o[0],z1+o[1]]}   // 512: the map library's tile size, as in core.js. bases[].region_zooms (10 Dec 2026, the Greene brief): where the fade runs, in zooms from where the field's terrain just covers the window; [-2, 0] unless set
/* bases[].region_lines "keep" (10 Dec 2026, the Greene brief): the field's lines are drawn at full strength at every zoom and only its
   terrain fades in, because the region leaves the field's ground empty and the two maps meet along a seam (seaboard-1776 round sc-1775). */
function rgFade(){ var b=base; if(!b.rg) return; var zs=rgZooms(b),X=TRN[b.rc.id],ids=(b.region_lines==='keep'?[]:(RCL[b.rc.id]||[])).concat(X?X.layers.concat(X.top):[]),key=zs.map(function(v){return v.toFixed(2)}).join()+'|'+ids.length; RGZ=zs; if(key===RGK) return; RGK=key;
  var PROP={line:'line-opacity',fill:'fill-opacity',raster:'raster-opacity',symbol:'icon-opacity',background:'background-opacity'},has=function(x){return JSON.stringify(x).indexOf('"zoom"')>=0};
  ids.forEach(function(id){var L=mv.map.getLayer(id);if(!L)return;var pr=PROP[L.type];if(!pr)return;if(!(id in RGO)){var o=mv.map.getPaintProperty(id,pr);RGO[id]=o==null?1:o}var o=RGO[id];
    if(has(o)){mv.map.setLayerZoomRange(id,zs[1]-0.3,24);return}   // a line that already changes with the zoom (fine detail) simply comes in at the end of the fade
    mv.map.setPaintProperty(id,pr,['interpolate',['linear'],['zoom'],zs[0],0,zs[1],o])});
  rgGive(b,zs,PROP)}
/* Kinds of line on the regional map that give way to the field's own as it fades in (bases[].region_fade, 1 Dec 2026, the land battles of the
   Second Punic War): a river the region draws coarsely would otherwise run beside the same river drawn finely on the field's sheet. */
function rgGive(b,zs,PROP){ var kinds=b.region_fade; if(!kinds||!kinds.length) return; var pre='rc-'+b.rg.rc.id+'-';
  (RCL[b.rg.rc.id]||[]).forEach(function(id){ if(id.indexOf(pre)!==0) return; var k=id.slice(pre.length); if(!kinds.some(function(x){return k.indexOf(x)===0})) return;
    var L=mv.map.getLayer(id); if(!L) return; var pr=PROP[L.type]; if(!pr) return; if(!(id in RGO)){var o=mv.map.getPaintProperty(id,pr);RGO[id]=o==null?1:o} var o=RGO[id];
    if(typeof o!=='number') return;   // an opacity that already changes with the zoom is left alone
    mv.map.setPaintProperty(id,pr,['interpolate',['linear'],['zoom'],zs[0],o,zs[1],0])})}
function rgNameOff(l){ if(!base.rg||!RGZ) return false; var zz=mv.map.getZoom(),mid=(RGZ[0]+RGZ[1])/2;
  if(base.region_lines==='keep'&&l.rc&&l.rc===base.rg.rc.id){var sh=base.rc.sheet,a=l.p;if(!sh||!a)return false;var q0=B.fromLL([sh[0],sh[1]]),q1=B.fromLL([sh[2],sh[3]]);return zz>mid&&a[0]>=Math.min(q0[0],q1[0])&&a[0]<=Math.max(q0[0],q1[0])&&a[1]>=Math.min(q0[1],q1[1])&&a[1]<=Math.max(q0[1],q1[1])}
  if(l.show==='far') return zz<mid&&B.labels.some(function(x){return x.rc===base.rg.rc.id}); if(!l.rc) return false; return l.rc===base.rg.rc.id?zz>mid:(l.rc===base.rc.id?zz<mid:false)}   // zoomed out over a region that names its own towns, the far names give way to them   // "keep" (10 Dec 2026): the region's names give way to the field's only over the field's own sheet
function through(){return opac<1&&!base.current&&!base.own&&!base.sat&&!base.rc}
function paintFade(){(PICS[base.id]||[]).forEach(function(p){mv.opacity(p.id,opac>=1?1:p.detail?0:opac)});if(series.length)mv.opacity('pic-series',opac);
  bases.forEach(function(b){if(b.sat)mv.map.setLayoutProperty('sat-'+b.id,'visibility',b===base?'visible':'none')});
  var cur=!!(base.current||base.backdrop==='current'||through()),own=cur&&!topo();   // the battle's own drawing of today's ground shows only when the modern map cannot
  var RB=base.rg?[base.rg,base]:[base];   // the reconstructions on screen: the base's own, and the region under it
  for(var rk in RCL) RCL[rk].forEach(function(id){mv.show(id,RB.some(function(b){return !!b.rc&&b.rc.id===rk}))});
  /* bases[].coast_from (12 Dec 2026, Morgan's review of the Greene lead-up: "a large amount of land jutting out into the Atlantic ocean that isn't
     real"): seaboard-1776 leaves the sea off the Carolinas to sc-1775, which draws its own from Mouzon; shown alone (the base "thr"), nothing drew
     the sea there. A base that names another reconstruction of the file here draws that one's sea and coast with its own, and nothing else of it. */
  var cf=base.coast_from;if(cf&&RCL[cf]&&!RB.some(function(b){return !!b.rc&&b.rc.id===cf}))RCL[cf].forEach(function(id){if(/-(sea|lining\d|shore)$/.test(id))mv.show(id,true)});
  /* bases[].lines_from (14 Dec 2026, Fix 8 of Morgan's review of the Greene lead-up: "Show the borders of the colonies ... on all these maps"):
     seaboard-1776 draws no line inside the Carolinas, which sc-1775 governs. A base that names another reconstruction of the file here draws
     that one's colony and province lines (features of kind boundary, with their own dates and records) with its own, and nothing else of it. */
  var lf=base.lines_from;if(lf&&RCL[lf]&&!RB.some(function(b){return !!b.rc&&b.rc.id===lf}))RCL[lf].forEach(function(id){if(/-boundu?$/.test(id))mv.show(id,true)});   // both kinds: run (dashed) and not run (dotted, Fix 8b)
  for(var tk in TRN){ var tb=RB.filter(function(b){return b.terrain&&b.rc&&b.rc.id===tk})[0],tx=TRN[tk],ton=!!tb,wide=ton&&tx.state==='ready'&&trnWide(tb);   // the terrain version's relief and contours
    tx.layers.forEach(function(id){mv.show(id,ton)}); tx.top.forEach(function(id){mv.show(id,wide&&!(base.rg&&base.region_lines==='keep'&&tk===base.rc.id))});   // "keep": the region carries on past the field's sheet, so no line marks where the field's traced lines stop
    if(wide)['-off','-frame','-frame2'].forEach(function(x){mv.show('rc-'+tk+x,false)}) }   // past the sheet's edge the terrain runs on: no frame, and nothing blanked
  if(base.rg){['-paper','-off','-frame','-frame2'].forEach(function(x){mv.show('rc-'+base.rc.id+x,false)});rgFade()}   // the field lies on the region's paper, with no frame of its own
  CUR.forEach(function(id){mv.show(id,own)});mv.show('b-mask',!topo()&&(cur||base.sat)&&!!(base.clip||(base.m&&P.bounds===base.map)));
  mv.bg(base.rc?'--rc-paper':(base.own||(base.m&&base.backdrop!=='current'&&!through()))?'--m-paper':'--land')}
function setOpacity(v){opac=Math.max(0,Math.min(1,v));var e=$('opac');if(e)e.value=Math.round(opac*100);var o=$('opv');if(o)o.textContent=Math.round(opac*100)+'%';paintFade();updateTiles();mv.retheme();mv.kick()}
/* ---------- full detail: the scan itself, streamed from the library that holds it ---------- */
/* The pictures that come with a playback are reduced copies. Where the holding library serves the full scan as tiles (the IIIF image
   service named in the battle file), the tiles for the part on screen are laid over the picture once the reader zooms in past what the
   picture can show. If the library cannot be reached, nothing changes: the reduced picture stays. */
var TILES={},tileSeq=0,tileFail=0,tilesOff=false,tileTimer=0;
function scanOf(){var m=base.m;return (m&&m.raw.iiif&&!tilesOff)?m:null}
function scanFrame(m){ // how the scan's pixels sit in the frame: the region lies on the map's first picture
  var I=m.raw.iiif,r=I.region,c;
  if(m.own) c=[[0,0],[m.size[0],0],[0,m.size[1]]]; else{var q=m.images[0].ll.map(B.fromLL);c=[q[0],q[1],q[3]]}   // top-left, top-right, bottom-left
  var ux=[(c[1][0]-c[0][0])/(r[2]-r[0]),(c[1][1]-c[0][1])/(r[2]-r[0])],uy=[(c[2][0]-c[0][0])/(r[3]-r[1]),(c[2][1]-c[0][1])/(r[3]-r[1])],det=ux[0]*uy[1]-ux[1]*uy[0];
  return {r:r,per:Math.hypot(ux[0],ux[1]),   // frame units per scan pixel
    toF:function(X,Y){X-=r[0];Y-=r[1];return [c[0][0]+ux[0]*X+uy[0]*Y,c[0][1]+ux[1]*X+uy[1]*Y]},
    fromF:function(p){var dx=p[0]-c[0][0],dy=p[1]-c[0][1];return [r[0]+(dx*uy[1]-dy*uy[0])/det,r[1]+(dy*ux[0]-dx*ux[1])/det]}}}
function scanScale(m){return mv.scale()*scanFrame(m).per}   // screen pixels per scan pixel
function updateTiles(){
  var m=scanOf(),want={},k;
  if(m&&opac>=1){var I=m.raw.iiif,F=scanFrame(m),toLL=WORLDS[worldOf(base)].toLL,s=mv.scale()*F.per,
      inv=m.own?function(q){return [q.lng/SKK,-q.lat/SKK]}:function(q){return B.fromLL([q.lng,q.lat])};
    var have=I.reduced,ctr=inv(mv.map.getCenter());   // how much of the scan's detail the pictures already give at the middle of the screen
    m.images.forEach(function(im){if(im.reduced>have&&im.box&&ctr[0]>im.box[0]&&ctr[0]<im.box[2]&&ctr[1]>im.box[1]&&ctr[1]<im.box[3])have=im.reduced});
    if(s>have*1.08){
      var sf=1; I.scale_factors.forEach(function(f){if(f<=1/s&&f>sf)sf=f});   // the coarsest level that still has a scan pixel for every screen pixel
      var z=mv.size(),x0=1e9,y0=1e9,x1=-1e9,y1=-1e9,r=F.r,T=I.tile*sf;
      [[0,0],[z.w,0],[z.w,z.h],[0,z.h]].forEach(function(c){var p=F.fromF(inv(mv.map.unproject(c)));x0=Math.min(x0,p[0]);y0=Math.min(y0,p[1]);x1=Math.max(x1,p[0]);y1=Math.max(y1,p[1])});
      x0=Math.max(x0,r[0]);y0=Math.max(y0,r[1]);x1=Math.min(x1,r[2])-0.01;y1=Math.min(y1,r[3])-0.01;
      if(x1>x0&&y1>y0&&(Math.floor(x1/T)-Math.floor(x0/T)+1)*(Math.floor(y1/T)-Math.floor(y0/T)+1)<=48)
        for(var i=Math.floor(x0/T);i<=Math.floor(x1/T);i++)for(var j=Math.floor(y0/T);j<=Math.floor(y1/T);j++){
          var ax=Math.max(i*T,r[0]),ay=Math.max(j*T,r[1]),bx=Math.min((i+1)*T,r[2]),by=Math.min((j+1)*T,r[3]); if(bx-ax<2||by-ay<2) continue;
          want[m.id+'/'+sf+'/'+i+'/'+j]={url:I.service+'/'+ax+','+ay+','+(bx-ax)+','+(by-ay)+'/'+Math.ceil((bx-ax)/sf)+',/0/default.jpg',q:[F.toF(ax,ay),F.toF(bx,ay),F.toF(bx,by),F.toF(ax,by)].map(toLL)}}
    }}
  for(k in TILES) if(!want[k]){if(mv.map.getLayer(TILES[k]))mv.map.removeLayer(TILES[k]);if(mv.map.getSource(TILES[k]))mv.map.removeSource(TILES[k]);delete TILES[k]}
  for(k in want) if(!TILES[k]){var id='iiif-'+(tileSeq++);TILES[k]=id;
    mv.map.addSource(id,{type:'image',url:want[k].url,coordinates:want[k].q});
    mv.layer({id:id,type:'raster',source:id,paint:{'raster-fade-duration':0,'raster-resampling':'linear','raster-brightness-max':function(c){return +c('--raster-max')||1}}},'iiif-slot')}
  var b11=$('z11'); if(b11){b11.hidden=!m&&!sheetOf(base);b11.title=sheetOf(base)?'The engraving as printed, unstretched, at full detail':'Full detail: one pixel of the scan to one pixel of the screen'}
}
function queueTiles(){clearTimeout(tileTimer);tileTimer=setTimeout(updateTiles,160)}
function tileError(e){ // three failures and the library is left alone for the rest of the visit
  if(e&&(e.sourceId==='dem'||e.sourceId==='dem-rc')){ if(++hsFail>=4){hsVis=null;hsRc=null;mv.show('hill',false);if(mv.map.getLayer('rc-hill'))mv.show('rc-hill',false);shLive=null;lastCredit='';panelKey='';mv.kick()} return }
  if(e&&e.sourceId==='sur'){ if(++modFail>=4&&!modOff){modOff=true;modOn=null;mv.show('sur',false);paintFade();lastCredit='';panelKey='';flashCredit();mv.kick()} return }   // the modern map cannot be reached: fall back to the drawing
  var er=e&&e.error,txt=String((er&&(er.url||er.message))||''),mine=(e&&/^iiif-/.test(String(e.sourceId||'')))||/iiif/i.test(txt)||(Object.keys(TILES).length&&/fetch|network|load/i.test(txt));
  if(mine&&++tileFail>=3&&!tilesOff){tilesOff=true;updateTiles();panelKey='';mv.kick()}}
/* ---------- pictures on first use (23 Dec 2026, code review 2) ---------- */
/* A period map's pictures are fetched when the map is first wanted. A reader's choice of a map whose pictures are not yet drawn leaves the map on screen
   as it is until they are; if one cannot be had, the reader stays there and the menu says so. picWant: the map on its way; picTurn: a later choice wins. */
var picWant=null,picTurn=0,picFail=null;
function needPics(b){   // the pictures base b shows as it comes on screen
  if(b.series){ if(!series.length) return []; var H=seriesAt(); mv.moveImage('pic-series',WM.asset(H.images[0].file),H.images[0].ll); return ['pic-series'] }
  return (PICS[b.id]||[]).filter(function(p){return opac>=1||!p.detail}).map(function(p){return p.id})}
function picText(){return 'Could not load \u201c'+picFail.label+'\u201d.'+(base!==picFail?' You are still on \u201c'+base.label+'\u201d.':'')+' Choose it again to retry.'}
function picNote(){var n=$('picnote');if(n){n.hidden=!picFail;n.textContent=picFail?picText():''}
  var om=panel.querySelector('.othermaps');if(!om)return;var p=om.querySelector('.picnote');
  if(!picFail){if(p)p.remove();return} if(!p){p=document.createElement('p');p.className='meta picnote';p.setAttribute('role','status');om.insertBefore(p,om.querySelector('ul')||om.firstChild)} p.textContent=picText();p.scrollIntoView({block:'nearest'})}
function picFailed(b){picFail=b;
  if(!(info&&!sel)){if(opts){if(!opts.shown())opts.open()}else if($('pType'))openPop('pType',true)}   // the reader must be able to see it: the i panel's list is open, or else the menu is opened
  picNote()}
/* a head start on the maps a list offers: their files only, so a choice from it is not slower than before */
function picAhead(list){list.forEach(function(b){if(b===base)return;
  if(b.series){if(series.length)mv.prefetch(WM.asset(seriesAt().images[0].file))} else (PICS[b.id]||[]).forEach(function(p){mv.prefetch(p.url)})})}
function aheadMenu(){picAhead(bases.filter(function(b){return !b.of&&!b.hidden}))}
function aheadOther(){picAhead(bases.filter(function(b){return !b.of&&(b.hidden||(base.hidden&&b===mainBase()))}))}
/* a link that names a map other than the opening one: if its picture cannot be had, the opening map comes on instead */
function picLink(b,home0){var ids=needPics(b);if(!ids.length)return;mv.load(ids,function(ok){if(ok||base!==b)return;setBase(home0,false,function(){mv.jump(home())},true);picFailed(b)})}
/* Does the view on the screen stay when the reader changes the map? (26 Dec 2026, D-519; Morgan: "Yes make the change".) Yes while Follow or a camera plan steers,
   which goes on from where it is; else when the camera stands anywhere but where the page itself would put it (home(), as the map's own limits let it stand). */
function keepView(){ if(base.own) return false; if(follow&&!landing) return !afCam&&!hoWait; if(goal) return false;
  var M=mv.map,at=function(){return {center:M.getCenter(),zoom:M.getZoom()}},c=at(); mv.jump(home()); var h=at(),a=mercLL(c.center),b=mercLL(h.center);
  if(Math.abs(c.zoom-h.zoom)<0.02&&Math.hypot(a[0]-b[0],a[1]-b[1])*512*Math.pow(2,c.zoom)<3) return false; mv.jump(c); return true}
/* then: what the caller does once the map is on (it may wait for pictures). now: the playback's own change of map, which never waits. */
function setBase(b,first,then,now){
  if(typeof b==='string') b=bases.filter(function(x){return x.id===b})[0]; if(!b) return;
  var turn=++picTurn; picWant=null; if(picFail){picFail=null;picNote()}
  if(!first&&!now&&b!==base){var ids=needPics(b); if(!mv.allDrawn(ids)){picWant=b;
    mv.load(ids,function(ok){if(turn!==picTurn)return; if(ok)setBase(b,false,then);else{picWant=null;picFailed(b)}});return}}
  var moved=first||worldOf(b)!==worldOf(base),keep=moved&&!first&&!now&&!b.own&&keepView(); base=b; flashCredit();   // keep: both maps lie on the ground, so a view the reader chose stays, as near as the new map's edges let it
  if(b.terrain&&b.rc) loadTerrain(b.rc); if(b.rg) loadTerrain(b.rg.rc);
  var tc=$('typeCur');if(tc){var tb=b.of?bases.filter(function(x){return x.id===b.of})[0]||b:b;tc.textContent=tb.label}
  bases.forEach(function(x){if(!x.of)press('b-'+x.id,x===b||b.of===x.id);(PICS[x.id]||[]).forEach(function(p){mv.show(p.id,x===b)})});
  if(moved){mv.setWorld(worldOf(b));if(keep){if(cv)cv.zoom=Math.max(cv.zoom,mv.map.getMinZoom())}else if(!first)calmReset()}   // another frame of reference: the calm camera starts again from the whole action
  if(!b.series&&series.length){mv.show('pic-series',false);seriesShown=null}
  wrap.classList.toggle('paper',!b.current&&!b.sat); wrap.classList.toggle('sat',b.sat); wrap.classList.toggle('recon',!!b.rc); var go=$('gOpac'); if(go) go.hidden=!!(b.current||b.own||b.sat||b.rc); paintFade();
  rcSel=null;
  if(moved&&!keep) mv.jump(home());
  updateTiles(); panelKey=''; mv.retheme(); mv.kick(); if(then) then()}

/* ---------- panel ---------- */
function curEvent(){return B.eventAt(stamp(t))}
function paintNarr(){var n=$('narr'),ev=curEvent(),tx=ev?ev.text:B.opening.text; n.hidden=!narrOn||!tx; if(narrOn&&tx) n.innerHTML=(ev?'<b>'+esc(ev.name)+'.</b> ':'')+esc(tx)}
function whenText(v){if(byDay){var d=B.dateOf(v);return d.day+' '+d.mon.slice(0,3)}if(PHS)return 'Phase '+phaseAt(v).n;return WM.fmtClock(v)}   // a phase clock shows no hour anywhere (SR-45; 30 Nov 2026)
function toEvent(dir){var eps=byDay?0.01:0.5,hit=null;B.events.forEach(function(e){if(dir>0?(e.t>t+eps&&!hit):(e.t<t-eps))hit=e});if(hit){clk.setPlaying(false);clk.setTime(hit.t)}}
function nowText(){if(byDay){var d=B.dateOf(stamp(t));return d.day+' '+d.mon}if(PHS)return 'phase '+phaseAt(Math.min(t,T1-0.01)).n+' of '+PHS.length;return WM.fmtClock(t)}
function cap(s){return s.charAt(0).toUpperCase()+s.slice(1)}
function viaText(k){return k.vb==='voyage'?'By sea; the course is not recorded, so the line is drawn offshore (inferred, low).':k.vb==='road'?'Along the road as the period map draws it, where the sources name it (inferred, low).':k.vb==='straight'?'A straight line between the two places: no source describes the road (inferred, low).':''}
function rowHtml(k,head){
  var h='<h3>'+esc(head)+'</h3><p><b>'+esc(k.act)+'.</b> '+esc(k.place)+'</p>';
  if(k.say) h+='<blockquote>'+esc(k.say)+'</blockquote>';
  if(k.co) h+='<p class="phase">'+esc(k.co)+'</p>';   // the waypoint's callout (27 Nov 2026)
  if(k.vb) h+='<p class="meta"><b>Route here:</b> '+esc(viaText(k))+'</p>';   // how the route to this waypoint was drawn
  h+='<h3>How sure</h3><dl><dt>Start</dt><dd>'+esc(k.ts)+'</dd><dt>End</dt><dd>'+esc(k.te)+(k.open&&byDay?'; not followed after this':'')+(k.tb?' <span class="meta">('+esc(k.tb)+')</span>':'')+'</dd>';
  var loc='';
  if(k.pl.length&&!k.basis){var n={},parts=[],order=[];k.pl.forEach(function(p){if(!n[p[2]])order.push(p[2]);n[p[2]]=(n[p[2]]||0)+1});
    order.forEach(function(c){parts.push((k.pl.length>1?n[c]+' ':'')+(found[c]||c))});loc=(k.pl.length>1?'A line through '+k.pl.length+' places: ':'A point ')+parts.join(', ')}
  else if(k.cs!=='none'&&!k.basis) loc=cap(found[k.cs]||k.cs);   // the record's own account of the place (basis) is shown where there is one
  var good=k.prec?'good to about '+(k.prec>=1000?(k.prec/1000)+' km':k.prec+' m'):'';
  if(good&&/good to about/i.test(k.cb)) good='';
  if(loc) loc+=(good?', '+good:'')+'.'; else if(good&&k.cb) loc=cap(good)+'.';
  h+='<dt>Location</dt><dd>'+(k.cc&&k.cc!=='n/a'?chip(k.cc)+' ':'')+(k.cb?esc(k.cb)+(/[.!?]$/.test(k.cb)?' ':'. '):'')+esc(loc)+'</dd><dt>Overall</dt><dd>'+chip(k.oc)+'</dd>';
  if(k.status) h+='<dt>Review</dt><dd>'+esc(k.status)+'</dd>';
  h+='</dl>';
  if(k.notes) h+='<h3>Notes</h3><p>'+esc(k.notes)+'</p>';
  var sl=smallScreen()?'':WM.srcList(B.sources,k.src); if(sl) h+='<h3>Sources</h3><ul class="srcs">'+sl+'</ul>';
  if(k.lat!=null){var zz=compact?14:16;h+='<p style="margin-top:10px"><a href="https://www.openstreetmap.org/?mlat='+k.lat+'&mlon='+k.lon+'#map='+zz+'/'+k.lat+'/'+k.lon+'" target="_blank" rel="noopener">Open this spot on OpenStreetMap</a></p>'}
  return h;
}
/* The phase on the clock, in the pane (30 Nov 2026, the first battles on a phase clock): its number and title, the playback's date as closely as the
   sources give it with whose date it is (time.calendar.note), what the phase is, what it rests on, and its sources. No hour: there is none. */
function phaseHtml(){var ph=phaseAt(Math.min(t,T1-0.01)),d=ph.date?B.dateTextOf(ph.date):B.dateText(),h='<div class="phs"><div class="eyebrow">Phase '+ph.n+' of '+PHS.length+(d?' &middot; '+esc(d):'')+'</div><h3>'+esc(ph.title)+'</h3>';
  if(ph.text)h+='<p>'+esc(ph.text)+'</p>';
  if(ph.basis)h+='<p class="meta"><b>What this rests on.</b> '+esc(ph.basis)+'</p>';
  if(ph.sources.length&&WM.srcList&&!smallScreen())h+='<ul class="srcs">'+WM.srcList(B.sources,ph.sources.join('; '))+'</ul>';
  h+='<p class="meta">The sources give the order of events and no hours, so the clock counts phases.'+(B.cal.note?' '+esc(B.cal.note):'')+'</p>';
  return h+'</div>'}
function about(){return '<details><summary>About this prototype</summary>'+(P.about||[]).map(function(p){return '<p>'+esc(p)+'</p>'}).join('')+'<p>The map is drawn with MapLibre GL JS.</p></details>'}
function status(o){return o.s.kind==='moving'?'Moving (interpolated)':o.s.kind==='early'?'Arrived (time inferred)':o.s.kind==='after'?'Last recorded position':o.s.k.act}
function item(o,text){return '<li><button data-pick="'+o.tr.id+'"><span class="sd" style="background:'+look(o.tr).ui+'"></span><span class="nm">'+esc(o.tr.label)+'</span><span class="ac">'+esc(text)+'</span></button></li>'}
var panelKey='';
function renderPanel(sc){
  var me=sel?sc.filter(function(o){return o.tr.id===sel})[0]:null,ev=curEvent();
  var gG=gateShown();if(gG&&!(info&&infoGate===gG.id)){var gk='gate|'+gG.id;if(gk!==panelKey){panelKey=gk;panel.innerHTML=gateHtml(gG);panel.scrollTop=0}return}   // a chapter's gate (BP-47)
  if(vwOn&&!sel&&!orSel&&!info&&!rcSel){var vk=vwPaneKey();if(vk!==panelKey&&!vwPressed()){panelKey=vk;var vst=vwPaneI===vwI&&vwI===0&&LINKS.some(function(l){return l.full});vwPaneI=vwI;vwPut(panel,vwPaneHtml());if(!vst)panel.scrollTop=0}return}   // a page in views: the view's text, its lines with their sources
  if(sumAt!=null){var sk='sum|'+sumAt+'|'+sumMode;if(sk!==panelKey){panelKey=sk;panel.innerHTML=summaryHtml();panel.scrollTop=0}return}
  if(rcSel&&!sel&&base.rc&&RCF[rcSel]){var rk2='rc|'+rcSel;if(rk2!==panelKey){panelKey=rk2;panel.innerHTML=featureHtml();panel.scrollTop=0}return}
  if(info&&!sel){var ik='info|'+base.id+'|'+(seriesShown?seriesShown.id:'')+(hsRc?'r':'');if(ik!==panelKey){panelKey=ik;panel.innerHTML=mapDetails()+aroundNote();panel.scrollTop=0}return}
  if(ORI&&!sel){var ok=oKey();if(ok!==panelKey){panelKey=ok;panel.innerHTML=oriPanel();if(orSel)panel.scrollTop=0}return}   // an orientation's own pane
  var key=base.id+'|'+(sel?sel+'|'+(me?me.s.k.id+me.s.kind+(byDay?stamp(t):''):'x'):'now|'+(landing?'L':'')+(ev?ev.id:0)+'|'+(PHS?'p'+phaseAt(Math.min(t,T1-0.01)).n+'|':'')+LINKS.filter(linkNow).map(function(x){return x.id}).join(',')+'|'+sc.map(function(o){return o.tr.id+(o.drawn?1:0)+o.s.kind+o.s.k.id}).join(','));
  if(key===panelKey) return; panelKey=key; var h='';
  if(sel){
    var tr=B.track(sel),lk=look(tr),p=parentAt(tr,t),pu=p&&p[2]&&B.units[p[2]];
    h+='<button class="back" id="back">&larr; All units</button><div class="who"><div><div class="side" style="color:'+lk.ui+'">'+esc(lk.name)+'</div><h2>'+esc(tr.name)+'</h2>';
    h+='<div class="meta">'+[p?p[3]:tr.cmd,pu?'under '+pu.name:'',p?p[4]:tr.str].filter(Boolean).map(esc).join(' &middot; ')+'</div></div></div>';
    if(!me){h+='<div class="state unplaced"><b>Not in the data at '+esc(nowText())+'</b>Move the time to see this unit.</div>'}
    else{var kd=me.s.kind,K=kinds[kd];
      h+='<div class="state '+((kd==='offthis'||kd==='lost'||kd==='offmap')?'unplaced':kd)+'"><b>'+K[0]+'</b>'+esc(kd==='offmap'?tr.offmap:K[1])+'</div>';
      if(kd==='moving'){h+=rowHtml(me.s.k,'Heading to');if(me.s.from)h+=rowHtml(me.s.from,'Coming from')}
      else if(kd==='early'){h+=rowHtml(me.s.k,'Next record');if(me.s.from)h+=rowHtml(me.s.from,'Came from')}
      else h+=rowHtml(me.s.k,(kd==='after'||kd==='lost')?'Last record':'Current record');}
    if(tr.notes) h+='<p class="meta" style="margin-top:12px">'+esc(tr.notes)+'</p>';
    var evs=(EVOF[sel]||[]).map(function(id){return B.events.filter(function(x){return x.id===id})[0]});
    if(evs.length){h+='<h3>Events that name this unit</h3><ul class="evl">';evs.forEach(function(x){h+='<li><button data-ev="'+esc(x.id)+'" data-evu="1"><span class="tm">'+esc(whenText(x.t))+'</span><span>'+esc(x.full)+'</span></button></li>'});h+='</ul>'}
  } else {
    /* the Now text and the lists of units share the pane: opening a list folds the Now text away, and closing every list opens it again */
    h+=linksHtml();
    var es=!landing&&t>=T1-1e-6?SUMS.filter(function(x){return x.kind==='end'})[0]:null;   // the end of the battle: its summary and the bridge to what came next (27 Nov 2026)
    if(es)h+='<div class="endsum"><div class="eyebrow">The end of the battle &middot; '+esc(nowText())+'</div><h2>'+esc(es.title)+'</h2><p class="phase">'+esc(es.text)+'</p>'+(es.bridge?'<div class="bridge"><b>What came next.</b> '+esc(es.bridge)+'</div>':'')+(WM.srcList&&!smallScreen()?'<ul class="srcs">'+WM.srcList(B.sources,(es.sources||[]).join('; '))+'</ul>':'')+'</div>';
    h+='<details class="nowd"'+(nowOpen?' open':'')+'><summary class="eyebrow">'+esc(ev?'Now: '+ev.name:B.opening.label)+'</summary><p class="phase">'+esc(ev?ev.text:B.opening.text)+'</p></details>';
    if(PHS&&!landing) h+=phaseHtml();   // the phase clock: which phase this is and what it rests on (SR-45: "the pane says what each phase rests on")
    if(landing) h+='<p class="meta start">Press play to begin. The units come onto the map as the battle starts.</p>';
    if(B.events.length){h+='<details class="evs"'+(evOpen?' open':'')+'><summary>Key events: jump to one</summary><ul class="evl">';
      B.events.forEach(function(e){h+='<li><button data-ev="'+esc(e.id)+'"'+(ev&&ev.id===e.id?' class="cur"':'')+'><span class="tm">'+esc(whenText(e.t))+'</span><span>'+esc(e.full)+'</span></button></li>'});h+='</ul></details>'}
    if(KS)h+=kbPaneHtml();
    h+=altHtml();
    if(SUMS.some(function(x){return x.kind==='day'})){h+='<details class="evs sums"'+(sumsOpen?' open':'')+'><summary>Day by day: summaries</summary><ul class="evl">';
      SUMS.forEach(function(x){if(x.kind!=='day')return;var bb=dayEndOf(x.from);h+='<li><button data-day="'+bb+'"><span class="tm">'+esc(shortDay(x.from))+'</span><span>'+esc(x.title)+'</span></button></li>'});h+='</ul></details>'}
    /* Unit movement details: one drop-down holding a drop-down for each side (or nation), then the units not placed and those no longer followed */
    var groups=[],seen={},U=''; (byNation?(raw.nations||[]).map(function(n){return [n.name,n.short]}):raw.sides.map(function(s){return [s.code,s.short]})).forEach(function(g){groups.push(g);seen[g[0]]=1});
    groups.forEach(function(g){var Ls=sc.filter(function(o){return (o.drawn||o.folded)&&look(o.tr).group===g[0]});if(!Ls.length)return;
      U+='<details class="evs onmap" data-g="'+esc(g[0])+'"'+(grpOpen[g[0]]?' open':'')+'><summary>'+esc(g[1])+' <span class="cnt">('+Ls.length+')</span></summary><ul class="ulist">';Ls.forEach(function(o){U+=item(o,status(o))});U+='</ul></details>'});
    var nd=sc.filter(function(o){return !o.hidden&&!o.folded&&o.s.kind!=='lost'&&(!o.drawn||o.s.kind==='unplaced')});
    if(nd.length){U+='<details class="evs onmap" data-g="_nd"'+(grpOpen._nd?' open':'')+'><summary>'+(base.own?'Not on this map or not placed':'Not placed right now')+' <span class="cnt">('+nd.length+')</span></summary><ul class="nd">';
      nd.forEach(function(o){var kd=o.s.kind;U+='<li><b>'+esc(o.tr.label)+'</b>: '+esc(kd==='offmap'?o.tr.offmap:o.s.k.act+(kd==='offthis'?' (not on this map)':'. No position on record.'))+'</li>'});U+='</ul></details>'}
    var lo=sc.filter(function(o){return o.s.kind==='lost'});
    if(lo.length){U+='<details class="evs onmap" data-g="_lo"'+(grpOpen._lo?' open':'')+'><summary>No longer followed by the sources <span class="cnt">('+lo.length+')</span></summary><ul class="ulist">';lo.forEach(function(o){U+=item(o,'last placed '+o.s.k.te.split(' or later')[0].split(' to ').pop())});U+='</ul></details>'}
    if(U) h+='<details class="evs umd"'+(umdOpen?' open':'')+'><summary>Unit movement details</summary><div class="umdb">'+U+'</div></details>';
    h+='<p class="meta" style="margin-top:14px">'+(smallScreen()?'Tap a unit for how sure its position is. The sources are under the i button.':'Tap a unit for its source and how sure the position is.')+'</p>'+about();
  }
  panel.innerHTML=h; if(sel) panel.scrollTop=0;
}
function select(id){
  if(id&&String(id).indexOf('N:')===0){orSel=null;sel=null;info=false;rcSel=null;panelKey='';if(sheet)sheet.open();if(pane)pane.show();mv.kick();return}   // a page in views: a number on the map opens the view's list
  if(ORI){orSel=(id&&/^[CP]:/.test(String(id)))?String(id):null;if(orSel){closeSummary();sel=null;info=false;rcSel=null;panelKey='';if(sheet)sheet.open();if(pane)pane.show();mv.kick();return}}   // an orientation: a clash or a place
  if(id&&String(id).indexOf('LV:')===0){ // SR-69: a level mark: zoom in on it until its parts come out
    var hv=null;mv.hits.forEach(function(h){if(h.id===id&&h.r)hv=h}); if(hv){setFollow(false);setPreset(null);var cv=mv.map.unproject([(hv.r[0]+hv.r[2])/2,(hv.r[1]+hv.r[3])/2]);
      mv.map.easeTo({center:cv,zoom:mv.map.getZoom()+1.5,duration:700})} return }
  if(id&&String(id).indexOf('F:')===0){ // a formation drawn zoomed out: zoom in on it until it breaks out into its units
    var hit=null;mv.hits.forEach(function(h){if(h.id===id&&h.r)hit=h}); if(hit){setFollow(false);setPreset(null);var W=WORLDS[worldOf(base)],c=mv.map.unproject([(hit.r[0]+hit.r[2])/2,(hit.r[1]+hit.r[3])/2]);
      mv.map.easeTo({center:c,zoom:mv.zoomFor(FM.below*1.15),duration:700})} return }
  if(id)closeSummary();sel=id||null;info=false;rcSel=null;panelKey='';if(sel&&sheet)sheet.open();if(sel&&pane)pane.show();mv.kick()}
var evOpen=false,sumsOpen=false,nowOpen=true,grpOpen={},umdOpen=false;
/* what lies around the map on screen, where the battle has a surround */
function aroundNote(){ if(!topo()||base.own||base.sat||base.current) return '';
  return '<div class="eyebrow" style="margin-top:18px">Around this map</div><p>Zoom out past the edge of this map and today\'s topographic map is drawn around it.</p><dl><dt>Source</dt><dd>'+esc(MOD.name?MOD.name+' ('+MOD.credit+')':MOD.credit)+'</dd>'+(MOD.rights?'<dt>Rights</dt><dd>'+esc(MOD.rights)+'</dd>':'')+'</dl>'}
/* the map on screen: what it is, who made it, where it is held, how it was placed */
/* Maps of this ground that are not on the Type of map menu (`hidden`), offered in the map details instead: each opens in the playback,
   with a link to the original where there is one. On a hidden map the panel offers the way back to the main one. */
function mainBase(){return bases.filter(function(b){return !b.hidden&&!b.of&&b.id===P.start_base})[0]||bases.filter(function(b){return !b.hidden&&!b.of})[0]}
function otherMaps(){ var hid=bases.filter(function(b){return b.hidden&&!b.of}); if(!hid.length) return '';
  var main=mainBase(),h='';
  var item=function(b){var url='';if(b.m){var s=B.sources[b.m.raw.source]||{};url=s.url||''}
    return '<li><button class="linkish" data-base="'+esc(b.id)+'">'+esc(b.label)+'</button>'+(b.note?'<span>'+esc(b.note)+'</span>':'')+(url?' <a href="'+esc(url)+'" target="_blank" rel="noopener">The original</a>':'')+'</li>'};
  if(base.hidden){ h+='<div class="othermaps"><p>This map is not on the Type of map menu.'+(main?' <button class="linkish" data-base="'+esc(main.id)+'">Back to '+esc(main.label)+'</button>':'')+'</p>';
    var rest=hid.filter(function(b){return b!==base}); if(rest.length) h+='<p class="meta">Also: </p><ul class="rcl">'+rest.map(item).join('')+'</ul>'; return h+'</div>' }
  var ext=(P.other_maps||[]).map(function(o){return '<li><b>'+esc(o.label)+'</b>'+(o.note?'<span>'+esc(o.note)+'</span>':'')+(o.link?' <a href="'+esc(o.link)+'" target="_blank" rel="noopener">'+esc(o.link_label||'The original')+'</a>':'')+'</li>'}).join('');   // playback.other_maps (10 Dec 2026, the Greene brief): maps linked, not hosted
  return '<div class="othermaps"><h3>Other maps of this ground</h3><ul class="rcl">'+hid.map(item).join('')+ext+'</ul></div>'}
/* Sources for this page (Fix 21, 19 Dec 2026; Morgan: "Build out a reference section in the info button"): every source the page's own rows cite, by what
   it stands behind, the most cited first; author, title, date and the pages the Sources sheet records, nothing quoted. At the top of the i button's panel
   at every screen size, and on a small screen the only place sources are listed. A source with no record in the page's file is listed by its number. */
var infoGate=null;   // the gate the reader pressed i at: until then a gate keeps the pane (Fix 21: without this the i button did nothing at a gate, and a gate's sources are there)
var REFS=null,refOpen={},REF_G=[['events','Events and results'],['positions','Positions, moves and who held what'],['summaries','Summaries and scorecards'],['units','Units and commanders'],['other','Other readings'],['map','The maps']];
function refOf(id){var S=(CH&&CH.chapter&&CH.chapter.sources)||{};return B.sources[id]||S[id]||null}
function refsAll(){if(REFS)return REFS;REFS={};REF_G.forEach(function(g){REFS[g[0]]={}});
  var add=function(g,id){REFS[g][id]=(REFS[g][id]||0)+1},
    walk=function(o,g){if(!o||typeof o!=='object')return;if(Array.isArray(o)){o.forEach(function(x){walk(x,g)});return}
      Object.keys(o).forEach(function(k){var v=o[k];
        if((k==='sources'||k==='verdict_sources')&&Array.isArray(v))v.forEach(function(id){if(typeof id==='string')add(g,id)});
        else if(k==='source'&&typeof v==='string')v.split(/;\s*/).forEach(function(id){if(refOf(id))add(g,id)});
        else walk(v,k==='other'?'other':k==='opening'&&g==='events'?'positions':g)})};
  var G={events:'events',clashes:'events',event_view:'events',views:'events',tracks:'positions',places:'positions',playback:'positions',summaries:'summaries',gates:'summaries',time:'summaries',units:'units',alternatives:'other',maps:'map',base:'map',reconstructions:'map'};
  Object.keys(raw).forEach(function(k){if(k!=='sources'&&k!=='__ch')walk(raw[k],G[k]||'events')});return REFS}
/* the pages a source's record gives: its citation from the page reference on, where it starts by repeating the title; whole where it names a larger work */
function refPages(s){var c=String(s.citation||'').replace(/[;.]?\s*(?:[Rr]ead (?:in full )?from )?(?:scans supplied by Morgan|Morgan's (?:PDF|copy|page images|transcription))[^;]*/g,'').trim();
  if(!/\bpp?\.\s?\d|\bcited by\b|\bchs?\.\s?\d|\bPages \d/.test(c))return '';
  var n=function(x){return String(x).toLowerCase().replace(/[^a-z0-9]+/g,' ').trim()},m=/(?:[Aa]s |\()?(?:printed|quoted) in |\bvol\. |\b(?:about )?pp?\.\s?\d|\bchs?\.\s?\d|\bcited by\b|\bPages \d/.exec(c);
  if(m&&n(c.slice(0,m.index)).indexOf(n(s.title).slice(0,14))>=0){var k=m.index;while(k>0&&!/[;,(]/.test(c.charAt(k-1)))k--;c=c.slice(k).trim()}
  return c.replace(/[;,.\s]+$/,'')}
function refItem(id){var s=refOf(id);if(!s)return '<li><code>'+esc(id)+'</code> <span class="meta">This page\'s file holds no details of this source.</span></li>';
  var t=esc(s.title||id),pg=refPages(s);return '<li><code>'+esc(id)+'</code> '+(s.author?esc(s.author)+', ':'')+(s.url?'<a href="'+esc(s.url)+'" target="_blank" rel="noopener">'+t+'</a>':'<b>'+t+'</b>')+(s.date&&!/^(n\/a|not stated|modern)$/.test(s.date)?' ('+esc(s.date)+')':'')+(pg?'<span class="refp">'+esc(pg)+'</span>':'')+'</li>'}
function refsHtml(){var R=refsAll(),all={},h='';REF_G.forEach(function(g){var ids=Object.keys(R[g[0]]);if(!ids.length)return;ids.forEach(function(id){all[id]=1});
    ids.sort(function(a,b){return R[g[0]][b]-R[g[0]][a]||(+a.slice(1)||0)-(+b.slice(1)||0)});
    h+='<details class="refg" data-ref="'+g[0]+'"'+(refOpen[g[0]]?' open':'')+'><summary>'+g[1]+' <span class="cnt">('+ids.length+')</span></summary><ul class="srcs">'+ids.map(refItem).join('')+'</ul></details>'});
  var n=Object.keys(all).length;return n?'<section class="refs"><h2>Sources for this page</h2><p class="meta">'+n+(n===1?' source':' sources')+', by what each stands behind; the most cited first.</p>'+h+'</section>':''}
panel.addEventListener('toggle',function(e){var d=e.target;if(d.classList&&d.classList.contains('refg'))refOpen[d.getAttribute('data-ref')]=d.open},true);
function mapDetails(){var h='<button class="back" id="back">&larr; All units</button>'+(smallScreen()&&base.rc?'<div class="state inferred rcw"><b>This map is a reconstruction</b>'+esc(base.rc.credit||'A WarMapper reconstruction')+'</div>':'')+refsHtml()+'<div class="eyebrow">The map on screen</div>',row=function(k,v){return v?'<dt>'+k+'</dt><dd>'+esc(v)+'</dd>':''};
  var cr='<p class="meta credits">Credits for what is on screen: '+lastCredit+'</p>';
  h+=otherMaps();
  if(base.rc&&base.rg&&base.region_lines==='keep') return h+reconDetails(base.rg)+reconDetails()+cr;   // "keep" (10 Dec 2026): two maps on screen as one, so both say what they are, the one round the other first
  if(base.rc) return h+reconDetails()+cr;   // a reconstruction says first that it is one (it carries no banner on the map: Morgan, 22 Nov 2026)
  h+=cr;
  if(base.sat){var im=base.imagery;h+='<h2>'+esc(im.name||base.label)+'</h2><p>'+esc(im.about||'Aerial or satellite imagery of the ground today, streamed from the provider\'s tile service. The names on it come from OpenStreetMap.')+'</p><dl>'+row('Source',im.credit)+row('Rights',im.rights||'')+row('Taken',im.date||'')+'</dl>'+(im.link?'<p style="margin-top:10px"><a href="'+esc(im.link)+'" target="_blank" rel="noopener">About this imagery</a></p>':'')+'<p class="meta" style="margin-top:12px">If the tile service cannot be reached, the map shows plain ground under the units.</p>';return h}
  if(base.current&&topo()){h+='<h2>'+esc(MOD.name||'Current map')+'</h2><p>'+esc(MOD.about||'Today\'s topographic map, streamed from the provider\'s tile service.')+'</p><dl>'+row('Source',MOD.credit)+row('Rights',MOD.rights||'')+'</dl>'+(MOD.link?'<p style="margin-top:10px"><a href="'+esc(MOD.link)+'" target="_blank" rel="noopener">About this map</a></p>':'')+'<p class="meta" style="margin-top:12px">If the map service cannot be reached, a plain drawing of today\'s roads and water, made from OpenStreetMap, is shown in its place.</p>'+hillAbout();return h}
  if(base.current){h+='<h2>Current map</h2>'+(MOD?'<p class="meta">The topographic map service could not be reached from here, so this plain drawing is shown in its place.</p>':'')+(function(){var bc=raw.base&&raw.base.credit,bs=raw.base&&raw.base.source&&B.sources[raw.base.source];
      if(bc&&!/OpenStreetMap/.test(bc))   // a drawing from other data (Luzon 1899: Natural Earth): say whose, from the source the base names
        return '<p>Today\'s coast, main roads, railways and rivers, drawn from '+esc(bs?bs.title:bc)+'. It is a drawing of that data, not a live map service, and much coarser than a street map.</p><dl>'+row('Source',bc)+row('Rights',bs?bs.rights||'':'')+'</dl>'+(bs&&bs.url?'<p style="margin-top:10px"><a href="'+esc(bs.url)+'" target="_blank" rel="noopener">'+esc(bs.author||bs.title)+'</a></p>':'');
      return '<p>Today\'s roads, water, railways, woods and names, cut down from OpenStreetMap to what this battle needs. It is a drawing of that data, not a live map service.</p><dl>'+row('Source','OpenStreetMap contributors')+row('Rights','Open Database License')+'</dl><p style="margin-top:10px"><a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap copyright and licence</a></p>'})();return h}
  var m=(base.series&&seriesShown)||base.m||series[0],s=B.sources[m.raw.source]||{},f=m.raw.fit||{},fit='';
  if(m.own) fit='No. It is not to scale, so it is shown as a picture of its own and units have separate positions on it.';
  else{fit='Yes';if(f.method)fit+=': '+f.method;if(f.metres_per_pixel)fit+='; '+f.metres_per_pixel+' m per scan pixel';if(f.turn_degrees)fit+='; turned '+f.turn_degrees+'\u00b0 from north';if(f.points)fit+=': fitted on '+f.points+' points'+(f.misfit_m?', typical misfit '+f.misfit_m+' m':'');fit+='.'}
  h+='<h2>'+esc(m.title)+'</h2><dl>'+row('Battle',B.title)+row('Shows',m.label)+row('Made by',s.author)+row('Date',s.date)+row('Kind',s.type)+row('Published or held',s.citation)+row('Scale',m.raw.scale_note||(m.own?'Not to scale':''))+row('Rights',s.rights||'Not checked')+row('Placed on the ground',fit)+'</dl>';
  if(m.raw.note) h+='<p style="margin-top:10px">'+esc(m.raw.note)+'</p>';
  if(s.url) h+='<p style="margin-top:10px"><a href="'+esc(s.url)+'" target="_blank" rel="noopener">Open the original record</a></p>';
  var I=m.raw.iiif,host=I?I.service.split('/')[2]:'';
  h+='<p class="meta" style="margin-top:12px">'+(I&&!tilesOff?'The picture that comes with this page is a reduced copy. When you zoom in, the full scan is streamed in pieces from '+esc(host)+'; the 1:1 button shows it at full size.':I?'The picture shown is a reduced copy. The full scan could not be reached at '+esc(host)+' from here.':'The picture shown here is a reduced copy of the scan.')+'</p>';return h}

/* ---------- controls ---------- */
/* One Options button (Fix 17, 17 Dec 2026; Morgan, 15 Dec: "Move 'Type of Map', 'Follow the Action', 'Map Option' and 'Battle Options' all under a
   small button under the hide the text button on the right side of the map. Label the button 'Options'."; 17 Dec, on the mock: "put the option button
   at the top of the stack of buttons on the right hand side"; every page). Optional playback.controls.options, set by the preset `all`; a page
   without it keeps its row of menus over the map, and nothing below marked OPT runs. With it the row over the map is empty, and the same menus,
   with the same names, ids and effects, stand one under another in the text pane's place (#optpane), opened by the button (#bopt). */
var OPT=!!(P.controls&&P.controls.options),opts=null;
/* Three menus over the map, plus Follow: Type of map (which map is under the units), Map options (how today's map and the names look),
   Battle options (how units are drawn, what else is shown, and the pauses with day or week summaries). */
(function(){var h='',seg=function(label,items){return '<div class="seg" role="group" aria-label="'+label+'">'+items.join('')+'</div>'},
    opt=function(id,x){return '<button class="opt" id="'+id+'" aria-pressed="false"'+(x.title?' title="'+esc(x.title)+'"':'')+'>'+esc(x.label)+'</button>'},
    chipb=function(id,label,title,on){return '<button class="chipbtn" id="'+id+'" aria-pressed="'+(on?'true':'false')+'" title="'+esc(title)+'"><span class="dot"></span><span>'+label+'</span></button>'},
    dd=function(id,pop,label,title,extra){return '<button class="chipbtn dd" id="'+id+'" aria-expanded="false" aria-controls="'+pop+'" title="'+esc(title)+'"><span>'+label+'</span>'+(extra||'')+'<span class="car">&#9662;</span></button>'};
  var many=bases.filter(function(b){return !b.of&&!b.hidden}).length>1||P.views;
  if(many) h+=dd('bType','pType','Type of map','Which map the battle is drawn on','<span class="cur" id="typeCur"></span>');
  if(P.follow||CAM) h+=chipb('bFollow','Follow<span class="long"> the action</span>','Keep the units in view as time moves (F)',true);
  h+=dd('bLayers','layers','Map options','How the map and its names are drawn');
  h+=dd('bBattle','pBattle','Battle options','How the units are drawn, and pauses with summaries');
  $('ctl').innerHTML=OPT?'':h;
  var ck=function(id,label,on,key){return '<label class="ck"><input type="checkbox" id="'+id+'"'+(on?' checked':'')+'><span>'+label+(key?'<kbd>'+key+'</kbd>':'')+'</span></label>'},
      sb=function(id,label,on){return '<button id="'+id+'" aria-pressed="'+(on?'true':'false')+'">'+esc(label)+'</button>'},T='',L='',G='';
  // Type of map
  if(many){T+='<div class="grp"><div class="gh">Map</div>'+bases.filter(function(b){return !b.of&&!b.hidden}).map(function(b){return opt('b-'+b.id,b)}).join('')+'<p class="gn" id="picnote" role="status" hidden></p></div>';
    if(P.views) T+='<div class="grp"><div class="gh">View</div>'+P.views.map(function(v){return opt('v-'+v.preset,v)}).join('')+'</div>';
    $('pType').innerHTML=T}
  // Map options
  if(MOD||bases.some(function(b){return b.sat})||HS) L+='<div class="grp"><div class="gh">Today\'s map</div>'+((MOD||bases.some(function(b){return b.sat}))?ck('cMute','Muted colours',muteOn):'')+(HS?ck('cHill','Terrain shading',hsOn):'')+'</div>';
  L+='<div class="grp"><div class="gh">Names on the map</div>'+ck('cPlaces','Place names',true)+ck('cLines','Road and stream names',true)+(NMS?seg('Place names',[sb('pn-ancient','Ancient',nmMode==='ancient'),sb('pn-modern','Modern',nmMode==='modern'),sb('pn-both','Both',nmMode==='both')])+'<p class="gn">Ancient: the name of the time, as on the clock&rsquo;s date. Modern: today&rsquo;s. Both: the ancient name, today&rsquo;s beneath it when zoomed in.</p>':'')+'</div>';
  if(ALTS.length) L+='<div class="grp"><div class="gh">Disputed ground</div>'+ck('cAlt','Other proposed readings (†)',altOn)+'<p class="gn">A dagger (†) marks a route or site other writers propose; no line is drawn for it. The side pane lists every reading with its sources.</p></div>';
  if(bases.some(function(b){return !b.current&&!b.own&&!b.sat})) L+='<div class="grp" id="gOpac"><div class="gh"><span>Period map</span><span id="opv">100%</span></div><input type="range" id="opac" min="0" max="100" step="5" value="100" aria-label="How strongly the period map is drawn"><p class="gn">Turn it down to see today&rsquo;s map through the period map.</p></div>';
  L+='<div class="grp"><button class="lnk" id="bLink">Copy a link to this view</button><span class="ok" id="linkok" hidden>Copied</span></div>';
  $('layers').innerHTML=L;
  // Battle options
  if(ORI) G+='<div class="grp"><div class="gh">Show</div>'+ck('cClash','Clashes and captures',true)+(OPL.length?ck('cCtl','Who held each place',true):'')+ck('cKey',KEYS?'Key':'Key to the symbols',true)+ck('cNarr','The current event, in words, on the map',false)+'<p class="gn">'+oShapeWords()+'Diamond: no side won, or a place contested. The colours say the same.</p></div>';
  else{
  G+='<div class="grp"><div class="gh">Show</div>'+ck('cUnits','Units',true,'U')+ck('cNames','Unit names',true,'N')+((P.fold&&P.fold.label)?ck('cFold',esc(P.fold.label)+' when zoomed in',true):'')+(FM?ck('cForm',esc(FM.label||'Divisions')+' when zoomed out',fmOn):'')+(TRL?ck('cTrail','Routes taken',trlOn):'')+(arrowsAny()?ck('cArrow','Arrows to where units go next',arwOn):'')+(BKEY?ck('cKey',KEYS?'Key':'Key to the lines',true):'')
    +(DE_OK?ck('cDayEnds','Where units began and ended each day',deOn):'')+ck('cNarr','The current event, in words, on the map',false)+(EVH_OK?ck('cEvh','Highlight the units in the current event',evhOn):'')+(DE_OK?'<p class="gn">Dashed: where a unit began the day. Thin solid: where it ended it.</p>':'')+'</div>';
  G+='<div class="grp"><div class="gh">Unit symbols</div>'+seg('Unit symbols',[sb('fr-none','Neutral',true)].concat(raw.sides.map(function(sd){return sb('fr-'+sd.code,sd.short,false)})))+'<p class="gn">Choose a side to see the battle from its point of view: the other side&rsquo;s units take the diamond frame of the standard military symbols.</p></div>';}
  if(PZ_OK) G+='<div class="grp"><div class="gh">Pause and summary</div>'+seg('Pause and summary',[sb('pz-off','Off',pzMode==='off'),sb('pz-day','Each day',pzMode==='day'),sb('pz-week','Each week',pzMode==='week')])+'<p class="gn">While it plays, the battle stops at the end of each day or week and shows a summary. Press Continue to go on.</p></div>';
  if(BXSW) G+='<div class="grp"><div class="gh">Info boxes: Full / Headlines / Off</div>'+seg('Info boxes',[sb('bx-full','Full',BXM==='full'),sb('bx-short','Headlines',BXM==='short'),sb('bx-off','Off',BXM==='off')])+'<p class="gn">Full: each box stays up until it has been read. Headlines: the date, who, and what happened, about 4 seconds. Off: no boxes on the map; the pane still tells every event.</p></div>';
  if(PRS) G+='<div class="grp"><div class="gh">Presenter mode</div>'+ck('cPres','Presenter mode: a clicker moves it on',false)+'<p class="gn">The map holds at every box, stop, gate and Next until you go on: Space, &rarr; or Page Down. &larr; or Page Up goes back to the hold before. Key P turns it on or off.</p></div>';
  $('pBattle').innerHTML=G;
  if(OPT)optBuild(many,(P.follow||CAM)?chipb('bFollow','Follow the action','Keep the units in view as time moves (F)',true):'');
  if(BKEY){var bk=wrap.querySelector('.bl'),kb=document.createElement('div');kb.className='orkey'+(KEYS?' std':'');kb.id='orkey';kb.innerHTML=bKeyHtml();bk.insertBefore(kb,bk.firstChild);   // R-6: a key on a phase-clock battle
    var nrw=window.matchMedia&&matchMedia('(max-width:860px)').matches,kss=null;if(!KEYS)try{kss=localStorage.getItem('wm.'+B.id+'.key')}catch(_){ }okeyOn=kss!=null?kss==='1':!(nrw||(P.key&&P.key.shut)||KB)}   // key.shut (D-114): a page whose open key would lie over its units starts with it shut; so does a battle with the box of key events (from a chapter), whose box stands in the key's corner, as a page in views shuts its key
  if(ORI){var ob=document.createElement('div');ob.id='obub';ob.className='obub';ob.setAttribute('aria-hidden','true');wrap.insertBefore(ob,$('ov').nextSibling);   // the year reveal's bubbles
    var bl=wrap.querySelector('.bl'),k=document.createElement('div');k.className='orkey'+(KEYS?' std':'');k.id='orkey';k.innerHTML=oKeyHtml();bl.insertBefore(k,bl.firstChild);wrap.classList.add('ori');
    var narrow=window.matchMedia&&matchMedia('(max-width:860px)').matches,ks=null;if(!KEYS)try{ks=localStorage.getItem('wm.'+B.id+'.key')}catch(_){ }okeyOn=ks!=null?ks==='1':!narrow}
  var cb=$('clockbattle'); if(cb){cb.textContent=P.clock_title||B.title;cb.hidden=P.clock_title===''}   // the battle's name in the date box
  wrap.classList.toggle('compact',compact); $('when').classList.toggle('date',byDay); $('tl').classList.toggle('days',byDay);
  if(byDay){$('hint').innerHTML=$('hint').innerHTML.replace('to move time','to move through the days')}
})();

/* the room the row of menus took on a screen wider than a phone's: a camera plan, the info boxes and a chapter's opening boxes keep it clear
   still, so every keyframe's view and every box stands where it did. optRow: button by button; optRoom: as one box, with m px round it */
function optRow(){if(!OPT||window.innerWidth<=860)return [];var f=P.follow||CAM,w=f?[226,138,106,115]:[226,106,114],x=10;return w.map(function(v){var r=[x,10,x+v,42];x+=v+6;return r})}
function optRoom(m){var r=optRow();return r.length?[[10-m,10-m,r[r.length-1][2]+m,42+m]]:[]}
/* the Options pane: the menus' own panels, moved out of the map, each under its name, in Morgan's order */
function optBuild(many,fol){document.querySelector('.app').classList.add('opton');
  var b=document.createElement('button'),a=document.createElement('aside');b.className='sq optb';b.id='bopt';b.title='Options: type of map, '+(fol?'follow the action, ':'')+'map options, battle options';
  b.setAttribute('aria-expanded','false');b.setAttribute('aria-controls','optpane');
  b.innerHTML='<svg viewBox="0 0 16 16" width="15" height="15" aria-hidden="true"><path d="M1.5 4h6M11.5 4h3M1.5 12h3M8.5 12h6" fill="none" stroke="currentColor" stroke-width="1.5"/><circle cx="9.5" cy="4" r="2" fill="none" stroke="currentColor" stroke-width="1.5"/><circle cx="6.5" cy="12" r="2" fill="none" stroke="currentColor" stroke-width="1.5"/></svg><span>Options</span>';
  $('zin').insertAdjacentElement('beforebegin',b);   // the top of the stack
  a.className='panel optp';a.id='optpane';a.hidden=true;a.tabIndex=-1;a.setAttribute('aria-label','Options');
  a.innerHTML='<button class="back" id="optback">&larr; Back to the text</button><h2>Options</h2>'+(many?'<section data-o="pType"><h3>Type of map <span class="cur" id="typeCur"></span></h3></section>':'')+
    (fol?'<section id="osFollow">'+fol+'</section>':'')+'<section data-o="layers"><h3>Map options</h3></section><section data-o="pBattle"><h3>Battle options</h3></section>';
  panel.insertAdjacentElement('afterend',a);
  [].forEach.call(a.querySelectorAll('[data-o]'),function(x){var p=$(x.getAttribute('data-o'));x.appendChild(p);p.hidden=false});
  var ag=$('ask').querySelector('.gn');if(ag)ag.textContent='You can change this later in Options.'}

/* ---------- map and time ---------- */
try{ mv=WM.mapView({container:'map',wrap:wrap,world:worldOf(base),worlds:WORLDS,
  onDraw:draw,onPick:select,
  onUserMove:function(){if(vwOn)vwMoved();if(KS)kbTouched();if(follow)pauseFollow();if(preset||goal)setPreset(null)},
  onResize:function(){if(vwOn){vwResized();return}if(KS)kbFit();if(preset){mv.jump(landing?home():cameraOf(preset));goal=null}else if(follow&&!landing)mv.jump(target());else if(landing)mv.jump(home())},
  onStep:function(ts){if(vwOn)return vwStep();var kw=KS?kbStep():0;if(prOn)prFreeze();var more=(clk.playing&&(kw||Date.now()<holdUntil))?true:clk.step(ts);if(more)doSkip(ts);if(goal){if(mv.chase(goal,gapK(goalK)))more=true;else{goal=null;goalK=0.2}}else if(KS&&!base.own&&(followK===1||KS.phase!=='run')){if(KS.phase!=='run'){}else if(Date.now()<fpause)more=true;else{if(fpause){resumeFollow();fpause=0;KS.sec=-1}if(kbCam())more=true}}else if(CAM&&follow&&!landing&&!base.own){if(Date.now()<fpause)more=true;else{if(fpause){resumeFollow();fpause=0}if(camStep())more=true}}else if(follow&&!landing&&calmOn()){if(Date.now()<fpause)more=true;else{if(fpause){if(!hoWait)resumeFollow();hoWait=false;fpause=0;cvAt=0}if(calmStep())more=true}}else if(follow&&!landing&&FHOLD!=null&&t<FHOLD){fHeld=true}else if(follow&&!landing){if(fHeld){fHeld=false;glide=Date.now()+FOL.glide_ms}if(Date.now()<fpause)more=true;else{if(fpause){resumeFollow();fpause=0}if(glide>Date.now()?mv.chase(target(),gapK(FOL.glide_rate)):mv.chase(calmTarget(),FOL.rate,FOL.zoom_rate))more=true}}return more}});
}catch(err){WM.noMap(wrap,err);return null}
S=mv.S;
mv.map.on('moveend',queueTiles); mv.map.on('error',tileError);
/* on a reconstructed map a tap that finds no unit may find one of its lines: show where that line came from */
mv.map.on('click',function(e){ if(sel||(ORI&&orSel)||!base.rc) return; var id=pickRecon(e.point);   // an orientation's clash or place, picked first, keeps the pane (26 Nov 2026)
   if(!id) return; closeSummary(); rcSel=id; info=false; panelKey=''; sheet.open(); pane.show(); mv.kick() });
mv.map.on('mousemove',function(e){ if(base.rc&&!mv.map.getCanvas().style.cursor&&pickRecon(e.point)) mv.map.getCanvas().style.cursor='help' });
/* the stretch before the part the data covers best (a night march before a fight) can be squeezed into a share of the bar and played faster */
var LD=(P.lead&&B.focus&&B.focus[0]>T0)?P.lead:null,TM=LD?B.focus[0]:T0,UM=LD?LD.share:0,RNG=4000;
var LDT=(LD&&LD.until)?Math.min(TM,B.time(LD.until)):TM;   // lead.until: the faster play ends here, before the focus (the bar keeps its share)
function u2t(u){return (LD&&u<=UM)?T0+(TM-T0)*u/UM:TM+(T1-TM)*(u-UM)/(1-UM)}
function t2u(v){return (LD&&v<=TM)?UM*(v-T0)/(TM-T0):UM+(1-UM)*(v-TM)/(T1-TM)}
function paintTime(v){if(sumAt!=null&&Math.abs(v-sumAt)>1e-6)closeSummary();if(LC)lcCross(t,v);t=v; if(landing&&(v!==T0||(clk&&clk.playing))){landing=false;panelKey='';glide=Date.now()+FOL.glide_ms;calmReset();if(!follow&&OPEN_OUT&&!base.own&&mv){goal=home();goalK=(P.opening_ease!=null?+P.opening_ease:0.03)}
    if(HO&&v===T0&&clk&&clk.playing&&!base.own){var hm=hoMs('hold_seconds',2.5)+hoMs('fade_seconds',1.5);hoT0=Date.now();holdUntil=hoT0+hm+hoMs('settle_seconds',2);goal=null;fpause=hoT0+hm;hoWait=true;glide=hoT0+hm+FOL.glide_ms;hoGoalAt=hoT0+hm}}   // the hand-off: hold the last map's symbols, fade them, then this map's come on   // without Follow, the camera eases in from the wide opening to the battle's own first view (playback.opening_ease: how fast, a share of the way each frame)   // the battle has been started: the units come on, and Follow takes the camera

  if(ORI&&oHalt!=null&&Math.abs(v-oHalt)>1e-6){oHalt=null;$('cont').hidden=true;panelKey=''}   // an orientation's stop ends once time moves on
  if(ORI&&O_RV&&t<O_RV.t1-1e-6)O_RV.halted=false;   // back before the recap: it comes again
  if(ORI&&!landing&&B.cal.precision==='year'){$('clock').textContent=WM.yr(oYM(t)[0]);$('clockdate').textContent='';WM.paintDayNumber(0)}   // a playback dated only by years (1 Dec 2026, the Punic Wars): the year alone, never a day the sources do not give (SR-44)
  else if(ORI&&!landing&&B.cal.precision==='month'){$('clock').textContent=oMon(B.isoOf(Math.floor(t+1e-6)));$('clockdate').textContent='';WM.paintDayNumber(0)}   // a playback dated by months (2 Dec 2026): the month alone
  else if(ORI&&!landing&&((O_MV.length&&oInMove(t))||(LEGS.length&&oLeg(t)))){$('clock').textContent=oDay(B.isoOf(Math.floor(t+1e-6)));$('clockdate').textContent='';WM.paintDayNumber(0)}   // day by day: the date (27 Nov 2026)
  else if(ORI&&oInRev(t)&&!landing&&!oYearMoves(oYM(t)[0])){$('clock').textContent=WM.yr(oYM(t)[0]);$('clockdate').textContent='';WM.paintDayNumber(0)}   // the year reveal: the year alone
  else if(ORI){var ym=oYM(t);$('clock').textContent=WM.MONTHS[ym[1]-1]+' '+WM.yr(ym[0]);$('clockdate').textContent=(clk&&clk.playing&&t<T1-1e-6)?'':oDay(B.isoOf(stamp(t)));WM.paintDayNumber(0)}   // an orientation: the month, and the day once stopped
  else if(byDay){var n=stamp(t),d=B.dateOf(n),night=Math.abs(t-Math.round(t))<0.02;
    $('clock').textContent=d.day+' '+d.mon+' '+WM.yr(d.year);$('clockdate').textContent=(d.year>0?d.wd+' · ':'')+(night?'at nightfall':'during the day');WM.paintDayNumber(B.cal.numbered?n+1:0)}
  else if(PHS){var ph=phaseAt(t),c=WM.calOf(B.cal,t);$('clock').textContent='Phase '+ph.n+' of '+PHS.length;$('clockdate').textContent=ph.title;WM.paintDayNumber(0);$('clock').title=(ph.date?B.dateTextOf(ph.date):B.dateText())||c.date}   // the phase clock (30 Nov 2026): no hours
  else{var c=WM.calOf(B.cal,t);$('clock').textContent=c.clock;$('clockdate').textContent=c.date;WM.paintDayNumber(c.n)}
  if(vwOn)vwClock();   // a page in views: the view's own words on the clock card, or the day
  var tn=P.time_note,ne=$('clocknote'); if(tn){ne.textContent=tn.text;ne.hidden=t<B.time(tn.from)} else ne.hidden=true;
  $('done').style.width=(t2u(t)*100)+'%'; var ev=curEvent(); paintNarr();
  Array.prototype.forEach.call(document.querySelectorAll('.tl .ev'),function(e){e.classList.toggle('on',!!ev&&e.dataset.id===ev.id)});
  var cur=ev?ev.id:''; if(cur!==namedFor){namedFor=cur;fitNames()}}
/* Event names on the timeline: where two would overlap, only one is written (the tick stays). The current event's name always is. */
var namedFor=null;
function fitNames(){
  var els=Array.prototype.slice.call(document.querySelectorAll('.tl .ev')),kept=[],i;
  els.forEach(function(e){e.classList.remove('crowd')});
  var box=els.map(function(e){var r=e.getBoundingClientRect();return [r.left-4,r.right+4,r.width]});
  function clash(b){for(var j=0;j<kept.length;j++)if(b[0]<kept[j][1]&&b[1]>kept[j][0])return true;return false}
  for(i=0;i<els.length;i++)if(els[i].classList.contains('on')&&box[i][2]>20)kept.push(box[i]);
  for(i=0;i<els.length;i++){var e=els[i]; if(e.classList.contains('on')||e.classList.contains('mute')||box[i][2]<=20)continue;   // a name already hidden (a quiet event, or a narrow screen) takes no room
    if(clash(box[i]))e.classList.add('crowd');else kept.push(box[i])}
}
window.addEventListener('resize',fitNames);
/* the time step: how far one arrow key or one notch of the scroll wheel moves time. Only steps the battle's span can use are offered. */
/* The same step sets how fast the playback runs: one step of battle time for each second played. */
/* The quiet-time speed-up (4 Dec 2026, R-3 of Morgan's map review; Morgan: "this is the case for all battles"; every war). playback.pace.quiet:
   {factor (4), ramp_seconds (1), min_seconds (2)}, from the preset all. The page marks, once, every stretch of the clock in which nothing moves,
   nothing fights and no event, stop, phase or leg begins (each with a second or two of play's room on either side); a stretch shorter than
   min_seconds of play is left alone. Playing through one, the clock gathers speed over ramp_seconds to factor times its pace and slows again so
   that it is back at its pace as the stretch ends: the change is never a jump. Never while a box, a stop, a hand-off or a summary is on, nor
   inside an orientation's year reveal or its event-by-event stretches, nor in a skip: those keep their own pace. Moving the clock by hand is not
   affected. (The page marks the stretches rather than the exporter: it already knows when each force sets out.)
   D-103 (9 Dec 2026; Morgan: "Empty years should take 4 seconds"; the Punic Wars): optional most_seconds. An empty gap (a stretch, with the
   empty second or two its neighbouring marks keep before and after their moment, such as a stop's run-in) that at factor times its pace would
   still take longer than most_seconds gets a factor of its own, and where little time is left a shorter ramp, so that the whole gap takes
   about most_seconds; shorter gaps keep factor. The run-ins themselves keep the clock's pace, so a stop is still seen to arrive. */
var QP=(P.pace&&P.pace.quiet&&+P.pace.quiet.factor>1)?P.pace.quiet:null,QS=null,qMul=1,qAt=0,qWhy='';
function quietBase(v){var n=STEPS[stepI][0];if(ORI)return oRate(v);if(byDay&&stepI===0&&P.rate>0&&P.rate<1)return P.rate;   /* a day battle can play slower than a day a second (Ypres: half a day) */
  return (LD&&v<LDT)?Math.max(LD.rate,n):n}
function quietMark(){var busy=[],r=function(v){return Math.max(1e-9,quietBase(Math.max(T0,Math.min(T1,v))))},add=function(a,b,lp,rp){if(b>a)busy.push([a,b,lp||0,rp||0])},
    PADM=+QP.most_seconds>0?0.5:9,   // D-103 (pace.quiet.most_seconds): a mark keeps at most half a second of play empty on either side, not a second or two, so an empty gap is not mostly run-in
    mark=function(v,pre,post){pre=Math.min(pre,PADM);post=Math.min(post,PADM);add(v-r(v)*pre,v+r(v)*post,pre,post)};   // lp, rp: the seconds of play a mark keeps empty before and after its moment (D-103 counts them as part of the gap)
  if(ORI){(PM?O_MV0:O_MV).forEach(function(w){add(w[0],w[1])});   // N-3 (pace.move): a march is busy while it moves; its tail (the line fading, no force moving) is quiet
   OC.forEach(function(c){mark(c.t,1,2)});O_RA.forEach(function(a){mark(a.t,1.5,1)});LEGS.forEach(function(g){mark(g.t0,1,1.5)});
    B.tracks.forEach(function(tr){if(tr.k.length)mark(tr.k[0].t0-1.35,1,1.5)});if(O_RV)add(T0,O_RV.t1+1)}   // forces on the move (with their tails), clashes, stops, legs, forces coming on; the year reveal keeps its own pace
  else{B.tracks.forEach(function(tr){var ks=tr.k;for(var i=0;i<ks.length;i++){var k=ks[i],nx=ks[i+1];
      if(i===0)mark(k.t0,1,1);
      if(k.along||k.virtual)add(k.t0-r(k.t0),nx?nx.t0:k.t1);
      if(nx){var g=k.g,gn=nx.g,far=!g||!gn||nx.via||Math.hypot(cen(g)[0]-cen(gn)[0],cen(g)[1]-cen(gn)[1])>=NEAR,Mi=phaseIn(ks,i+1);
        if(far&&Mi>0)add(nx.t0-r(nx.t0),nx.t0+Mi+r(nx.t0+Mi));   // R-6: the move is made at the next phase's start
        else if(far)add(k.t1-(byDay?0:BLEND)-r(k.t1),nx.t0+r(nx.t0))}   // a move between two steps (or its last minutes' shift)
      else{mark(k.t1,1,1);if(tr.hideAfter)add(k.t1,k.t1+LINGER)}}});
    if(PHS)PHS.forEach(function(p){mark(p.t0,1,1)});SKIP.forEach(function(x){add(x.a,x.b)});if(FHOLD!=null&&!(PM&&CAM))mark(FHOLD,1,1);   /* N-3: with a camera plan the Follow camera's hold (follow.hold_until) moves nothing */
    if(PZ_OK)[].concat(stopsFor('day')||[]).forEach(function(v){mark(v,1.5,1)})}
  B.events.forEach(function(e){if(!PM)mark(e.t,1,2);else if(!ORI)mark(e.t,0.5,0.5)});add(T0,T0+r(T0));   // N-3 (pace.move): on an orientation an event's clash, its forces and its stop are marked above, and the event alone draws nothing on the map; in a battle its box holds the clock while it is read, so half a second either side is enough
add(T1-r(T1)*1.5,T1);
  busy.sort(function(a,b){return a[0]-b[0]});var m=[];busy.forEach(function(w){var l=m[m.length-1];if(l&&w[0]<=l[1]){if(w[1]>l[1]){l[1]=w[1];l[3]=w[3]}}else m.push(w.slice())});
  var out=[],from=T0,mn=+(QP.min_seconds!=null?QP.min_seconds:2),play=function(a,b){var n=+QP.most_seconds>0?64:12,s=0;for(var i=0;i<n;i++){var v=a+(b-a)*(i+0.5)/n;s+=(b-a)/n/r(v)}return s};
  var F0=+QP.factor,R0=+(QP.ramp_seconds!=null?QP.ramp_seconds:1),MS=+QP.most_seconds>R0?+QP.most_seconds:0,rpad=0;
  m.concat([[T1,T1,0,0]]).forEach(function(w){var a=Math.max(T0,from),b=Math.min(T1,w[0]),p=b>a?play(a,b):0;
    if(p>=mn){var F=F0,Rs=R0;
      if(MS){var T=Math.max(1,MS-rpad-(w[2]||0));Rs=Math.min(R0,T/2);F=Math.max(F0,(p-Rs)/(T-Rs))}   // D-103 (pace.quiet.most_seconds): the empty gap a reader sees is the stretch and the empty run-in and run-out of the marks on either side (a stop's 1.5 s before it, a clash's 2 s after); the stretch gets its own factor (and, where little time is left, a shorter ramp) so the whole gap takes about most_seconds. With ramps of R a stretch of p seconds at its pace takes 2R+(p-R(F+1))/F = T when F=(p-R)/(T-R)
      out.push([a,b,F,Rs])}
    if(w[1]>=from){from=w[1];rpad=w[3]||0}});
  QS=out}
function quietBlocked(v){if(landing||!clk||!clk.playing)return 'paused';if(Date.now()<holdUntil)return 'hold';if(sumAt!=null)return 'summary';if(hoPhase())return 'hand-off';
  if(ORI&&(oHalt!=null||oRev))return 'stop';if(ORI&&(oPhase(v)||(O_RV&&v<O_RV.t1)))return 'own pace';
  return LC_MOM.some(function(x){return (x.on&&lcOp(x)>0&&!(bxOff()&&x.kind!=='mark'))||(bxN()&&x.due&&!x.on)})?'box':''}   // a box on the map: read at the clock's own pace
function quietMul(v,r){if(!QP)return 1;if(!QS)quietMark();var now=performance.now(),dt;
  if(PM){var gap=qAt?now-qAt:1e9;if(gap>=1000)qMul=1;dt=gap<1000?Math.min(0.1,gap/1000):0}   // N-3 (pace.move): the map steps the clock more than once in a frame, and a second call in the same millisecond read as a fresh start and dropped the speed-up to 1 (1a's quiet year reached 1.2 times, not 4); now only a pause of a second starts it again, and a slow frame (a phone) no longer does
  else{dt=(qAt&&now-qAt<300)?(now-qAt)/1000:0;if(!dt)qMul=1}qAt=now;
  var F=+QP.factor,R=+(QP.ramp_seconds!=null?QP.ramp_seconds:1),s=null,want=1;for(var i=0;i<QS.length;i++)if(v>=QS[i][0]&&v<QS[i][1]){s=QS[i];F=s[2]||F;R=s[3]||R;break}
  qWhy=s?quietBlocked(v):'busy';if(s&&!qWhy){var brake=r*(qMul+1)/2*R*(qMul-1)/Math.max(1e-6,F-1)+r*qMul*0.12;want=(s[1]-v)>brake?F:1;if(want===1)qWhy='slowing'}   // slow down in time to be back at the pace when the stretch ends
  var st=(F-1)/Math.max(0.05,R)*dt;qMul=want>qMul?Math.min(want,qMul+st):Math.max(want,qMul-st);return qMul}
/* One movement rate on the screen (8 Dec 2026, N-3 of Morgan's second map review; Morgan: "Long inactivity is accelerated. Unit movement rate
   at a given playback speed is the same across all events"; his pick, (a): the same on the screen). playback.pace.move: {land_px_second
   (60), ship_px_second (85), most (2.5)}, from the preset punic-wars. While bodies move, the clock runs so that the fastest of them crosses
   land_px_second screen pixels a second (ship_px_second at sea), measured at the scale the camera shows at that moment (the camera plan's
   view for the stretch, else the calm camera's, else the page's own view: never the reader's own zoom, so zooming by hand does not change the
   clock), on a 1068-pixel-wide map as at 1440 by 900 (a narrower window keeps the same share of the screen). A move faster than that slows the
   clock; one slower is brought up to it, at most `most` times the clock's pace, gathering speed over about half a second, and never while a
   box, a stop, a hand-off or a summary is up (only slowing then). The playback speed the reader picks scales it. On a phase clock this is the
   whole rule (before, every move took the 25 minutes of rules.blend, about 5 s, whatever its length: 6 to 150 px/s); an orientation keeps its
   own pace on the screen (march_px_second, SR-51), now measured at the camera plan's scale and brought up as well as capped. Nothing on
   record changes: no date, no place, no order of moves, only how long the clock takes to pass them. Without the setting nothing changes. */
var PM=(P.pace&&P.pace.move&&+P.pace.move.land_px_second>0)?P.pace.move:null,PM_L=PM?+PM.land_px_second:0,PM_S=PM?+(PM.ship_px_second||PM_L*85/60):0,PM_MOST=PM?Math.max(1,+(PM.most!=null?PM.most:2.5)):1,pmK=1,pmAt=0,pmG=null,pmN0=0;
function pmView(v){if(CAM&&!base.own)return camSpanView(camIdx(v));if(calmOn()&&cv)return cv;return preset?cameraOf(preset):mv.cameraFor(EXT,{t:48,b:22,l:14,r:14})}
function pmMpp(v){var c=pmView(v),lat=Array.isArray(c.center)?c.center[1]:c.center.lat;return 40075016.686*Math.cos(lat*Math.PI/180)/(512*Math.pow(2,c.zoom))/Math.min(1,mv.size().w/1068)}   // metres a pixel of the 1440-by-900 map
function pmUp(v,want){var now=performance.now(),gap=pmAt?now-pmAt:1e9,dt=gap<1000?Math.min(0.1,gap/1000):0;pmAt=now;   // how far above its pace the clock may run now: towards want, at most PM_MOST, ramped up over half a second
  want=Math.max(1,Math.min(PM_MOST,want||1));if(quietBlocked(v))want=1;if(gap>=1000){pmK=1;return 1}
  pmK=want>pmK?Math.min(want,pmK+(PM_MOST-1)/0.5*dt):want;return pmK}
/* a phase-clock battle: the fastest body's speed in metres a minute of the clock, land and sea, every half minute, worked out once */
function pmGrid(){var key=gkey();if(pmG&&pmG.key===key)return pmG;var N=Math.max(60,Math.min(2000,Math.ceil((T1-T0)/0.5))),dt=(T1-T0)/N,h=dt/3,L=[],S=[],prev={};
  var at=function(tr,v){var s=stateAt(tr,v,key),g=(s&&s.g&&!s.hid&&s.kind!=='offmap')?s.g:null;return g?[cen(g),g[0],g[g.length-1]]:null},   // the middle and the two ends of a line: a wing that swings counts
      dist=function(p,q){var d=0;for(var j=0;j<3;j++)d=Math.max(d,Math.hypot(q[j][0]-p[j][0],q[j][1]-p[j][1]));return d};
  for(var i=0;i<=N;i++){var v=T0+dt*i,ml=0,ms=0;
    B.tracks.forEach(function(tr){var q=at(tr,v),p=prev[tr.id];prev[tr.id]=q;if(!p||!q)return;var a=at(tr,v-2*h),b=at(tr,v-h);if(!a||!b)return;
      var d=[dist(p,a),dist(a,b),dist(b,q)].sort(function(x,y){return x-y})[1]/h;   // the middle of three: a snap in one frame (a row that jumps) is not a march, and slowing the clock would not smooth it
      if(tr.branch==='nav')ms=Math.max(ms,d);else ml=Math.max(ml,d)});L.push(ml);S.push(ms)}
  return (pmG={key:key,N:N,dt:dt,L:L,S:S})}
function pmNeed(v){var G=pmGrid(),i=Math.max(1,Math.min(G.N,Math.ceil((v-T0)/G.dt))),mpp=pmMpp(v),f=1e9;   // how many times its opening pace the clock may run at v for the fastest body to cross the rate
  if(!pmN0)pmN0=STEPS[stepNear(P.rate||(byDay?1:5))][0];
  [[G.L,PM_L],[G.S,PM_S]].forEach(function(x){var sp=Math.max(x[0][i],x[0][Math.min(G.N,i+1)])/mpp*pmN0;if(sp>0.5&&sp<PM_L*60)f=Math.min(f,x[1]/sp)});   // px a second at the opening pace (a jump of a whole screen in a frame is not a march)
  return f}
function pmBattle(v){var n=STEPS[stepI][0],look=Math.max(0.5,n*pmK*0.6),f=Math.min(pmNeed(v),pmNeed(Math.min(T1,v+look/2)),pmNeed(Math.min(T1,v+look)));   // looking 0.6 s of play ahead, so a fast move is met slowed, not overshot
  if(f>=1e8){pmK=1;pmAt=performance.now();return 1}   // nothing moves: the quiet-time speed-up's to decide
  if(f<=1){pmK=f;pmAt=performance.now();return f}   // a fast move: the clock slows at once (it was seen coming)
  return pmUp(v,f)}
var STEPS=ORI?O_SP.map(function(x){return [x,(x===0.5?'\u00bd':String(x))+' s a month']}):(byDay?[[1,'1 day'],[7,'1 week'],[30,'1 month']]:[[1,'1 min'],[5,'5 min'],[15,'15 min'],[60,'1 hour'],[1440,'1 day']]).filter(function(x,i){return i===0||x[0]*3<=T1-T0});   // an orientation: the speeds, as seconds of play for a month
function setStep(i){stepI=(i+STEPS.length)%STEPS.length;wheelAcc=0;var e=$('step'),w=STEPS[stepI][1];e.textContent=w;e.hidden=STEPS.length<2;
  e.title='Step: '+w+'. The back and forward buttons and the arrow keys move '+w+'; playing runs '+w+' a second. Click to change.';
  var b=$('evprev'),f=$('evnext');if(b){b.title='Back '+w;b.setAttribute('aria-label','Back '+w)}if(f){f.title='Forward '+w;f.setAttribute('aria-label','Forward '+w)}
  if(ORI){e.title='Speed: '+w+', more for a month with more events. The back and forward buttons and the arrow keys move a month. Click to change.';if(b){b.title='Back a month';b.setAttribute('aria-label','Back a month')}if(f){f.title='Forward a month';f.setAttribute('aria-label','Forward a month')}}}
function stepNear(r){var best=0;STEPS.forEach(function(x,i){if(Math.abs(Math.log(x[0]/r))<Math.abs(Math.log(STEPS[best][0]/r)))best=i});return best}   // the step nearest a play rate
function stepBy(dir,v){var n=STEPS[stepI][0];
  if(ORI) return oStep(dir,v);   // an orientation moves a month at a time
  if(byDay) return (dir>0?Math.floor(v+1e-6):Math.ceil(v-1e-6))+dir*n;
  if(stepI===0) return v+dir*((LD&&(dir>0?v<TM:v<=TM))?(LD.step||5):1);
  return Math.round(v)+dir*n}   // always exactly one step, so every press moves time the same amount
var rng=$('time'); rng.min=0; rng.max=RNG; rng.step=1; rng.value=0; rng.setAttribute('aria-label',byDay?'Day of the battle':'Time of day');
clk=WM.clock({T0:T0,T1:T1,mv:mv,stopAt:chStopAt(ORI?oStopAt:stopAt),onStop:chOnStop(function(b){if(ORI){oOnStop(b);return}openSummary(b,b>=T1-1e-6&&pzMode==='week'?'week':pzMode)}),
  beforePlay:function(){if(opbOn){opbNext();return false}if(PZ_OK&&pzMode==null&&t<T1-1e-6){ask();return false}},toRange:function(v){return Math.round(t2u(v)*RNG)},fromRange:function(v){return u2t(v/RNG)},
  rate:function(v){var n=clkRate(v);return KS&&KS.ff?kbRunRate(v,n):n},onTime:paintTime,   // N-2 (SR-66): never faster than a box up can be read   // the clock's pace, faster through a quiet stretch (pace.quiet)
  snap:byDay?function(v){return Math.round(v)}:null,   // the sources give one position a day, so time settles on nightfall
  arrow:stepBy,
  wheel:function(dd,v){if(stepI===0&&!ORI)return u2t(Math.max(0,Math.min(1,t2u(v)+dd*0.0002)));   // at the finest step scrolling is smooth; at a coarser one each notch is one step
    wheelAcc+=dd;if(Math.abs(wheelAcc)<50)return v;var dir=wheelAcc>0?1:-1;wheelAcc=0;return stepBy(dir,v)},
  onKey:function(e){var k=e.key.toLowerCase();
    if(e.key==='['||e.key==='PageUp'){toEvent(-1);e.preventDefault()}else if(e.key===']'||e.key==='PageDown'){toEvent(1);e.preventDefault()}
    else if(e.key==='Escape')select(null);else if(k==='p'&&PRS)setPres(!prOn);else if(k==='n')setNames(!names);else if(k==='u')setUnits(!unitsOn);else if(k==='f'&&(P.follow||CAM))setFollow(!follow);
    else if(k==='m'&&bases.length>1){var vis=bases.filter(function(x){return !x.of}),at=picWant||base,cb=at.of?bases.filter(function(x){return x.id===at.of})[0]:at;setBase(vis[(vis.indexOf(cb)+1)%vis.length])}}});

/* timeline furniture: ticks, the part the data covers best, and the events */
(function(){var tl=$('tl'),pc=function(m){return (t2u(m)*100)+'%'},h='',m,lg=!byDay&&(T1-TM)>360,fmt=function(v){return WM.fmtClock(v)};
  var win=$('win'); if(B.focus){win.style.left=pc(B.focus[0]);win.style.width=((t2u(B.focus[1])-t2u(B.focus[0]))*100)+'%';if(B.focus[1]>=T1)win.style.borderRadius='0 5px 5px 0'} else win.hidden=true;
  if(ORI){var tkLast=-1;O_MS_T.forEach(function(v,i){if(v>T1+1e-6)return;var ym=oYM(v),jan=ym[1]===1;h+='<span class="tick'+(jan?' maj':'')+'" style="left:'+pc(v)+'"></span>';
    if(LD&&v<TM&&i&&jan&&(t2u(v)-tkLast<0.05||t2u(TM)-t2u(v)<0.05))return;   // C-4 (6 Dec 2026): in a lead squeezed into a share of the bar (2a's prologue, 237 to 221) a year is named only where its name has room
    if(jan||i===0){h+='<span class="tk" style="left:'+pc(Math.max(v,T0))+'">'+WM.yr(ym[0])+'</span>';tkLast=t2u(Math.max(v,T0))}});
    O_GAPS.forEach(function(g){var a=Math.max(T0,g.t0),b=Math.min(T1,g.t1);if(b>a)h+='<span class="ogap" style="left:'+pc(a)+';width:'+((t2u(b)-t2u(a))*100)+'%" title="'+esc(g.text)+'"></span>'})}
  else if(byDay&&(T1-T0)>120){for(m=T0;m<=T1;m++){var dl=B.dateOf(m);   // a campaign of months: a tick at each month's start and middle, the month named at its start
      if(dl.day===1){h+='<span class="tick maj" style="left:'+pc(m)+'"></span><span class="tk" style="left:'+pc(m)+'">'+dl.mon.slice(0,3)+'</span>'}
      else if(dl.day===15)h+='<span class="tick" style="left:'+pc(m)+'"></span>'}}
  else if(byDay){var nth=0;for(m=T0;m<=T1;m++){var d=B.dateOf(m),maj=d.day%5===0;h+='<span class="tick'+(maj?' maj':'')+'" style="left:'+pc(m)+'"></span>';
      if(maj){h+='<span class="tk'+(nth%2?' minor':'')+'" style="left:'+pc(m)+'">'+d.day+' '+d.mon.slice(0,3)+'</span>';nth++}}}
  else if(PHS){PHS.forEach(function(ph){h+='<span class="tick maj" style="left:'+pc(ph.t0)+'"></span><span class="tk" style="left:'+pc((ph.t0+ph.t1)/2)+'">'+ph.n+'</span>'})}   // the phase clock: a tick and a number for each phase
  else{for(m=Math.ceil(T0/60)*60;m<TM;m+=60){h+='<span class="tick" style="left:'+pc(m)+'"></span>';if(m%120===0)h+='<span class="tk minor" style="left:'+pc(m)+'">'+fmt(m)+'</span>'}
    var st=lg?30:15,lb=lg?60:30;   // a long day: a tick each half hour and a time each hour
    for(m=Math.ceil(TM/30)*30;m<=T1;m+=st){h+='<span class="tick" style="left:'+pc(m)+'"></span>';if(m%lb===0)h+='<span class="tk'+(m%(lb*2)?' minor':'')+'" style="left:'+pc(m)+'">'+fmt(m)+'</span>'}}
  LINKS.forEach(function(x){if(x.kind!=='battle')return;var a0=Math.max(T0,x.t0),a1=Math.min(T1,x.t1+(byDay?1:0));if(a1<a0)return;
    h+='<button class="cblb" data-t="'+a0+'" style="left:'+pc(a0)+';width:'+((t2u(a1)-t2u(a0))*100)+'%" title="'+esc(x.name+', '+lspan(x))+'" aria-label="'+esc('Go to '+x.name)+'"></button>'});
  if(ORI) B.events.forEach(function(e){var c=oClashOf(e.id),sd=c?oWin(c.raw):null,R=OEVR[e.id]||{},nm=e.full+', '+oWhen(R)+(c?': '+oResult(c.raw):'');
    h+='<button class="ev mute ori" data-id="'+esc(e.id)+'" data-t="'+e.t+'" style="left:'+pc(e.t)+(sd?';--c:'+sd.col:'')+'" title="'+esc(nm)+'" aria-label="'+esc(nm)+'"><i class="'+(sd?sd.shape:'none')+(c&&c.raw.kind==='capture'?' cap':'')+'"></i></button>'});
  else B.events.forEach(function(e){h+='<button class="ev'+(e.quiet?' mute':'')+'" data-id="'+esc(e.id)+'" data-t="'+e.t+'" style="left:'+pc(e.t)+'" title="'+esc(e.name)+'" aria-label="'+esc(e.name)+'">'+esc(e.name)+'</button>'});
  tl.insertAdjacentHTML('afterbegin',h);
  tl.addEventListener('click',function(ev){var b=ev.target.closest('.ev,.cblb');if(b){clk.setPlaying(false);clk.setTime(+b.dataset.t)}});
})();
function on(id,fn){var e=$(id);if(e)e.addEventListener('click',fn)}
bases.forEach(function(b){if(!b.of)on('b-'+b.id,function(){if(base.of===b.id){var p=sheetToGround(base,mv.map.getCenter());setBase(b,false,function(){if(p)mv.map.jumpTo({center:p,zoom:mv.zoomFor(0.2)})})}else setBase(b)})});
(P.views||[]).forEach(function(v){on('v-'+v.preset,function(){setPreset(v.preset)})});
on('bFollow',function(){setFollow(!follow)});
document.addEventListener('keydown',function(e){var tg=(e.target&&e.target.tagName)||''; if(tg==='INPUT'||tg==='TEXTAREA'||e.metaKey||e.ctrlKey||e.altKey) return;
  var d={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key];
  if(d&&e.shiftKey){setFollow(false);setPreset(null);mv.map.panBy([d[0]*120,d[1]*120],{duration:160});e.preventDefault();e.stopPropagation();return}   // shift + arrows move the map; plain arrows move time
  if(e.key==='+'||e.key==='='){zoomStep(1.45);e.preventDefault()} else if(e.key==='-'||e.key==='_'){zoomStep(1/1.45);e.preventDefault()}},true);
/* the three menus over the map: one open at a time, each under its own button */
var POPS=[['bType','pType'],['bLayers','layers'],['bBattle','pBattle']].filter(function(x){return $(x[0])&&$(x[1])});
function openPop(id,v){POPS.forEach(function(x){var on=x[1]===id&&v,p=$(x[1]);p.hidden=!on;$(x[0]).setAttribute('aria-expanded',on?'true':'false');
  if(on){if(x[1]==='pType')aheadMenu();var bt=$(x[0]),wl=wrap.getBoundingClientRect().left,l=bt.getBoundingClientRect().left-wl;p.style.left=Math.max(10,Math.min(l,wrap.clientWidth-p.offsetWidth-10))+'px'}})}
function openLayers(v){openPop('layers',v)}
POPS.forEach(function(x){on(x[0],function(){openPop(x[1],$(x[1]).hidden)})});
document.addEventListener('pointerdown',function(e){POPS.forEach(function(x){if(!$(x[1]).hidden&&!e.target.closest('#'+x[1])&&!e.target.closest('#'+x[0]))openPop(x[1],false)})});
document.addEventListener('keydown',function(e){if(e.key!=='Escape')return;POPS.forEach(function(x){if(!$(x[1]).hidden){openPop(x[1],false);$(x[0]).focus();e.stopPropagation()}})},true);
/* a choice of map closes its menu */
bases.forEach(function(b){var e=$('b-'+b.id);if(e)e.addEventListener('click',function(){openPop('pType',false)})});
(P.views||[]).forEach(function(v){var e=$('v-'+v.preset);if(e)e.addEventListener('click',function(){openPop('pType',false)})});
function onCheck(id,fn){var e=$(id);if(e)e.addEventListener('change',function(){fn(e.checked)})}
onCheck('cPres',setPres); onCheck('cUnits',setUnits); onCheck('cNames',setNames); onCheck('cFold',setFold); onCheck('cNarr',setNarr); onCheck('cForm',setFormations); onCheck('cTrail',setTrails); onCheck('cArrow',setArrows); onCheck('cMute',setMute); onCheck('cHill',setHill);
onCheck('cEvh',setEvh); onCheck('cClash',function(v){ocOn=v;mv.kick()}); onCheck('cCtl',function(v){octlOn=v;mv.kick()}); onCheck('cKey',function(v){setOKey(v);if(!KEYS)remember('key',v)});   // N-1: a standard key is remembered for the visit only
if(KEYS&&$('orkey'))$('orkey').addEventListener('toggle',function(e){var d=e.target;if(d&&d.dataset&&d.dataset.g){KEY_OPEN[d.dataset.g]=d.open;camSpanC={};mv.kick()}},true);   // N-1: a group opened or shut; the camera's clear-of-boxes views are worked out again
if(ORI||BKEY){setOKey(okeyOn);on('okb',function(){setOKey(!okeyOn);if(!KEYS)remember('key',okeyOn)})} onCheck('cPlaces',function(v){placeNames=v;mv.kick()}); onCheck('cAlt',function(v){altOn=v;remember('alt',v);mv.kick()});
if(NMS)['ancient','modern','both'].forEach(function(k){on('pn-'+k,function(){nmMode=k;['ancient','modern','both'].forEach(function(j){press('pn-'+j,j===k)});try{localStorage.setItem('wm.'+B.id+'.pnames',k)}catch(_){ }mv.kick()})}); onCheck('cLines',function(v){lineNames=v;mv.kick()});
on('sy-standard',function(){setSymbols('standard')}); on('sy-period',function(){setSymbols('period')});
on('fr-none',function(){setSeenFrom('')}); raw.sides.forEach(function(sd){on('fr-'+sd.code,function(){setSeenFrom(sd.code)})});
var opr=$('opac'); if(opr) opr.addEventListener('input',function(){setOpacity(+opr.value/100)});
on('zin',function(){zoomStep(1.45)}); on('zout',function(){zoomStep(1/1.45)});
on('z11',function(){var sb=sheetOf(base);
  if(sb){var c=mv.map.getCenter(),xy=groundToSheet(sb,[c.lng,c.lat]);setFollow(false);setPreset(null);setBase(sb,false,function(){if(xy)mv.map.jumpTo({center:ownLL(xy)});var m2=scanOf();if(m2)mv.zoomBy(1/scanScale(m2))});return}
  var m=scanOf();if(!m)return;setFollow(false);setPreset(null);mv.zoomBy(1/scanScale(m))});
/* A fitted map that is stretched to lie on the ground can have its engraving shown as printed (a base with `of` naming the fitted one):
   1:1 opens it at full detail where the reader is looking, and its own button brings the fitted map back. A table laid over the ground
   (lookup) gives the engraving's pixel for each place; units carry their own positions on it. */
function sheetOf(b){return bases.filter(function(x){return x.of===b.id})[0]||null}
function groundToSheet(sb,ll){var L=sb.m.raw.lookup;if(!L)return null;var e=L.ext,n=L.n,fx=(ll[0]-e[0])/(e[2]-e[0])*(n[0]-1),fy=(e[3]-ll[1])/(e[3]-e[1])*(n[1]-1);
  if(fx<0||fy<0||fx>n[0]-1||fy>n[1]-1)return null;var i=Math.min(n[0]-2,Math.floor(fx)),j=Math.min(n[1]-2,Math.floor(fy)),u=fx-i,v=fy-j,P=function(a,b){return L.xy[b*n[0]+a]};
  var a=P(i,j),b=P(i+1,j),c=P(i,j+1),d=P(i+1,j+1);return [0,1].map(function(k){return a[k]*(1-u)*(1-v)+b[k]*u*(1-v)+c[k]*(1-u)*v+d[k]*u*v})}
function sheetToGround(sb,c){var L=sb.m.raw.lookup;if(!L)return null;var x=c.lng/SKK,y=-c.lat/SKK,best=1e18,bi=0;L.xy.forEach(function(p,i){var d=(p[0]-x)*(p[0]-x)+(p[1]-y)*(p[1]-y);if(d<best){best=d;bi=i}});
  var e=L.ext,n=L.n,i=bi%n[0],j=Math.floor(bi/n[0]);return [e[0]+(e[2]-e[0])*i/(n[0]-1),e[3]-(e[3]-e[1])*j/(n[1]-1)]}
on('zfit',function(){setFollow(false);setPreset(null);mv.jump(mv.cameraFor(base.own?WORLDS[worldOf(base)].ext:EXT,{t:48,b:22,l:14,r:14}))});
(function(){var app=document.querySelector('.app'),b=$('zfull'); if(!b) return;   // full screen is not offered where the browser does not allow it (inside some embedded views)
  if(!document.fullscreenEnabled||!app.requestFullscreen){b.hidden=true;return}
  b.addEventListener('click',function(){if(document.fullscreenElement)document.exitFullscreen();else app.requestFullscreen()})})();
on('binfo',function(){closeSummary();sel=null;rcSel=null;var gi=gateShown();info=(opts&&opts.shown())||!info||!!(gi&&infoGate!==gi.id);infoGate=info&&gi?gi.id:null;panelKey='';if(info){sheet.open();pane.show();aheadOther()}mv.kick()});
/* phones: the text sheet under the map. It starts as a strip; a tap on the handle opens it to about half the screen and closes it
   again, and dragging the handle sets any height in between. Dragged right down, or with the map's hide-text button, it goes away
   and only the handle is left; a tap or a drag on the handle brings it back. Tapping a unit opens it so the unit's details can be read. */
var sheet=(function(){var st=document.querySelector('.stage'),bar=$('sheetbar'),MIN=72,DEF=96,GONE=44,h=DEF,drag=null;
  function phone(){return getComputedStyle(bar).display!=='none'}
  function hidden(){return st.classList.contains('nopane')}
  function maxH(){return Math.round(st.getBoundingClientRect().height*0.72)}
  function set(v,anim,free){h=Math.max(free?0:MIN,Math.min(maxH(),v));st.classList.toggle('sheet-anim',!!anim);st.style.setProperty('--sheet-h',h+'px');$('grab').setAttribute('aria-expanded',!hidden()&&h>DEF+20?'true':'false')}
  function open(){if(phone()&&h<DEF+40)set(st.getBoundingClientRect().height*0.5,true)}
  function toggle(){if(hidden()){set(DEF,false);pane.show();return}if(h>DEF+20)set(DEF,true);else open()}
  bar.addEventListener('pointerdown',function(e){if(!phone())return;drag={y:e.clientY,h:hidden()?0:h,moved:false};bar.setPointerCapture(e.pointerId);e.preventDefault()});
  bar.addEventListener('pointermove',function(e){if(!drag)return;var dy=drag.y-e.clientY;if(Math.abs(dy)>4)drag.moved=true;if(!drag.moved)return;
    set(drag.h+dy,false,true);if(hidden()&&h>0)pane.show(true)});
  bar.addEventListener('pointerup',function(){if(!drag)return;var m=drag.moved;drag=null;if(!m)toggle();else if(h<GONE){set(DEF,false);pane.hide()}else if(h<MIN)set(MIN,true)});
  bar.addEventListener('pointercancel',function(){drag=null;if(h<MIN&&!hidden())set(MIN,true)});
  $('grab').addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();toggle()}});
  return {open:open,phone:phone,at:function(){return h},to:function(v){set(v,true)},sync:function(){$('grab').setAttribute('aria-label',hidden()?'Show the text':'Show more of the text')}}})();
/* the text pane beside the map (under it on a phone) folds away and comes back; choosing a unit or the i panel brings it back */
var pane=(function(){var st=document.querySelector('.stage'),b=$('bpane');
  function set(hide,keep){if(opts)opts.close();st.classList.remove('sheet-anim');st.classList.toggle('nopane',hide);b.setAttribute('aria-pressed',hide?'true':'false');var t=hide?'Show the text':'Hide the text';b.setAttribute('aria-label',t);b.title=t;if(keep)remember('pane',!hide);sheet.sync();mv.kick()}   // only the button's own choice is kept (19 Dec 2026): opening the text for a unit or a summary does not make it the default
  b.addEventListener('click',function(){set(!st.classList.contains('nopane'),true)});
  /* every view opens with the text hidden, all map (Morgan, 19 Dec 2026); it is shown only if the reader chose to show it with the button */
  var keepOpen=false;try{keepOpen=localStorage.getItem('wm.'+B.id+'.pane')==='1'}catch(e){}
  if(!keepOpen)set(true)
  return {show:function(){if(opts)opts.close();if(st.classList.contains('nopane'))set(false)},hide:function(){if(!st.classList.contains('nopane'))set(true)},hidden:function(){return st.classList.contains('nopane')}}})();
/* Options (Fix 17): the button opens the pane on the options, whatever it showed, and the text waits underneath. "Back to the text", the button again
   or Escape closes them; the button and Escape also put the pane back as it was (folded away, or a strip on a phone). Whatever opens the pane on
   something to read (a unit, the i button, a gate, a summary) closes them, since the pane shows one thing at a time. */
if(OPT)opts=(function(){var b=$('bopt'),a=$('optpane'),was=null;
  function show(v){panel.hidden=v;a.hidden=!v;b.setAttribute('aria-expanded',v?'true':'false')}
  function close(){if(!a.hidden)show(false)}
  function open(){was={hid:pane.hidden(),h:sheet.at()};if($('pType'))aheadMenu();pane.show();show(true);sheet.open();a.scrollTop=0;a.focus({preventScroll:true});mv.kick()}
  function back(all){if(a.hidden)return;close();if(all&&was.hid)pane.hide();else if(all&&sheet.phone())sheet.to(was.h);b.focus({preventScroll:true});mv.kick()}
  b.addEventListener('click',function(){if(a.hidden)open();else back(true)});
  $('optback').addEventListener('click',function(){back(false)});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!a.hidden){back(true);e.stopPropagation()}},true);
  return {open:open,close:close,shown:function(){return !a.hidden}}})();
/* the edge between the map and the text pane beside it: drag it to make the text wider or narrower; double-click, or Home, puts it
   back to the usual width. The width chosen is kept for every battle on this browser. */
(function(){var st=document.querySelector('.stage'),s=$('split'),KEY='wm.panew',w=null,drag=null,raf=0;
  function lim(v){var W=st.getBoundingClientRect().width;return Math.round(Math.max(240,Math.min(W*0.7,W-320,v)))}
  function now(){return Math.round((panel.hidden?$('optpane'):panel).getBoundingClientRect().width)}
  function apply(){raf=0;if(w==null)st.style.removeProperty('--pane-w');else st.style.setProperty('--pane-w',lim(w)+'px');s.setAttribute('aria-valuenow',now())}
  function set(v,save){w=v==null?null:lim(v);if(!raf)raf=requestAnimationFrame(apply);
    if(save)try{if(w==null)localStorage.removeItem(KEY);else localStorage.setItem(KEY,String(w))}catch(e){}}
  s.addEventListener('pointerdown',function(e){if(e.button)return;drag={x:e.clientX,w:now()};s.setPointerCapture(e.pointerId);st.classList.add('resizing');e.preventDefault()});
  s.addEventListener('pointermove',function(e){if(drag)set(drag.w+(drag.x-e.clientX))});
  function end(){if(!drag)return;drag=null;st.classList.remove('resizing');set(w,true)}
  s.addEventListener('pointerup',end);s.addEventListener('pointercancel',end);
  s.addEventListener('dblclick',function(){set(null,true)});
  s.addEventListener('keydown',function(e){var k=e.key;if(k==='ArrowLeft'||k==='ArrowRight'){e.preventDefault();set(now()+(k==='ArrowLeft'?40:-40),true)}else if(k==='Home'){e.preventDefault();set(null,true)}});
  s.setAttribute('aria-valuemin','240');
  window.addEventListener('resize',function(){if(w!=null&&!raf)raf=requestAnimationFrame(apply)});   // the wish is kept; it is fitted to the window as it now is
  try{var v=+localStorage.getItem(KEY);if(v>0){w=v;apply();requestAnimationFrame(function(){mv.map.resize()})}}catch(e){}})();   // MapLibre does not notice a change made before its first look at the page
/* phones: while playing, a tap on the map brings the hidden buttons back for a few seconds */
(function(){var tmo=0;wrap.addEventListener('touchstart',function(){if(!document.documentElement.classList.contains('wm-playing'))return;wrap.classList.add('peek');clearTimeout(tmo);tmo=setTimeout(function(){wrap.classList.remove('peek')},4000)},{passive:true})})();
// back and forward one step; [ and ] jump between key events
on('restart',restart);   // start over: the first moment, the opening map and view, no unit picked
function restart(){closeSummary();orSel=null;if(ORI){oHalt=null;$('cont').hidden=true;oRev=null;oStopKind=null;if(O_RV)O_RV.halted=false}$('ask').hidden=true;clk.setPlaying(false);select(null);setPreset(null);fpause=0;followK=1;glide=0;calmReset();skipAcc=0;brk={};mrg={};lastW=null;holdUntil=0;
  if(P.follow||CAM){follow=true;press('bFollow',true)} landing=true;camAt=null;panelKey='';clk.setTime(T0);if(KS)kbReset();setBase(startBase(),false,function(){mv.jump(home());mv.kick()})}
on('evprev',function(){clk.setPlaying(false);clk.setTime(stepBy(-1,t))}); on('evnext',function(){clk.setPlaying(false);clk.setTime(stepBy(1,t))}); on('step',function(){setStep(stepI+1)});
WM.panelClicks(panel,select);
panel.addEventListener('click',function(e){var b=e.target.closest('[data-ev]');if(!b)return;var ev=B.events.filter(function(x){return x.id===b.getAttribute('data-ev')})[0];if(ev){clk.setPlaying(false);if(b.hasAttribute('data-evu')){sel=null;panelKey=''}clk.setTime(ev.t);frameEvent(ev)}});
panel.addEventListener('click',function(e){var b=e.target.closest('[data-lnk]');if(b)openLink(b.getAttribute('data-lnk'))});
if(ORI) panel.addEventListener('click',function(e){var b=e.target.closest('[data-orev]');if(b){oPick(b.getAttribute('data-orev'));return}   // an orientation: an event frames its clash; a year goes to its start; a date in a place's record goes there
  b=e.target.closest('[data-ory]');if(b){clk.setPlaying(false);orSel=null;panelKey='';clk.setTime(Math.max(T0,B.time(b.getAttribute('data-ory')+'-01-01')));return}
  b=e.target.closest('[data-ort]');if(b){clk.setPlaying(false);clk.setTime(+b.getAttribute('data-ort'))}});
panel.addEventListener('toggle',function(e){if(e.target.classList&&e.target.classList.contains('cbls'))lnkOpen=e.target.open},true);
panel.addEventListener('click',function(e){var b=e.target.closest('[data-base]');if(!b)return;setBase(b.getAttribute('data-base'));info=true;rcSel=null;panelKey='';mv.kick()});   // a map offered in the map details
panel.addEventListener('toggle',function(e){if(!e.target.classList)return;
  if(e.target.classList.contains('nowd')){nowOpen=e.target.open;return}
  if(e.target.classList.contains('onmap')){grpOpen[e.target.getAttribute('data-g')]=e.target.open;return}
  /* the Now text changes only when the reader opens or closes it, except that folding the unit details away opens it again */
  if(e.target.classList.contains('umd')){umdOpen=e.target.open;if(!umdOpen&&!nowOpen){var nd=panel.querySelector('details.nowd');nowOpen=true;if(nd)nd.open=true}return}
  if(e.target.classList.contains('sums'))sumsOpen=e.target.open;else if(e.target.classList.contains('evs'))evOpen=e.target.open},true);
panel.addEventListener('click',function(e){var b=e.target.closest('[data-day]');if(b){jumpToDay(+b.getAttribute('data-day'),'day');return} if(e.target.closest('#sumgo'))goOn()});
function goOn(){closeSummary();if(ORI&&oHalt!=null){oHalt=null;$('cont').hidden=true;panelKey=''}glide=Date.now()+FOL.glide_ms;clk.setPlaying(true)}
on('cont',goOn);
['off','day','week'].forEach(function(k){on('pz-'+k,function(){setPause(k)})});
if(BXSW)['full','short','off'].forEach(function(k){on('bx-'+k,function(){setBoxes(k)})});
onCheck('cDayEnds',setDayEnds);
/* a long battle asks, the first time it is played, whether to stop at the end of each day */
function ask(){var a=$('ask'),n=Math.round(NDAYS+(byDay?1:0)),long=n>60;   // a campaign of months is not offered a stop every day: there would be hundreds
  $('askq').textContent=(long?'This campaign runs '+n+' days. Stop at the end of each week':'This battle runs '+n+' days. Stop at the end of each day')+' for a summary of what happened?';
  $('ask-day').hidden=long;a.hidden=false;$(long?'ask-week':'ask-day').focus()}
['day','week','off'].forEach(function(k){on('ask-'+k,function(){$('ask').hidden=true;setPause(k);glide=Date.now()+FOL.glide_ms;clk.setPlaying(true)})});

/* ---------- a chapter's gates, opening boxes and presenter mode (10 Dec 2026, the Greene preview) ----------
   Gates (BP-47): a stop at a moment (the page's end, or within it: Gate III on the 1781 page) where the pane shows the posture's scorecard
   (each side's objectives, their status, one line of why, its source), the verdict, the next phase's plans and the bridge, then Continue or
   Next. Opening boxes (BP-49; Morgan, 10 Dec: "the boxes should stay on the screen until 'next' is clicked"): large text boxes over most of
   the map when a page opens, set where they cover the fewest forces, places and clashes; Next (or Play) fades them over about a second and
   play begins; on a phone they are a stack of cards, one at a time. Presenter mode (BP-51; off by default): the clock holds at every event,
   phase, leg, stop, gate and the end until the presenter goes on (Space, Right, Page Down: what a classroom clicker sends); Left and Page Up
   go back to the hold before. Timed stops (a leg's bubbles, a box held for reading) wait too. Nothing here runs on a page without gates,
   opening boxes or a presenter setting. */
function chStopAt(orig){if(!GATES.length&&!PRS)return orig;return function(a,b){var s=orig?orig(a,b):null,best=s;
  GATES.forEach(function(G){if(G.t<T1-1e-6&&G.t>a+1e-6&&G.t<=b+1e-9&&(best==null||G.t<best))best=G.t});
  if(prOn&&!KS){var p=prNext(a);if(p!=null&&p<=b+1e-9&&(best==null||p<best-1e-9))best=p}
  if(best!==s){chStopKind=best;if(ORI)oStopKind=null}else chStopKind=null;return best}}
function chOnStop(orig){if(!GATES.length&&!PRS)return orig;return function(b){if(chStopKind!=null&&Math.abs(b-chStopKind)<1e-9){chStopKind=null;var G=gateAt(b);
    if(G){gateHeld=G;if(sheet)sheet.open();if(pane)pane.show()}panelKey='';mv.kick();return}orig(b)}}
function gateAt(v){for(var i=0;i<GATES.length;i++)if(Math.abs(GATES[i].t-v)<1e-6)return GATES[i];return null}
function gateEnd(){return GATES.filter(function(G){return G.t>=T1-1e-6})[0]||null}
function gateShown(){if(vwOn)return vwGateNow();if(!GATES.length||landing||opbOn)return null;var pl=clk&&clk.playing;if(gateHeld&&Math.abs(t-gateHeld.t)<1e-6&&!pl)return gateHeld;
  var e=gateEnd();if(e&&t>=T1-1e-6&&!pl&&(!ORI||oHalt==null))return e;return null}
function chSrc(ids){ids=ids||[];if(!ids.length||smallScreen())return '';var S=(CH&&CH.chapter&&CH.chapter.sources)||{};
  return '<span class="chsrc">'+ids.map(function(id){var s=S[id]||B.sources[id];return esc(s?((s.author?String(s.author).split(',')[0]+', ':'')+(s.short||s.title||id)+(s.page?' '+s.page:'')):id)}).join('; ')+'</span>'}
var GSTAT={'not yet tested':'nyt','on track':'ok','at risk':'risk','met':'met','failed':'fail'};
function gateHtml(G){var g=G.g,end=G.t>=T1-1e-6,h='<div class="eyebrow">'+esc(g.eyebrow||'Gate')+'</div><h2 class="sumh">'+esc(g.title||'Is the plan working?')+'</h2>';
  if(g.text)h+='<p class="sumtx">'+esc(g.text)+'</p>';
  var rows=g.scorecard||[];if(rows.length){h+='<div class="chscw"><table class="chsc"><thead><tr><th>Side</th><th>Objective</th><th>Status</th><th>Why</th></tr></thead><tbody>';
    rows.forEach(function(r){var sd=SIDES[r.side]||{},col=sd.colour?'var(--m-'+String(sd.colour).toLowerCase()+')':'inherit';
      h+='<tr><td class="chsd" style="color:'+col+'">'+esc(r.side_name||sd.short||r.side||'')+'</td><td>'+esc(r.objective||'')+'</td><td><span class="chst '+(GSTAT[r.status]||'nyt')+'">'+esc(r.status||'')+'</span></td><td>'+esc(r.why||'')+' '+chSrc(r.sources)+'</td></tr>'});h+='</tbody></table></div>'}
  if(g.verdict)h+='<div class="chv"><b>'+esc(g.verdict)+'</b>'+(g.verdict_why?' '+esc(g.verdict_why):'')+' '+chSrc(g.verdict_sources)+'</div>';
  if((g.plans||[]).length){h+='<h3>'+esc(g.plans_title||'What each side intends next')+'</h3>';g.plans.forEach(function(p){var sd=SIDES[p.side]||{};
    h+='<p class="sumtx"><b>'+esc(p.side_name||sd.short||p.side||'')+':</b> '+esc(p.text||'')+' '+chSrc(p.sources)+'</p>'})}
  if(g.bridge)h+='<p class="sumtx bridge"><b>What came next:</b> '+esc(g.bridge)+'</p>';
  LINKS.forEach(function(x){if(x.full&&linkNow(x))h+='<div class="cbl"><span class="eyebrow">The full battle</span><button data-lnk="'+esc(x.id)+'">'+esc(x.name)+' <span class="cbg">Open the full battle &#8599;</span></button></div>'});
  if(!end)h+='<p style="margin-top:14px"><button class="lnk" id="gatego">&#9654; Continue</button></p>';
  else if(NXT)h+='<div class="cbl on"><span class="eyebrow">Next in this chapter</span><button data-lnk="'+esc(NXT.id)+'">'+esc(NXT.name)+' <span class="cbg">Open it &rarr;</span></button></div>';
  return h}
function gateGo(){if(vwOn){vwNext();return}if(!gateHeld)return;gateHeld=null;panelKey='';clk.setPlaying(true)}
panel.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('#gatego'))gateGo();var ob=e.target.closest&&e.target.closest('[data-opb]');if(ob){opbI=+ob.getAttribute('data-opb')||0;opbShow(true)}});
/* presenter mode: where it holds, going on and going back */
function prPts(){if(PRP)return PRP;if(KS)return (PRP=KS.lines.map(function(x){return x.m}));   // Fix 14: Right and Left step between the key events; nothing stops the clock there
  var s={},add=function(v){if(isFinite(v)&&v>T0+1e-6&&v<T1-1e-6)s[v.toFixed(6)]=v};
  B.events.forEach(function(e){add(e.t)});if(PHS)PHS.forEach(function(p){add(p.t0)});LEGS.forEach(function(l){add(Math.min(l.t1,T1))});GATES.forEach(function(G){add(G.t)});
  if(PZ_OK)dayEnds().forEach(add);
  PRP=Object.keys(s).map(function(k){return s[k]}).sort(function(a,b){return a-b});return PRP}
function prNext(a){var p=prPts();for(var i=0;i<p.length;i++)if(p[i]>a+1e-6)return p[i];return null}
function prPrev(a){var p=prPts(),r=T0;for(var i=0;i<p.length;i++)if(p[i]<a-1e-3)r=p[i];return r}
function prFreeze(){if(!clk)return;var nw=Date.now(),boxHold=LC&&LC_MOM.some(function(m){return m.on&&m.hold&&!m.off});
  if(!prHeld&&clk.playing&&nw<holdUntil&&((ORI&&oRev)||boxHold)){prHeld=true;prTick=nw}
  if(prHeld){var dt=nw-prTick;prTick=nw;if(!clk.playing){prHeld=false;return}holdUntil=Math.max(holdUntil,nw+400);if(oRev)oRev.at+=dt;if(LC)LC_MOM.forEach(function(m){if(m.on&&!m.off)m.on+=dt})}}
function prAdvance(){if(vwOn){vwNext();return}if(opbOn){opbNext();return}if(KS&&kbGo())return;
  var G=gateShown();if(G){if(G.t>=T1-1e-6){if(NXT)openLink(NXT.id);return}gateGo();return}
  if(prHeld){prHeld=false;holdUntil=Date.now();mv.kick();return}
  if(t>=T1-1e-6&&!(clk&&clk.playing)){if(NXT)openLink(NXT.id);return}
  if(ORI&&oHalt!=null){goOn();return}if(sumAt!=null){goOn();return}
  if(clk.playing){var n=prNext(t);if(n!=null){clk.setPlaying(false);clk.setTime(n)}else{clk.setPlaying(false);clk.setTime(T1)}return}
  landing=false;clk.setPlaying(true)}
function prBack(){if(vwOn){vwBack();return}if(KS&&t<=KS.lines[0].m+1e-6){restart();return}if(opbOn){if(opbI>0){opbI--;opbRender()}return}gateHeld=null;prHeld=false;closeSummary();if(ORI&&oHalt!=null){oHalt=null;$('cont').hidden=true}
  clk.setPlaying(false);clk.setTime(prPrev(t));panelKey='';mv.kick()}
function setPres(v){if(!PRS)return;prOn=!!v;tick('cPres',prOn);prHeld=false;wrap.classList.toggle('pres',prOn);if(opbOn)opbRender();prPaint()}
function prWhat(){if(vwOn)return vwGateNow()?'the gate':vwWord(vwCur()).toLowerCase()+' '+chsNo(vwCur());if(opbOn)return 'the opening boxes';if(KS&&kbOpening())return 'the opening';var G=gateShown();if(G)return esc(G.g.eyebrow||'the gate');if(prHeld)return 'a stop';if(t>=T1-1e-6)return 'the end: Next';
  var ev=B.events.filter(function(e){return Math.abs(e.t-t)<1e-6})[0];return ev?esc(ev.name||ev.text||'an event'):(clk&&clk.playing?'playing':'paused')}
function prPaint(){var p=$('prpill');if(!prOn){if(p)p.hidden=true;return}
  if(!p){p=document.createElement('div');p.id='prpill';p.className='prpill';p.innerHTML='<button class="prb" id="prback" aria-label="Back to the hold before">&#9664;</button><span class="prdot"></span><span id="prtx"></span><button class="prb" id="prgo" aria-label="Go on">&#9654;</button>';wrap.appendChild(p);
    $('prback').addEventListener('click',prBack);$('prgo').addEventListener('click',prAdvance)}
  p.hidden=false;var tx='Presenter &middot; '+(clk&&clk.playing&&!prHeld?'playing':'holding at <b>'+prWhat()+'</b>');if(KS&&kbOpening()&&KS.phase!=='zoom')tx='Presenter &middot; holding at <b>the opening</b>';if($('prtx').innerHTML!==tx)$('prtx').innerHTML=tx;
  if(OPT){var bx=$('vwbox'),cd=$('vwcard'),W=wrap.clientWidth,l=bx&&!bx.hidden?bx.offsetLeft+bx.offsetWidth:0,r=W-60,m=Math.max(W/2,Math.min(l+p.offsetWidth/2+8,r-p.offsetWidth/2)),x=Math.round(m)+'px',y=(cd&&!cd.hidden?cd.offsetTop+cd.offsetHeight+6:12)+'px';   // Fix 17: the box and the card now reach the top, so the bar stands beside the one and under the other
    if(l&&p.style.left!==x)p.style.left=x;if(p.style.top!==y)p.style.top=y}}
if(PRS){window.addEventListener('keydown',function(e){if(!prOn)return;var tg=(e.target&&e.target.tagName)||'';if(tg==='INPUT'||tg==='TEXTAREA'||tg==='SELECT'||e.metaKey||e.ctrlKey||e.altKey)return;var k=e.key;
    if(k===' '||k==='ArrowRight'||k==='PageDown'){prAdvance();e.preventDefault();e.stopPropagation()}else if(k==='ArrowLeft'||k==='PageUp'){prBack();e.preventDefault();e.stopPropagation()}},true);
  setInterval(prPaint,250)}
/* opening boxes */
function opbPhone(){return wrap.clientWidth<560}
function opbBoxHtml(x,i){var lines=String(x.text||'').split(/\n+/),h='<h2>'+esc(x.title||'')+'</h2>',inL=false;
  lines.forEach(function(l){l=l.trim();if(!l)return;if(/^[-•] /.test(l)){if(!inL){h+='<ul>';inL=true}h+='<li>'+esc(l.replace(/^[-•] /,''))+'</li>'}else{if(inL){h+='</ul>';inL=false}h+='<p>'+esc(l)+'</p>'}});if(inL)h+='</ul>';
  var src=x.sources||x.source_ids||[];if(src.length&&!smallScreen())h+='<div class="opbs">'+chSrc(src)+'</div>';return h}
function opbRender(){var L=$('opb');if(!L)return;var ph=opbPhone(),n=OPB.length,one=ph||prOn,h='';
  OPB.forEach(function(x,i){if(one&&(ph?i!==opbI:i>opbI))return;h+='<section class="opbx" data-i="'+i+'">'+(ph?'<div class="opbc">'+(i+1)+' of '+n+(i<n-1?' &middot; swipe for the next':'')+'</div>':'')+opbBoxHtml(x,i)+'</section>'});
  var last=!one||opbI>=n-1;h+='<button class="opbn" id="opbn">'+(last?'Next: to the map &rarr;':'Next box &rarr;')+'</button>';
  if(ph){h+='<div class="opbd">'+OPB.map(function(x,i){return '<span class="'+(i===opbI?'on':'')+'"></span>'}).join('')+'</div>'}
  L.className='opb'+(ph?' phone':'');L.innerHTML=h;$('opbn').addEventListener('click',opbNext);if(!ph)opbPlace()}
var OPB_LAY={1:[[[.04,.05,.5,.8]],[[.46,.05,.5,.8]]],
  2:[[[.03,.04,.46,.85],[.52,.04,.45,.85]],[[.03,.04,.94,.42],[.03,.52,.94,.42]]],
  3:[[[.03,.04,.44,.58],[.56,.14,.41,.38],[.56,.56,.41,.38]],[[.53,.04,.44,.58],[.03,.14,.41,.38],[.03,.56,.41,.38]],
     [[.03,.04,.94,.32],[.03,.42,.45,.5],[.52,.42,.45,.5]],[[.03,.04,.45,.5],[.52,.04,.45,.5],[.03,.62,.94,.32]],
     [[.03,.42,.44,.54],[.56,.04,.41,.38],[.56,.46,.41,.38]],[[.53,.42,.44,.54],[.03,.04,.41,.38],[.03,.46,.41,.38]]]};
function opbObstacles(){var o=[],wr=wrap.getBoundingClientRect(),pd=4;(mv.hits||[]).forEach(function(q){if(q.r){var u=!/^[CP]:/.test(q.id);o.push({r:[q.r[0]-pd,q.r[1]-pd,q.r[2]+pd,q.r[3]+pd],w:u?8:2,unit:u,id:q.id})}
    else if(q.pts)for(var i=0;i<q.pts.length;i+=3){var p=q.pts[i];o.push({r:[p[0]-2,p[1]-2,p[0]+2,p[1]+2],w:0.3,id:q.id})}});
  [].slice.call(document.querySelectorAll('button,select,.orkey,#when,.scale,#prpill')).filter(function(el){return !el.closest('#opb')&&!el.closest('#panel')&&!el.closest('.tlbar')&&el.offsetParent!==null}).forEach(function(el){var r=el.getBoundingClientRect();
    if(r.width&&r.height&&r.right>wr.left&&r.left<wr.right&&r.bottom>wr.top&&r.top<wr.bottom)o.push({r:[r.left-wr.left-pd,r.top-wr.top-pd,r.right-wr.left+pd,r.bottom-wr.top+pd],w:5,id:'ui'})});
  optRow().forEach(function(r){o.push({r:[r[0]-pd,r[1]-pd,r[2]+pd,r[3]+pd],w:5,id:'ui'})});return o}
function opbRects(){var wr=wrap.getBoundingClientRect();return [].slice.call(document.querySelectorAll('#opb .opbx')).map(function(el){var r=el.getBoundingClientRect();return [r.left-wr.left,r.top-wr.top,r.right-wr.left,r.bottom-wr.top]})}
function rOver(a,b){return a[0]<b[2]&&b[0]<a[2]&&a[1]<b[3]&&b[1]<a[3]}
/* where the boxes go: each in turn, its width a share of the map's (three boxes: 42 per cent each, fewer: 46), at the place on a grid of
   candidates that covers the least: a unit counts most, then the map's own buttons and key, then a clash or a place, a line least; never
   another box. Ties go to the place nearer the top left, so the boxes read in order. */
function opbPlace(){var L=$('opb');if(!L||!opbOn||opbPhone())return;var W=wrap.clientWidth,H=wrap.clientHeight,bx=[].slice.call(L.querySelectorAll('.opbx')),n=bx.length,obs=opbObstacles(),m=12,
    /* Session 5b (11 Dec 2026): three boxes of real length did not fit side by side at 42 per cent of the map, and one lay under another. The
       placer now tries narrower, taller boxes in turn (42, 36, then 31 per cent of the map's width) and keeps the first try in which no box
       lies on another; if none is clear it keeps the try with the lowest score. One or two boxes are placed as before. */
    tries=n>=3?[[0.42,0.62],[0.36,0.74],[0.31,0.88]]:[[0.46,0.62]],bestT=null;
  tries.forEach(function(T){if(bestT&&bestT.tot<1000)return;var done=[],tot=0,bw=Math.round(Math.max(260,Math.min(680,W*T[0]))),pl=[];
    bx.forEach(function(el){el.style.width=bw+'px';el.style.maxHeight=Math.round(H*T[1])+'px';el.style.left='0px';el.style.top='0px'});
    bx.forEach(function(el){var bh=el.offsetHeight,best=null;
      for(var gy=0;gy<=24;gy++)for(var gx=0;gx<=24;gx++){var x=Math.round(m+(W-bw-2*m)*gx/24),y=Math.round(m+(H-bh-2*m)*gy/24),q=[x,y,x+bw,y+bh],sc=0;
        obs.forEach(function(o){if(rOver(q,o.r))sc+=o.w});done.forEach(function(d){if(rOver([q[0]-10,q[1]-10,q[2]+10,q[3]+10],d))sc+=1000});sc+=0.002*(y+x*0.6);
        if(best==null||sc<best.sc)best={sc:sc,x:x,y:y,q:q}}
      pl.push(best);done.push(best.q);tot+=best.sc});
    if(!bestT||tot<bestT.tot)bestT={tot:tot,bw:bw,mh:Math.round(H*T[1]),pl:pl}});
  bx.forEach(function(el,k){el.style.width=bestT.bw+'px';el.style.maxHeight=bestT.mh+'px';el.style.left=bestT.pl[k].x+'px';el.style.top=bestT.pl[k].y+'px'});
  L.setAttribute('data-score',bestT.tot.toFixed(1))}
function opbShow(again){if(!OPB.length)return;opbOn=true;if(!again)opbI=0;landing=false;if(clk){clk.setPlaying(false)}panelKey='';var L=$('opb');if(!L){L=document.createElement('div');L.id='opb';wrap.appendChild(L)}
  L.hidden=false;L.style.opacity=1;opbRender();mv.kick();[450,1500,3000].forEach(function(ms){setTimeout(opbPlace,ms)})}
function opbNext(){if(!opbOn)return;var one=opbPhone()||prOn;if(one&&opbI<OPB.length-1){opbI++;opbRender();return}opbDismiss()}
function opbDismiss(){if(!opbOn)return;opbOn=false;opbDone=true;var L=$('opb');if(L){L.style.opacity=0;setTimeout(function(){if(!opbOn)L.hidden=true},1000)}panelKey='';mv.kick();
  setTimeout(function(){if(!opbOn&&clk&&!clk.playing){landing=false;clk.setPlaying(true)}},1000)}
function opbPaneHtml(){if(!OPB.length||opbOn)return '';var h='<details class="evs opbp"><summary>The opening boxes ('+OPB.length+')</summary>';
  OPB.forEach(function(x,i){h+='<div class="opbpx">'+opbBoxHtml(x,i)+'</div>'});return h+'<p><button class="lnk" data-opb="0">Show them on the map again</button></p></details>'}
(function(){var x0=null;wrap.addEventListener('touchstart',function(e){if(opbOn&&opbPhone()&&e.touches.length===1)x0=e.touches[0].clientX},{passive:true});
  wrap.addEventListener('touchend',function(e){if(x0==null)return;var dx=e.changedTouches[0].clientX-x0;x0=null;if(!opbOn)return;if(dx<-40)opbNext();else if(dx>40&&opbI>0){opbI--;opbRender()}},{passive:true});
  if(OPB.length)window.addEventListener('resize',function(){if(opbOn){opbRender()}})})();
function chStart(){if(OPB.length&&(!/[#&]at=/.test(String(location.hash||''))||(CH&&CH.atSet)))opbShow();if(PRS&&P.presenter.on)setPres(true)}

/* ---------- a page in views (12 Dec 2026, the Greene lead-up; claude/greene-lead-up-session1-design.md in the Project) ----------
   Morgan, 12 Dec: "The reader will click 'next' to see each step in the slides." A battle file with `views` is shown as a short sequence:
   Next and Back on the bar step from one view to the next (and to the chapter's end gate, if it has one); each view has its own base map, a
   fixed camera reached by one slow ease on Next, its own stretch of time and one box on the left with its lines. A view plays its stretch
   once and then holds: it never ends by itself, and nothing moves the map inside it. A numbered line and the number on the map are one
   mark: when the clock reaches the line, its number comes on beside its clash, its force's stop, its move or its plan arrow, grows and
   shrinks once (the year reveal's timing, O_SC) while the clock waits, and then stays. Lines still to come are pale, the current one is
   lit. Sources are never in the box: they are in the pane, under the view's text. On a phone there is no box over the map: a one-line card
   names the view, and the list with its sources is in the pane below the map. Presenter mode holds once a view. Nothing here runs on a
   page whose battle file has no `views`. */
function vwCur(){return vwOn?VW[Math.min(vwI,VW.length-1)]:null}
function vwWord(v){return String((v&&v.raw.word)||'View')}   // word (Fix 11): what a step is called in the pane, the phone's card and presenter mode ("Leg" on the campaign)
function vwHead(v){return esc(v.title)+(v.raw.dates?', '+esc(v.raw.dates):'')}   // dates (Fix 11): the box's heading names the view's dates
function vwTrackOk(tr){var v=vwCur();return !v||!v.tracks||!!v.tracks[tr.id]}
function vwPlaceOk(p){var v=vwCur();return !v||!v.places||!!v.places[p.id]}
function vwFlagOk(p){var v=vwCur();return !!v&&(v.flags==='all'||!!(v.flags&&v.flags[p.id]))}
function vwClashOk(c){var v=vwCur();if(!v)return true;if(v.clashes)return !!v.clashes[c.id];return c.t>=v.t0-1e-6}
/* 13 Dec 2026 (Greene lead-up Fix 3): options a view may ask for in its stepper.N.* settings. Each is off unless the view's own settings turn it
   on, so no other page, and no other view, changes: still_at (its forces stand where they were on that day), no_trails, solid (no dashed
   route lines), fixed_routes (a numbered move drawn as a fixed line when its number comes on), clash_at (a clash drawn against a place's mark),
   clash_names, skip_names (base-map names left off), steady (one speed on screen, no waits). A numbered group line brings all its clashes on
   together at its `at` and they grow and shrink once with its number. */
function vwStill(tt,tr){var v=vwOn?vwCur():null;if(!v||!v.raw.still_at)return tt;var st=B.time(v.raw.still_at),m=tr&&v.move?v.move[tr.id]:null;return m?vwMoveT(v,m,st):st}
/* move_routes (Fix 7, 13 Dec 2026; Morgan, workbook row 3: "Show Cornwallis move to Winnsboro, then fade out the movement line."): in a view
   that stands still (still_at) and plays in beats, the force of each named route stands where it was when it set out on it until its number's
   beat, crosses to the route's end during the beat (the move takes the beat, eased), and stands there after it. Everyone else keeps still_at.
   With the route in fade_routes its line is drawn behind the force as it goes, then fades over fade_seconds once it has arrived (the beat is
   that much longer). On Back the view is shown at its end: the force at the route's end, and no line. */
function vwMoveT(v,m,st){return vwMoveF(v,m)<0?m.dep:st}   // before its beat the force stands where it set out (its last row's end); from its beat on, still_at (during the beat vwMoving places it)
function vwMoveF(v,m){var s=vwSt||{};if(s.mode==='complete'||s.phase==='end')return 2;var X=VN[m.x.key];if(!X||!X.born)return -1;return (Date.now()-X.born)/(1000*v.beat)}   // the move's progress: below 0 not yet, 0 to 1 moving, 1 to 1 + fade/beat fading
function vwMoveE(f){f=Math.max(0,Math.min(1,f));return f*f*(3-2*f)}   // eased: the share of the route covered
function vwMoveV(m){if(m.V)return m.V;var V=m.k.via;if(V&&V.length>1)return V;var ga=geo(m.ka,'g'),gb=geo(m.k,'g');return ga&&gb?[cen(ga),cen(gb)]:null}
/* the force on its move (audit of 13 Dec 2026: easing the clock let the day-by-day march rule hold him at Charlotte for half the beat and then
   cross in a fraction of a second): during its beat the force is drawn at the eased share of its route, so it moves the whole beat long */
function vwMoving(tr,st){var v=vwOn?vwCur():null,m=v&&v.move?v.move[tr.id]:null;if(!m)return st;var f=vwMoveF(v,m);if(!(f>=0&&f<1))return st;
  var V=vwMoveV(m);if(!V)return st;return {k:m.k,from:m.ka,g:[WM.along(V,vwMoveE(f)).p],kind:'moving'}}
function vwSkipName(l){var v=vwCur(),k=v&&v.raw.skip_names;return !!(k&&(k.indexOf(l.t)>=0||k.indexOf(l.t+'|'+(l.rc||''))>=0))}
function vwLabSide(id){var v=vwOn&&id?vwCur():null,k=v&&v.raw.label_side,s=k&&k[id];if(Array.isArray(s))s=s[0];return s?['right','left','below','above'].indexOf(s):-1}
function vwLabOff(id){var v=vwOn&&id?vwCur():null,k=v&&v.raw.label_side,s=k&&k[id];return Array.isArray(s)?[+s[1]||0,+s[2]||0]:[0,0]}   // label_side (15 Dec 2026, Fix 9): {"GL-CW": "left"}: the side of its symbol a force's name is drawn on in this view (the other sides follow only if it would run off the map); on no other page
function labTie(u,x,y){if(!u.labOff)return '';var l=u.lab,cx=Math.min(Math.max(x,l[0]),l[2]),cy=Math.min(Math.max(y,l[1]+1),l[1]+15),dx=cx-x,dy=cy-y,k=Math.max(Math.abs(dx)/15,Math.abs(dy)/12)||1,sx=x+dx/k,sy=y+dy/k;return '<line class="ltie" x1="'+f1(cx)+'" y1="'+f1(cy)+'" x2="'+f1(sx)+'" y2="'+f1(sy)+'" stroke="var(--u-ink)" stroke-width=".8"/>'}   // a thin tie from a label a view moved off its symbol (Fix 9)
/* name_small (23 Dec 2026, MD and DE; Morgan: "on small screens i dont see "DE" or "MD" for those states"): {"MD": {"at": [lon, lat], "lead":
   [[lon, lat, point lon, point lat], ...]}} gives one name its place on a small screen. A phone (under 768 px wide or under 600 px high) takes
   `lead`, the name at a clear spot with a thin line to its state, as name_leader; a wider screen under 1100 px takes `at`, as name_at. From 1100 px
   up name_at and name_leader rule as before. A name the setting does not list is drawn as before. */
function vwWide(){return (window.innerWidth||wrap.clientWidth)>=1100}
function vwSmall(l){var v=vwCur(),k=v&&v.raw.name_small;return (k&&k[l.t])||null}
function vwPhoneName(){return (window.innerWidth||wrap.clientWidth)<768||(window.innerHeight||wrap.clientHeight)<600}
function vwNameAt(l){var s=vwSmall(l),ph=s&&vwPhoneName();if(ph&&s.lead)return null;var v=vwCur(),k=v&&v.raw.name_at,a=vwWide()?k&&k[l.t]:s&&!ph&&s.at;return a&&a.length>1?a:null}   // 13 Dec 2026: the places were chosen at 1280 px and wider; narrower, the map's own crowding rule decides (the audit found names over forces on a phone)   // name_at: {"NORTH CAROLINA": [lon, lat]}
function vwLeader(l){var s=vwSmall(l),v=vwCur(),k=v&&v.raw.name_leader,a=s&&s.lead&&vwPhoneName()?s.lead:vwWide()&&k&&k[l.t];return a&&(a.length===4||Array.isArray(a[0]))?a:null}
/* name_leader as a list of places (14 Dec 2026, Fix 8b; Morgan: "Place South Carolnia on the left hand side ... with a line pointing into it", and
   "Left where it fits"): {"SOUTH CAROLINA": [[lon, lat, point lon, point lat], ...]}. The first place whose name and line are clear of the box, the
   map's buttons and cards, the forces, flags, clashes and numbers, the other names and the colony lines is used; if none is, the last. One place
   (four numbers) works as before. */
function vwLeadPick(l,list,L,z){if(!(list&&list.length&&Array.isArray(list[0])))return list;var ob=vwLeadObs(L),bp=vwLeadBorders(),i,c;
  for(i=0;i<list.length-1;i++){c=list[i];var q=S(B.fromLL([c[0],c[1]])),aw=l.t.length*(base.rc?12.8:8.2)/2,ar=[q[0]-aw-2,q[1]-11,q[0]+aw+2,q[1]+9],p=S(B.fromLL([c[2],c[3]]));
    if(ar[0]<4||ar[1]<4||ar[2]>z.w-4||ar[3]>z.h-4||p[0]<4||p[1]<4||p[0]>z.w-4||p[1]>z.h-4)continue;
    if(L.hit(ar)||ob.some(function(o){return rOver(ar,o)})||bp.some(function(b){return b[0]>ar[0]&&b[0]<ar[2]&&b[1]>ar[1]&&b[1]<ar[3]}))continue;
    var cx=(ar[0]+ar[2])/2,cy=(ar[1]+ar[3])/2,dx=p[0]-cx,dy=p[1]-cy,k=Math.min(dx?(ar[2]-ar[0])/2/Math.abs(dx):1e9,dy?(ar[3]-ar[1])/2/Math.abs(dy):1e9),a=[cx+dx*k,cy+dy*k],n=Math.max(2,Math.ceil(Math.hypot(p[0]-a[0],p[1]-a[1])/3)),bad=false;
    for(var j=1;j<n&&!bad;j++){var x=a[0]+(p[0]-a[0])*j/n,y=a[1]+(p[1]-a[1])*j/n,r=[x-1,y-1,x+1,y+1];bad=L.hit(r)||ob.some(function(o){return rOver(r,o)})}
    if(!bad)return c}
  return list[list.length-1]}
function vwLeadObs(L){var o=[],cr=mv.map.getContainer().getBoundingClientRect();   // the box and the map's own buttons and cards, and the names the loop has not placed yet (towns, places, and area names a view sets)
  wrap.querySelectorAll('#vwbox,.bl,.ctl,.credit,.split,.optb,.ffg.onmap').forEach(function(e){if(e.hidden)return;var b=e.getBoundingClientRect();if(b.width>2&&b.height>2)o.push([b.left-cr.left,b.top-cr.top,b.right-cr.left,b.bottom-cr.top])});
  B.labels.forEach(function(x){if(x.k!=='town'&&x.k!=='place'&&!(x.k==='area'&&vwNameAt(x)))return;if(x.k!=='area'&&(x.show||'current')!==(base.rc?'recon':'current'))return;var na=x.k==='area'?vwNameAt(x):null,q=S(na?B.fromLL(na):x.p);
    if(x.k==='area'){var aw=x.t.length*12.8/2;o.push([q[0]-aw,q[1]-9,q[0]+aw,q[1]+7])}else o.push([q[0]-3,q[1]-15,q[0]+8+x.t.length*5.9+4,q[1]+3])});
  return o}
var VWLB={k:'',p:[]};
function vwLeadBorders(){var m=mv.map,c=m.getCenter(),k=[c.lng.toFixed(4),c.lat.toFixed(4),m.getZoom().toFixed(3),base.id,t].join(),pts=[];if(VWLB.k===k)return VWLB.p;   // the colony lines on screen, as points every 3 px (kept until the camera, base or clock moves)
  m.getStyle().layers.forEach(function(ly){if(!/^rc-.*-boundu?$/.test(ly.id)||m.getLayoutProperty(ly.id,'visibility')!=='visible')return;
    m.queryRenderedFeatures({layers:[ly.id]}).forEach(function(f){var g=f.geometry,cs=g.type==='LineString'?[g.coordinates]:g.type==='MultiLineString'?g.coordinates:[];
      cs.forEach(function(cc){for(var i=1;i<cc.length;i++){var a=m.project(cc[i-1]),b=m.project(cc[i]),n=Math.max(1,Math.ceil(Math.hypot(b.x-a.x,b.y-a.y)/3));for(var j=0;j<=n;j++)pts.push([a.x+(b.x-a.x)*j/n,a.y+(b.y-a.y)*j/n])}})})});
  VWLB={k:k,p:pts};return pts}   // name_leader (Fix 7): {"SOUTH CAROLINA": [label lon, lat, point lon, lat]}; off under 1100 px, as name_at
function vwLeaderSvg(ar,p){var cx=(ar[0]+ar[2])/2,cy=(ar[1]+ar[3])/2,dx=p[0]-cx,dy=p[1]-cy,hw=(ar[2]-ar[0])/2+3,hh=(ar[3]-ar[1])/2+3,k=Math.min(dx?hw/Math.abs(dx):1e9,dy?hh/Math.abs(dy):1e9);if(k>=1)return '';
  var a=[cx+dx*k,cy+dy*k];
  return '<g class="vwlead" style="pointer-events:none"><path d="M'+f1(a[0])+' '+f1(a[1])+'L'+f1(p[0])+' '+f1(p[1])+'" fill="none" stroke="var(--rc-ink)" stroke-width="1" opacity=".85"/><circle cx="'+f1(p[0])+'" cy="'+f1(p[1])+'" r="2" fill="var(--rc-ink)" opacity=".85"/></g>'}   // the line from the edge of the name's box to the point, in the map's border ink
function vwGrpOf(c){var v=vwCur();return v&&v.grp?v.grp[c.id]||null:null}
function vwAtPlace(c){var v=vwCur(),id=v&&v.raw.clash_at&&v.raw.clash_at[c.id];if(!id)return null;for(var i=0;i<OPL.length;i++)if(OPL[i].id===id)return OPL[i];return null}
function vwNamed(c){var v=vwCur();return !!(v&&v.raw.clash_names&&v.raw.clash_names.indexOf(c.id)>=0)}
/* 13 Dec 2026 (Greene lead-up Fix 5; Morgan: "Cycle through 1 to 6 at 2 seconds each", "Fade out the red movement line", "At the end of the sequence slowly move
   the map so that Savannah is in view", "The map doesn't move east or west", "Don't start moving arrows or units until the map stops"). Four more view
   options, each off unless a view asks for it: beat_seconds (each numbered line its own beat of that many seconds, in place of the clock's pace: its
   number comes on, grows and shrinks once inside the beat, its box line lights, then the next; a picture's numbers too), fade_routes with fade_seconds
   (a fixed line held for its beat and faded over the last fade_seconds of it, so it is gone before the next number), end_fit with end_seconds (one slow
   eased move of the camera after the last beat, to that ground: the one exception to "nothing moves the map inside a view", asked for in View 2 only;
   Back shows the view at its own camera) and past_edge (the map may go past the edge of its period map, which otherwise stops the camera and the
   reader's drag there). In every view the forces, their plan arrows, the numbers and the fixed lines wait for the camera to stop. */
/* A force can have two plans (25 Dec 2026, D-492: Washington's two columns). Its line names one; the other, named by no line, comes on with it. */
function vwItBeat(x){var v=vwCur();if(!v||!v.beat)return 0;var l=null,m=null;v.lines.forEach(function(y){if(y.n!=null&&y.tie&&y.tie.kind==='intent'){if(y.tie.x===x)l=y;else if(!m&&y.tie.x.tr===x.tr)m=y}});l=l||m;return l?(vwShown(v,l)?1:-1):0}
function vwEasing(){var s=vwSt;return !!(s&&!s.gate&&s.phase==='ease')}
function vwShown(v,x){if(!v.beat)return x.m<=t+1e-6&&!(x.n!=null&&vwReading());var s=vwSt||{};return s.mode==='complete'||s.phase==='end'||!!VN[x.key]}
function vwWorld(v){var w=worldOf(base);if(v&&v.raw.past_edge){var k=w+'|past';if(!WORLDS[k]){var o={},W0=WORLDS[w];for(var q in W0)o[q]=W0[q];o.cover=false;o.minFactor=o.minFactor||Z.min_factor||0.9;WORLDS[k]=o}w=k}mv.setWorld(w)}
function vwSet(a){if(!a||!a.length)return null;var o={};a.forEach(function(x){o[x]=1});return o}
function vwPhone(){return (window.innerWidth||wrap.clientWidth)<=860}
function vwInit(){var ocOf={},stepOf={},itOf={};OC.forEach(function(c){ocOf[c.id]=c;if(c.raw.event)ocOf['E:'+c.raw.event]=c});
  B.tracks.forEach(function(tr){tr.k.forEach(function(k,i){stepOf[k.id]={tr:tr,k:k,i:i}})});ITS.forEach(function(x){itOf[x.it.id]=x});
  var evOf={};B.events.forEach(function(e){evOf[e.id]=e});
  VW=VWR.map(function(v,i){var o={i:i,n:i+1,raw:v,title:v.title||'',text:v.text||'',t0:B.time(v.from),t1:B.time(v.to),sources:v.sources||[],tracks:vwSet(v.tracks),places:vwSet(v.places),
      flags:(v.flags===true||v.flags==='true'||v.flags==='all')?'all':vwSet(Array.isArray(v.flags)?v.flags:null),clashes:null,lines:[]};
    if(!(o.t1>=o.t0))o.t1=o.t0;
    var cl={},anyCl=false;(v.clashes||[]).forEach(function(id){cl[id]=1;anyCl=true});
    o.lines=(v.lines||[]).map(function(L,j){var x={j:j,key:i+':'+j,raw:L,n:L.number==null?null:L.number,kind:L.kind||'line',text:L.text||'',sources:L.sources||[],tie:null,ties:[],m:L.at?B.time(L.at):null};
      (L.tie||[]).forEach(function(id){var c=ocOf[id]||ocOf['E:'+id],st=/^route:/.test(id)?stepOf[id.slice(6)]:stepOf[id],it=itOf[id],e=evOf[id],pl=/^place:/.test(id)?OPL.filter(function(q){return q.id===id.slice(6)})[0]:null,T=null;
        if(pl)T={kind:'place',p:pl,t:L.at?B.time(L.at):o.t0};else if(c)T={kind:'clash',c:c,t:c.t};else if(st)T={kind:/^route:/.test(id)?'route':'step',tr:st.tr,k:st.k,t:st.k.t0};else if(it)T={kind:'intent',x:it,t:it.it.t0};else if(e)T={kind:'event',t:e.t};
        if(!T)return;x.ties.push(T);if(T.kind==='clash'){cl[T.c.id]=1;anyCl=true}if(!x.tie&&T.kind!=='event')x.tie=T;if(x.m==null)x.m=T.t});
      if(x.kind==='group'&&x.ties.length&&L.at==null)x.m=Math.min.apply(null,x.ties.map(function(T){return T.t}));   // a group line is current from its first clash
      return x});
    for(var j=0;j<o.lines.length;j++){var x=o.lines[j];if(x.m!=null)continue;if(x.kind==='heading'){for(var k=j+1;k<o.lines.length;k++)if(o.lines[k].m!=null){x.m=o.lines[k].m;break}}else x.m=j?o.lines[j-1].m:o.t0}
    o.lines.forEach(function(x){if(x.m==null)x.m=o.t0;x.m=Math.max(o.t0,Math.min(o.t1,x.m))});
    if(anyCl)o.clashes=cl;
    /* side_colours (25 Dec 2026, the Trenton chapter, D-475; Morgan: "The two plans in red and blue"): in this view a numbered line's number, in the box and
       on the map, takes the colour of the side of the force its tie names, and a heading that of the numbered lines under it. */
    if(v.side_colours){o.lines.forEach(function(x){var T=x.tie,tr=T&&(T.tr||(T.kind==='intent'?T.x.tr:null));if(x.n!=null&&tr)x.lk=look(tr)});
      o.lines.forEach(function(x,j){if(x.kind==='heading')for(var k=j+1;k<o.lines.length&&o.lines[k].kind!=='heading';k++)if(o.lines[k].lk){x.lk=o.lines[k].lk;break}})}
    o.grp=null;o.fixed=[];o.lines.forEach(function(x){if(x.kind==='group'&&x.n!=null&&x.raw.at){o.grp=o.grp||{};x.ties.forEach(function(T){if(T.kind==='clash')o.grp[T.c.id]={m:x.m,key:x.key}})}   // a numbered group line: its clashes come on together
      if(x.n!=null&&x.tie&&x.tie.kind==='route'&&v.fixed_routes&&v.fixed_routes.indexOf(x.tie.k.id)>=0)o.fixed.push({x:x,k:x.tie.k,tr:x.tie.tr})});   // a move drawn as a fixed line, from its number
    o.progress=v.progress!=null?!!v.progress:(!v.clock&&o.t1>o.t0+1e-6);
    o.beat=+v.beat_seconds>0?+v.beat_seconds:0;o.beats=[];   // beat_seconds (Fix 5): the numbered lines in order, one beat each; a heading lights with the next, another line with the one before it (or from the start)
    if(o.beat){o.lines.forEach(function(x){x.bk=null;if(x.n!=null&&x.kind!=='heading'){x.bk=o.beats.length;o.beats.push(x)}});
      var last=-1;o.lines.forEach(function(x,j){if(x.bk!=null&&x.n!=null){last=x.bk;return}if(x.kind==='heading'){for(var k=j+1;k<o.lines.length;k++)if(o.lines[k].n!=null){x.bk=o.lines[k].bk;return}x.bk=last}else x.bk=last});
      if(!o.beats.length)o.beat=0}
    o.fade=o.beat?vwSet(v.fade_routes):null;o.fadeS=Math.min(o.beat||1,v.fade_seconds!=null?+v.fade_seconds:1);
    o.move=null;if(o.beat&&v.still_at&&v.move_routes)o.fixed.forEach(function(f){if(v.move_routes.indexOf(f.k.id)<0)return;var ks=f.tr.k,ka=ks[ks.indexOf(f.k)-1];if(!ka)return;   // move_routes (Fix 7): this force moves along this route in its beat
      o.move=o.move||{};o.move[f.tr.id]={x:f.x,k:f.k,ka:ka,tr:f.tr,dep:ka.t1,arr:f.k.t0};f.move=true;f.x.longer=o.fade&&o.fade[f.k.id]?o.fadeS:0});
    /* end_moves (Fix 7, 14 Dec 2026; Morgan: "Show Gates HQ in the appropriate location prior to late November, and then show him move to
       Charlotte."): chains of a force's rows with no number of their own. The force stands where the chain sets out (the row before it) until
       the numbered beats are done; each chain then plays as a beat of its own, in order, its line drawn behind the force and faded like a
       move_routes line. The box keeps its last line lit. */
    o.ends=[];if(o.beat&&v.still_at&&Array.isArray(v.end_moves))v.end_moves.forEach(function(ch,c){var ss=(ch||[]).map(function(id){return stepOf[id]}).filter(Boolean);if(!ss.length||ss.length!==ch.length)return;
      var tr=ss[0].tr,ks=tr.k,ka=ks[ss[0].i-1];if(!ka||ss.some(function(q,j){return q.tr!==tr||(j&&q.i!==ss[j-1].i+1)}))return;
      var V=[],ok=true;ss.forEach(function(q){var a=ks[q.i-1],W=(q.k.via&&q.k.via.length>1)?q.k.via:(function(){var ga=geo(a,'g'),gb=geo(q.k,'g');return ga&&gb?[cen(ga),cen(gb)]:null})();if(!W){ok=false;return}V=V.length?V.concat(W.slice(1)):W.slice()});if(!ok)return;
      var last=ss[ss.length-1].k,fd=!!(o.fade&&ch.every(function(id){return o.fade[id]})),x={j:-1,key:i+':m'+c,raw:{},n:null,kind:'move',text:'',sources:[],tie:null,ties:[],m:o.t1,longer:fd?o.fadeS:0};
      var f={x:x,k:last,tr:tr,move:true,V:V,fd:fd};o.fixed.push(f);o.ends.push(x);o.move=o.move||{};o.move[tr.id]={x:x,k:last,ka:ka,tr:tr,dep:ka.t1,arr:last.t0,V:V}});
    o.grow=+v.grow_seconds>0&&!o.beat?+v.grow_seconds:0;   // grow_seconds (Fix 7): how long a number grows, and how long it shrinks, in a view not in beats
    return o})}
/* a gate inside a page in views (Fix 16, 16 Dec 2026, the Greene chapter: South Carolina 1781, whose Gate III stands at 19 Jun between
   legs 4 and 5; the brief: "Keep Gates III and IV"). Until now a page in views showed only its end gate (the step after the last view). A gate of
   the page that falls after the first view begins and before the page's end is now a step of its own on the bar, after the last view that begins
   before it: that view runs on into it (3 s, then the fade, as into the next view), and it waits for Next, Right or Continue, then the next view
   plays. Back from it shows its view whole; Back from the view after it shows the gate. The map keeps its view's picture and the box gives way to
   the gate's, as at the end gate. vwI stays on that view, and vwSt.gate with vwSt.G says which gate is shown. A gate at the page's first moment (the
   campaign's Gate I) is no step, as before; the end gate is still vwI = VW.length. */
var VWG=null;
function vwMidGates(){if(VWG)return VWG;if(!VW.length)return [];VWG=[];GATES.forEach(function(G){if(G.t>=T1-1e-6||G.t<=VW[0].t0+1e-6)return;var k=-1;VW.forEach(function(v,i){if(v.t0<G.t-1e-6)k=i});if(k>=0)VWG.push({G:G,after:k})});return VWG}
function vwGateAfter(i){var m=vwMidGates();for(var j=0;j<m.length;j++)if(m[j].after===i)return m[j].G;return null}
function vwGateNow(){var s=vwSt;return s&&s.gate?(s.G||gateEnd()):null}
function vwGateLabel(G,short){var e=String(G.g.eyebrow||'Gate').split(':')[0];return short?e.split(/\s*\u00b7\s*/)[0]:e}   // short (Fix 16): "Gate III" where the steps show numbers alone
function vwGateGo(G){var mg=null;vwMidGates().forEach(function(x){if(x.G===G)mg=x});if(!mg)return;var k=mg.after,lv=VW[k],was=vwSt,bx0=$('vwbox');vwScr=null;if(bx0)bx0.scrollTop=0;
  var stay=!!(was&&!was.gate&&was.i===k&&vwI===k);vwI=k;panelKey='';orSel=null;sel=null;closeSummary();gateHeld=null;clk.setPlaying(false);prHeld=false;vwBoxOp(1);
  vwSt={gate:true,G:G,i:k,phase:'end',mode:'complete'};
  if(!stay){mv.map.stop();if(lv.raw.base&&base.id!==lv.raw.base){var c1=mv.map.getCenter(),z1=mv.map.getZoom();setBase(lv.raw.base,false,null,true);mv.map.jumpTo({center:c1,zoom:z1})}vwWorld(lv);mv.map.jumpTo(vwAim(lv))}   // reached from another step: its view's picture, whole
  clk.setTime(lv.t1);vwBoxKey='';vwBar();vwBox();if(sheet)sheet.open();if(pane)pane.show();mv.kick()}
/* the bar (D-161): Back, the steps (the views, then the gate), Next; a thin line for how far a view has played */
function vwBar(){var f=document.querySelector('.tlbar');if(!f)return;document.querySelector('.app').classList.add('vwon');var b=$('vwbar');
  if(!b){b=document.createElement('div');b.id='vwbar';b.className='vwbar';f.appendChild(b);
    b.addEventListener('click',function(e){var q=e.target.closest('button');if(!q)return;if(q.id==='vwback')vwBack();else if(q.id==='vwnext')vwNext();else if(q.hasAttribute('data-vs'))chsOpen(CHS[+q.getAttribute('data-vs')]);else if(q.hasAttribute('data-vg')){var gid=q.getAttribute('data-vg');vwMidGates().forEach(function(x){if(x.G.id===gid)vwGateGo(x.G)})}else if(q.hasAttribute('data-vw')){var k=+q.getAttribute('data-vw'),mid=!!(vwSt&&vwSt.G);vwGo(k,k>vwI||(k===vwI&&!mid)?'play':'complete')}})}   // Fix 16: from a gate inside the page, its own view's step shows that view whole
  var G=gateEnd(),GN=vwGateNow(),ph=vwPhone(),h='<div class="vwprog" id="vwprog"><i></i></div><button class="vwb" id="vwback" aria-label="Back to the view before">&larr; Back</button><div class="vwsteps" role="tablist">';
  var stp=function(v,i){var on=i===vwI&&!GN;h+='<button role="tab" data-vw="'+i+'" aria-selected="'+on+'" class="vwc'+(on?' on':'')+'" title="'+esc(v.title)+'">'+chsNo(v)+(ph?'':' '+esc(v.title))+'</button>';
    var M=vwGateAfter(i);if(M){var mo=GN===M;h+='<button role="tab" data-vg="'+esc(M.id)+'" aria-selected="'+mo+'" class="vwc vwg'+(mo?' on':'')+'" title="'+esc(vwGateLabel(M))+': '+esc(M.g.title||'')+'">'+esc(vwGateLabel(M,ph))+'</button>'}};   // Fix 16: a gate inside the page, after its view
  if(CHS)CHS.forEach(function(x,k){if(chsMine(x)&&VW[x.view-1])stp(VW[x.view-1],x.view-1);else h+='<button role="tab" data-vs="'+k+'" aria-selected="false" class="vwc" title="'+esc(x.title)+'">'+x.n+(ph?'':' '+esc(x.title))+'</button>'});else VW.forEach(stp);
  if(G)h+='<button role="tab" data-vw="'+VW.length+'" aria-selected="'+(vwI===VW.length)+'" class="vwc'+(vwI===VW.length?' on':'')+'">'+esc(vwGateLabel(G,ph&&vwMidGates().length>0))+'</button>';   // Fix 16: on a phone, a page with a gate inside it names both gates short
  h+='</div><button class="vwb vwnx" id="vwnext">'+(vwI>=VW.length-(G?0:1)&&NXT?(CHS?(NXT.course?'Start again':'Next'):'Next page'):'Next')+' &rarr;</button>';b.innerHTML=h;ffPlace();$('vwback').disabled=vwI<=0&&!vwPrevLink();
  var bs=b.querySelectorAll('.vwsteps button[data-vw],.vwsteps button[data-vs]');if(!ph&&bs.length>1&&bs[bs.length-1].offsetTop>bs[0].offsetTop+2){Array.prototype.forEach.call(bs,function(q){if(q.hasAttribute('data-vs')){q.textContent=String(CHS[+q.getAttribute('data-vs')].n);return}var k=+q.getAttribute('data-vw');if(k<VW.length)q.textContent=String(chsNo(VW[k]))});if(vwMidGates().length){Array.prototype.forEach.call(b.querySelectorAll('.vwsteps button.vwg'),function(q){var gid=q.getAttribute('data-vg');vwMidGates().forEach(function(x){if(x.G.id===gid)q.textContent=vwGateLabel(x.G,true)})});if(G){var eg=b.querySelector('.vwsteps button[data-vw="'+VW.length+'"]');if(eg)eg.textContent=vwGateLabel(G,true)}}}}   // Fix 16: and, on a page with a gate inside it, the gates their names alone ("Gate III")   // Fix 11: steps whose titles would take two rows (the campaign's six legs) show their numbers alone, the title on hover, as on a phone
function vwProg(){var p=$('vwprog');if(!p)return;var v=VW[vwI],on=!!(v&&v.progress&&vwI<VW.length&&!vwGateNow());if(p.hidden!==!on)p.hidden=!on;if(on){var f=Math.max(0,Math.min(1,(t-v.t0)/Math.max(1e-6,v.t1-v.t0))),w=(f*100).toFixed(1)+'%';if(p.firstChild.style.width!==w)p.firstChild.style.width=w}}
/* the box: under the map's own buttons, above the folded key; its type the largest of 20 to 16 px that fits without scrolling (rule 2) */
function vwTx(s){return esc(s).replace(/\*\*(.+?)\*\*/g,'<b>$1</b>')}
/* the full battle, from the box (27 Dec 2026, D-171; Morgan: "Also provide a link to the battle."): a page in views whose chapter entry has a `full` battle link
   (Chapter display battle_links) shows it on a line of its own at the end of its opening paragraph: the first line of its first view, unnumbered, kind
   plain. Drawn with the line, so the box has it and, on a phone, which has no box, the text under the map. openLink opens the battle in a new tab.
   vwPressed: the box and the text are not redrawn while a link in them is pressed (a line lights every few seconds, and a tap whose button is replaced
   half way is lost). vwPut: nor does a redrawing take the keyboard's focus off a link. */
function vwFull(x){if(x.key!=='0:0'||x.n!=null)return '';return LINKS.filter(function(l){return l.full}).map(function(l){return '<button class="vwfull" data-lnk="'+esc(l.id)+'" aria-label="Open the full battle: '+esc(l.name)+' (opens in a new tab)">Open the full battle <span aria-hidden="true">&#8599;</span></button>'}).join('')}
var vwPress=0,vwPaneI=-1;   // vwPaneI: the view whose text is shown: where that text holds the link it stays where the reader has scrolled it, not back to its top at each line that lights
function vwPressed(){return vwPress>Date.now()}
function vwPut(el,h){var a=document.activeElement,id=a&&el.contains(a)?a.getAttribute('data-lnk'):null;el.innerHTML=h;if(id){var b=el.querySelector('[data-lnk="'+id+'"]');if(b)b.focus({preventScroll:true})}}
if(VWR){document.addEventListener('pointerdown',function(e){if(e.target.closest&&e.target.closest('#vwbox [data-lnk],#panel [data-lnk]'))vwPress=Date.now()+3000},true);
  document.addEventListener('pointerup',function(){if(vwPress)vwPress=Date.now()+400},true);   // a tap's click comes a moment after the finger is up
  ['click','pointercancel'].forEach(function(k){document.addEventListener(k,function(){vwPress=0})})}
/* away at the full battle: the browser draws nothing on a page that is not in view, but its clock runs on, so a reader who came back after a minute found the
   leg played out and the next one starting. The leg waits from the moment the page goes out of view, and goes on from there when it comes back. */
var vwGone=null;
if(VWR)document.addEventListener('visibilitychange',function(){if(!vwGone)return;if(document.visibilityState==='hidden'){vwGone.at=Date.now();return}if(vwGone.at==null)return;
  var d=Date.now()-vwGone.at,s=vwSt;vwGone=null;if(!s)return;['start','until','easeAt','endAt','fadeAt'].forEach(function(k){if(s[k]!=null)s[k]+=d});if(s.ff)s.ff.at+=d;if(s.pan)s.pan.until+=d;
  Object.keys(VN).forEach(function(k){if(VN[k].born)VN[k].born+=d});mv.kick()});
function vwLineHtml(x,cls){var num=x.n!=null?'<span class="vwn"'+(x.lk?' style="--vn:'+x.lk.col+'"':'')+'>'+x.n+'</span>':'<span class="vwn dash">&ndash;</span>';
  if(x.kind==='heading')return '<div class="vwh '+cls+'"'+(x.lk?' style="--vh:'+x.lk.ui+'"':'')+'>'+vwTx(x.text)+'</div>';
  if(x.kind==='rule')return '<div class="vwr '+cls+'">'+vwTx(x.text)+'</div>';
  if(x.kind==='plain')return '<div class="vwl plain '+cls+'"><span class="vwt">'+vwTx(x.text)+'</span>'+vwFull(x)+'</div>';   // Fix 12b (15 Dec 2026, Morgan): an unnumbered line with no dash and no indent
  var ic='';if(x.kind==='group'){var seen={};x.ties.forEach(function(T){if(T.kind!=='clash')return;var w=oWin(T.c.raw);if(seen[w.col])return;seen[w.col]=1;ic+='<svg class="oic" width="13" height="13" viewBox="-7 -7 14 14" aria-hidden="true">'+oShape(w.shape,4.6,w.col,w.col,1)+'</svg>'});if(ic)ic='<span class="vwic">'+ic+'</span> '}
  return '<div class="vwl '+cls+'">'+num+'<span class="vwt">'+ic+vwTx(x.text)+'</span></div>'}
function vwState(v){var s=vwSt||{},played=s.phase&&s.phase!=='ease'||s.mode==='complete',flat=v.t1-v.t0<1e-6,cur=-1;
  if(v.beat){var cb=(s.mode==='complete'||s.phase==='end')?v.beats.length-1:(s.beat!=null?s.beat:-1);   // beat_seconds: a line lights with its beat, the latest numbered one is current
    return v.lines.map(function(x){if(!played||x.bk>cb)return 'pale';return x.n!=null&&x.bk===cb&&(s.phase==='play'||s.phase==='end')&&vwI<VW.length?'cur':''})}
  var sp=!!(v.raw.space_seconds&&s.phase==='play'&&s.mode==='play'),on=function(x){return sp&&x.n!=null&&x.tie?!!VN[x.key]:x.m<=t+1e-6};   // space_seconds (Fix 11): a numbered line lights with its number, so two on one day light one after the other
  if(!flat&&played)v.lines.forEach(function(x,j){if(x.kind!=='heading'&&on(x))cur=j});
  return v.lines.map(function(x,j){if(flat)return '';if(!played||!on(x))return 'pale';return j===cur&&(s.phase==='play'||s.phase==='end')&&vwI<VW.length?'cur':''})}
function vwGateBox(G){var g=G.g,dt=String(g.eyebrow||'').split(/\s*\u00b7\s*/)[1]||'',h='<h2>'+esc(g.title||'')+(dt?', '+esc(dt.replace(/^Gate \d+\s*/,'')):'')+'</h2>';
  if(g.verdict)h+='<p><b>'+esc(g.verdict)+'.</b> '+esc(g.verdict_why||'')+'</p>';
  (g.plans||[]).forEach(function(p){var sd=SIDES[p.side]||{};h+='<p><b>'+esc(p.side_name||sd.short||p.side||'')+':</b> '+esc(p.text||'')+'</p>'});
  return h}
function vwBox(){var bx=$('vwbox'),card=$('vwcard'),v=VW[Math.min(vwI,VW.length-1)];if(!v)return;
  if(!bx){bx=document.createElement('div');bx.id='vwbox';bx.className='vwbox';wrap.appendChild(bx);bx.addEventListener('click',function(e){var q=e.target.closest('[data-lnk]');if(q)openLink(q.getAttribute('data-lnk'))});card=document.createElement('div');card.id='vwcard';card.className='vwcard';wrap.appendChild(card)}
  var ph=vwPhone(),st=vwState(v),GN=vwGateNow(),key=vwI+'|'+v.i+'|'+ph+'|'+st.join(',')+'|'+(GN?GN.id:'');if((key===vwBoxKey&&(ph||bx.firstChild))||(vwPressed()&&bx.firstChild&&vwBoxKey))return;   // nothing to change: touch no element (a write here each frame cost the page its frame rate)
  bx.hidden=ph;card.hidden=!ph;if(ph){var wr0=wrap.getBoundingClientRect();card.style.top=Math.round($('ctl').getBoundingClientRect().bottom-wr0.top+6)+'px';ffPlace()}
  card.innerHTML='<b>'+(GN?esc(vwGateLabel(GN)):esc(vwWord(v))+' '+chsNo(v)+' of '+(CHS||VW).length)+'</b> &middot; '+esc(GN?(GN.g.title||''):v.title);
  if(ph){vwBoxKey=key;return}
  var pk=vwBoxKey.split('|'),fresh=!bx.innerHTML||pk[1]!==String(v.i)||(pk[4]||'')!==(GN?GN.id:'');vwBoxKey=key;
  if(GN){bx.innerHTML=vwGateBox(GN);if(fresh)vwFit();return}   // the gate: the map keeps the last view's picture, and the box gives way to the gate's (13 Dec 2026)
  var h='<h2>'+vwHead(v)+'</h2>';
  if(!v.lines.length&&v.text)String(v.text).split(/\n+/).forEach(function(l){l=l.trim();if(!l)return;h+=/^[-•] /.test(l)?'<div class="vwl"><span class="vwn dash">&bull;</span><span class="vwt">'+vwTx(l.replace(/^[-•] /,''))+'</span></div>':'<p>'+vwTx(l)+'</p>'});
  v.lines.forEach(function(x,j){h+=vwLineHtml(x,st[j])});var sT=bx.scrollTop;vwPut(bx,h);if(fresh)vwFit();if(!fresh&&bx.scrollTop!==sT)bx.scrollTop=sT;vwKeep(bx)}
/* Fix 7 (13 Dec 2026; Morgan: "Item 8, Charlotte, never gets highlighted"): a box too long for its room at 16 px (it is never made smaller and
   no line is cut) scrolls gently so that its current line stays in view; it starts each view at the top, on Next and on Back alike. A box
   that fits never scrolls, so on every page whose boxes fit nothing changes. */
function vwKeep(bx){if(!bx||bx.hidden||bx.scrollHeight<=bx.clientHeight+1)return;var c=bx.querySelector('.cur');if(!c)return;
  var top=c.offsetTop,bot=top+c.offsetHeight,H=bx.clientHeight,y=bx.scrollTop,m=10,want=y;
  if(bot>y+H-m)want=bot-H+m;if(top<want+m)want=top-m;want=Math.max(0,Math.min(bx.scrollHeight-H,Math.round(want)));
  if(Math.abs(want-(vwScr?vwScr.to:y))>1){vwScr={from:y,to:want,t0:Date.now(),ms:600};mv.kick()}}
var vwScr=null;   // the box's gentle scroll: from, to, start, length (ms); eased, stepped each frame by vwScrollStep
function vwScrollStep(now){var bx=$('vwbox');if(!vwScr||!bx)return false;var f=Math.min(1,(now-vwScr.t0)/vwScr.ms);f=f*f*(3-2*f);bx.scrollTop=Math.round(vwScr.from+(vwScr.to-vwScr.from)*f);if(f>=1){vwScr=null;return false}return true}
/* the map's width with the text beside it, whether the text is shown or not: the box takes its width from this, so it is no wider with the text
   hidden and covers no more of the map (Fix 21c; Morgan, 19 Dec 2026, D-376) */
function vwRoomW(){var st=document.querySelector('.stage');if(!st||!st.classList.contains('nopane'))return wrap.clientWidth;st.classList.remove('nopane');var w=wrap.clientWidth;st.classList.add('nopane');return w}
/* the map has a new size (the text shown or hidden, or its edge dragged): the box is fitted again and the view's camera placed beside it, as at the
   start. A map the reader has moved or zoomed stays where the reader put it. Not on a phone, which has no box. */
var vwAimed=null;   // the last camera a view set: {v,end}; null once the reader has moved the map, by hand or with the zoom buttons
function vwAim(v,end){var c=vwCamera(v,end);vwAimed={v:v,end:!!end};return c}
function vwMoved(){vwAimed=null}
function vwResized(){if(!vwOn||vwPhone())return;vwFit();vwKeep($('vwbox'));var A=vwAimed,s=vwSt,now=Date.now();if(!A)return;
  var left=s&&s.phase==='ease'&&now<s.until?s.until-now:(s&&s.pan&&now<s.pan.until?s.pan.until-now:0),n=vwAim(A.v,A.end);   // a move under way goes on to the new place in the time it had left
  if(s&&s.pan)s.pan.cam=n;else if(s&&s.cam)s.cam=n;
  if(left)mv.map.easeTo({center:n.center,zoom:n.zoom,duration:left,easing:function(f){return f*f*(3-2*f)}});else mv.map.jumpTo(n)}
function vwFit(){var bx=$('vwbox');if(!bx||bx.hidden)return;var wr=wrap.getBoundingClientRect(),c=$('ctl').getBoundingClientRect(),bl=document.querySelector('.bl'),br=bl?bl.getBoundingClientRect():null,W=vwRoomW();
  var top=Math.round(c.bottom-wr.top+10),bot=Math.round((br?br.top:wr.bottom)-wr.top-10),w=Math.round(Math.max(300,Math.min(470,W*0.32)));
  bx.style.top=top+'px';bx.style.width=w+'px';bx.style.maxHeight=Math.max(120,bot-top)+'px';bx.style.overflow='hidden';bx.classList.remove('snug');var best=null;
  for(var px=20;px>=16;px--){bx.style.fontSize=px+'px';if(bx.scrollHeight<=bx.clientHeight+1){best=px;break}}
  if(!best&&KB&&KB.tight){bx.classList.add('snug');bx.style.fontSize='16px';   // D-405: a tight box too long for its width is set closer and made only as much wider as it needs, never past 470 px
    for(var x=w;x<=470;x+=10){bx.style.width=x+'px';if(bx.scrollHeight<=bx.clientHeight+1){best=16;break}}
    if(!best){bx.classList.remove('snug');bx.style.width=w+'px'}}
  vwFontPx=best||16;bx.style.fontSize=vwFontPx+'px';vwOverPx=best?0:bx.scrollHeight-bx.clientHeight;bx.style.overflow=best?'hidden':'auto';   // too long at 16 px: never smaller (rule 2); Morgan cuts
  bx.setAttribute('data-px',vwFontPx);bx.setAttribute('data-over',vwOverPx)}
/* the camera: the view's ground fitted beside the box (fit), or its centre and zoom in the middle of the room beside the box */
function vwPad(){var z=mv.size(),wr=wrap.getBoundingClientRect(),c=$('ctl').getBoundingClientRect(),cr=document.querySelector('.ctl.c-r'),R=cr?cr.getBoundingClientRect():null,ph=vwPhone();
  var top=OPT&&!ph?50:Math.round(c.bottom-wr.top+8),right=R?Math.round(wr.right-R.left+8):60;
  if(ph){var cd=$('vwcard'),was=OPT?((P.follow||CAM)&&$('bFollow')&&!$('bFollow').hidden&&wr.width<465?71:35):0;   // Fix 17: the camera stands as it did under the row of menus (two rows of it where Follow made it wrap), though the card has moved up
    return {t:cd&&!cd.hidden?Math.round(cd.getBoundingClientRect().bottom-wr.top+6)+was:top+was,l:8,r:right,b:10}}
  var bx=$('vwbox'),l=bx&&!bx.hidden?Math.round(bx.getBoundingClientRect().right-wr.left+14):20;return {t:top,l:l,r:right,b:12}}
function vwMerc(ll){var s=Math.sin(ll[1]*Math.PI/180);return [(ll[0]+180)/360,0.5-Math.log((1+s)/(1-s))/(4*Math.PI)]}
function vwUnmerc(m){return [m[0]*360-180,360/Math.PI*Math.atan(Math.exp((0.5-m[1])*2*Math.PI))-90]}
function vwCamera(v,end){var R=v.raw,pad=vwPad();
  if(end&&R.end_fit){var e=R.end_fit;return mv.cameraFor([[e[0],e[3]],[e[2],e[3]],[e[2],e[1]],[e[0],e[1]]],pad)}   // end_fit (Fix 5): where the view's one slow move ends
  if(R.center&&R.zoom!=null){var ws=512*Math.pow(2,R.zoom),m=vwMerc(R.center);return {center:vwUnmerc([m[0]-((pad.l-pad.r)/2)/ws,m[1]-((pad.t-pad.b)/2)/ws]),zoom:+R.zoom}}
  var f=R.fit||raw.view.extent;return mv.cameraFor([[f[0],f[3]],[f[2],f[3]],[f[2],f[1]],[f[0],f[1]]],pad)}
/* how a view plays: the clock runs so the fastest force on the move crosses the screen at the page's pace (orientation.march_px_second,
   SR-65), crosses a stretch with no move at a month a second (orientation.month_seconds), and waits at each numbered line while its
   number grows and shrinks (hold_seconds, 3.2), and a moment at each other dated line. `seconds` sets the play's length, holds aside. */
/* read_first (27 Dec 2026, D-171; Morgan's opening paragraph on the campaign): the map waits, the forces still and no number on, until the unnumbered plain lines
   before the view's first number have been read: 3 words a second, at least 4 s (N-2's rule), from the moment the camera stops and the box is whole. Only the
   lines' own words count, not a link's. Next event runs over the wait. A phone
   has no box: with its text closed there is nothing to read, and no wait. */
function vwReading(){var s=vwSt;return !!(s&&s.phase==='play'&&s.plan&&s.plan.read&&Date.now()-s.start<1000*s.plan.read)}   // number 1 is due at the view's first moment, where the clock stands: it waits too
function vwReadS(v){if(!v.raw.read_first||(vwPhone()&&document.querySelector('.stage.nopane')))return 0;var n=0;for(var i=0;i<v.lines.length&&v.lines[i].n==null;i++)if(v.lines[i].kind==='plain')n+=bxWords(v.lines[i].text);return n?Math.max(4,n/3):0}
function vwPlan(v){var p=vwPlay(v),r=p?vwReadS(v):0;if(!r)return p;p.P.forEach(function(q){q[0]+=r});p.P.unshift([0,p.P[0][1]]);p.born.forEach(function(b){b.w+=r});p.total+=r;p.read=r;return p}
function vwPlay(v){var a=v.t0,b=v.t1,R=v.raw,pxs=+(OR.march_px_second||60),q0=30/Math.max(0.05,+(OR.month_seconds||1)),mv_=[],holds=[],H=R.hold_seconds!=null?+R.hold_seconds:(v.grow?2*v.grow:((O_SC.grow||1.6)+(O_SC.shrink||1.6)));
  if(v.beat)return vwBeats(v);   // beat_seconds (Fix 5): the beats set the timing, a picture's too
  if(b-a<1e-6)return null;
  B.tracks.forEach(function(tr){if(!vwTrackOk(tr)||R.still_at)return;for(var i=1;i<tr.k.length;i++){var ka=tr.k[i-1],kb=tr.k[i];if(!ka.g||!kb.g)continue;var V=kb.via&&kb.via.length>1?kb.via:[cen(ka.g),cen(kb.g)];
    var dep=(ORI&&kb.via&&kb.via.length>1)?legStart(ka,kb,kb.via):ka.t1,arr=kb.t0;if(!(arr>dep+1e-6)||arr<a||dep>b)continue;var px=plen(V.map(S));if(px<3)continue;mv_.push([dep,arr,px])}});
  v.lines.forEach(function(x){if(x.kind==='heading')return;var h=x.n!=null&&x.tie?H:(x.raw.at!=null&&x.kind!=='group'?1.2:0);if(!h)return;var o=holds.filter(function(y){return Math.abs(y.m-x.m)<1e-6})[0];if(o){o.h=Math.max(o.h,h);if(x.n!=null)o.keys.push(x.key);return}holds.push({m:x.m,h:h,keys:x.n!=null?[x.key]:[]})});
  if(R.steady&&(R.seconds>0||R.pace)){var sp=vwSteady(v);if(sp)return sp}   // pace (Fix 11): the ride at the page's own speed, with no seconds set   // 13 Dec 2026: one speed on screen, no waits (steady)
  holds.sort(function(p,q){return p.m-q.m});
  var N=Math.max(200,Math.min(2000,Math.round((b-a)*8))),dt=(b-a)/N;
  function rate(tt,q){var r=q;mv_.forEach(function(m){if(tt>=m[0]&&tt<m[1])r=Math.min(r,pxs*(m[1]-m[0])/m[2])});return r}
  function total(q){var s=0;for(var j=0;j<N;j++)s+=dt/rate(a+(j+0.5)*dt,q);return s}
  var q=q0,k=1;if(R.seconds!=null&&+R.seconds>0){var lo=0.01,hi=1e5;if(total(hi)>+R.seconds){q=hi;k=+R.seconds/total(hi)}else{for(var it=0;it<50;it++){var mid=Math.sqrt(lo*hi);if(total(mid)>+R.seconds)lo=mid;else hi=mid}q=hi}}
  var P=[[0,a]],w=0,hi_=0,born=[];
  function hold(hd){born.push({w:w,keys:hd.keys,g:v.grow||null,sh:v.grow||null});w+=hd.h;P.push([w,hd.m])}
  while(hi_<holds.length&&holds[hi_].m<=a+1e-9)hold(holds[hi_++]);
  for(var j=0;j<N;j++){var ta=a+j*dt,tb=ta+dt;while(hi_<holds.length&&holds[hi_].m<=tb+1e-9){var m=holds[hi_].m;w+=k*(m-ta)/rate((ta+m)/2,q);P.push([w,m]);ta=m;hold(holds[hi_++])}
    if(tb>ta){w+=k*(tb-ta)/rate((ta+tb)/2,q);P.push([w,tb])}}
  return {P:P,total:w,born:born}}
/* beat_seconds (Fix 5): beat k starts k beats after the camera stops; the clock steps to its line's moment (a picture stays on its day); the
   number grows and shrinks inside the beat (each half at most 45% of it); the view ends one beat after the last number comes on. */
function vwBeats(v){var Bt=v.beat,P=[],born=[],g=Math.min(O_SC.grow||1.6,Bt*0.45),sh=Math.min(O_SC.shrink||1.6,Bt*0.45),w=0;
  v.beats.forEach(function(x,k){var m=v.t1-v.t0<1e-6?v.t0:x.m;if(k)P.push([w-1e-3,P[P.length-1][1]]);P.push([w,m]);born.push({w:w,k:k,keys:[x.key],g:g,sh:sh});w+=Bt+(x.longer||0)});   // a line whose force moves and whose line then fades (move_routes, Fix 7) has a beat longer by the fade
  (v.ends||[]).forEach(function(x){P.push([w,P[P.length-1][1]]);born.push({w:w,keys:[x.key],g:g,sh:sh});w+=Bt+(x.longer||0)});   // end_moves (Fix 7): a beat each after the numbered ones; the clock and the box stay as they were
  var T=w;P.push([T,P[P.length-1][1]]);return {P:P,total:T,born:born,beats:true}}
/* steady (13 Dec 2026, Morgan: "Have Greene move at a steady pace. Don't pause his movement along his route."): the force crosses the screen at one
   speed from its first move to its last, so that the whole ride takes `seconds`; a wait between two moves takes no time at all (the clock jumps over
   it), and nothing holds. Each numbered line comes on as the clock reaches it, while the force rides on. */
function vwRide(v){var a=v.t0,b=v.t1,key=gkey(),N=3000,dt=(b-a)/N,trs=B.tracks.filter(function(tr){return (!v.tracks||!!v.tracks[tr.id])&&tr.k.length>1}),prev=null,D=0,ds=[];   // how far the fastest force on the move goes in each slice of the view's clock, in pixels at the camera the map has now
  function at(tt){return trs.map(function(tr){var s=stateAt(tr,tt,key);return s&&s.g&&!s.hid&&s.kind!=='offmap'?S(cen(s.g)):null})}
  prev=at(a);for(var j=1;j<=N;j++){var cur=at(a+j*dt),d=0;cur.forEach(function(c,i){if(c&&prev[i])d=Math.max(d,Math.hypot(c[0]-prev[i][0],c[1]-prev[i][1]))});ds.push(d<0.02?0:d);D+=d<0.02?0:d;prev=cur}
  return {D:D,ds:ds}}
/* pace_seconds (Fix 23, 20 Dec 2026; Morgan, SC-13: "shorten it to no more than 10 minutes"): the marches of all the page's views together take this
   many seconds, at one speed on the screen from the first view to the last, whatever the size of the map. At a fixed number of pixels a second (pace
   alone) the same page took a quarter longer on a wide map than on a narrow one. The speed is worked out once for each size of the map: every view's
   marches measured at that view's own camera, added up, and divided by the seconds. */
var VWPX={};
function vwPagePx(){var z=mv.size(),k=z.w+'x'+z.h,z0=mv.map.getZoom(),D=0,sec=0;if(VWPX[k])return VWPX[k];
  VW.forEach(function(v){if(!(v.raw.pace&&+v.raw.pace_seconds>0))return;sec=+v.raw.pace_seconds;D+=vwRide(v).D*Math.pow(2,vwCamera(v).zoom-z0)});return (VWPX[k]=sec>0&&D>1?D/sec:0)}
function vwSteady(v){var a=v.t0,b=v.t1,R=v.raw,sec=+R.seconds,N=3000,dt=(b-a)/N,q=vwRide(v),D=q.D,ds=q.ds;
  if(D<1)return null;
  if(!(sec>0)&&R.pace)sec=D/Math.max(1,(+R.pace_seconds>0&&vwPagePx())||+(OR.march_px_second||60));   // pace (Fix 11): the fastest force on the move crosses the screen at the page's own speed (SR-65)
  var cost=ds.map(function(d){return sec*d/D}),hold={},stands=[],tight=[],gap=+R.space_seconds||0;   // the wall seconds of each slice of the clock (a wait: none)
  function jOf(m){return Math.max(0,Math.min(N,Math.round((m-a)/dt)))}
  function wAt(m){var j=jOf(m),w=0;for(var k=0;k<j;k++)w+=cost[k]+(hold[k]||0);return w+(hold[j]||0)}
  /* space_seconds (Fix 11, 15 Dec 2026; Morgan: "There is far too much delay between each movement", and two seconds an event, D-222): each
     numbered line comes on at least that long after the one before. The time comes from the waits between the two (the clock runs through
     them while the forces stand, as they did). Where two fall at one moment and every force stands, the clock waits (stands); where a force is on
     the move between them it is never halted (SR-65): the number comes on when the clock reaches it, sooner than the spacing (tight). */
  var bw={};if(gap>0){var nl=v.lines.filter(function(x){return x.kind!=='heading'&&x.n!=null&&x.tie}).sort(function(p,q){return p.m-q.m||p.j-q.j}),ms=nl.map(function(x){return x.m});
    if(nl.length)bw[nl[0].key]=wAt(ms[0]);
    for(var i=1;i<ms.length;i++){bw[nl[i].key]=null;var e=wAt(ms[i-1])+gap-wAt(ms[i]);if(e<=1e-6){bw[nl[i].key]=wAt(ms[i]);continue}var j0=jOf(ms[i-1]),j1=jOf(ms[i]),rest=[];for(var k=j0;k<j1;k++)if(!ds[k])rest.push(k);
      if(rest.length){rest.forEach(function(k){cost[k]+=e/rest.length});bw[nl[i].key]=wAt(ms[i]);continue}
      if(!ds[Math.max(0,j1-1)]&&!ds[Math.min(N-1,j1)]){hold[j1]=(hold[j1]||0)+e;stands.push({m:ms[i],s:e});bw[nl[i].key]=wAt(ms[i]);continue}   // two lines at one moment while every force stands: the clock waits, and nothing that moves is stopped
      tight.push({m:ms[i],gap:gap-e});bw[nl[i].key]=wAt(ms[i])}}   // each number's moment on the wall clock, taken as it is placed: a wait added for a later one at the same moment comes after it   // a force on the move between them: never halted (SR-65); the number comes on when the clock reaches it, sooner than the spacing (reported)
  var P=[[0,a]],w=0,last=a;for(var j=0;j<=N;j++){var t0=a+j*dt;if(hold[j]){if(last<t0-1e-9){P.push([w,t0]);last=t0}w+=hold[j];P.push([w,t0])}if(j===N||!(cost[j]>0))continue;if(last<t0-1e-9){P.push([w,t0])}w+=cost[j];P.push([w,t0+dt]);last=t0+dt}P.push([w,b]);
  var born=[];v.lines.forEach(function(x){if(x.kind==='heading'||x.n==null||!x.tie)return;var ww=0;
    if(gap>0)ww=bw[x.key]!=null?bw[x.key]:wAt(x.m);else for(var j=1;j<P.length;j++){var A=P[j-1],Z=P[j];if(x.m<=Z[1]+1e-9){ww=Z[1]>A[1]&&Z[0]>A[0]?A[0]+(Z[0]-A[0])*Math.max(0,x.m-A[1])/(Z[1]-A[1]):Z[0];break}ww=Z[0]}
    born.push({w:ww,keys:[x.key],g:v.grow||null,sh:v.grow||null})});   // grow_seconds (Fix 7): each half of the grow and shrink
  return {P:P,total:w,born:born,pxs:sec>0?D/sec:0,stands:stands,tight:tight}}   // pxs: the force's one speed on the screen, px a second (ahead_seconds, Fix 7)
function vwAt(pl,e){var P=pl.P;if(e<=0)return P[0][1];for(var j=1;j<P.length;j++)if(P[j][0]>=e){var A=P[j-1],Z=P[j],f=Z[0]>A[0]?(e-A[0])/(Z[0]-A[0]):1;return A[1]+(Z[1]-A[1])*f}return P[P.length-1][1]}
/* a step: the view (i < the number of views) or the end gate (i = the number of views). mode: play (from the view's first moment), complete
   (at its last, every number on: going back), instant (as play, with no ease: the page opening) */
function vwGo(i,mode){var n=VW.length,G=gateEnd();if(i<0||i>n||(i===n&&!G))return;var prev=vwI,old=VW[Math.min(Math.max(prev,0),n-1)],bx0=$('vwbox');vwScr=null;if(bx0)bx0.scrollTop=0;   // every step's box, the gate's too, starts at its top (Fix 7)
  vwI=i;panelKey='';orSel=null;sel=null;closeSummary();gateHeld=null;clk.setPlaying(false);prHeld=false;vwBoxOp(1);
  if(i===n){vwSt={gate:true,phase:'end',mode:'complete'};
    if(prev!==n-1){var lv=VW[n-1];if(lv.raw.base&&base.id!==lv.raw.base){var c1=mv.map.getCenter(),z1=mv.map.getZoom();setBase(lv.raw.base,false,null,true);mv.map.jumpTo({center:c1,zoom:z1})}vwWorld(lv);vwBoxKey='';vwBar();vwBox();mv.map.jumpTo(vwAim(lv));clk.setTime(lv.t1)}   // the gate holds the last view's picture, from whichever step it is reached (13 Dec 2026)
    vwBar();vwBox();if(sheet)sheet.open();if(pane)pane.show();mv.kick();return}
  var v=VW[i],now=Date.now();
  if(v.raw.base&&base.id!==v.raw.base){var c0=mv.map.getCenter(),z0=mv.map.getZoom();setBase(v.raw.base,false,null,true);mv.map.jumpTo({center:c0,zoom:z0})}
  vwWorld(v);   // past_edge (Fix 5): this view's map is not stopped at its period map's edge; every other view keeps the edge
  mv.map.stop();
  if(prev!==i||mode!=='complete')Object.keys(VN).forEach(function(k){if(k.split(':')[0]===String(i))delete VN[k]});
  vwSt={i:i,mode:mode==='complete'?'complete':'play',phase:'ease',off:{}};vwBoxKey='';vwBar();vwBox();
  var cam=vwAim(v),dur=Math.max(0,1000*(v.raw.ease_seconds!=null?+v.raw.ease_seconds:2.5));
  if(mode==='instant'||!dur){mv.map.jumpTo(cam);dur=0}else mv.map.easeTo({center:cam.center,zoom:cam.zoom,duration:dur,easing:function(f){return f*f*(3-2*f)}});
  vwSt.until=now+dur;vwSt.cam=cam;if(v.raw.run_on&&dur){vwSt.fadeIn=dur;vwSt.easeAt=now;vwBoxOp(0)}   // run_on (Fix 11): the box fades in while the camera eases
  clk.setTime(vwSt.mode==='complete'?v.t1:v.t0);mv.kick()}
function vwNext(){var n=VW.length,G=gateEnd(),s0=vwSt;if(s0&&!s0.gate&&s0.mode==='play'&&s0.phase==='end'&&vwRunsOn(s0.i)&&s0.fadeAt==null){s0.fadeAt=Date.now();s0.held=false;mv.kick();return}
  if(s0&&s0.G){vwGo(vwI+1,'play');return}if(vwI<n){var M=vwGateAfter(vwI);if(M){vwGateGo(M);return}}   // Fix 16: a gate inside the page comes after its view, and the next view after it
  if(vwI<n-1||(vwI===n-1&&G)){vwGo(vwI+1,'play');return}if(NXT)openLink(NXT.id)}
function vwBack(){if(vwSt&&vwSt.G){vwGo(vwI,'complete');return}if(vwI>0){var M=vwGateAfter(vwI-1);if(M){vwGateGo(M);return}vwGo(vwI-1,'complete');return}var pv=vwPrevLink();if(pv)openLink(pv.id)}   // Fix 16: Back from a gate inside the page shows its view whole; Back from the view after it, the gate   // Fix 11: Back on the first view opens the page before it in the chapter, where there is one
function vwStep(){if(vwGone&&vwGone.at!=null)return false;var s=vwSt,now=Date.now(),sc=vwScrollStep(now);if(!s||s.gate)return vwAnim(now)||sc;var v=VW[s.i];
  if(s.phase==='ease'){if(now<s.until){if(s.fadeIn)vwBoxOp(Math.min(1,(now-s.easeAt)/s.fadeIn));return true}if(s.fadeIn)vwBoxOp(1);s.phase=(s.mode==='complete'||(v.t1-v.t0<1e-6&&!v.beat))?'end':'play';if(s.phase==='play'){s.plan=vwPlan(v);s.start=now;if(!s.plan)s.phase='end';else if(s.ffq){s.ffq=0;vwFf(-1)}}vwBoxKey='';panelKey='';vwBox()}   // a picture in beats (Fix 5) plays its beats too
  vwProg();var anim=vwAnim(now);
  if(s.phase==='play'&&s.ff){var q=Math.min(1,(now-s.ff.at)/s.ff.ms);s.start=now-1-1000*(s.ff.from+(s.ff.to-s.ff.from)*ease(q));if(q>=1)s.ff=null}   // D-498: the quick run to the next numbered event
  if(s.phase==='play'){var e=(now-s.start)/1000;s.plan.born.forEach(function(b){if(b.w<=e){if(b.k!=null)s.beat=Math.max(s.beat!=null?s.beat:-1,b.k);b.keys.forEach(function(k){if(!VN[k])VN[k]={born:s.start+b.w*1000,g:b.g,sh:b.sh}})}});
    if(e>=s.plan.total){s.phase='end';panelKey='';vwPan(v,s,now);if(vwRunsOn(s.i))mv.kick()}clk.setTime(s.phase==='end'?v.t1:vwAt(s.plan,e));vwBox();return false}   // the box after the clock (Fix 7): before, the last step set the clock to the view's end after the box was drawn, so the last line (View 3's 8, Charlotte) never lit   // at the end, a box scroll just begun (vwKeep) still wants its frames   // setTime asks for the next frame itself: asking again here would double the frames each time
  if(s.phase==='end'&&s.mode==='play'&&vwRunsOn(s.i)){if(s.endAt==null)s.endAt=now;var hd=1000*(v.raw.run_on_seconds!=null?+v.raw.run_on_seconds:3),fd=1000*(v.raw.fade_out_seconds!=null?+v.raw.fade_out_seconds:1);
    if(s.fadeAt==null){if(now-s.endAt<hd)return true;if(prOn){s.held=true;return anim||sc||vwFading(v,now)}s.fadeAt=now}   // presenter mode holds here, once a view, until Right (BP-51)
    var f=Math.min(1,(now-s.fadeAt)/Math.max(1,fd));vwBoxOp(1-f);if(f>=1){var M=vwGateAfter(s.i);if(M)vwGateGo(M);else vwGo(s.i+1,'play')}return true}   // Fix 16: or into the gate after it
  return anim||sc||s.phase!=='end'||!!(s.pan&&now<s.pan.until)||vwFading(v,now)}
/* run_on (Fix 11, 15 Dec 2026; Morgan: "Show the consolidated info box for 3 seconds after the last event, fade out the info box, then transition to
   the new info box for the next section"): a view that runs on goes to the next by itself, never past the last view (the gate or the next page
   waits for Next). vwBoxOp: the box's opacity (whole: no style at all, as on every other page). */
function vwRunsOn(i){var v=VW[i];return !!(v&&v.raw.run_on&&i<VW.length-1)}
function vwBoxOp(o){[$('vwbox'),$('vwcard')].forEach(function(el){if(!el)return;var x=o>=0.999?'':Math.max(0,o).toFixed(3);if(el.style.opacity!==x)el.style.opacity=x})}
/* end_fit (Fix 5): the one slow move, after the last beat of a view played through (never on Back, which shows the view at its own camera) */
function vwPan(v,s,now){if(!v.raw.end_fit||s.mode!=='play')return;var cam=vwAim(v,true),dur=1000*(v.raw.end_seconds!=null?+v.raw.end_seconds:6);
  s.pan={until:now+dur,cam:cam};mv.map.easeTo({center:cam.center,zoom:cam.zoom,duration:dur,easing:function(f){return f*f*(3-2*f)}})}
function vwFading(v,now){if(!v.fade&&!v.move)return false;var on=false;v.fixed.forEach(function(f){var x=VN[f.x.key];if(((v.fade&&v.fade[f.k.id])||f.move)&&x&&x.born&&now-x.born<(v.beat+(f.x.longer||0))*1000+50)on=true});return on}   // a fading line, or a force on its move (Fix 7), wants the next frame
function vwAnim(now){var any=false;Object.keys(VN).forEach(function(k){var x=VN[k],b=x.born,g=(x.g||O_SC.grow||1.6)*1000,sh=(x.sh||O_SC.shrink||1.6)*1000;if(b&&now-b<g+sh)any=true});return any}
function vwScale(k,now){var x=VN[k];if(!x||!x.born)return 1;var f=now-x.born,g=(x.g||O_SC.grow||1.6)*1000,sh=(x.sh||O_SC.shrink||1.6)*1000,S2=O_SC.scale||2.3;if(f<0)return 1;if(f<g)return 1+(S2-1)*oEase(f/g);if(f<g+sh)return S2-(S2-1)*oEase((f-g)/sh);return 1}
function vwTieAt(x,T){T=T||x.tie;if(!T)return null;
  if(T.kind==='clash'){var a=CL_AT[T.c.id];return a?{p:a,side:true}:null}
  if(T.kind==='step'){var g=geo(T.k,'g');return g?{p:S(cen(g)),side:true}:null}
  if(T.kind==='place')return {p:S(T.p.p),side:true};   // place:<id> (Fix 11): beside a place's mark (Cheraw, where no force of the page stands)
  if(T.kind==='route'){var V=T.k.via;if(!V||V.length<2)return null;return {p:WM.along(V.map(S),0.5).p,side:false}}
  if(T.kind==='intent'){var I=INT_PTS[T.x.it.id];if(vwPlanMarks())return I?{p:VW_SYM[T.x.tr.id]||I.pts[0],side:true}:null;return I&&I.full?{p:WM.along(I.pts,0.5).p,side:false}:null}
  return null}
var VW_SYM={};   // where each force's symbol stands in this drawing (plan_marks): crowded symbols are set out on a ring, off their places
var VW_OFF=[[16,-15],[-16,-15],[17,13],[-17,13],[0,-24],[0,24],[28,0],[-28,0],[0,-34],[-30,-18],[30,-18],[-30,20],[30,20],[0,36],[-42,0],[42,0]];   // the last eight (Fix 13): a step further out, tried only where the first eight are all taken (a phone), where the number used to fall back on the first and lie on its own force
function vwRoutes(){var v=vwCur();if(!v||!v.fixed.length||landing)return '';var s=vwSt||{};if(s.phase==='ease')return '';var h='',w=compact?3:4,now=Date.now();
  v.fixed.forEach(function(f){var VV=f.V||f.k.via;if(!vwShown(v,f.x)||!VV||VV.length<2)return;var op=0.85;
    var pts=(f.V||f.k.via).map(S);
    if(f.move){var mf=vwMoveF(v,v.move[f.tr.id]),fd=f.V?f.fd:v.fade&&v.fade[f.k.id];if(mf<0||(fd&&mf>=2))return;   // move_routes (Fix 7): the line follows the force as it goes, behind it; then it fades (fade_routes) or stays
      if(mf<1){if(mf<=0.005)return;pts=subPath(pts,vwMoveE(mf))}
      else if(fd){var e=(mf-1)*v.beat;if(e>=v.fadeS)return;op*=Math.max(0,1-e/v.fadeS)}}   // with no fade the line stays whole once he has arrived, as a fixed line does
    else if(v.fade&&v.fade[f.k.id]){var x=VN[f.x.key];if(!x||!x.born)return;var e=(now-x.born)/1000,h0=v.beat-v.fadeS;if(e>=v.beat)return;if(e>h0)op*=Math.max(0,1-(e-h0)/v.fadeS)}   // fade_routes (Fix 5): held for its beat, gone before the next number (and on Back)
    var d=pts.map(function(p,j){return (j?'L':'M')+f1(p[0])+' '+f1(p[1])}).join(''),c=look(f.tr).col;
    h+='<g class="trail vwfix" data-route="'+esc(f.k.id)+'" opacity="'+op.toFixed(3)+'" style="pointer-events:none" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="'+d+'" stroke="var(--u-halo)" stroke-width="'+(w+3)+'"/><path d="'+d+'" style="stroke:'+c+'" stroke-width="'+w+'"/></g>'});
  return h}
function vwSvg(L){var v=vwCur();if(!v||landing)return '';var s=vwSt||{},now=Date.now(),h='',R=11,z=mv.size(),put=[];
  if(s.phase==='ease')return '';   // the numbers wait for the camera, on Back too (Fix 5)
  /* Fix 18 (16 Dec 2026, Morgan: "Make 'Supply' number 6 and show number 6 on the map near Oliphant's Mill and Salisbury"): a line tied to several
     places (ties of kind place only) has its number at each of them; any other line has one number, at its first tie, as before. */
  if(v.raw.plan_marks)h+=vwPlanWords(L,put,true);
  v.lines.forEach(function(x){if(x.n==null||!x.tie||x.kind==='group'||!vwShown(v,x))return;var pls=x.ties.filter(function(T){return T.kind==='place'});(pls.length>1?pls:[x.tie]).forEach(function(T,ti){var at=vwTieAt(x,T),ok=x.key+(ti?'+'+ti:'');if(!at)return;var p=at.p,o=s.off&&s.off[ok];
    if(at.side&&!o){o=VW_OFF[0];for(var j=0;j<VW_OFF.length;j++){var c=[p[0]+VW_OFF[j][0],p[1]+VW_OFF[j][1]],r=[c[0]-R,c[1]-R,c[0]+R,c[1]+R];if(!L.hit(r)&&!put.some(function(u){return Math.hypot(u[0]-c[0],u[1]-c[1])<2*R+2})){o=VW_OFF[j];break}}if(s.off)s.off[ok]=o}
    if(!at.side)o=[0,0];var cx=p[0]+o[0],cy=p[1]+o[1];put.push([cx,cy]);if(cx<-20||cy<-20||cx>z.w+20||cy>z.h+20)return;
    var k=vwScale(x.key,now);if(VN[x.key])VN[x.key].peak=Math.max(VN[x.key].peak||1,k);var ring=k>1.02?Math.min(1,(k-1)/Math.max(0.01,(O_SC.scale||2.3)-1)):0;L.keep([cx-R-2,cy-R-2,cx+R+2,cy+R+2]);
    mv.hits.push({id:'N:'+x.key,r:[cx-R*k,cy-R*k,cx+R*k,cy+R*k]});
    h+='<g class="vwmk" transform="translate('+f1(cx)+' '+f1(cy)+')">'+(ring?'<circle r="'+f1(R*k*1.55)+'" fill="#f2a900" fill-opacity="'+(0.22*ring).toFixed(3)+'" stroke="#f2a900" stroke-width="3" stroke-opacity="'+ring.toFixed(2)+'"/>':'')+
      '<g transform="scale('+k.toFixed(3)+')"><circle r="'+(R+2)+'" fill="var(--u-halo)"/><circle r="'+R+'" fill="#2b2724"'+(x.lk?' style="fill:'+x.lk.col+'"':'')+'/><text text-anchor="middle" y="4.6" style="font-size:13px;font-weight:700;fill:#fff;stroke:none">'+x.n+'</text></g></g>'})});
  if(v.raw.plan_marks)h+=vwPlanWords(L,put,false);
  return h.replace(/<circle /g,'<circle class="os" ')}
/* plan_marks (25 Dec 2026, the Trenton chapter, D-475; Morgan: "Plan numbers beside the force"): in this view a plan's number stands beside its force's
   symbol, not halfway along the arrow, and the arrow carries the one word "plan" (or "hope") on its line in place of the force's name and the word at its
   head, where the names of plans with one aim lay on each other. An arrow too short to carry its word has it beside the line. */
/* old: the words that have their place already are put down before the numbers, so that none moves when the next number comes on */
function vwPlanWords(L,put,old){var h='',off=(vwSt&&vwSt.off)||{},one={};INT_SEEN.forEach(function(q){var I=INT_PTS[q.intent],kp='w:'+q.intent;if(one[q.id])return;one[q.id]=1;   // two plans of one force carry the word once (D-492)
    if(!I||!I.full||(off[kp]!=null)!==old)return;var n=plen(I.pts),w=q.kind.length*7.4+6,R=13,pick=null,C=[];
    var free=function(c){var r=[c[0]-w/2,c[1]-7,c[0]+w/2,c[1]+7];return !L.hit(r)&&!put.some(function(u){return Math.abs(u[0]-c[0])<R+w/2&&Math.abs(u[1]-c[1])<R+7})};
    var at=function(f,off){var a=WM.along(I.pts,f).p,b=WM.along(I.pts,Math.min(1,f+0.02)).p,dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1;return [a[0]-dy/l*off,a[1]+dx/l*off]};
    if(n>=w+44)[0.5,0.42,0.58,0.34,0.66,0.26,0.74].forEach(function(f){C.push(at(f,0))});[18,26,34,44,56].forEach(function(o){[0.5,0.3,0.7,0.1,0.9].forEach(function(f){C.push(at(f,o));C.push(at(f,-o))})});
    if(old)pick=C[Math.min(off[kp],C.length-1)];else{var j=0;for(var i=0;i<C.length&&!pick;i++)if(free(C[i])){pick=C[i];j=i}if(!pick)pick=C[0];off[kp]=j}L.keep([pick[0]-w/2,pick[1]-7,pick[0]+w/2,pick[1]+7]);
    h+='<text class="lm vwplan" text-anchor="middle" style="pointer-events:none;font:italic 600 14px var(--body);fill:'+look(B.track(q.id)).col+'" x="'+f1(pick[0])+'" y="'+f1(pick[1]+4)+'">'+esc(q.kind)+'</text>'});return h}
function vwPlanMarks(){var v=vwOn?vwCur():null;return !!(v&&v.raw.plan_marks)}
function vwClock(){var v=vwCur();if(!v)return;var R=v.raw,a=R.clock||oDay(B.isoOf(Math.floor(t+1e-6))),b=R.clock?(R.clock_note||''):'',c=$('clock'),d=$('clockdate');if(c.textContent!==a)c.textContent=a;if(d.textContent!==b)d.textContent=b}
function vwPaneKey(){var v=vwCur(),st=v?vwState(v):[];return 'vw|'+vwI+'|'+st.join(',')+'|'+vwPhone()}
function vwPrevLink(){return LINKS.filter(function(x){return x.kind==='previous'})[0]||null}   // Fix 11: a page in views that has a page before it in the chapter (the campaign: Cowpens)
function vwSrc(ids){return ids.length&&!smallScreen()?'<div class="vwsrc">'+chSrc(ids)+'</div>':''}
function vwPaneHtml(){var v=vwCur();if(!v)return '';var pv=vwPrevLink(),st=vwState(v),h=(pv?'<div class="cbl"><span class="eyebrow">Before this, in the chapter</span><button data-lnk="'+esc(pv.id)+'">'+esc(pv.name)+' <span class="cbs">'+esc(lspan(pv))+'</span><span class="cbg">&larr; Open it '+(linkAt(pv)===pv.to?'where it ends':'at '+esc(lday(linkAt(pv).slice(0,10))))+'</span></button></div>':'')+'<div class="eyebrow">'+esc(vwWord(v))+' '+chsNo(v)+' of '+(CHS||VW).length+(v.raw.dates?' &middot; '+esc(v.raw.dates):'')+'</div><h2>'+esc(v.title)+'</h2>',all={};
  v.sources.forEach(function(s){all[s]=1});
  if(v.text)String(v.text).split(/\n+/).forEach(function(l){l=l.trim();if(l)h+='<p class="sumtx">'+vwTx(l.replace(/^[-•] /,''))+'</p>'});
  if(v.lines.length){h+='<div class="vwpl">';v.lines.forEach(function(x,j){x.sources.forEach(function(s){all[s]=1});
      h+=vwLineHtml(x,st[j])+vwSrc(x.sources);
      if(x.kind==='group'){var cs=x.ties.filter(function(T){return T.kind==='clash'}).map(function(T){return T.c}).sort(function(a,b){return a.t-b.t});
        if(cs.length){h+='<ul class="vwraids">';cs.forEach(function(c){var R=c.raw,e=OEVR[R.event]||{};(R.sources||[]).forEach(function(s){all[s]=1});
          h+='<li><button data-orev="'+esc(R.event||'')+'">'+oIcon(c)+'<span><b>'+esc(e.name||R.place||c.id)+'</b>, '+esc(oWhen(e))+': '+esc(oResult(R))+'</span></button>'+(smallScreen()?'':'<div class="vwsrc">'+chSrc(R.sources||[])+'</div>')+'</li>'});h+='</ul>'}}});h+='</div>'}
  if(v.raw.pane_events){var les=B.events.filter(function(e){return e.t>=v.t0-1e-6&&e.t<=v.t1+1e-6});   // pane_events (Fix 11): the view's every event, and all of the page's, each a button to its view
    h+='<h3>'+esc(v.raw.pane_events===true?'In this view':String(v.raw.pane_events))+'</h3>'+(les.length?'<ul class="evl">'+les.map(function(e){return oEvItem(e,false)}).join('')+'</ul>':'');
    if(B.events.length){h+='<details class="evs"'+(evOpen?' open':'')+'><summary>All events: jump to one</summary><ul class="evl">'+B.events.map(function(e){return oEvItem(e,false)}).join('')+'</ul></details>'}}
  var ids=Object.keys(all);if(ids.length&&!smallScreen())h+='<details class="evs"><summary>Sources ('+ids.length+')</summary>'+oSrc(ids)+'</details>';
  return h}
function vwPick(evid){var e=B.events.filter(function(x){return x.id===evid})[0];if(!e)return;var k=-1;VW.forEach(function(v,i){if(k<0&&e.t>=v.t0-1e-6&&e.t<=v.t1+1e-6)k=i});if(k<0)return;   // an event in the pane (Fix 11): its view, whole, and its clash's detail
  vwGo(k,'complete');var c=oClashOf(evid);if(c){orSel='C:'+c.id;panelKey=''}mv.kick()}
function vwStart(){vwInit();if(!VW.length)return;vwOn=true;landing=false;setFollow(false);goal=null;var fb=$('bFollow');if(fb){fb.hidden=true;if(OPT)$('osFollow').hidden=true}setOKey(false);
  var m=/[#&]vw=(\d+)/.exec(String(location.hash||'')),i=m?Math.max(0,Math.min(VW.length,+m[1]-1)):0,cs=m&&CHS?CHS.filter(function(x){return x.n===+m[1]&&chsMine(x)&&x.view})[0]:null;if(cs)i=cs.view-1;   // #vw=4 opens the chapter's view 4 where this page holds it; #vw=1 its own first
  ['zfit','z11'].forEach(function(k){var e=$(k);if(e)e.addEventListener('click',vwMoved)});
  vwBar();vwBox();vwGo(i,i?'complete':(VW[0].raw.run_on?'play':'instant'));   // a view that runs on (Fix 11) opens with the camera's ease from the page's opening view
  var bl0=document.querySelector('.bl'),rf0=0;if(bl0&&window.ResizeObserver)new ResizeObserver(function(){if(!vwOn||rf0)return;rf0=requestAnimationFrame(function(){rf0=0;vwFit();vwKeep($('vwbox'))})}).observe(bl0);   // the box is fitted above the bottom-left stack; refit when the stack grows or shrinks (the Key button, the clock card), 13 Dec 2026
  window.addEventListener('keydown',function(e){if(!vwOn||prOn)return;var tg=(e.target&&e.target.tagName)||'';if(tg==='INPUT'||tg==='TEXTAREA'||tg==='SELECT'||e.metaKey||e.ctrlKey||e.altKey)return;var k=e.key;
    if(tg==='BUTTON'&&(k===' '||k==='Enter'))return;
    if(k===' '||k==='ArrowRight'||k==='PageDown'){vwNext();e.preventDefault();e.stopPropagation()}else if(k==='ArrowLeft'||k==='PageUp'){vwBack();e.preventDefault();e.stopPropagation()}else if((k===']'||k==='[')&&ffHas()){if(k===']')ffGo();else ffBack();e.preventDefault();e.stopPropagation()}},true);
  var rz=0;window.addEventListener('resize',function(){clearTimeout(rz);rz=setTimeout(function(){if(!vwOn)return;vwBar();vwBoxKey='';vwBox();vwFit();var v=VW[Math.min(vwI,VW.length-1)];if(v&&vwSt&&!vwSt.gate){mv.map.jumpTo(vwAim(v,!!vwSt.pan))}mv.kick()},200)})}

/* ---------- the event buttons (26 Dec 2026, D-498, SR-74; Morgan: "There needs to be an ability to fast forward through each of the events if a viewer
   wants to review them quickly", then "Next event button" and "Every map with numbered events") ----------
   Every page with a box of numbered events (a page in views, or a battle's key events) has two buttons in the bar. Next event: the page's own play is run
   quickly, in about a second and never slower than it would have gone, to the next numbered line, and goes on from there at its own pace; the forces cross the
   ground between, none is skipped over. Pressed again on the way it aims at the event after. After the last event it runs to the end of the view or the battle,
   and at the end it does what Next does. The other button goes back to the event before (or to the start of this one, once it has played a little), and plays
   on from there. The camera keeps its rule: it moves only between views and between a battle's stretches, and the run waits for it. */
function ffHas(){if(KS)return KS.lines.some(function(x){return x.n!=null});return VW.some(function(v){return v.lines.some(function(x){return x.n!=null&&x.kind!=='heading'})})}
var FFE=null;
function ffPlace(){if(!ffHas())return;var ph=vwPhone(),g=FFE,n=$('vwnext'),st=$('step'),cd=$('vwcard');   // beside Next, or beside a battle's own buttons; on a phone, where the bar is full, on the map at the end of the one-line card
  if(!g){g=FFE=document.createElement('span');g.className='ffg';g.innerHTML='<button class="ffb" id="ffback" aria-label="Back one event" title="Back one event"><svg viewBox="0 0 16 16"><path d="M2 3v10M9 3L4 8l5 5zM15 3l-5 5 5 5z"/></svg></button><button class="ffb" id="ffgo" aria-label="Next event" title="Run quickly to the next event"><span>Next event</span><svg viewBox="0 0 16 16"><path d="M14 3v10M7 3l5 5-5 5zM1 3l5 5-5 5z"/></svg></button>';
    g.addEventListener('click',function(e){var q=e.target.closest('button');if(!q)return;if(q.id==='ffgo')ffGo();else ffBack()});document.querySelector('.app').classList.add('ffon')}
  g.classList.toggle('onmap',ph);if(ph){if(g.parentNode!==wrap)wrap.appendChild(g);if(cd&&cd.style.top)g.style.top=cd.style.top}
  else{g.style.top='';if(vwOn){if(n&&g.nextSibling!==n)n.parentNode.insertBefore(g,n)}else if(st&&g.previousSibling!==st)st.insertAdjacentElement('afterend',g)}}
function ffGo(){if(KS)kbFf();else if(vwOn)vwFf()}
function ffBack(){if(KS)kbFb();else if(vwOn)vwFb()}
function ffMs(sec){return Math.max(200,Math.min(1000,sec*400))}   // the run's length for a stretch that plays `sec` seconds
function vwBorn(v,pl){var n={};v.lines.forEach(function(x){if(x.n!=null)n[x.key]=1});return pl.born.filter(function(b){return b.keys.some(function(k){return n[k]})}).map(function(b){return b.w}).sort(function(a,b){return a-b})}
function vwFf(at){var s=vwSt;if(!s||s.gate||s.mode!=='play'||s.phase==='end'){vwNext();return}
  if(s.phase==='ease'){s.ffq=1;return}   // asked for while the camera eases: as soon as it stops
  var now=Date.now(),e=(now-s.start)/1000,a=at!=null?at:s.ff?s.ff.to:e,to=s.plan.total;vwBorn(VW[s.i],s.plan).some(function(w){if(w>a+0.02){to=w;return true}return false});
  s.ff={at:now,from:e,to:Math.max(e,to),ms:ffMs(to-e)};mv.kick()}
function vwFb(){var s=vwSt;if(!s||s.gate||s.phase==='ease'){vwBack();return}var v=VW[s.i],now=Date.now();if(!s.plan)s.plan=vwPlan(v);if(!s.plan){vwBack();return}
  var W=vwBorn(v,s.plan),i=ffPrev(s,W,s.phase==='end'?s.plan.total:(now-s.start)/1000,1,now);if(i<0){vwBack();return}
  if(s.pan){mv.map.stop();mv.map.jumpTo(vwAim(v));s.pan=null}   // an end_fit had moved the camera on: back to the view's own
  s.plan.born.forEach(function(b){if(b.w>=W[i]-1e-9)b.keys.forEach(function(k){delete VN[k]})});
  s.mode='play';s.phase='play';s.ff=null;s.beat=null;s.endAt=null;s.fadeAt=null;s.held=false;s.start=now-1-1000*W[i];vwBoxOp(1);vwBoxKey='';panelKey='';mv.kick()}
/* which event the back button means: this one, once it has played 1.5 s, else the one before; pressed again at once, the one before that (two events can lie close) */
function ffPrev(o,W,at,rate,now){var i=-1;W.forEach(function(w,j){if(w<=at+0.02*rate)i=j});if(o.fb&&now-o.fb.at<1500)i=Math.min(i,o.fb.i-1);else if(i>=0&&(at-W[i])/rate<=1.5)i--;o.fb={at:now,i:i};return i}
function kbFf(){var k=KS;if(kbOpening()||k.phase==='open'){k.ffq=1;kbGo();return}   // the opening gives way at once; the run starts when the camera has gone in
  if(t>=T1-1e-6){if(NXT)openLink(NXT.id);return}
  var a=k.ff,n=prNext(a?a.to:t),r=ffPace(t);k.ff=null;k.ff={from:t,to:n==null?T1:n,seen:t,r:0};k.ff.r=(k.ff.to-t)/(ffMs((k.ff.to-t)/r)/1000);if(!clk.playing)clk.setPlaying(true);mv.kick()}
function ffPace(v){var q=KS.ff;KS.ff=null;var r=clkRate(v);KS.ff=q;return r||P.rate||1}   // the battle's own pace at v
/* the run is the battle's own clock at a quicker pace: it gathers speed, slows to the event and never overruns it, and waits, as in play, while the camera moves */
function kbRunRate(v,n){var q=KS.ff,p=Math.max(0,Math.min(1,(v-q.from)/Math.max(1e-6,q.to-q.from)));return Math.max(n,Math.min(1.35*q.r*Math.max(0.25,6*p*(1-p)),n+Math.max(0,q.to-v)/0.1))}
function kbRun(pl){var k=KS,q;if(k.ffq&&k.phase==='run'){k.ffq=0;kbFf()}q=k.ff;if(!q)return;if(!pl&&!clk.playing||t<q.seen-1e-6){k.ff=null;return}
  holdUntil=0;SKIP.forEach(function(x){if(x.note&&q.seen<x.b&&t>=x.b)toast(x.note)});q.seen=t;if(t>=q.to-1e-4)k.ff=null}
function kbFb(){var k=KS;if(kbOpening()||k.phase==='open')return;var L=k.lines,i=ffPrev(k,L.map(function(x){return x.m}),t,ffPace(t),Date.now());if(i<0){restart();return}
  k.ff=null;k.gl={};L.forEach(function(x){if(x.m>=L[i].m-1e-9)delete VN[x.key]});k.lt=L[i].m-1e-4;lastW=null;clk.setTime(L[i].m);if(!clk.playing)clk.setPlaying(true);panelKey='';mv.kick()}

/* ---------- a battle with a box of key events (Fix 14, 16 Dec 2026, the Greene chapter: Cowpens) ----------
   Morgan, 15 Dec: "Start the battle of Cowpens zoomed out like the previous map, with the other units on the map. Then zoom in quickly to Cowpens and
   begin the sequence." "Build info box on left hand side with key events." The chapter file gives the page an `event_view` (docs/chapter-file.md); a page
   opened without the chapter has none, and nothing here runs. The battle keeps its clock, its time bar, its pane and its menus:
   - the opening (phase open): the window of the page before, with the forces and posts of that day, each at a row some page already has;
   - Play: the opening stands hold_seconds (hold), one eased move of zoom_seconds goes in to the field (zoom), and only then does the clock start (run).
     The two forces of this battle give way to its own units as the field comes up; the others stay where they are and go out of the window;
   - the camera stands still inside each stretch of `cameras` and moves only where the next one starts; the clock waits while it moves, so no unit moves
     while the camera does. + and -, a drag and the Follow button work as before;
   - one box on the left, up from the opening to the end: a line a key event, pale until the clock reaches it, the latest one lit; the same number comes
     on at the event's own position row, grows and shrinks once, and stays, clear of every symbol and line (a thin line runs to its spot from further out);
   - `approach`: a force that is not drawn until a moment; there the clock steps on, and it comes on where its rows put it with its road drawn behind it;
   - presenter mode holds once, on the opening; then the battle plays through to its end. Right and Left step between the key events.
   On a phone there is no box over the map: a one-line card names the latest key event, and the lines are in the pane. */
function kbInit(){var of={};B.tracks.forEach(function(tr){tr.k.forEach(function(k,i){if(k.g&&!of[k.id])of[k.id]={tr:tr,k:k,i:i}})});
  KS={phase:'open',at:0,sec:-1,mv:null,lt:null,ap:0,go:false,off:{},key:'',fr:[],pr:[],mk:[],
    cams:KB.cameras.map(function(c){return {t:B.time(c.from),fit:c.fit}}),A:null,
    lines:KB.lines.map(function(x,j){return {j:j,key:'E:'+j,n:x.number,kind:'line',text:x.text,ties:[],m:B.time(x.at),sources:x.sources||[],row:x.row,ev:x.event,spot:of[x.row]?cen(of[x.row].k.g):null}})};
  kbInit2();
  var a=KB.approach,q=a&&B.track(a.track);if(q){var i=q.k.map(function(k){return k.id}).indexOf(a.row),p=q.k[i-1],k=q.k[i],ids={};[a.track].concat(a['with']||[]).forEach(function(id){ids[id]=1});
    KS.A={t0:B.time(a.from),t1:B.time(a.to),arr:p.t1+0.92*(k.t0-p.t1),set:k.t0,dep0:p.t1,row:k.id,via:k.via,s:+a.seconds,w:+(a.wait_seconds||0.5),dep:a.deploy_until?B.time(a.deploy_until):null,ds:+(a.deploy_seconds||0),ids:ids,id:a.track,col:{}};
    B.tracks.forEach(function(tr){if(tr.id!==a.track&&tr.k[0].id===a.row)KS.A.col[tr.id]=1})}}   // arr: a force on a route is at its end after 92 per cent of the move (move())
function kbOpening(){return landing||KS.phase==='hold'||KS.phase==='zoom'}
function kbCorners(f){return [[f[0],f[3]],[f[2],f[3]],[f[2],f[1]],[f[0],f[1]]]}
function kbCamOf(f){return mv.cameraFor(kbCorners(f),vwPad())}   // the ground beside the box, as a view's
function kbSec(v){var j=0;KS.cams.forEach(function(c,i){if(c.t<=v+1e-6)j=i});return j}
function kbOpenFit(){var f=KB.opening.fit;return mv.map.getContainer().clientWidth<600?[f[0]-0.08*(f[2]-f[0]),f[1],f[2],f[3]]:f}   // a phone: a little more ground to the west, so the name left of the westmost force is not cut
function kbView(){return (landing||KS.phase==='hold')?kbCamOf(kbOpenFit()):kbCamOf(KS.cams[KS.phase==='zoom'?0:kbSec(t)].fit)}
function kbNow(){var c=mv.map.getCenter();return {center:[c.lng,c.lat],zoom:mv.map.getZoom()}}
/* part of the way between two cameras: the zoom by e, the middle so that the ground zoomed in on keeps its place on the screen's way there (a straight pan would throw it off the screen) */
function kbMix(a,b,e){var A=vwMerc(a.center),Z=vwMerc(b.center),z=a.zoom+(b.zoom-a.zoom)*e,pa=Math.pow(2,-a.zoom),pb=Math.pow(2,-b.zoom),w=Math.abs(b.zoom-a.zoom)>0.05?(Math.pow(2,-z)-pb)/(pa-pb):1-e;
  return {center:vwUnmerc([Z[0]+(A[0]-Z[0])*w,Z[1]+(A[1]-Z[1])*w]),zoom:z}}
/* one step of the page: whether the clock must wait. Nothing here asks for the next frame (mv.kick inside a step doubles the steps each time): kbDraw does, from the drawing */
function clkRate(v){var kr=KS?kbRate(v):0;if(kr)return kr;var r=quietBase(v);return Math.min(r*quietMul(v,r)*(PM&&!ORI?pmBattle(v):1),bxCap(v))}   // the clock's own pace at v
function kbStep(){var k=KS,now=Date.now(),pl=clk.playing,A=k.A;
  if(k.phase==='open'){if(landing&&pl){landing=false;k.phase='hold';k.at=now;panelKey=''}else if(landing)return 0;else{k.phase='run';k.sec=-1}}
  if((k.phase==='hold'||k.phase==='zoom')&&Math.abs(t-T0)>1e-6){k.phase='run';k.sec=-1}   // the reader moved the clock
  if(k.phase==='hold'){if(!pl){k.phase='open';landing=true;k.go=false;panelKey='';return 0}
    if(k.go||(!prOn&&now-k.at>=1000*KB.hold_seconds)){k.go=false;k.phase='zoom';k.at=now;k.c0=kbNow();k.c1=kbCamOf(k.cams[0].fit);followK=1;fpause=0;goal=null}return 1}
  if(k.phase==='zoom'){var f=Math.min(1,(now-k.at)/(1000*KB.zoom_seconds));mv.map.jumpTo(f<1?kbMix(k.c0,k.c1,ease(f)):k.c1);if(f<1)return 1;k.phase='run';k.sec=0;k.lt=null}
  kbRun(pl);
  if(A&&pl&&k.lt!=null&&k.lt<A.t0-1e-9&&t>=A.t0-1e-9&&t<A.t1){lastW=null;k.ap=now;k.jump=true;k.lt=t;setTimeout(function(){k.jump=false;if(clk.playing)clk.setTime(A.t1)},0);return 1}   // the step: played over, never when the reader moves the clock
  if(pl&&k.lt!=null)k.lines.forEach(function(x){if(x.m>k.lt+1e-9&&x.m<=t+1e-9)VN[x.key]={born:now,g:0.9,sh:0.9}});
  if(k.lt!=null&&t<k.lt)k.lines.forEach(function(x){if(x.m>t+1e-9)delete VN[x.key]});
  k.lt=t;if(k.ap&&now-k.ap<KB_FADE)return 1;
  return k.mv||(pl&&follow&&!preset&&!goal&&!base.own&&followK===1&&now>=fpause&&k.sec!==kbSec(t))?1:0}
function kbDraw(){var now=Date.now();kbBox();if(vwScrollStep(now)||vwAnim(now)||KS.phase==='zoom'||KS.mv||(KS.ap&&now-KS.ap<KB_FADE)||KS.more){KS.more=false;mv.kick()}}   // at each drawing: the box, and the next frame while anything of its own is moving
var KB_FADE=600;   // ms over which a force of `approach` comes on; the clock waits
/* the camera inside the battle: still, but for one eased move where a stretch starts (or where the reader has moved the map or the clock) */
function kbCam(){var k=KS,now=Date.now();if(landing||k.phase!=='run')return false;if(!follow||preset){k.mv=null;return false}
  if(k.mv){var f=Math.min(1,(now-k.mv.at)/k.mv.ms);mv.map.jumpTo(f<1?kbMix(k.mv.a,k.mv.b,ease(f)):k.mv.b);if(f<1)return true;k.mv=null;return false}
  var s=kbSec(t);if(k.sec===s)return false;k.sec=s;var a=kbNow(),b=kbCamOf(k.cams[s].fit),p=vwMerc(a.center),q=vwMerc(b.center);
  if(Math.abs(a.zoom-b.zoom)<0.01&&Math.hypot(p[0]-q[0],p[1]-q[1])*512*Math.pow(2,b.zoom)<2){mv.map.jumpTo(b);return false}
  k.mv={at:now,ms:1000*(Math.abs(a.zoom-b.zoom)>3?KB.zoom_seconds:KB.move_seconds),a:a,b:b};return true}
function kbTouched(){KS.mv=null;if(KS.phase==='zoom'){KS.phase='run';KS.sec=-1}}
function kbReset(){KS.phase='open';KS.sec=-1;KS.mv=null;KS.lt=null;KS.ap=0;KS.go=false;KS.off={};KS.key='';KS.gl={};VN={};setTimeout(function(){kbBox()},0)}
function kbGo(){if(landing){landing=false;KS.phase='hold';KS.at=Date.now();KS.go=true;panelKey='';clk.setPlaying(true);return true}if(KS.phase==='hold'){KS.go=true;mv.kick();return true}return KS.phase==='zoom'}   // presenter mode: Right on the opening goes in at once
/* the clock's pace on the approach: its last stretch in `seconds`, the wait at its end in wait_seconds and, where set, the deployment in deploy_seconds */
function kbRate(v){var A=KS.A;if(KS.P)return KS.phase==='run'?kbPace(v)*STEPS[stepI][0]/(P.rate||1):0;if(!A||KS.phase!=='run')return 0;var q=STEPS[stepI][0]/(P.rate||1);
  if(v>=A.t1-1e-6&&v<A.arr-1e-6)return q*(A.arr-A.t1)/A.s;if(v>=A.arr-1e-6&&v<A.set-1e-6)return q*(A.set-A.arr)/A.w;if(A.dep&&v>=A.set-1e-6&&v<A.dep)return q*(A.dep-A.set)/A.ds;return 0}
/* the deployment (Morgan, 16 Dec: "remove the stops ... Smooth deployment of Tarleton's units"). On the standard page the units come out of the column one
   after another as their symbols find room, and each stops the clock for 2.5 s. Here they all set out together from under the column's symbol, which
   fades, and each slides in one eased move to the place its symbol has once the line is formed (asked of the page's own layout at that moment); the
   clock runs on, the lines open out as they always do, and the names come on as the line is formed. */
function kbDeploys(){var A=KS.A;return !!(A&&A.dep&&t>=A.set-1e-6&&t<A.dep-1e-6)}
function kbDeployed(){var c=mv.map.getCenter(),z=mv.size(),k=[c.lng.toFixed(6),c.lat.toFixed(6),mv.map.getZoom().toFixed(4),z.w,z.h,names,unitsOn].join();if(KS.dp&&KS.dp.k===k)return KS.dp.p;
  var s=[t,lastW,lastT,holdUntil,brk,mrg,LABS],p={};t=KS.A.dep;lastW=null;brk={};mrg={};LABS={};
  try{layout(scene()).forEach(function(u){if(u.o.tr.id&&!u.noSym)p[u.o.tr.id]=[u.x,u.y]})}finally{t=s[0];lastW=s[1];lastT=s[2];holdUntil=s[3];brk=s[4];mrg=s[5];LABS=s[6]}KS.dp={k:k,p:p};return p}
function kbSpread(L){var A=KS.A;if(!A||!A.dep)return;var C=L.filter(function(u){return u.o.tr.id===A.id})[0];if(t<A.set-1e-6){if(C&&t>=A.t1-1e-6)KS.at0=[C.x-C.c[0],C.y-C.c[1]];return}if(!kbDeploys())return;
  var o=KS.at0||[0,0],q=S(A.via[A.via.length-1]),a=[q[0]+o[0],q[1]+o[1]],D=kbDeployed(),f=ease((t-A.set)/(A.dep-A.set));
  L.forEach(function(u){var to=A.col[u.o.tr.id]&&D[u.o.tr.id];if(!to)return;u.x=a[0]+(to[0]-a[0])*f;u.y=a[1]+(to[1]-a[1])*f;u.nudged=false});
  if(C){C.x=a[0];C.y=a[1];C.nudged=false;L.splice(L.indexOf(C),1);L.push(C)}}   // the column's own symbol over them all
function kbNameless(u){if(u.o.kb)return u.o.kb.nameless(u.o.tr.id);return kbDeploys()&&!!KS.A.col[u.o.tr.id]&&t<KS.A.dep-0.25}
function kbFade(id){var A=KS.A;if(!A||!A.ids[id])return 1;if(t<A.t0-1e-9||(t<A.t1-1e-9&&clk&&clk.playing&&KS.lt!=null&&(KS.jump||KS.lt<A.t0-1e-9)))return 0;return KS.ap?Math.min(1,(Date.now()-KS.ap)/KB_FADE):1}
function kbTrail(id,row){return KS.A&&KS.A.id===id&&KS.A.row===row?0:kbFade(id)}   // the approach's own road is drawn by kbRoad
/* the road behind the force that comes on part of the way (Morgan, 16 Dec: "showing a route line up to the point where he is"): put down whole to where it
   stands, the one exception to "lines grow and go" (SR-67), then growing with it; once it is there the line fades over three minutes of the clock, as lines do */
function kbRoad(){var A=KS.A;if(!A||!trlOn||!unitsOn||landing||t<A.t0-1e-9||t>=A.set+3||!A.via)return '';var f=Math.max(0,Math.min(1,(t-A.dep0)/(A.arr-A.dep0))),op=0.9*kbFade(A.id)*(t>A.set?1-(t-A.set)/3:1);if(op<=0.01||f<=0)return '';
  var p=subPath(A.via,f).map(S),d=p.map(function(q,j){return (j?'L':'M')+f1(q[0])+' '+f1(q[1])}).join(''),c=look(B.track(A.id)).col;
  return '<g class="trail kbroad" opacity="'+op.toFixed(3)+'" style="pointer-events:none" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="'+d+'" stroke="var(--u-halo)" stroke-width="7"/><path d="'+d+'" style="stroke:'+c+'" stroke-width="4"/></g>'}
function kbScene(out){out=kbMoves(out);var A=KS.A;if(!A)return out;return out.filter(function(o){if(!A.ids[o.tr.id])return true;var f=kbFade(o.tr.id);if(f<=0)return false;if(A.dep&&o.tr.id===A.id&&t>A.set){o.s.fade=Math.max(0,1-(t-A.set)/1.8);return o.s.fade>0.01}if(f<1)o.s.fade=(o.s.fade==null?1:o.s.fade)*f;return true})}
/* ---------- Fix 19 (17 Dec 2026, the Greene chapter: Guilford Courthouse) ----------
   Morgan, 16 Dec: "Both of these maps should play like Cowpens and Greene's campaign in the Carolinas. Playback speed, smoothness, and left hand side
   info box with numbers corresponding to key events on the map." Five optional settings of the event view (docs/chapter-file.md); without them nothing
   below runs. None moves a force's place or hour: they say how the symbols travel between the places the rows give, and how fast the clock passes.
   - pace: [{from, rate}]: the clock's minutes a second from each moment; one rate passes into the next over about a second of play, never in a step;
   - deploy: [{track, row, with, from, until}]: from `from` to `until` every unit whose first row is `row` slides out from under the column's symbol, and
     those named in `with` (on the map already, with earlier rows) from where their symbols stand, all in one eased move to their places in the line;
   - close: {track, with, minutes}: a unit of `with`, when its rows are over and the column is on the map, slides into the column's symbol in one eased
     move of `minutes` of the clock; any other unit whose rows are over fades where it stands. No unit's going stops the clock;
   - all.glide: a symbol set aside to make room slides there and back (a damped spring) where it used to jump, and units that part company with a higher unit
     do so while the clock runs;
   - all.edge: a force on its way behind the box fades out at the box's edge and comes on again at the other side, so nothing is drawn under the box. */
function kbInit2(){KS.P=KB.pace?KB.pace.map(function(p){return {t:B.time(p.from),r:+p.rate}}):null;KS.gl={};KS.gT=0;KS.gt=null;KS.lay={};
  KS.D=(KB.deploy||[]).map(function(d){var D={id:d.track,t0:B.time(d.from),t1:B.time(d.until),out:{},w:{},lag:{}};(d['with']||[]).forEach(function(id){D.w[id]=1});
    B.tracks.forEach(function(tr){if(tr.id!==d.track&&!D.w[tr.id]&&tr.k[0].id===d.row)D.out[tr.id]=1});
    D.nameless=function(id){return id!==D.id&&t<D.t1-0.06*(D.t1-D.t0)};return D});
  KS.C=null;var c=KB.close,q=c&&B.track(c.track);if(q){KS.C={id:c.track,m:+c.minutes,u:{},nameless:function(){return true}};
    c['with'].forEach(function(id){var tr=B.track(id),k=tr.k[tr.k.length-1];KS.C.u[id]={tr:tr,k:k,t1:k.t1,ts:Math.max(k.t1,q.k[0].t0)}})}}
/* the pace at v: the stretch's own rate, but for about a second of play at its start (coming up to a faster one) or before its end (slowing to a slower one) */
function kbPace(v){var R=KS.P,i=0;R.forEach(function(p,j){if(p.t<=v+1e-9)i=j});var r=R[i].r,mix=function(a,b,f){return a*Math.pow(b/a,ease(f))},w;
  if(i>0&&R[i-1].r<r){w=(R[i-1].r+r)/2;if(v<R[i].t+w)r=mix(R[i-1].r,r,(v-R[i].t)/w)}
  if(i+1<R.length&&R[i+1].r<R[i].r){w=(R[i+1].r+R[i].r)/2;if(v>R[i+1].t-w)r=Math.min(r,mix(R[i].r,R[i+1].r,(v-R[i+1].t+w)/w))}
  return r}
function kbOpens(){return KS.D.some(function(d){return t>=d.t0-1e-6&&t<d.t1-1e-6})}
function kbMoves(out){if(!KS.D.length&&!KS.C)return out;
  KS.D.forEach(function(d){if(t>=d.t1-1e-6)return;if(t<d.t0-1e-6){out=out.filter(function(o){return !d.out[o.tr.id]});return}
    out=out.filter(function(o){var id=o.tr.id;if(id===d.id){o.s.fade=1-(t-d.t0)/Math.min(LINGER,d.t1-d.t0);if(o.s.fade<=0.01)return false;o.kb=d}else if(d.out[id]||d.w[id])o.kb=d;return true})});
  var C=KS.C;if(C)Object.keys(C.u).forEach(function(id){var x=C.u[id],key=gkey(),g;if(t<=x.t1+1e-6)return;out=out.filter(function(o){return o.tr.id!==id});
    if(t>=x.ts+C.m-1e-6||!(g=geo(x.k,key)))return;var f=(t-x.ts)/C.m,o={tr:x.tr,s:{k:x.k,g:g,kind:placed(x.k)},drawn:true,hidden:false};if(f>=0){o.kb=C;if(f>0.6)o.s.fade=1-(f-0.6)/0.4}out.push(o)});
  return out}
/* where the page's own layout puts every symbol at another moment, with this camera: the ends of a slide */
function kbLay(v){var c=mv.map.getCenter(),z=mv.size(),k=[c.lng.toFixed(6),c.lat.toFixed(6),mv.map.getZoom().toFixed(4),z.w,z.h,names,unitsOn].join();if(KS.lay.k!==k)KS.lay={k:k};if(KS.lay[v])return KS.lay[v];
  var s=[t,lastW,lastT,holdUntil,brk,mrg,LABS],p={};t=v;lastW=null;brk={};mrg={};LABS={};KS.snap=true;
  try{layout(scene()).forEach(function(u){if(u.o.tr.id&&!u.noSym)p[u.o.tr.id]=[u.x,u.y]})}finally{t=s[0];lastW=s[1];lastT=s[2];holdUntil=s[3];brk=s[4];mrg=s[5];LABS=s[6];KS.snap=false}return (KS.lay[v]=p)}
function kbTop(L,u){if(u){L.splice(L.indexOf(u),1);L.push(u)}}   // the column's own symbol over them all
function kbSlide(L){if(KS.snap||!KS.D.length)return;var top=null;
  KS.D.forEach(function(d){if(t<d.t0-1e-6||t>=d.t1-1e-6){d.lag={};return}var A=kbLay(d.t0-0.001),Z=kbLay(d.t1),a0=A[d.id],f=ease((t-d.t0)/(d.t1-d.t0));
    L.forEach(function(u){if(u.o.kb!==d)return;var id=u.o.tr.id,a=d.w[id]?A[id]||a0:a0,b=id===d.id?a0:Z[id];u.nudged=false;if(!a||!b)return;
      var q=KS.gl[id],g=d.lag[id];if(!g&&d.w[id]&&q)g=d.lag[id]=f<0.05?[u.c[0]+q.o[0]-a[0],u.c[1]+q.o[1]-a[1]]:[0,0];if(g)a=[a[0]+g[0],a[1]+g[1]];   // it sets out from where it was last drawn, which the room-making spring may hold off its place (D-423)
      u.x=a[0]+(b[0]-a[0])*f;u.y=a[1]+(b[1]-a[1])*f;if(id===d.id)top=u})});kbTop(L,top)}
function kbClose(L){var C=KS.C;if(KS.snap||!C)return;var col=L.filter(function(u){return u.o.tr.id===C.id&&!u.noSym})[0];
    for(var i=L.length-1;i>=0;i--){var u=L[i];if(u.o.kb!==C)continue;var x=C.u[u.o.tr.id],p=kbLay(x.ts-0.001)[u.o.tr.id],e=ease((t-x.ts)/C.m);u.nudged=false;if(!col){L.splice(i,1);continue}if(!p)p=[u.x,u.y];u.x=p[0]+(col.x-p[0])*e;u.y=p[1]+(col.y-p[1])*e}if(Object.keys(C.u).some(function(id){return t>=C.u[id].ts-1e-6&&t<C.u[id].ts+C.m}))kbTop(L,col)}   // after kbGlide: they make for where the column's symbol is drawn
/* the room a symbol is given beside its place eases in and out: the orientation's damped spring (29 Nov 2026), held to 60 px a second. The step itself is
   glideStep, above layout, which a battle opened alone uses too (rules.set_aside) */
function kbGlide(L){if(!KB.glide||KS.snap)return;var now=Date.now(),gap=now-KS.gT,dt=Math.min(100,gap)/1000,snap=gap>400||(KS.gt!=null&&t!==KS.gt&&!(clk&&clk.playing)),live={},mov=false;KS.gT=now;KS.gt=t;
  L.forEach(function(u){var id=u.o.tr.id;if(!id||u.noSym||u.ghost)return;live[id]=1;var tx=u.x-u.c[0],ty=u.y-u.c[1],q=KS.gl[id];
    if(!q||snap||u.o.kb){KS.gl[id]={o:[tx,ty],v:[0,0]};return}
    if(glideStep(q,tx,ty,dt))mov=true;
    u.x=u.c[0]+q.o[0];u.y=u.c[1]+q.o[1];if(!u.line)u.nudged=Math.hypot(q.o[0],q.o[1])>4});
  Object.keys(KS.gl).forEach(function(id){if(!live[id])delete KS.gl[id]});if(mov)KS.more=true}
function kbUnder(x,y,r){var b=$('vwbox');return !!b&&!b.hidden&&x+r>b.offsetLeft&&x-r<b.offsetLeft+b.offsetWidth&&y+r>b.offsetTop&&y-r<b.offsetTop+b.offsetHeight}   // a number the camera's move would carry under the box is not drawn
function kbEdge(L){if(!KB.edge||KS.snap||kbOpening())return;var bx=$('vwbox');if(!bx||bx.hidden)return;var b=[bx.offsetLeft,bx.offsetTop,bx.offsetLeft+bx.offsetWidth,bx.offsetTop+bx.offsetHeight],F=16;
  for(var i=L.length-1;i>=0;i--){var u=L[i],hw=symHW(u.o.tr),g=Math.max(b[0]-u.x-hw,u.x-hw-b[2],b[1]-u.y-10,u.y-19-b[3]);
    if(u.line)u.pts.forEach(function(p){g=Math.min(g,Math.max(b[0]-p[0],p[0]-b[2],b[1]-p[1],p[1]-b[3]))});
    if(g>=F)continue;if(g<=1){L.splice(i,1);continue}u.o.s.fade=(u.o.s.fade==null?1:u.o.s.fade)*(g-1)/(F-1)}}
/* how the opening's symbols of this battle's forces give way to its own units as the camera goes in */
function kbHand(){if(landing||KS.phase==='hold'||KS.phase==='open')return {old:1,own:0};if(KS.phase!=='zoom')return null;var f=(Date.now()-KS.at)/(1000*KB.zoom_seconds);return {old:1-Math.max(0,Math.min(1,(f-0.4)/0.3)),own:Math.max(0,Math.min(1,(f-0.72)/0.25))}}
function kbPostHere(l){return KB.opening.posts.some(function(x){var q=x._p||(x._p=B.fromLL(x.at));return x.name===l.t||Math.hypot(q[0]-l.p[0],q[1]-l.p[1])<4000})}   // a town the opening draws as a post is not named twice
/* the opening map: the posts (a flag, or the side's mark) and the forces, drawn as a view draws them. old: how strongly this battle's own two stand */
function kbOpenSvg(L,old){var O=KB.opening,z=mv.size(),h='',hf='',U=[],nm=[];KS.fr=[];KS.pr=[];var on=function(q){return q[0]>-40&&q[1]>-40&&q[0]<z.w+40&&q[1]<z.h+40};
  O.posts.forEach(function(p){var q=S(B.fromLL(p.at));if(!on(q))return;var sd=oSide(p.side),r=[q[0]-7,q[1]-7,q[0]+7,q[1]+7],fs=p.flag_scale||1;
    if(p.flag){hf+='<g transform="translate('+f1(q[0])+' '+f1(q[1])+')"><circle r="2.2" fill="var(--u-ink)"/>'+oFlag(p.flag,fs,1)+'</g>';r=[q[0]-3,q[1]-22*fs,q[0]+18*fs,q[1]+3]}
    else h+='<g transform="translate('+f1(q[0])+' '+f1(q[1])+')">'+oShape(sd.shape,4.6,'none','var(--u-halo)',3.6)+oShape(sd.shape,4.6,sd.col,sd.col,1)+'</g>';
    L.keep(r);KS.pr.push({id:p.id,name:p.name,flag:!!p.flag,r:r});nm.push([q,p.name])});
  O.forces.forEach(function(x){var op=x.field?old:1,c=S(B.fromLL(x.at));if(op<=0.01||!on(c))return;var low=x.confidence==='low',txt=x.label+(low?' ?':'');
    U.push({x0:x,o:{tr:{id:'',label:txt,side:x.side,nation:x.nation,ech:String(x.echelon||'brigade').toLowerCase(),branch:{infantry:'inf',cavalry:'cav',dragoons:'drg',artillery:'art',militia:'mil'}[x.branch]||'inf',parent:'',frame:x.frame||''},s:{kind:'stated',k:{oc:x.confidence}}},
      pts:[c],len:0,c:c,x:c[0],y:c[1],low:low,txt:txt,w:txt.length*7.1+6,pr:1,nudged:false,line:false,fade:op})});
  if(U.length){lastSpreadL=U;oriSpread(U);lastSpreadL=null}   // two at one place are set out on a ring, each with a line to it
  U.forEach(function(u){var e=symHW(u.o.tr)-13;L.keep([u.x-14-e,u.y-19,u.x+14+e,u.y+10]);KS.fr.push({id:u.x0.id,label:u.txt,r:[u.x-13-e,u.y-19,u.x+13+e,u.y+9],at:u.c})});
  U.forEach(function(u){var e=symHW(u.o.tr)-13,R=[u.x+16+e,u.y-8,u.x+16+e+u.w,u.y+8,'start',u.x+17+e,u.y+4.5],F=[u.x-16-e-u.w,u.y-8,u.x-16-e,u.y+8,'end',u.x-17-e,u.y+4.5],T=u.x<u.c[0]-1?[F,R]:[R,F];
    u.lab=T.filter(function(q){return !L.hit(q)&&q[2]<z.w-4&&q[0]>4})[0]||T[0];L.keep(u.lab)});
  nm.forEach(function(x){var q=x[0],w=x[1].length*6.1+4,T=[[q[0]+8,q[1]-7,'start'],[q[0]-8-w,q[1]-7,'end'],[q[0]-w/2,q[1]-22,'middle'],[q[0]-w/2,q[1]+8,'middle'],[q[0]+24,q[1]-7,'start'],[q[0]-24-w,q[1]-7,'end'],[q[0]-w/2,q[1]+22,'middle']];
    for(var i=0;i<T.length;i++){var r=[T[i][0],T[i][1],T[i][0]+w,T[i][1]+14];if(L.hit(r))continue;L.keep(r);if(placeNames)h+='<text class="opl" text-anchor="'+T[i][2]+'" x="'+f1(T[i][2]==='start'?r[0]:T[i][2]==='end'?r[2]:(r[0]+r[2])/2)+'" y="'+f1(r[1]+11)+'">'+esc(x[1])+'</text>';break}});
  U.forEach(function(u){hf+=unitSvg(u,'sym')});
  return (h+hf).replace(/<circle /g,'<circle class="os" ')}
/* the numbers on the field. A number stands beside its event's row, where no symbol and no line lies on it now or, as far as the next minutes of the
   record tell, will; if one comes to lie on it after all, it slides to the nearest clear place. From further out a thin line runs to its spot. */
var KB_R=11,KB_OFF=(function(){var o=[];[21,30,42,56,72,90,110].forEach(function(r){for(var i=0;i<16;i++){var a=-Math.PI/3+i*Math.PI/8;o.push([Math.cos(a)*r,Math.sin(a)*r,r])}});return o})();
/* does a number sliding from (ax,ay) to (bx,by) come to lie on one standing at (x,y) */
function kbCross(ax,ay,bx,by,x,y){for(var i=1;i<=12;i++){if(Math.abs(ax+(bx-ax)*i/12-x)<2*KB_R&&Math.abs(ay+(by-ay)*i/12-y)<2*KB_R)return true}return false}
function kbRects(L){var R=[];L.forEach(function(u){if(u.ghost)return;var hw=symHW(u.o.tr)+1;if(!u.noSym)R.push([u.x-hw,u.y-21,u.x+hw,u.y+11]);
    if(u.line)for(var i=1;i<u.pts.length;i++){var a=u.pts[i-1],b=u.pts[i],d=Math.hypot(b[0]-a[0],b[1]-a[1]),n=Math.max(1,Math.round(d/9));for(var j=0;j<=n;j++){var x=a[0]+(b[0]-a[0])*j/n,y=a[1]+(b[1]-a[1])*j/n;R.push([x-4,y-4,x+4,y+4])}}});return R}
function kbAhead(){var out=[],key=gkey();for(var i=1;i<=14;i++){var tt=Math.min(T1,t+i*0.7),R=[];B.tracks.forEach(function(tr){if(tr.parent||(KS.A&&KS.A.ids[tr.id]&&tt<KS.A.t0))return;var s=stateAt(tr,tt,key);if(!s||!s.g||s.hid)return;
      var p=s.g.map(S),c=cen(p);if(plen(p)>7){var v=WM.along(p,0.5).v,q=S(cen(s.g));[1,-1].forEach(function(d){R.push([q[0]-v[1]*21*d-13,q[1]+v[0]*17*d-19,q[0]-v[1]*21*d+13,q[1]+v[0]*17*d+10])});
        for(var j=1;j<p.length;j++){var n=Math.max(1,Math.round(Math.hypot(p[j][0]-p[j-1][0],p[j][1]-p[j-1][1])/12));for(var m=0;m<=n;m++){var x=p[j-1][0]+(p[j][0]-p[j-1][0])*m/n,y=p[j-1][1]+(p[j][1]-p[j-1][1])*m/n;R.push([x-4,y-4,x+4,y+4])}}}
      else R.push([c[0]-14,c[1]-21,c[0]+14,c[1]+11])});out.push(R)}return out}
function kbUi(){var w=wrap.getBoundingClientRect(),o=[];[].forEach.call(wrap.querySelectorAll('#vwbox,#vwcard,.ctl,.bl,.optb,.ffg.onmap'),function(e){if(e.hidden||!e.offsetParent)return;var r=e.getBoundingClientRect();if(r.width)o.push([r.left-w.left-4,r.top-w.top-4,r.right-w.left+4,r.bottom-w.top+4])});return o}
function kbSvg(L){KS.mk=[];if(kbOpening()||sNow<0.05)return '';var h='',z=mv.size(),now=Date.now(),R=null,UI=null,AH=null,put=[],r=KB_R+2,hitR=function(X,x,y){for(var i=0;i<X.length;i++){var q=X[i];if(x-r<q[2]&&x+r>q[0]&&y-r<q[3]&&y+r>q[1])return true}return false};
  var LN=KS.lines.filter(function(x){return x.spot&&x.m<=t+1e-6});if(!LN.length)return '';R=kbRects(L);
  LN.forEach(function(x){var p=S(x.spot),o=KS.off[x.key];if(p[0]<-60||p[1]<-60||p[0]>z.w+60||p[1]>z.h+60)return;
    if(!o||(!KS.mv&&hitR(R,p[0]+o.to[0],p[1]+o.to[1]))||(!KS.mv&&o.z!==z.w+'x'+z.h+kbSec(t))){UI=UI||kbUi();AH=AH||kbAhead();var best=null,F=o?kbAt(o,now):null;
      KB_OFF.forEach(function(c){var X=p[0]+c[0],Y=p[1]+c[1],s=c[2];if(X<r+3||Y<r+3||X>z.w-r-3||Y>z.h-r-3)return;if(hitR(UI,X,Y))s+=1e6;if(hitR(R,X,Y))s+=1e5;
        LN.forEach(function(y){if(y===x)return;var u=KS.off[y.key],q=S(y.spot);if(u&&Math.hypot(q[0]+u.to[0]-X,q[1]+u.to[1]-Y)<2*r+3)s+=3e4;
          if(u&&F&&kbCross(p[0]+F[0],p[1]+F[1],X,Y,q[0]+u.to[0],q[1]+u.to[1]))s+=2e4});   // nor slides across another number on its way there (D-423)
        AH.forEach(function(a,i){if(hitR(a,X,Y))s+=28*(1-i/20)});if(!best||s<best.s)best={s:s,c:c}});
      if(best){var f0=o?kbAt(o,now):best.c;o=KS.off[x.key]={from:[f0[0],f0[1]],to:[best.c[0],best.c[1]],t0:o?now:0,z:z.w+'x'+z.h+kbSec(t)}}}
    if(!o)return;var d=kbAt(o,now);if(now-o.t0<450)mv.kick();if(KB.edge&&kbUnder(p[0]+d[0],p[1]+d[1],KB_R))return;var cx=p[0]+d[0],cy=p[1]+d[1],k=vwScale(x.key,now),ring=k>1.02?Math.min(1,(k-1)/Math.max(0.01,(O_SC.scale||2.3)-1)):0,D=Math.hypot(d[0],d[1]);
    KS.mk.push({n:x.n,row:x.row,r:[cx-KB_R,cy-KB_R,cx+KB_R,cy+KB_R],spot:p,s:k,far:D,gl:now-o.t0<450});mv.hits.push({id:'',r:[cx-KB_R,cy-KB_R,cx+KB_R,cy+KB_R]});
    if(D>KB_R+9){var ux=d[0]/D,uy=d[1]/D,a=f1(p[0])+' '+f1(p[1]),b=f1(cx-ux*KB_R)+' '+f1(cy-uy*KB_R);h+='<g class="kblead" style="pointer-events:none"><path d="M'+a+'L'+b+'" fill="none" stroke="var(--u-halo)" stroke-width="3" opacity=".8"/><path d="M'+a+'L'+b+'" fill="none" stroke="var(--u-ink)" stroke-width="1.1"/><circle class="os" cx="'+f1(p[0])+'" cy="'+f1(p[1])+'" r="2.4" fill="var(--u-ink)"/></g>'}
    put.push('<g class="vwmk" transform="translate('+f1(cx)+' '+f1(cy)+')">'+(ring?'<circle class="os" r="'+f1(KB_R*k*1.55)+'" fill="#f2a900" fill-opacity="'+(0.22*ring).toFixed(3)+'" stroke="#f2a900" stroke-width="3" stroke-opacity="'+ring.toFixed(2)+'"/>':'')+
      '<g transform="scale('+k.toFixed(3)+')"><circle class="os" r="'+(KB_R+2)+'" fill="var(--u-halo)"/><circle class="os" r="'+KB_R+'" fill="#2b2724"/><text text-anchor="middle" y="4.6" style="font-size:13px;font-weight:700;fill:#fff;stroke:none">'+x.n+'</text></g></g>')});
  return h+put.join('')}
function kbAt(o,now){var f=o.t0?ease((now-o.t0)/450):1;return [o.from[0]+(o.to[0]-o.from[0])*f,o.from[1]+(o.to[1]-o.from[1])*f]}
function kbKeep(R){if(kbOpening())return;KS.mk.forEach(function(m){R.push([m.r[0]-2,m.r[1]-2,m.r[2]+2,m.r[3]+2])});var b=$('vwbox');if(b&&!b.hidden)R.push([b.offsetLeft,b.offsetTop,b.offsetLeft+b.offsetWidth+3,b.offsetTop+b.offsetHeight])}   // where they were at the last drawing; and no name runs under the box
/* the box, and a phone's card */
function kbStates(){var cur=-1;if(!kbOpening())KS.lines.forEach(function(x,j){if(x.m<=t+1e-6)cur=j});return KS.lines.map(function(x,j){return j>cur?'pale':j===cur?'cur':''})}
function kbLead(x){var m=/\*\*(.+?)\*\*/.exec(x.text);return (m?m[1]:x.text).replace(/[:;.]$/,'')}
function kbBox(){var bx=$('vwbox'),card=$('vwcard'),ph=vwPhone();if(!bx){bx=document.createElement('div');bx.id='vwbox';bx.className='vwbox kb'+(KB.tight?' tight':'');wrap.appendChild(bx);card=document.createElement('div');card.id='vwcard';card.className='vwcard';wrap.appendChild(card)}
  var st=kbStates(),key=ph+'|'+st.join(',');if(key===KS.key)return;var fresh=!KS.key||KS.key.split('|')[0]!==String(ph);KS.key=key;bx.hidden=ph;card.hidden=!ph;
  if(ph){var c=st.indexOf('cur'),x=KS.lines[c];card.style.top=Math.round($('ctl').getBoundingClientRect().bottom-wrap.getBoundingClientRect().top+6)+'px';ffPlace();card.innerHTML='<b>Key events</b> &middot; '+(x?x.n+' of '+KS.lines.length+': '+esc(kbLead(x)):KS.lines.length+', as the clock runs');return}
  var h='<h2>'+esc(KB.tight?KB.title.replace(/(\d+) (\w+) (\d{4})$/,'$1\u00a0$2\u00a0$3'):KB.title)+'</h2>';KS.lines.forEach(function(x,j){h+=vwLineHtml(x,st[j])});var sT=bx.scrollTop;bx.innerHTML=h;if(fresh){vwFit();bx.scrollTop=0}else if(bx.scrollTop!==sT)bx.scrollTop=sT;vwKeep(bx)}
function kbFit(){KS.key='';kbBox();ffPlace();vwFit();if(KS.phase==='zoom')KS.c1=kbCamOf(KS.cams[0].fit);KS.mv=null;if(KS.phase==='run')KS.sec=kbSec(t)}   // the window or the pane has changed size: the box is fitted again, and the camera after it
function kbStart(){document.querySelector('.app').classList.add('kbon');vwBoxOp(1);kbBox();ffPlace();vwFit();if(!landing){KS.phase='run';KS.lt=t;if(follow){KS.sec=kbSec(t);mv.map.jumpTo(kbCamOf(KS.cams[KS.sec].fit))}}else mv.map.jumpTo(kbView());
  var bl=document.querySelector('.bl'),rf=0;if(bl&&window.ResizeObserver)new ResizeObserver(function(){if(rf)return;rf=requestAnimationFrame(function(){rf=0;var bx=$('vwbox'),w0=bx&&bx.offsetWidth;vwFit();vwKeep(bx);
    if(landing&&bx&&bx.offsetWidth!==w0)mv.map.jumpTo(kbView())})}).observe(bl);mv.kick()}   // D-423: the box can widen after the page has opened (a tight box's width follows its height): the camera is aimed clear of it again
function kbPaneHtml(){var st=kbStates(),h='<details class="evs kbl"'+(vwPhone()?' open':'')+'><summary>The '+KS.lines.length+' numbered events</summary><div class="vwpl">';
  KS.lines.forEach(function(x,j){h+=vwLineHtml(x,st[j]==='pale'?'':st[j])+(smallScreen()?'':'<div class="vwsrc">'+chSrc(x.sources)+'</div>')});h+='</div></details>';
  if(!kbOpening())return h;h+='<details class="evs kbo"><summary>Where the opening map puts each force</summary><ul class="nd">';
  KB.opening.forces.forEach(function(x){var a=lday(x.from),b=lday(x.to);h+='<li><b>'+esc(x.label)+'</b>: '+esc((a===b?a:a+' to '+b)+' '+WM.yr(WM.ymd(x.to)[0]))+' '+chip(x.confidence)+(x.precision_m?' good to about '+(x.precision_m>=1000?x.precision_m/1000+' km':x.precision_m+' m'):'')+'.'+(x.to<String(raw.time.start).slice(0,10)?' Nothing places it on 17 January: this is its last known position.':'')+(smallScreen()?'':'<div class="vwsrc">'+chSrc(x.sources)+'</div>')+'</li>'});
  return h+'</ul></details>'}
function kbInfo(){var w=wrap.getBoundingClientRect(),bx=$('vwbox'),r=bx&&!bx.hidden?bx.getBoundingClientRect():null,st=kbStates();   // for tests
  return {phase:landing?'open':KS.phase,t:t,playing:clk.playing,moving:!!KS.mv||KS.phase==='zoom',sec:KS.sec,zoom:mv.map.getZoom(),center:mv.map.getCenter().toArray(),size:mv.size(),box:r?[r.left-w.left,r.top-w.top,r.right-w.left,r.bottom-w.top]:null,px:vwFontPx,over:vwOverPx,
    card:$('vwcard')&&!$('vwcard').hidden?$('vwcard').textContent:null,lines:KS.lines.map(function(x,j){return {n:x.n,m:x.m,state:st[j],row:x.row}}),marks:KS.mk.slice(),forces:KS.fr.slice(),posts:KS.pr.slice(),held:KS.phase==='hold'&&prOn,ui:kbUi(),follow:follow,k:followK}}

/* ---------- a link to this view ---------- */
/* The page address carries the moment, the map, the place and zoom, and the unit picked, so a copied link opens the same view. */
function linkHash(){var c=mv.map.getCenter(),p=['at='+B.isoOf(byDay?Math.round(t):Math.round(t)),'map='+base.id,'view='+c.lng.toFixed(5)+','+c.lat.toFixed(5)+','+mv.map.getZoom().toFixed(2)];if(sel)p.push('unit='+encodeURIComponent(sel));if(BXSW&&BXM!==BXM_DEF)p.push('boxes='+BXM);if(vwOn)p.push('vw='+(vwI+1));return '#'+p.join('&')}   // N-2b: the setting, when it is not the default
var hashT=0; function noteView(){clearTimeout(hashT);hashT=setTimeout(function(){try{history.replaceState(null,'',linkHash())}catch(_){ }},500)}
function readLink(){var q={};String(location.hash||'').replace(/^#/,'').split('&').forEach(function(kv){var i=kv.indexOf('=');if(i>0)q[kv.slice(0,i)]=decodeURIComponent(kv.slice(i+1))});
  if(KS&&q.at&&!q.unit&&B.time(q.at)<=T0+1e-6){try{if(q.map&&bases.some(function(b){return b.id===q.map}))setBase(q.map)}catch(_){ }return}   // Fix 14: a link to the battle's first moment (the address the page itself writes while it stands open) opens on the wide opening
  if(q.at||q.unit||q.view) landing=false;   // a link to a moment opens on that moment, units and all
  try{ if(q.map&&bases.some(function(b){return b.id===q.map})) setBase(q.map);
    if(q.at){var v=B.time(q.at);if(isFinite(v))clk.setTime(v)}
    if(q.view){var a=q.view.split(',').map(Number);if(a.length===3&&a.every(isFinite)){setFollow(false);setPreset(null);mv.jump({center:[a[0],a[1]],zoom:a[2]})}}
    if(q.unit&&B.track(q.unit)) select(q.unit);
  }catch(_){ }}
on('bLink',function(){var url=location.href.split('#')[0]+linkHash(),ok=$('linkok'),done=function(){ok.hidden=false;setTimeout(function(){ok.hidden=true},1600)};
  try{history.replaceState(null,'',linkHash())}catch(_){ }
  if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(url).then(done,function(){ok.textContent='Copy it from the address bar';done()});else{ok.textContent='Copy it from the address bar';done()}});

/* ---------- start ---------- */
try{if(DE_OK&&localStorage.getItem('wm.'+B.id+'.dayends')==='1'){deOn=true;tick('cDayEnds',true)}}catch(e){}
try{if(localStorage.getItem('wm.'+B.id+'.arrow')==='0'){arwOn=false;tick('cArrow',false)}}catch(e){}
try{if(EVH_OK&&localStorage.getItem('wm.'+B.id+'.evh')==='0'){evhOn=false;tick('cEvh',false)}}catch(e){}
try{if(localStorage.getItem('wm.'+B.id+'.hill')==='0'){hsOn=false;tick('cHill',false)} if(localStorage.getItem('wm.'+B.id+'.mute')==='0'){muteOn=false;tick('cMute',false);wrap.classList.add('vivid')} if(localStorage.getItem('wm.'+B.id+'.names')==='0'){names=false;tick('cNames',false)} if(localStorage.getItem('wm.'+B.id+'.narr')==='1'){narrOn=true;tick('cNarr',true);wrap.classList.add('narr-on')} var fs=localStorage.getItem('wm.'+B.id+'.form'); if(FM&&fs!=null){fmOn=fs==='1';tick('cForm',fmOn)} var ts=localStorage.getItem('wm.'+B.id+'.trail'); if(TRL&&ts!=null){trlOn=ts==='1';tick('cTrail',trlOn)}}catch(_){ }
setStep(ORI?Math.max(0,O_SP.indexOf(O_MS)):stepNear(P.rate||(byDay?1:5)));
if(P.views&&!HO&&!CAM&&!calmOn()) preset=P.views[0].preset;   // the calm camera opens on the whole action (SR-58)
   // a camera plan opens on its first keyframe (SR-54)   // a hand-off opens on the last map's view instead (29 Nov 2026)
base=startBase();if(KB)kbInit();
mv.start(function(){buildBase();paintTime(T0);(P.views||[]).forEach(function(v){press('v-'+v.preset,preset===v.preset)});
  var lm=(/[#&]map=([^&]*)/.exec(String(location.hash||''))||[])[1],lb=bases.filter(function(x){return x.id===lm})[0],ob=base;setBase(lb||ob,true);if(lb&&lb!==ob)picLink(lb,ob);clk.setTime(T0);readLink();WM.hint(mv);chStart();if(VWR)vwStart();if(KS)kbStart()});
var api={battle:B,setTime:clk.setTime,select:select,setFollow:setFollow,setBase:setBase,setNames:setNames,setUnits:setUnits,setBoxes:setBoxes,boxMode:function(){return BXM},setFold:setFold,setPreset:setPreset,mv:mv,
  focus:function(){var f=focusPoint();return f?WORLDS[worldOf(base)].toLL(f):null},setNarrative:setNarr,setSymbols:setSymbols,setSeenFrom:setSeenFrom,setOpacity:setOpacity,setStep:setStep,link:linkHash,
  begin:function(){landing=false;panelKey='';mv.kick()},setFormations:setFormations,setMute:setMute,setHill:setHill,
  scene:function(){var f=evFocus();return scene().map(function(o){return {id:o.tr.id,kind:o.s.kind,row:o.s.k.id,drawn:o.drawn,c:o.s.g?cen(o.s.g):null,dim:!!(f&&!f[o.tr.id])}})}};   // c: where it stands, in the frame's metres; dim: faded by the event focus (BP-32)
api.relief=function(){ var z=mv.map.getZoom(),b=mv.map.getBounds(),r=(RRL&&base.rg&&RGZ)?[+(RRL.from_zoom||8),RGZ[1]+0.5]:null,T={};   // for tests and tools/make_relief.py: where the relief on screen comes from
  for(var k in TRN){var X=TRN[k];if(X.state!=='idle')T[k]={state:X.state,picture:!!X.pic&&!X.live,heights:!!(X.eng&&X.eng.file),contours:!!X.cur}}
  return {maps:T,shading:!!hsRc&&(!r||(z>=r[0]&&z<r[1])),level:Math.round(z+1),live:!!shLive,shade:SHP.filter(function(q){return q.on}).map(function(q){return q.q.file}),shadeFailed:SHP.some(function(q){return q.st<0}),box:[b.getWest(),b.getSouth(),b.getEast(),b.getNorth()]}};
Object.defineProperty(api,'view',{get:function(){return {s:mv.scale()}}}); Object.defineProperty(api,'terrain',{get:function(){var o={};for(var k in TRN)o[k]=TRN[k].state;return o}});   // terrain: each reconstruction's terrain state (the load test, 30 Nov 2026)  Object.defineProperty(api,'base',{get:function(){return base.id}}); Object.defineProperty(api,'landing',{get:function(){return landing}}); Object.defineProperty(api,'summary',{get:function(){return sumAt==null?null:{at:sumAt,mode:sumMode}}});
api.stops=function(m){return stopsFor(m)};api.quiet=function(){if(QP&&!QS)quietMark();return {on:!!QP,stretches:QS||[],mul:qMul,why:qWhy}};api.camera=function(){return CAM?{keyframes:CAM.k.length,at:camKf(t).t,km:camKf(t).km,c:camKf(t).c,ease:camKf(t).ease,view:camSpanView(camIdx(t)),spans:CAM.k.map(function(k,i){var v=camSpanView(i);return {at:k.t,km:k.km,z0:camOf(k).zoom,z:v.zoom,c:v.center,fit:!!v.fit}})}:null};
api.chapter=function(){var u=0,obs=opbOn?opbObstacles():[],rs=opbOn?opbRects():[];obs.forEach(function(o){if(o.unit&&rs.some(function(q){return rOver(q,o.r)}))u++});   // the chapter preview, for tests (10 Dec 2026)
  var G=gateShown();return {id:CH?CH.id:null,gates:GATES.map(function(x){return {id:x.id,t:x.t}}),gate:G?G.id:null,opb:opbOn,opbI:opbI,opbN:OPB.length,opbScore:opbOn&&$('opb')?+$('opb').getAttribute('data-score'):null,unitsUnder:u,units:obs.filter(function(o){return o.unit}).length,
    presenter:{offer:PRS,on:prOn,held:prHeld,points:prPts().length},links:LINKS.map(function(x){return {kind:x.kind,id:x.page||x.id,full:x.full}}),clashes:OC?OC.length:null,events:B.events.length}};
api.presenter={set:setPres,advance:prAdvance,back:prBack};
api.clashIcons=function(){return OC.map(function(c){var w=oWin(c.raw),e=OEVR[c.raw.event]||{};return {id:c.id,name:e.name||c.raw.place||'',won_by:c.raw.won_by||'',kind:c.raw.kind||'',shape:w.shape,col:w.col}})};   // for tests: each clash's symbol, to check it against its row (13 Dec 2026)
api.views=function(){if(!vwOn)return null;var v=vwCur(),bx=$('vwbox'),wr=wrap.getBoundingClientRect(),r=bx&&!bx.hidden?bx.getBoundingClientRect():null,s=vwSt||{},now=Date.now();   // a page in views, for tests (12 Dec 2026)
  var GN=vwGateNow();return {i:vwI,n:VW.length,gate:!!GN,gateId:GN?GN.id:null,midGates:vwMidGates().map(function(x){return {id:x.G.id,after:x.after}}),phase:s.phase||null,mode:s.mode||null,t:t,t0:v.t0,t1:v.t1,base:base.id,center:mv.map.getCenter().toArray(),zoom:mv.map.getZoom(),
    box:r?[r.left-wr.left,r.top-wr.top,r.right-wr.left,r.bottom-wr.top]:null,px:vwFontPx,over:vwOverPx,phone:vwPhone(),clock:$('clock').textContent,clockNote:$('clockdate').textContent,
    lines:v.lines.map(function(x,j){return {n:x.n,kind:x.kind,m:x.m,state:vwState(v)[j],mark:!!(x.n!=null&&x.tie)}}),
    marks:mv.hits.filter(function(h){return /^N:/.test(h.id)}).map(function(h){var k=h.id.slice(2);return {key:k,n:(v.lines[+k.split(':')[1]]||{}).n,r:h.r,s:vwScale(k,now),peak:VN[k]?VN[k].peak||1:1}}),
    hits:mv.hits.filter(function(h){return h.r}).map(function(h){return {id:h.id,r:h.r}}),prog:(($('vwprog')||{}).hidden===false),
    runOn:vwRunsOn(vwI),held:!!s.held,ending:s.endAt!=null,fading:s.fadeAt!=null,endAt:s.endAt||null,fadeAt:s.fadeAt||null,easeAt:s.easeAt||null,now:now,op:bx&&bx.style.opacity!==''?+bx.style.opacity:1,stands:s.plan&&s.plan.stands?s.plan.stands:[],tight:s.plan&&s.plan.tight?s.plan.tight:[],total:s.plan?s.plan.total:null,pxs:s.plan&&s.plan.pxs||null,read:s.plan&&s.plan.read||0}};   // Fix 11: run_on, the box's fade, the spacing's holds
api.keyBox=function(){return KS?kbInfo():null};
api.viewGo=function(i,mode){vwGo(i,mode||'play')};api.viewNext=function(){vwNext()};api.viewBack=function(){vwBack()};
api.calm=function(){return calmOn()?{on:true,view:cv,whole:calmWhole(),moves:cvLog.slice(),set:CALM}:null};   // for tests (SR-58): the calm camera's view, the whole action, each change of scale it has made [ms, clock, from, to]
api.boxInfo=function(){var wr=wrap.getBoundingClientRect(),out=[];   // N-2 (9 Dec 2026), for tests: every box on the map now, with its place, words and the span of what it tells
  var rc=function(el){var r=el.getBoundingClientRect();return [r.left-wr.left,r.top-wr.top,r.right-wr.left,r.bottom-wr.top]},words=function(el){return (el.textContent||'').trim().split(/\s+/).filter(Boolean).length};
  LC_ACT.forEach(function(m,i){var el=$('lcb'+i);if(!el)return;var op=+el.style.opacity||0;if(op<=0.05)return;var sp=bxSpan(m);
    out.push({id:m.id,kind:m.kind,sys:'lc',who:lcWho(m).map(function(x){return x.id}),r:rc(el),op:op,words:words(el),at:LC_A[i]||null,span:sp,t:m.t,track:m.tr?m.tr.id:null,clash:m.clash?m.clash.id:null,ev:m.ev?m.ev.id:null,side:bxSideOf(m),text:(el.textContent||'').slice(0,90)})});
  var ob=$('obub');if(ob)Array.prototype.forEach.call(ob.children,function(el){var op=+el.style.opacity||0;if(op<=0.05)return;var bi=+String(el.id).replace(/\D/g,''),bb=(typeof oBubs!=='undefined'&&oBubs&&oBubs[bi])||{};out.push({id:'stop:'+(bb.id||el.id)+':'+(el.textContent||'').slice(0,40),track:/^U:/.test(bb.id||'')?bb.id.slice(2):null,clash:/^U:/.test(bb.id||'')?null:(bb.id||null),kind:'stop',sys:'ob',r:rc(el),op:op,words:words(el),at:null,span:null,t:t,text:(el.textContent||'').slice(0,90)})});
  return out};
api.boxMoments=function(){var now=Date.now();return LC_MOM.map(function(m){return {id:m.id,kind:m.kind,t:m.t,a:m.a,b:m.b,due:m.due?(now-m.due)/1000:null,on:m.on?(now-m.on)/1000:null,off:m.off?(now-m.off)/1000:null,need:m.need,forced:!!m.forced,placed:!!lcPl[m.id],track:m.tr?m.tr.id:null}})};   // N-2, for tests
api.moves=function(){var o=[];B.tracks.forEach(function(tr){var ks=tr.k;for(var i=1;i<ks.length;i++){var a=ks[i-1],b=ks[i],ga=geo(a,'g'),gb=geo(b,'g');if(!ga||!gb)continue;   // N-2, for tests: every move, its clock span and its length on the ground (m)
    var V=b.via,ca=cen(ga),cb=cen(gb),d=(V&&V.length>1)?vlen(V):Math.hypot(ca[0]-cb[0],ca[1]-cb[1]);if(d<1)continue;
    o.push({track:tr.id,name:tr.name,side:tr.side,step:b.id,dep:(ORI&&V&&V.length>1)?legStart(a,b,V):a.t1,arr:b.t0,m:d,ret:!!b.ret,co:!!b.co})}});return o};
api.objectives=function(){var z=mv.size(),o=[];if(ORI&&ocOn&&!landing)OC.forEach(function(c){if(t<c.t-1e-6)return;var q=S(c.p);if(q[0]<0||q[1]<0||q[0]>z.w||q[1]>z.h)return;o.push({id:c.id,kind:'clash',x:q[0],y:q[1],r:10})});   // N-2, for tests: the marks a box must not cover (clash marks; camps and fields by name)
  B.labels.forEach(function(l){if(l.k!=='place')return;var q=S(l.p);if(q[0]<0||q[1]<0||q[0]>z.w||q[1]>z.h)return;o.push({id:'L:'+l.t,kind:'place',x:q[0],y:q[1],r:6})});return o};
api.trails=function(){return TRL_SEEN};api.flot=function(){return FLOT_SEEN};   // N-1, for tests: the front lines drawn now
api.arrows=function(){return ARW_SEEN};api.intents=function(){return INT_SEEN};api.marks=function(){return LC_MOM.filter(function(m){return m.kind==='mark'&&m.on&&lcOp(m)>0}).map(function(m){return {label:m.mk.label||'',center:m.mk.center,op:lcOp(m)}})};api.boxes=function(){return LC_MOM.filter(function(m){return m.on&&lcOp(m)>0&&m.kind!=='mark'}).map(function(m){return {kind:m.kind,track:m.tr?m.tr.id:null,who:lcWho(m).map(function(x){return x.id})}})};   // for tests (R-2)
if(ORI) api.orientation={passes:function(){var o=[];B.tracks.forEach(function(tr){tr.k.forEach(function(k){if(k._pass)o.push(k.id)})});return o},pace:function(){oPxFix();return {march:O_MK,voyage:O_VK}},stop:function(){return oRev?oRev.kind:null},legs:function(){return LEGS.length},moving:function(){return oInMove(t)},halted:function(){return oHalt!=null},month:function(){var ym=oYM(t);return ym[0]+'-'+oP2(ym[1])},rate:function(){return oRate(t)},shown:function(){return OC.filter(function(c){return !landing&&t>=c.t-1e-6}).map(function(c){return c.id})},held:function(id){var p=OPL.filter(function(x){return x.id===id})[0],c=p&&oHeld(p,t);return c?c.by:null}};api.merging=function(){return Object.keys(mrg)};api.stopAt=stopAt;
Object.defineProperty(api,'modern',{get:function(){return {on:!!modOn,off:modOff,hill:!!hsVis}}});
global.__wm=api; return api;
};
})(window);
