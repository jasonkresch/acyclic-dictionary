import re,json,sys
s=[json.loads(i)for i in open('../input/starts.jsonl')]
for i in sorted(s,key=lambda i:i['label']):
 if any(re.search(r,i[f],re.I)for f,r in zip(('spelling','english','pos','label'),sys.argv[1:])): print(i['label'],i['english'])
