#!/usr/bin/env python3
"""Apply reviewed tags to existing Telegraph articles in explicit bounded batches."""
import argparse, json, time
from pathlib import Path
import yaml
import telegraph

p=argparse.ArgumentParser();p.add_argument('start',type=int);p.add_argument('end',type=int);a=p.parse_args()
if not (1 <= a.start <= a.end <= 17 and a.end-a.start < 7): raise SystemExit('Choose a batch of at most seven, within 1–17')
rows=telegraph.register(); tags=yaml.safe_load((telegraph.ROOT/'docs/publishing/stream-creation-tags.yml').read_text())['posts']
for number in range(a.start,a.end+1):
 row=next((r for r in rows if r.get('series')=='creation' and r.get('series_order')==number),None)
 if not row: raise SystemExit(f'Missing local record for {number:02d}')
 page=telegraph.api('getPage',path=row['telegraph_path'],return_content='true')
 if page.get('title') != row['title']: raise SystemExit(f'Title mismatch for {number:02d}; stopped')
 content=page.get('content',[])
 if content and content[0].get('tag')=='aside':
  existing=''.join(x for x in content[0].get('children',[]) if isinstance(x,str))
  if existing != ', '.join(tags[number]): raise SystemExit(f'Existing tags differ for {number:02d}; stopped for review')
 else:
  backup=telegraph.PAGES/row['id']/'before-tags.json';backup.parent.mkdir(parents=True,exist_ok=True)
  if not backup.exists(): backup.write_text(json.dumps(page,ensure_ascii=False,indent=2)+'\n')
  content=[{'tag':'aside','children':[', '.join(tags[number])]}]+content
  page=telegraph.api('editPage',access_token=telegraph.token(),path=row['telegraph_path'],title=row['title'],author_name='Babb',author_url='https://www.babb.tel/',content=json.dumps(content,ensure_ascii=False),return_content='true')
 row['tags']=tags[number]
 source=telegraph.PAGES/row['id']/'source.md';row['word_count']=len(source.read_text().split()) if source.exists() else 0
 telegraph.snapshot(row,page=page);telegraph.save(rows)
 print(f'{number:02d} tagged and saved',flush=True);time.sleep(1)
