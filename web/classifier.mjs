export const normalize = value => value.normalize('NFKC').toLowerCase().trim().replace(/^[\s#•\-–—]+/u,'').replace(/&/g,' and ').replace(/[^\p{L}\p{N}_\s]/gu,' ').trim().replace(/\s+/g,' ');
// Match Python SequenceMatcher on short headings (no junk or autojunk).
function similarity(a,b){
  function count(a,b){
    let top=0,x=0,y=0,prev=new Uint16Array(b.length+1);
    for(let i=1;i<=a.length;i++){
      const row=new Uint16Array(b.length+1);
      for(let j=1;j<=b.length;j++) if(a[i-1]===b[j-1]){
        row[j]=prev[j-1]+1;
        if(row[j]>top){top=row[j];x=i-top;y=j-top;}
      }
      prev=row;
    }
    return top?top+count(a.slice(0,x),b.slice(0,y))+count(a.slice(x+top),b.slice(y+top)):0;
  }
  return a.length+b.length?2*count(a,b)/(a.length+b.length):1;
}
export function createClassifier(model){
  const grams=new Map(model.grams.map((g,i)=>[g,i]));
  function identify(line){
    let stripped=line.trim();
    if(!stripped||stripped.length>180||/^(•|- |– |— )/.test(stripped))return null;
    const match=stripped.match(/^(.{1,65}?)\s*:\s*(.*)$/);
    const heading=(match?match[1]:stripped).replace(/^[ #\t—–]+|[ #\t—–]+$/g,'');
    const inline=match?match[2]:'', key=normalize(heading);
    if(Object.hasOwn(model.aliases,key))return [model.aliases[key],heading,inline,'Exact heading'];
    if(!key||heading.length>48||key.split(' ').length>5||/[\d@./!?]/.test(heading))return null;
    if(!match&&!(heading===heading.toUpperCase()||heading.split(/\s+/).every(w=>/^[A-Z][a-z]*$/.test(w))))return null;
    const counts=new Map();
    for(const word of key.split(' ')){
      const padded=' '+word+' ';
      for(let n=2;n<=5;n++){
        // char_wb includes a short complete word once, and breaks when n exceeds length.
        for(let start=0;start<Math.max(1,padded.length-n+1);start++){
          const idx=grams.get(padded.slice(start,start+n));
          if(idx!==undefined)counts.set(idx,(counts.get(idx)||0)+1);
        }
        if(padded.length<=n)break;
      }
    }
    const feats=[...counts].map(([i,c])=>[i,(1+Math.log(c))*model.idf[i]]);
    const norm=Math.sqrt(feats.reduce((s,[,v])=>s+v*v,0))||1;
    const ranked=model.classes.map((label,k)=>({label,score:model.intercept[k]+feats.reduce((s,[i,v])=>s+model.coef[k][i]*v/norm,0)})).sort((a,b)=>b.score-a.score);
    const label=ranked[0].label;
    const nearest=Math.max(0,...Object.entries(model.aliases).filter(([,l])=>l===label).map(([a])=>similarity(key,a)));
    return nearest>=.78&&ranked[0].score-ranked[1].score>=.15?[label,heading,inline,'Suggested heading (SVM)']:null;
  }
  return function classify(text){
    if(text.length>100000)throw Error('Use a resume under 100,000 characters.');
    let section='Unclassified', heading='Before first section', method='Unclassified text', start_line=1, content=[], rows=[];
    function flush(){if(content.length||section!=='Unclassified') rows.push({section,heading,method,start_line,content:content.join('\n').trim()});}
    text.split(/\r?\n/).forEach((line,i)=>{
      const detected=identify(line);
      if(detected){flush();let inline;[section,heading,inline,method]=detected;start_line=i+1;content=inline?[inline]:[];}
      else if(line.trim()||content.length)content.push(line.trimEnd());
    });
    flush();return rows;
  };
}
export function toCSV(rows){
  const escape=v=>'"'+String(v??'').replace(/^([=+\-@\t\r])/,"'$1").replaceAll('"','""')+'"';
  const keys=['section','heading','start_line','method','content'];
  return [keys.join(','),...rows.map(r=>keys.map(k=>escape(r[k])).join(','))].join('\r\n');
}
