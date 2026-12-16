import base64, json, re, io, html
from pathlib import Path
from playwright.sync_api import sync_playwright
import os, sys, datetime as dt
from shuffle import route_for
from live import TODAY
os.chdir(Path(__file__).parent)
info=json.loads(Path("build/live.json").read_text("utf8"))
day=dt.date.fromisoformat(info["day"])
assert day == TODAY, "Run live.py first"
names=info["stickers"]
route_no,route=route_for(day)
print(day, "route",route_no+1, names)


assets=Path('assets')
out=Path('build');out.mkdir(exist_ok=True)
def data(b,mime):
    return 'data:'+mime+';base64,'+base64.b64encode(b).decode()
def image(name):
    b=(out/name).read_bytes()
    return data(b,'image/png' if b.startswith(b'\x89PNG') else 'image/webp' if b.startswith(b'RIFF') else 'image/jpeg')
def logo(n):
    return (assets/(n+'.svg')).read_text('utf8').replace('<svg ','<svg aria-hidden="true" fill="currentColor" ')
def draw(path):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{path}</svg>'

heart='<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 21.4C10.7 20.3 1 14.5 1 8.2 1 1.8 8.4-.1 12 5 15.6-.1 23 1.8 23 8.2c0 6.3-9.7 12.1-11 13.2Z"/></svg>'
pad=draw('<path d="M7 5.8C4.5 5.8 3.4 7.4 2.8 10L1.6 16c-.6 3.6 2.6 4.3 4.3 2.2l2.3-2.7h7.6l2.3 2.7c1.7 2.1 4.9 1.4 4.3-2.2L21.2 10c-.6-2.6-1.7-4.2-4.2-4.2Z"/><path d="M6 10.7h4M8 8.7v4M15.4 11.6h.1M18 9.6h.1"/>')
cal=info["calendar"]
def tile(i):
    return f'<div class="tile {"pink" if i==3 else ""}"><img src="{data((out/(names[i]+".webp")).read_bytes(),"image/webp")}" alt=""></div>'
def portrait(i,name,pos):
    return f'<div><img style="object-position:50% {pos}%" src="{image(str(i)+".img")}" alt=""><span>{html.escape(name)}</span></div>'
people=info["people"]
def social(icon,label,account):
    return f'<div class="social">{logo(icon)}<div><b>{label}</b><span>{account}</span></div></div>'
def game(id,name,minutes):
    hours, mins=divmod(minutes,60)
    label=(f"{hours}h {mins:02}m" if hours else f"{mins}m")
    name=html.escape(name)

    filename=f"{int(id)}header.jpg"
    visual=f'<img src="{image(filename)}" alt="">' if (out/filename).exists() else f'<i class="fallback">{logo("steam")}</i>'
    return f'<div class="game">{visual}<b>{name}</b><span>{label}</span></div>'
def heatmap():
    levels=['#f3f4f6','#fce7f3','#f9a8d4','#ef5ca7','#e4007f','#c2006b']
    boxes=[]
    for w,week in enumerate(cal['weeks']):
        for cell in week['contributionDays']:
            d = (dt.date.fromisoformat(cell['date']).weekday()+1)%7
            value=cell['contributionCount']
            color=levels[sum(value>=k for k in [1,2,4,8,16])]
            boxes.append(f'<rect x="{w*10}" y="{d*10}" width="8" height="8" rx="2" fill="{color}"></rect>')
    return '<svg class="heat" viewBox="0 0 '+str(len(cal['weeks'])*10-2)+' 68" role="img" aria-label="GitHub contributions over the past year">'+''.join(boxes)+'</svg>'
