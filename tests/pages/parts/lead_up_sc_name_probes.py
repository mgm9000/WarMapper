"""The probes of tests/pages/parts/lead_up_sc_name.py (15 Dec 2026): JS run in the page that measure where a name and a unit's label stand and what they overlap.
lead_up_sc_name_polygon.json is South Carolina's outline in 1780 (lon, lat): the boundary lines of data/recon/sc-1775.geojson with its shore segments."""
import json, os
POLY = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lead_up_sc_name_polygon.json')))
# JS helpers: overlay overlap finder, SC probe, Cornwallis probe
HELP = """
var POLY=%s;
function inPoly(lon,lat){var c=false;for(var i=0,j=POLY.length-1;i<POLY.length;j=i++){var a=POLY[i],b=POLY[j];if(((a[1]>lat)!==(b[1]>lat))&&(lon<(b[0]-a[0])*(lat-a[1])/(b[1]-a[1])+a[0]))c=!c}return c}
function rectOf(el){var b=el.getBoundingClientRect();return [b.left,b.top,b.right,b.bottom]}
function ovl(a,b,pad){pad=pad||0;return a[0]<b[2]+pad&&a[2]>b[0]-pad&&a[1]<b[3]+pad&&a[3]>b[1]-pad}
function pathHit(el,R){var L=0;try{L=el.getTotalLength()}catch(e){return false}var m=el.getScreenCTM();if(!m)return false;var svg=el.ownerSVGElement,pt=svg.createSVGPoint();
  for(var s=0;s<=L;s+=2){var p=el.getPointAtLength(s);pt.x=p.x;pt.y=p.y;var q=pt.matrixTransform(m);if(q.x>=R[0]&&q.x<=R[2]&&q.y>=R[1]&&q.y<=R[3])return true}return false}
function kindOf(el,ov){var top=el;while(top.parentNode&&top.parentNode!==ov)top=top.parentNode;var h=top.outerHTML||'';var idx=Array.prototype.indexOf.call(ov.children,top);var k;
  if(/class="vwmk"/.test(h))k='number';else if(/†/.test(h)&&/m-red|m-blue/.test(h))k='clash+dagger';else if(/ulab/.test(h))k='force';else if(/<rect[^>]*rx="1.4"/.test(h))k='clash';else if(/class="(al|sl|opl|wl|rl|hl|pl|lm)/.test(h)&&top.tagName==='text')k='name';else if(top.tagName==='g'&&/stroke-dasharray|stroke-width="[0-9.]+"/.test(h)&&/<path/.test(h)&&!/<rect/.test(h))k='line/flag';else k='other';
  var tx=(top.textContent||'').trim().slice(0,24);return k+'#'+idx+(tx?'('+tx+')':'')}
function overlaps(R,skip,ov,pad){var seen={},out=[];ov.querySelectorAll('path,rect,circle,ellipse,text,line,polygon,image').forEach(function(el){if(skip&&skip.contains(el))return;
  var cs=el.tagName==='text'&&/^(al|sl|opl|wl|rl|hl|pl|lm)(\\s|$)/.test(el.getAttribute('class')||'');var b=rectOf(el);if(!(b[2]-b[0])&&!(b[3]-b[1]))return;if(!ovl(b,R,pad||0))return;
  if(el.tagName==='path'||el.tagName==='line'){if(el.tagName==='line'){var x1=+el.getAttribute('x1'),y1=+el.getAttribute('y1'),x2=+el.getAttribute('x2'),y2=+el.getAttribute('y2');var m=el.getScreenCTM(),svg=el.ownerSVGElement,pt=svg.createSVGPoint(),hit=false;for(var s=0;s<=20;s++){pt.x=x1+(x2-x1)*s/20;pt.y=y1+(y2-y1)*s/20;var q=pt.matrixTransform(m);if(q.x>=R[0]&&q.x<=R[2]&&q.y>=R[1]&&q.y<=R[3])hit=true}if(!hit)return}
    else if(!pathHit(el,R)&&(b[2]-b[0]>30||b[3]-b[1]>30))return}
  var k=kindOf(el,ov);if(!seen[k]){seen[k]=1;out.push(k)}});return out}
""" % json.dumps(POLY)
SC = HELP + """
(function(){var m=__wm.mv.map,cr=m.getContainer().getBoundingClientRect(),ov=document.getElementById('ov'),out={};
 var t=null;ov.querySelectorAll('text.al').forEach(function(e){if(e.textContent==='SOUTH CAROLINA'||e.textContent==='SC')t=e});
 var v=__wm.views();if(v){out.view=v.i;out.gate=v.gate;out.phase=v.phase;out.zoom=+v.zoom.toFixed(2);out.box=v.box}
 out.cr=[cr.width,cr.height];
 if(!t){out.drawn=false;return out}
 var R=rectOf(t);out.drawn=true;out.rect=[R[0]-cr.left,R[1]-cr.top,R[2]-cr.left,R[3]-cr.top].map(function(x){return Math.round(x)});out.w=Math.round(R[2]-R[0]);
 var c=m.unproject([(R[0]+R[2])/2-cr.left,(R[1]+R[3])/2-cr.top]);out.at=[+c.lng.toFixed(2),+c.lat.toFixed(2)];
 var cs=[[R[0],R[1]],[R[2],R[1]],[R[0],R[3]],[R[2],R[3]],[(R[0]+R[2])/2,(R[1]+R[3])/2]].map(function(p){var q=m.unproject([p[0]-cr.left,p[1]-cr.top]);return inPoly(q.lng,q.lat)});
 out.inside=cs.filter(Boolean).length+'/5';out.insideAll=cs.every(Boolean);
 out.leader=!!document.querySelector('g.vwlead');
 out.edge=R[0]<cr.left+2||R[2]>cr.right-2||R[1]<cr.top+2||R[3]>cr.bottom-2;
 out.order={sc:Array.prototype.indexOf.call(ov.children,t),n:ov.children.length};
 var ui=[];document.querySelectorAll('#vwbox,.bl,.ctl,.credit,#credit,.mapbtn,.maplibregl-ctrl').forEach(function(e){var b=e.getBoundingClientRect();if(b.width>2&&b.height>2&&getComputedStyle(e).visibility!=='hidden'&&ovl(R,[b.left,b.top,b.right,b.bottom],0))ui.push((e.id||e.className).toString().slice(0,20))});out.ui=ui;
 out.under=overlaps(R,t,ov,0).filter(function(k){return !/^name#/.test(k)});out.names=overlaps(R,t,ov,0).filter(function(k){return /^name#/.test(k)});
 return out})()
"""
CW = HELP + """
(function(){var m=__wm.mv.map,cr=m.getContainer().getBoundingClientRect(),ov=document.getElementById('ov'),out={};
 var lab=null;ov.querySelectorAll('text.ulab').forEach(function(e){if(/^Cornwallis/.test(e.textContent.trim()))lab=e});if(!lab)return {drawn:false};
 var g=lab.parentNode,R=rectOf(lab);out.drawn=true;out.label=[R[0]-cr.left,R[1]-cr.top,R[2]-cr.left,R[3]-cr.top].map(function(x){return Math.round(x)});
 var fr=g.querySelector(':scope > g');if(fr){var F=rectOf(fr);out.symbol=[F[0]-cr.left,F[1]-cr.top,F[2]-cr.left,F[3]-cr.top].map(function(x){return Math.round(x)})}
 var ln=g.querySelector(':scope > line');out.tether=!!ln;if(ln){out.tetherLen=Math.round(Math.hypot(ln.getAttribute('x2')-ln.getAttribute('x1'),ln.getAttribute('y2')-ln.getAttribute('y1')))}
 var o=overlaps(R,g,ov,1);out.over=o.filter(function(k){return !/^name#/.test(k)});out.names=o.filter(function(k){return /^name#/.test(k)});
 var edge=R[0]<cr.left+2||R[2]>cr.right-2||R[1]<cr.top+2||R[3]>cr.bottom-2;out.edge=edge;
 var bx=document.getElementById('vwbox');if(bx&&!bx.hidden){var b=bx.getBoundingClientRect();out.box=ovl(R,[b.left,b.top,b.right,b.bottom],0)}
 var c=m.unproject([(R[0]+R[2])/2-cr.left,(R[1]+R[3])/2-cr.top]);out.at=[+c.lng.toFixed(2),+c.lat.toFixed(2)];
 return out})()
"""
