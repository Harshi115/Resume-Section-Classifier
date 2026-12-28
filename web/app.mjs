import {createClassifier,toCSV} from './classifier.mjs';
const $=id=>document.getElementById(id), input=$('input'), result=$('result'), status=$('status'), classify=$('classify');
const labels=['Unclassified','Summary','Education','Experience','Skills','Projects','Certifications','Achievements','Languages','Activities','Contact'];
let rows=[], loading=false;
const model=fetch('./model.json').then(r=>{if(!r.ok)throw Error('Model could not load.');return r.json()}).then(createClassifier);
model.catch(()=>{status.textContent='Model failed to load. Refresh to retry.';});
const sample='Alex Morgan\nSoftware Developer\n\nProfessional Summary\nDeveloper building accessible applications.\n\nTechnical Skills\nPython, JavaScript, SQL, React\n\nEducation\nMCA — Example University\n\nWork Experience\nDeveloped reusable UI components and tests.\n\nPersonal Projects\nExpense Tracker — React and Node.js\n\nCertifications\nPython Fundamentals\n\nLanguages\nEnglish, Hindi';
$('sample').onclick=()=>{input.value=sample;classify.click()};
$('clear').onclick=()=>{input.value='';$('file').value='';rows=[];render();status.textContent=''};
input.addEventListener('input',()=>{if(rows.length)status.textContent='Text edited — classify again to refresh results.'});
async function extract(file){
  if(!file||!file.size||file.size>8*1024*1024)throw Error('Select a non-empty document under 8 MB.');
  const ext=file.name.split('.').pop().toLowerCase();
  if(ext==='txt')return new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer());
  if(ext==='pdf'){
    const pdfjs=await import('https://cdn.jsdelivr.net/npm/pdfjs-dist@4.10.38/build/pdf.mjs');
    pdfjs.GlobalWorkerOptions.workerSrc='https://cdn.jsdelivr.net/npm/pdfjs-dist@4.10.38/build/pdf.worker.mjs';
    const doc=await pdfjs.getDocument({data:new Uint8Array(await file.arrayBuffer()),isEvalSupported:false}).promise;
    try{
      if(doc.numPages>12)throw Error('Use a PDF with 12 pages or fewer.');
      let pages=[];
      for(let n=1;n<=doc.numPages;n++){
        const page=await doc.getPage(n), text=await page.getTextContent();let lastY=null,line='',lines=[];
        for(const it of text.items){if(!('str' in it))continue;const y=it.transform?.[5];if(lastY!==null&&Math.abs(y-lastY)>3&&line){lines.push(line);line='';}line+=(line?' ':'')+it.str;lastY=y;if(it.hasEOL){lines.push(line);line='';}}
        if(line)lines.push(line);pages.push(lines.join('\n'));
      }
      const out=pages.join('\n');if(!out.trim())throw Error('No selectable text found. Scanned PDFs need OCR.');return out;
    }finally{await doc.destroy();}
  }
  if(ext==='docx'){
    if(!window.mammoth)await new Promise((resolve,reject)=>{const s=document.createElement('script');s.src='https://cdn.jsdelivr.net/npm/mammoth@1.9.0/mammoth.browser.min.js';s.onload=resolve;s.onerror=()=>reject(Error('Document parser did not load.'));document.head.append(s);});
    const data=await window.mammoth.extractRawText({arrayBuffer:await file.arrayBuffer()});return data.value;
  }
  throw Error('Choose PDF, DOCX or TXT.');
}
async function handleFile(file){
  if(loading)return;loading=true;classify.disabled=true;status.textContent='Extracting document locally…';
  try{const text=await extract(file);if(!text.trim())throw Error('No readable text found.');input.value=text;rows=[];render();status.textContent='Text extracted. Review it, then classify.'}catch(e){status.textContent=e.message;}finally{loading=false;classify.disabled=false;}
}
$('file').onchange=e=>handleFile(e.target.files[0]);$('drop').ondragover=e=>{e.preventDefault();$('drop').classList.add('drag')};$('drop').ondragleave=()=>$('drop').classList.remove('drag');$('drop').ondrop=e=>{e.preventDefault();$('drop').classList.remove('drag');handleFile(e.dataTransfer.files[0]);};
classify.onclick=async()=>{if(!input.value.trim()){status.textContent='Paste text or choose a document first.';return}classify.disabled=true;status.textContent='Classifying headings…';try{rows=(await model)(input.value);render();status.textContent='Done. Review or correct any section.';}catch(e){status.textContent=e.message;}finally{classify.disabled=false;}};
function stats(){$('count').textContent=rows.length+' sections';$('stats').replaceChildren(...labels.map(label=>[label,rows.filter(r=>r.section===label).length]).filter(([,n])=>n).map(([l,n])=>{const s=document.createElement('span');s.textContent=l+' · '+n;return s;}));}
function render(){
  result.replaceChildren();result.className=rows.length?'':'empty';
  if(!rows.length)result.textContent='Add a resume or try the sample to see its section structure.';
  for(const row of rows){
    const section=document.createElement('article');section.className='section';const select=document.createElement('select');select.setAttribute('aria-label','Section label for '+row.heading);
    labels.forEach(l=>select.add(new Option(l,l,false,l===row.section)));select.onchange=()=>{row.section=select.value;stats()};
    const meta=document.createElement('p');meta.textContent='Line '+row.start_line+' · '+row.heading+' · '+row.method;const area=document.createElement('textarea');area.setAttribute('aria-label','Section content for '+row.heading);area.value=row.content;area.oninput=()=>row.content=area.value;
    section.append(select,meta,area);result.append(section);
  }
  stats();document.querySelectorAll('[data-export]').forEach(b=>b.disabled=!rows.length);
}
function download(data,ext,type){const url=URL.createObjectURL(new Blob([data],{type}));const a=document.createElement('a');a.href=url;a.download='resumelens.'+ext;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}
document.querySelectorAll('[data-export]').forEach(b=>b.onclick=()=>{const f=b.dataset.export;if(f==='json')download(JSON.stringify(rows,null,2),f,'application/json');else if(f==='csv')download(toCSV(rows),f,'text/csv');else download(rows.map(r=>'## '+r.section+'\n'+r.content).join('\n\n'),f,'text/markdown');});
