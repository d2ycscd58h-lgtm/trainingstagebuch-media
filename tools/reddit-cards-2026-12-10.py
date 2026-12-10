# Bilder 4:5 für den Reddit-Post (10.12.2026): Überschrift + App-Screenshot
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import re
F = re.search(r"^F = '(.*?)'", open(__file__.replace('reddit-cards-2026-12-10.py','render-2026-12-10.py')).read(), re.M).group(1)
def font(w, s): return ImageFont.truetype(F + w + '.ttf', s)
SRC='/home/claude/work/reddit/'; W,H=1080,1350
cards=[('r1','Log a set in seconds','Last time and today\'s goal, right there'),
       ('r2','See what you trained','Muscle map and progress charts'),
       ('r3','Recipes for your training','Scale servings and meal-prep days'),
       ('r4','Optional cycle calendar','Phases, tips and your best training day')]
for i,(n,t1,t2) in enumerate(cards,1):
    im=Image.new('RGB',(W,H),(14,18,28)); d=ImageDraw.Draw(im)
    for y in range(H):
        a=y/H; d.line([(0,y),(W,y)],fill=(int(14+16*a),int(22+10*a),int(40+20*(1-a))))
    d.text((W/2,92),t1,font=font('Bold',64),fill=(255,255,255),anchor='mm')
    d.text((W/2,168),t2,font=font('Medium',38),fill=(150,190,255),anchor='mm')
    sc=Image.open(SRC+n+'.png').convert('RGB'); h=1090; w=int(sc.width*h/sc.height); sc=sc.resize((w,h),Image.LANCZOS)
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle([0,0,w-1,h-1],46,fill=255)
    x=(W-w)//2; y=232
    sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).rounded_rectangle([x,y+14,x+w,y+h+14],50,fill=150); sh=sh.filter(ImageFilter.GaussianBlur(26))
    im.paste((0,0,0),(0,0),sh)
    ImageDraw.Draw(im).rounded_rectangle([x-5,y-5,x+w+4,y+h+4],51,fill=(52,60,78))
    im.paste(sc,(x,y),m)
    im.save(f'/home/claude/work/reddit/trainingstagebuch-{i}.jpg',quality=92)
print('ok')
