import { normalizeTags } from './_tags.mjs';
const cp = s => [...s].length;
function show(id, raw, note=''){ const r=normalizeTags(raw); console.log(JSON.stringify({id, note, in_cp: raw==null?null:cp(String(raw)), in_utf16: raw==null?null:String(raw).length, out:r})); return r; }
// 1.1
show('1.1a','花生，片段阅读'); show('1.1b','a，b,c，，d');
// 1.2
show('1.2a','  花生  , ,片段阅读,'); show('1.2b','\u3000花生\u3000,\u3000片段阅读\u3000'); show('1.2c','  ，  '); show('1.2d','');
// 1.3/1.4/1.5
show('1.3','PDF,History,AbC,片段阅读'); show('1.4','Foo,foo,FOO,花生,花生'); show('1.5','花生,花生 ，片段阅读,片段阅读');
// 1.6
show('1.6-20han','汉'.repeat(20)); show('1.6-21han','汉'.repeat(21)); show('1.6-20lat','a'.repeat(20)); show('1.6-21lat','a'.repeat(21));
// 1.7
show('1.7-8', Array.from({length:8},(_,i)=>'t'+i).join(',')); show('1.7-9', Array.from({length:9},(_,i)=>'t'+i).join(','));
// 1.8 Q2: normalized joined incl commas. Max under single<=20,count<=8 is 8*20+7=167. Construct pre-normalization input whose normalized=167 (max valid) and show 200/201 pre-input behavior + direct joined-length proof.
const maxValid = Array.from({length:8},()=> '汉'.repeat(20)).join(',');
console.log('1.8-maxValid joined cp=', cp(maxValid), 'utf16=', maxValid.length);
show('1.8-maxValid', maxValid);
// To probe total>200 branch: need joined>200 which is unreachable given single+count caps if dedup/caps enforced first... test raw with 11 tags of 20 (count cap hits first)
show('1.8-raw11x20', Array.from({length:11},()=> '汉'.repeat(20)).join(','));
// raw input exactly 200/201 cp (pre-norm): 10 tags x19 +9 commas=199... construct: 8 tags: 7*20 + 1*53? single cap hits. So document: total branch unreachable via valid singles; test via many duplicates collapsing? duplicates collapse before count.
show('1.8-dup-collapse', Array.from({length:20},()=> '汉'.repeat(20)).join(','));
// 1.9
const fam='\u{1F468}\u200D\u{1F469}\u200D\u{1F467}\u200D\u{1F466}';
const skin='\u{1F44D}\u{1F3FD}'; const flag='\u{1F1E8}\u{1F1F3}'; const grin='\u{1F600}';
for(const [n,s] of [['1.9a-grin19', grin+'汉'.repeat(19)],['1.9b-fam13', fam+'汉'.repeat(13)],['1.9c-skin18', skin+'汉'.repeat(18)],['1.9d-flag18', flag+'汉'.repeat(18)],['1.9e-grin20over', grin+'汉'.repeat(20)]]){
  const r=normalizeTags(s); console.log(JSON.stringify({id:n, cp:cp(s), utf16:s.length, ok:r.ok, err:r.error||null, out_cp: r.ok?cp(r.tags):null}));
}
// 1.11 C0 + DEL + pure C0
show('1.11a','花\t生,片\n段'); show('1.11b','\u0000\u0001,abc'); show('1.11c','a\u007fb'); show('1.11d','\u001f\u001f');
// 1.12
show('1.12','machine learning,深度 学习');
// 1.13
show('1.13a',''); show('1.13b','   '); show('1.13c',',,，'); show('1.13-null',null); show('1.13-undef',undefined);
// 1.14 determinism
const mixed=' Foo，FOO, foo ,花生，\u3000花生\u3000';
for(let i=0;i<3;i++) show('1.14-'+i, mixed);
// extra probes: order of checks - duplicate long tag second occurrence (length checked before dedup?)
show('X-dup-long','汉'.repeat(21)+','+'汉'.repeat(21));
show('X-count-after-dedup', Array.from({length:9},()=> 'same').join(','));
show('X-trim-fullwidth-space-only','\u3000');
// Turkish/non-latin lower: JS toLowerCase folds more than A-Z (e.g. Ä->ä, İ). Record.
show('X-nonascii','ÄBC,İ');
