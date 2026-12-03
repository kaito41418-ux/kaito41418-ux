"""Look up one public example in first-party directories. Python 3.10+."""
import argparse
import json
import re
from datetime import datetime, timezone
from html import unescape
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

CIPO = 'https://ised-isde.canada.ca/cipo/trademark-search'

def read(url, payload=None):
    body = json.dumps(payload).encode() if payload is not None else None
    req = Request(url, data=body, headers={'Content-Type':'application/json','User-Agent':'PublicNameCheck/1.0'})
    with urlopen(req, timeout=15) as response:
        return response.read().decode('utf-8')

def row(area, result, observation, url, **fields):
    return dict(area=area, result=result, observation=observation, source=url,
                checked_utc=datetime.now(timezone.utc).isoformat(timespec='seconds'), **fields)

def uncertain(area, url, error):
    reason = f'HTTP {error.code}' if isinstance(error, HTTPError) else type(error).__name__
    return row(area,'unconfirmed',reason,url)

def domain(name):
    label=name+'.com'
    url='https://rdap.verisign.com/com/v1/domain/'+label
    try:
        d=json.loads(read(url))
        if d.get('ldhName','').lower()==label and d.get('objectClassName')=='domain':
            return row('Domain','registered',label,url)
        return row('Domain','unconfirmed','Registry returned no matching record.',url)
    except HTTPError as e:
        if e.code==404:
            return row('Domain','unconfirmed','No registry record; registrar availability still needs checking.',url)
        return uncertain('Domain',url,e)
    except (URLError,ValueError,TimeoutError) as e:
        return uncertain('Domain',url,e)

def github(name):
    url='https://api.github.com/users/'+name
    try:
        d=json.loads(read(url))
        if d.get('login','').casefold()==name:
            return row('GitHub','taken','@'+d['login'],d['html_url'])
        return row('GitHub','unconfirmed','Account identity did not match.',url)
    except (URLError,ValueError,TimeoutError) as e:
        return uncertain('GitHub',url,e)

def match(title, name):
    if title.casefold()==name:
        return 'exact title'
    if re.search(r'(?<!\w)'+re.escape(name)+r'(?!\w)',title,re.I):
        return 'contains name'
    return 'different title'

def apple(name):
    url='https://itunes.apple.com/search?'+urlencode(dict(term=name,entity='software',country='us',limit=50))
    try:
        results=json.loads(read(url))['results']
        rows=[row('US App Store',match(r['trackName'],name),r['trackName'],r['trackViewUrl'],store_id=r['trackId'])
              for r in results if match(r['trackName'],name)!='different title']
        return [row('US App Store search','search results',f'{len(results)} results returned',url),*rows]
    except (KeyError,URLError,ValueError,TimeoutError) as e:
        return [uncertain('US App Store',url,e)]

class PageTitle(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title=None
    def handle_starttag(self,tag,attrs):
        attributes=dict(attrs)
        if tag=='meta' and attributes.get('property')=='og:title':
            self.title=attributes.get('content')

def social(name,platform):
    url=('https://www.instagram.com/'+name+'/' if platform=='Instagram'
         else 'https://www.tiktok.com/@'+name)
    try:
        doc=PageTitle()
        doc.feed(read(url))
        title=doc.title or ''
        if re.search(r'@'+re.escape(name)+r'(?![\w.])',title,re.I):
            return row(platform,'taken',title,url)
        return row(platform,'unconfirmed','No exact public profile identity in the page title.',url)
    except (URLError,ValueError,TimeoutError) as e:
        return uncertain(platform,url,e)

def android(name,package):
    url='https://play.google.com/store/apps/details?'+urlencode(dict(id=package,hl='en',gl='US'))
    try:
        doc=PageTitle()
        doc.feed(read(url))
        suffix=' - Apps on Google Play'
        if not doc.title or not doc.title.endswith(suffix):
            return row('US Google Play','unconfirmed','Could not verify a store listing.',url)
        title=doc.title.removesuffix(suffix)
        return row('US Google Play',match(title,name),title,url,package=package)
    except (URLError,ValueError,TimeoutError) as e:
        return uncertain('US Google Play',url,e)

def trademarks(name):
    url=CIPO+'/srch'
    params=dict(searchfield1='tmlookup_ext',textfield1=name,display='list',maxReturn='100',lang='eng',
                nicetextfield1=[],cipotextfield1=[])
    try:
        data=json.loads(read(url,params))
    except (URLError,ValueError,TimeoutError) as e:
        return [uncertain('Canadian trademarks',url,e)]
    rows=[row('Canadian trademarks','query',
              f"{len(data['docs'])} of {data['numFound']} search hits returned",url,query=name)]
    for doc in data['docs']:
        detail=CIPO+'/'+quote(doc['appNo'],safe='')+'?lang=eng'
        try:
            page=read(detail)
            status=re.search(r'id\s*=\s*"cipoStat"\s*>([^<]+)',page)
            reg=re.search(r'>Registration number</h3>\s*</div>\s*<div[^>]*>([^<]+)',page,re.I)
            if not status:
                rows.append(row('Canadian trademarks','unconfirmed',doc['markName'],detail,application=doc['appNo']))
                continue
            rows.append(row('Canadian trademarks',match(doc['markName'],name),doc['markName'],detail,
                            application=doc['appNo'],registration=reg.group(1).strip() if reg else None,
                            status=unescape(status.group(1)).strip(),nice_classes=doc['niceCodes']))
        except (URLError,ValueError,TimeoutError) as e:
            rows.append(uncertain('Canadian trademarks',detail,e))
    return rows

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name',help='one ASCII brand/handle label')
    p.add_argument('--play-id',help='a known package to check in US Google Play')
    args=p.parse_args()
    name=args.name.lower()
    if not re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?',name):
        p.error('Provide one ASCII domain label.')
    rows=[domain(name),github(name),social(name,"Instagram"),social(name,"TikTok"),*apple(name)]
    if args.play_id:
        rows.append(android(name,args.play_id))
    rows.extend(trademarks(name))
    print(json.dumps(rows,indent=2,ensure_ascii=False))
