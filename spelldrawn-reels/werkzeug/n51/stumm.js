// stumm.js: deutsche Hinweistexte und Ansagen des Spiels in den Aufnahmen unterdrücken
{const io=g.G.sim.io;if(!io._still2){io._still2=1;for(const k of ['sendTo','emit']){const f=io[k];if(typeof f==='function')io[k]=function(...a){const m=a.find(x=>x&&typeof x==='object'&&x.t);if(m&&(m.t==='hint'||m.t==='ann'))return;return f.apply(this,a)}}}}
return 1
