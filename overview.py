"""Render the public GitHub contribution calendar as a profile overview."""
from datetime import date, timedelta
from pathlib import Path
import re
from urllib.request import urlopen
from PIL import Image, ImageDraw, ImageFont

html = urlopen("https://github.com/users/Rohit7696/contributions",timeout=30).read().decode()
counts = {key:int(n.replace(",","")) if n!="No" else 0 for key,n in
          re.findall(r'<tool-tip[^>]* for="([^"]+)"[^>]*>\s*(No|[\d,]+) contributions? on',html)}
days = {}
for tag in re.findall(r'<td[^>]*data-date=[^>]*>',html):
    attrs = dict(re.findall(r'([\w-]+)="([^"]*)"',tag))
    days[date.fromisoformat(attrs["data-date"])] = counts[attrs["id"]]
end = max(days)
start = end - timedelta(days=364)
values = [days[start+timedelta(days=i)] for i in range(365)]
bits = "".join("1" if v else "0" for v in values)
# A day in progress does not break yesterday's streak.
current = len(bits.removesuffix("0").split("0")[-1])
best = max(map(len,"".join("1" if days[k] else "0" for k in sorted(days)).split("0")))
weeks = [sum(values[i:i+7]) for i in range(1,365,7)]
bars = [sum(weeks[i:i+4]) for i in range(0,52,4)]
S=2
im=Image.new("RGBA",(1100*S,408*S))
d=ImageDraw.Draw(im)
ink="#1B1C20"; white="#FAFAF7"; grey="#BCBEC6"; mint="#84E8B4"; lemon="#F6E786"
def box(x,y,w,h,c,r=16):
    d.rounded_rectangle((x*S,y*S,(x+w)*S,(y+h)*S),r*S,fill=c)
def label(x,y,t,n=18,c=white,b=False,a="lm"):
    font=("segoeuib.ttf" if b else "segoeui.ttf") if Path("C:/Windows/Fonts").exists() else ("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf")
    f=ImageFont.truetype(font,n*S)
    assert f.getlength(str(t)) < (1100-x)*S if a=="lm" else True
    d.text((x*S,y*S),str(t),font=f,fill=c,anchor=a)
box(0,0,1100,408,"#232429",26)
box(0,0,274,408,ink,26)
box(240,0,34,408,ink,0)
box(28,28,65,65,mint,21)
label(60,59,"RP",27,ink,True,"mm")
label(110,60,"@Rohit7696",18,grey)
label(28,140,"Rohit Pawar",32,white,True)
label(28,183,"AI/ML Consultant",21,mint,True)
label(28,218,"Pune, India",18,grey)
box(28,257,216,1,"#414247",0)
for i,t in enumerate(["Machine learning","Data engineering","Business intelligence"]):
    box(30,290+i*36,7,7,lemon if i==0 else mint,3)
    label(49,293+i*36,t,17)
label(302,42,"GitHub activity",26,white,True)
label(1071,43,min(days).strftime("%d %b %Y") + " – " + end.strftime("%d %b %Y"),17,grey,False,"rm")
for i,(t,v) in enumerate([("Contributions",sum(days.values())),("Current streak",current),("Longest streak",best)]):
    x=302+i*260
    box(x,81,248,117,lemon if i==1 else "#34353B")
    label(x+18,110,t,18,ink if i==1 else grey,True)
    label(x+18,157,str(v)+((" day" if v==1 else " days") if i else ""),34,ink if i==1 else white,True)
label(302,236,"Contributions per 4 weeks",17,grey,True)
for i,v in enumerate(bars):
    x=304+i*40
    h=86*v/max(max(bars),1)
    box(x,270,25,86,"#38393F",7)
    if v: box(x,356-h,25,h,lemon if v==max(bars) else mint,6)
label(302,379,"52 weeks ago",15,grey)
label(811,379,"Today",15,grey,False,"rm")
box(834,222,236,163,"#2C2D32")
d.arc((898*S,236*S,1006*S,344*S),0,360,fill="#45464C",width=10*S)
active=sum(v>0 for v in weeks)
if active:d.arc((898*S,236*S,1006*S,344*S),-90,-90+360*active/52,fill=mint,width=10*S)
label(952,289,f"{active}/52",22,white,True,"mm")
label(952,362,"Active weeks",17,grey,True,"mm")
print(sum(days.values()),current,best,active)
im.save("overview.png")

