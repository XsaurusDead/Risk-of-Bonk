// Bewegung im Schloss: mehrere Bilder mit Zeitabstand + Prüfung, ob wandernde Bausteine springen
const fs=require('fs'); let s=fs.readFileSync(__dirname+'/hub.cjs','utf8'); s=s.replace("console.log(n,T(),JSON.stringify(r));","console.log(n,T(),JSON.stringify(r)); await pg.waitForTimeout(+(process.env.PAUSE||400));"); fs.writeFileSync(__dirname+'/hub_bew.cjs',s);
