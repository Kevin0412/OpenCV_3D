import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import cv2
from cv3d import IIID, IIID2
from PIL import Image, ImageDraw
from itertools import product

out=Path("render-output")
out.mkdir(exist_ok=True)
preview=Path("docs/generated")
preview.mkdir(parents=True,exist_ok=True)
# The original frame-return mode still calls waitKey; disable only GUI polling.
cv2.waitKey=lambda *args: -1
objects=[]
vertices=list(product((-100,100),repeat=3))
for i,a in enumerate(vertices):
    for b in vertices[i+1:]:
        if sum(x!=y for x,y in zip(a,b))==1:
            objects.append([a,b,(230,200,90),2,8,"line"])
for end,color in [((230,0,0),(70,70,255)),((0,230,0),(70,255,70)),((0,0,230),(255,120,70))]:
    objects.append([(0,0,0),end,color,3,8,"line"])
objects.append([(0,0,70),(80,220,255),45,2,"ring"])
objects.append([(60,45,70),(70,230,140),15,-1,"sphere"])
def image(frame):
    return Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB))
def render(angle,d):
    return image(IIID.show(objects,(0,0,0),800,560,[angle,30,1,0,0],d))
ortho=render(45,(1,0))
perspective=render(45,(495,330))
panorama=image(IIID2.show([o for o in objects if o[-1]!="sphere"],(300,260,120),960,480))
gallery=Image.new("RGB",(960,856),"#161b22")
draw=ImageDraw.Draw(gallery)
for i,(name,im) in enumerate([("orthographic",ortho),("perspective",perspective),("panoramic",panorama)]):
    im.save(out/(name+".png"))
    if i<2:
        gallery.paste(im.resize((480,336)),(i*480,0))
        draw.text((i*480+8,340),name,fill="white")
    else:
        gallery.paste(im,(0,368))
        draw.text((8,370),name,fill="white")
frames=[render(a,(1,0)).resize((480,336)) for a in range(0,360,6)]
frames[0].save(out/"rotation.gif",save_all=True,append_images=frames[1:],duration=70,loop=0,optimize=True)
gallery.save(preview/"gallery.webp",quality=88)