doc=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Wayne · @ywh555hhh</title><style>STYLE</style></head>
<body><main>
<div class="intro">
<section class="text">
<div class="brand">{logo("github")}<strong>Wayne</strong><span>@ywh555hhh</span></div>
<div class="bio"><span>MSc in AI at CityU</span><i></i>Exploring Harness · Infra · Model</div>
<h1>No work. No pay.<br><span class="word">I’m going feral<svg viewBox="0 0 256 15" preserveAspectRatio="none" aria-hidden="true"><path d="M2 11 Q100 -5 247 5 Q256 7 251 9 Q127 4 6 15 Q0 15 2 11" fill="currentColor"/></svg></span><em>!</em></h1>
<p>I’m forgetting how to talk to people.<br>Even if we’ve only talked once, hit me up.</p>
</section>
<div class="stickers">
<div></div>{tile(0)}{tile(1)}<div></div>
{tile(2)}{tile(3)}<div class="stamp">{heart}</div>{tile(4)}
<div></div>{tile(5)}{tile(6)}{tile(7)}
</div></div>
<div class="contact">
<strong>Come say hi<span>!</span></strong>
{social('steam','Steam Friend Code',info['friend'])}
{social('wechat','WeChat','Happymettermost')}
{social('qq','QQ','1916647616')}
</div>
<section class="likes">
<div class="heading"><h2 lang="ja">{heart}私の推し</h2></div>
<p>Give me a messy love triangle. I’ll pick a side and suffer. <span>Anime, manga, novels. No galgames.</span></p>
<div class="cast">{''.join(portrait(*v) for v in people)}</div>
</section>
<div class="bottom">
<section class="games">
<div class="heading"><h2>{pad}Steam <small>Last 14 days</small></h2></div>
{''.join(game(**row) for row in info['games']) or '<p>No recent games reported by Steam.</p>'}
</section>
<section class="commits">
<div class="heading"><h2>{logo("github")}GitHub</h2></div>
<p><strong>{cal["totalContributions"]}</strong> contributions in the past year</p>
{heatmap()}
<div class="totals"><div><b>{(day-dt.date.fromisoformat(info['joined'])).days:,}</b> days on GitHub</div><div><b>{info['commits']:,}</b> total commits</div></div>
</section></div>
</main></body></html>'''
sty='@font-face{font-family:Nun;src:url('+data((assets/'nunito.woff2').read_bytes(),'font/woff2')+');font-weight:200 1000}'+Path('english.css').read_text('utf8')
oshi_font=data((assets/'zen-maru-oshi.woff2').read_bytes(),'font/woff2')
sty+=f'@font-face{{font-family:ZenMaru;src:url({oshi_font});font-weight:900}}'
doc=doc.replace('STYLE',sty)
file=out/'index.html'
file.write_text(doc,'utf8')
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,channel=os.environ.get('CHROME_CHANNEL','chrome' if sys.platform=='win32' else None))
    pg=b.new_page(viewport={'width':1040,'height':400},device_scale_factor=1.5)
    pg.goto(file.resolve().as_uri())
    pg.evaluate("document.fonts.ready")
    assert pg.locator('.likes h2[lang="ja"]').inner_text() == '私の推し'
    assert pg.evaluate("Array.from(document.fonts).some(f=>f.family==='ZenMaru' && f.status==='loaded')")
    assert pg.locator('a,button').count()==0
    assert pg.evaluate("document.body.scrollWidth===1040 && Array.from(document.images).every(i=>i.complete && i.naturalWidth)")
    assert pg.locator('.games small').inner_text() == 'Last 14 days'
    assert pg.locator('.game').count() == len(info['games']) <= 4
    assert pg.locator('.cast img').count() == len(people) <= 8
    assert pg.evaluate("Array.from(document.querySelectorAll('.game, .likes p, .text, .cast')).every(el=>el.scrollWidth<=el.clientWidth+1)")
    assert pg.locator('.text').bounding_box()['height']<=355
    box=pg.locator('.stickers').bounding_box()
    pg.add_style_tag(content='.stickers{visibility:hidden}')
    pic=pg.screenshot(full_page=True)
    height=int.from_bytes(pic[20:24],'big')
    offset=[int(box[k]*.75)*2-2 for k in ('x','y')]
    pg.evaluate(Path('animate.js').read_text('utf8'),dict(background=data(pic,'image/png'),route=route,offset=offset,anchor=[1.5*box[k]-offset[j] for j,k in enumerate(('x','y'))]))
    import subprocess, imageio_ffmpeg,struct
    def render(frame,mode):
        return base64.b64decode(pg.evaluate("([i,mode])=>window.render(i,mode)",[frame,mode]).split(',')[1])
    cover=render(0,'cover')
    (out/'profile.png').write_bytes(cover)
    (out/'check1.png').write_bytes(render(0,'small'))
    (out/'check2.png').write_bytes(render(126,'small'))
    (out/'check3.png').write_bytes(render(76,'small'))
    ff=imageio_ffmpeg.get_ffmpeg_exe()
    first=subprocess.run([ff,'-loglevel','error','-f','image2pipe','-i','-','-c:v','libwebp','-lossless','1','-compression_level','4','-f','webp','-'],input=cover,stdout=subprocess.PIPE,check=True).stdout
    def u24(n):return int(n).to_bytes(3,'little')
    def chunk(tag,d):return tag+struct.pack('<I',len(d))+d+bytes(len(d)%2)
    def frame(x,y,w,h,d,img):
        assert img[8:12]==b'WEBP'
        idx=12
        while img[idx:idx+4] not in (b'VP8L',b'VP8 '):
            z=int.from_bytes(img[idx+4:idx+8],'little')
            idx+=8+z+(z%2)
            assert idx<len(img)
        z=int.from_bytes(img[idx+4:idx+8],'little')
        img=img[:12]+img[idx:idx+8+z+(z%2)]
        data=b''.join(map(u24,(x//2,y//2,w-1,h-1,d)))+b'\x02'+img[12:]
        return chunk(b'ANMF',data)
    def mux(frames):
        body=b'WEBP'+chunk(b'VP8X',b'\x02\0\0\0'+u24(1559)+u24(height-1))+chunk(b'ANIM',b'\xff'*4+b'\0\0')+b''.join(frames)
        return b'RIFF'+struct.pack('<I',len(body))+body
    parts=[[0,0,1560,height,50,first]]
    for i in range(1,200):
        patch=pg.evaluate("n=>window.render(n,'diff')",i)
        if patch:
            x,y,w,h,payload=patch
            parts.append([x,y,w,h,50,base64.b64decode(payload)])
        else: parts[-1][4]+=50
    anim=mux([frame(*x) for x in parts])
    assert sum(x[4] for x in parts)==10000
    assert all(x[0]+x[2]<=1560 and x[1]+x[3]<=height for x in parts)
    assert pg.evaluate("""async src=>{const img=new Image();img.src=src;await img.decode();return img.naturalHeight}""",data(anim,'image/webp'))==height
    (out/'profile.webp').write_bytes(anim)
    print('anim',len(anim),len(parts),sum(x[4] for x in parts))
    b.close()

