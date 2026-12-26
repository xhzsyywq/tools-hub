"""Readonly GET comparison; no API and no script execution; omit challenge tokens from evidence."""
import json,pathlib,subprocess,hashlib,difflib,datetime
R=pathlib.Path(__file__).resolve().parents[3]; O=pathlib.Path(__file__).resolve().parent
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
out={}
for name,url,filename in [('home','https://tools.sleepywhale.loc.cc/','public/index.html'),('tools','https://tools.sleepywhale.loc.cc/tools','public/tools.html')]:
 r=subprocess.run(['curl','-fsSL','--max-time','30','-A',UA,url],capture_output=True,check=True)
 a=(R/filename).read_bytes(); b=r.stdout
 # Compare content by finding the longest shared prefix and suffix.
 start=0
 while start<min(len(a),len(b)) and a[start]==b[start]: start+=1
 end=0
 while end<min(len(a)-start,len(b)-start) and a[-1-end]==b[-1-end]: end+=1
 old=a[start:len(a)-end] if end else a[start:]; new=b[start:len(b)-end] if end else b[start:]
 out[name]={'http':'200 (curl -f)','local_sha256':hashlib.sha256(a).hexdigest(),'online_sha256':hashlib.sha256(b).hexdigest(),'local_bytes':len(a),'online_bytes':len(b),'prefix_bytes':start,'suffix_bytes':end,'local_changed_bytes':len(old),'online_insert_bytes':len(new),'local_equals_online_after_removing_insertion':len(old)==0 and b[:start]+b[len(b)-end:]==a,'insertion_contains_inline_script':b'<script' in b[max(0,start-1):len(b)-end], 'insertion_contains_cf_challenge_marker':b'__CF$cv$params' in new,'insertion_references_same_origin_cdn_cgi':b'/cdn-cgi/challenge-platform/' in new,'note':'不保存动态挑战脚本原文或参数；此比较不能证明完整部署commit。'}
(O/'online-html-compare.json').write_text(json.dumps({'ts':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),'pages':out},ensure_ascii=False,indent=2)+'\n')
print(json.dumps(out,ensure_ascii=False,indent=2))
