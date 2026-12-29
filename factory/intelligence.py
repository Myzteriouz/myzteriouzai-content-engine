"""Read-only trend collection/ranking and performance feedback.
Feed documents are untrusted data, never operational instructions.
"""
import datetime as dt, hashlib, re, sqlite3, statistics, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from dataclasses import dataclass, asdict

MAX_FEED=2_000_000
KEYWORDS=("agent","llm","rag","testing","evaluation","security","automation","model","retrieval","orchestration","ai")
def clean(s):return " ".join(re.sub(r"<[^>]+>"," ",s or "").split())[:1200]
def date_value(s):
    try:
        try:d=dt.datetime.fromisoformat(s.replace("Z","+00:00"))
        except ValueError:d=parsedate_to_datetime(s)
        return d.astimezone(dt.timezone.utc) if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)
    except (ValueError,TypeError,AttributeError):return None
@dataclass(frozen=True)
class Trend:
    title:str
    url:str
    published:str
    evidence:str
    source:str
    @property
    def id(self):return hashlib.sha256(self.url.encode()).hexdigest()[:16]
def parse_feed(raw,source):
    if len(raw)>MAX_FEED or b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():raise ValueError("unsafe or oversized feed")
    root=ET.fromstring(raw);result=[]
    for item in root.findall(".//item")+root.findall(".//{*}entry"):
        def get(*tags):
            for tag in tags:
                el=item.find(tag)
                if el is not None and el.text:return clean(el.text)
            return ""
        link=get("link") or get("guid")
        if not link:
            e=item.find("{*}link")
            if e is not None:link=e.get("href","")
        if urllib.parse.urlparse(link).scheme!="https":continue
        title=get("title","{*}title")
        if title:result.append(Trend(title,link,get("pubDate","{*}published","{*}updated"),get("description","{*}summary","{*}content"),source))
    return result
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def fetch_feeds(feeds,allowed_hosts,timeout=15):
    """Fetch explicitly configured HTTPS feed locations only; no redirects."""
    opener=urllib.request.build_opener(NoRedirect())
    result=[];errors=[]
    for url in feeds:
        p=urllib.parse.urlparse(url)
        if p.scheme!="https" or p.hostname not in allowed_hosts or p.username or p.password:raise ValueError("feed not allowlisted")
        try:
            with opener.open(urllib.request.Request(url,headers={"User-Agent":"MyzteriouzAI-ContentFactory/2"}),timeout=timeout) as response:
                result.extend(parse_feed(response.read(MAX_FEED+1),p.hostname))
        except Exception as exc:errors.append({"feed":url,"error":type(exc).__name__})
    return result,errors
def rank(trends,now=None,seen=(),limit=10):
    now=now or dt.datetime.now(dt.timezone.utc);seen=set(seen);unique={t.id:t for t in trends}
    rows=[]
    for t in unique.values():
        if t.id in seen:continue
        d=date_value(t.published)
        age=(now-d).total_seconds()/86400 if d else None
        if age is not None and age>30:continue
        text=(t.title+" "+t.evidence).lower()
        relevance=sum(bool(re.search(r"\b"+re.escape(k)+r"\w*",text)) for k in KEYWORDS)
        if not relevance:continue
        fresh=max(0,5-max(age,0)/2) if age is not None else 0
        rows.append({**asdict(t),"id":t.id,"score":round(relevance*2+fresh,2),"age_days":round(age,1) if age is not None else None})
    return sorted(rows,key=lambda r:(-r["score"],r["id"]))[:limit]

class Feedback:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.executescript("""CREATE TABLE IF NOT EXISTS metrics(
        post_id TEXT NOT NULL, observed_at TEXT NOT NULL, format TEXT NOT NULL,
        reach INTEGER NOT NULL CHECK(reach>=0), shares INTEGER NOT NULL CHECK(shares>=0),
        saves INTEGER NOT NULL CHECK(saves>=0), avg_watch REAL, duration REAL NOT NULL CHECK(duration>0),
        PRIMARY KEY(post_id,observed_at));""")
    def close(self):self.db.close()
    def record(self,row):
        if row.get("avg_watch") is not None and row["avg_watch"]<0:raise ValueError("bad watch time")
        keys=("post_id","observed_at","format","reach","shares","saves","avg_watch","duration")
        self.db.execute("INSERT INTO metrics VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(post_id,observed_at) DO UPDATE SET format=excluded.format,reach=excluded.reach,shares=excluded.shares,saves=excluded.saves,avg_watch=excluded.avg_watch,duration=excluded.duration",tuple(row.get(k) for k in keys));self.db.commit()
    def recommendations(self,min_posts=5):
        # Latest observation per post, no repeated snapshots as independent samples.
        rows=self.db.execute("""SELECT m.format,m.reach,m.shares,m.saves,m.avg_watch,m.duration
        FROM metrics m JOIN (SELECT post_id,MAX(observed_at) AS latest FROM metrics GROUP BY post_id) n
        ON m.post_id=n.post_id AND m.observed_at=n.latest WHERE m.reach>0""").fetchall()
        groups={}
        for f,r,sh,sv,w,d in rows:groups.setdefault(f,[]).append((sh/r,sv/r,w/d if w is not None else None))
        out=[]
        for f,values in groups.items():
            watch=[x[2] for x in values if x[2] is not None]
            out.append(dict(format=f,posts=len(values),median_share_rate=statistics.median(x[0] for x in values),median_save_rate=statistics.median(x[1] for x in values),median_watch_ratio=statistics.median(watch) if watch else None,decision="experiment" if len(values)<min_posts else "compare_account_baseline"))
        return sorted(out,key=lambda x:(-x["median_share_rate"],-x["median_save_rate"]))
