"""Build an A4 lesson spread. Supply Korean and Simplified Chinese TTF/TTC fonts."""
import argparse
import json
import re
from pathlib import Path
import qrcode
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

def build(lesson, url, korean, chinese, latin):
    data = json.loads((lesson / "lesson.json").read_text(encoding="utf-8"))
    for name, path in [("KR", korean), ("CN", chinese), ("Latin", latin)]:
        pdfmetrics.registerFont(TTFont(name, str(path)))
    c = Canvas(str(lesson / "lesson.pdf"), pagesize=A4)
    c.setTitle(data["title"] + " | 천자문으로 배우는 한국어")
    c.setAuthor("천자문으로 배우는 한국어")
    ink, muted, teal, paper, line = "#142D30", "#4C6565", "#17685D", "#FAF8F0", "#D7E1D8"
    width, height = A4

    def box(x, y, w, h, color, radius=0):
        c.setFillColor(HexColor(color))
        if radius:
            c.roundRect(x, height-y-h, w, h, radius, fill=1, stroke=0)
        else:
            c.rect(x, height-y-h, w, h, fill=1, stroke=0)

    def text(x, y, s, size=11, font="KR", color=ink):
        c.setFillColor(HexColor(color))
        for part in re.findall(r"[가-힣]+|[^가-힣]+", s):
            face = "KR" if "가" <= part[0] <= "힣" else font
            c.setFont(face, size)
            c.drawString(x, height-y, part)
            x += pdfmetrics.stringWidth(part, face, size)

    def rule(x1, y, x2, color=line):
        c.setStrokeColor(HexColor(color))
        c.setLineWidth(.65)
        c.line(x1, height-y, x2, height-y)

    def dot(x, y, radius, color):
        c.setFillColor(HexColor(color))
        c.circle(x, height-y, radius, stroke=0, fill=1)

    def shape(points, color):
        p = c.beginPath()
        for i, (x, y) in enumerate(points):
            (p.moveTo if i == 0 else p.lineTo)(x, height-y)
        p.close()
        c.setFillColor(HexColor(color))
        c.drawPath(p, stroke=0, fill=1)

    def picture(x, y, w, h, index):
        box(x, y, w, h, ["#A2D6E0", "#DBE9BE", "#233F60", "#F5DA91"][index])
        if index == 0:
            for dx, dy, size in [(32,24,13),(48,19,16),(66,25,11),(164,28,10),(176,22,14),(192,27,10)]:
                dot(x+dx, y+dy, size, "#FBFAF0")
        elif index == 1:
            shape([(x,y+h),(x,y+31),(x+51,y+14),(x+110,y+36),(x+168,y+7),(x+w,y+34),(x+w,y+h)], "#638858")
            shape([(x,y+h),(x+70,y+30),(x+132,y+40),(x+w,y+25),(x+w,y+h)], "#9CB46A")
            shape([(x+81,y+h),(x+130,y+27),(x+137,y+28),(x+113,y+h)], "#E5D39F")
        elif index == 2:
            dot(x+172, y+21, 14, "#F2DC9A")
            dot(x+178, y+17, 13, "#233F60")
            for dx,dy in [(20,14),(43,31),(72,17),(108,29),(132,11),(213,19),(199,36)]:
                dot(x+dx,y+dy,1.2,"#F8E8B7")
            shape([(x,y+h),(x,y+42),(x+44,y+35),(x+90,y+46),(x+142,y+37),(x+w,y+44),(x+w,y+h)], "#162F45")
        else:
            dot(x+183,y+18,12,"#FFF1B8")
            shape([(x,y+h),(x,y+39),(x+85,y+29),(x+164,y+37),(x+w,y+31),(x+w,y+h)], "#CB943A")
            for dx, top in [(29,21),(50,16),(72,26),(109,15),(142,25),(207,24)]:
                shape([(x+dx-1,y+h),(x+dx-1,y+top),(x+dx+2,y+top),(x+dx+2,y+h)], "#7D541E")
                for j in range(3):
                    dot(x+dx+3*(-1)**j,y+top+4*j,2.6,"#9A6925")

    def page(number):
        box(0,0,width,height,paper)
        box(0,0,width,8,teal)
        text(38,43,"천자문으로 배우는 한국어",12,color=teal)
        text(218,43,"跟着《千字文》学韩语",11,"CN",teal)
        rule(38,57,557)
        rule(38,793,557)
        text(38,813,"제1권 · 제1과",9,color=muted)
        text(119,813,"入门",9,"CN",muted)
        text(529,813,f"{number} / 2",9,"Latin",muted)

    def qr(x, y, size):
        matrix = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=4)
        matrix.add_data(url)
        matrix.make(fit=True)
        cells = matrix.get_matrix()
        box(x,y,size,size,"#FFFFFF")
        step = size/len(cells)
        c.setFillColor(HexColor("#122426"))
        path = c.beginPath()
        for row, values in enumerate(cells):
            for col, marked in enumerate(values):
                if marked:
                    path.rect(x+col*step,height-y-(row+1)*step,step,step)
        c.drawPath(path, fill=1, stroke=0)
        c.linkURL(url,(x,height-y-size,x+size,height-y),relative=0)

    page(1)
    box(38,72,519,148,"#183C3E",13)
    text(57,99,"제1과",12,color="#C4E4D5")
    text(101,99,"第1课",11,"CN","#C4E4D5")
    text(56,153,data["title"],44,"CN","#FFFFFF")
    text(59,178,data["pinyin"],13,"Latin","#D8EEE6")
    text(206,178,"천지현황",12,color="#D8EEE6")
    text(59,202,"하늘은 검고 땅은 누렇다.",12,color="#FFFFFF")
    text(239,202,"天色幽暗，大地呈黄色。",11,"CN","#FFFFFF")
    qr(449,91,86)
    text(455,196,"음원",9,color="#FFFFFF")
    text(484,196,"扫码听音",9,"CN","#FFFFFF")
    text(38,248,"글자에서 단어로",16,color=teal)
    text(186,248,"从汉字到韩语词汇",11,"CN",muted)
    for index, (han, pinyin, gloss, meaning, words) in enumerate(data["characters"]):
        x = 38 + (index % 2)*264
        y = 267 + (index // 2)*243
        box(x,y,255,227,"#FFFFFF",10)
        picture(x+10,y+10,235,51,index)
        text(x+12,y+112,han,37,"CN",teal)
        text(x+68,y+84,pinyin,13,"Latin")
        text(x+68,y+108,gloss,13)
        text(x+147,y+108,meaning,11,"CN",muted)
        rule(x+12,y+123,x+242)
        for row, (word, ko, zh) in enumerate(words):
            baseline = y+147+28*row
            text(x+13,baseline,ko,12)
            text(x+82,baseline,word,10,"CN",muted)
            text(x+138,baseline,zh,10,"CN")
            if row < 2:
                rule(x+12,baseline+8,x+242)
    text(38,763,"황색은 일상에서 ‘노란색’이라고도 해요.",10)
    text(305,763,"日常更常说“노란색”。",10,"CN",muted)
    c.showPage()

    page(2)
    text(38,100,"한국어로 말해요",27)
    text(292,100,"开口说韩语",16,"CN",teal)
    text(38,129,"실생활 예문",16,color=teal)
    text(157,129,"实用例句",11,"CN",muted)
    box(38,141,519,130,"#FFFFFF",10)
    for i,(ko,zh) in enumerate(data["examples"]):
        y = 164+29*i
        text(54,y,ko,12)
        text(314,y,zh,11,"CN",muted)
        if i < 3:
            rule(54,y+8,537)
    text(38,299,"문법",16,color=teal)
    text(91,299,"语法",11,"CN",muted)
    box(38,310,519,155,"#EBF2EB",10)
    for i,(particle,meaning,ko,zh) in enumerate(data["grammar"]):
        y = 333+26*i
        text(54,y,particle,12,color=teal)
        text(125,y,meaning,10,"CN")
        text(267,y,ko,11)
        text(436,y,zh,10,"CN",muted)
    rule(54,423,537)
    text(54,443,"有收音用 은、이、을，无收音用 는、가、를。에 的形式不变。",10,"CN",muted)
    text(38,495,"길 묻기",16,color=teal)
    text(121,495,"问路",11,"CN",muted)
    for i,(speaker,ko,zh) in enumerate(data["dialogue"]):
        y = 508+34*i
        box(38,y,519,29,"#FFFFFF" if i%2 == 0 else "#EBF2EB",7)
        text(54,y+19,speaker,11,"Latin",teal)
        text(82,y+19,ko,12)
        text(348,y+19,zh,11,"CN",muted)
    text(38,668,"연습",16,color=teal)
    text(91,668,"练习",11,"CN",muted)
    text(38,693,"① 빈칸 채우기",11)
    text(154,693,"填空",10,"CN",muted)
    text(208,693,"땅 ___ 넓어요.     지도 ___ 봐요.",11)
    text(38,720,"② 짝과 말하기",11)
    text(154,720,"两人练习",10,"CN",muted)
    text(246,720,"지하철역 → 버스 정류장",11)
    text(426,720,"地铁站 → 公交站",10,"CN",muted)
    text(38,753,"① 이, 를",9,color=muted)
    text(120,753,"② 버스 정류장이 어디에 있어요? / 저기 앞에 있어요.",9,color=muted)
    text(38,776,"음원 05 예문 · 06 회화",9,color=teal)
    text(198,776,"音频 05 例句 · 06 会话",9,"CN",teal)
    c.linkURL(url,(38,height-782,335,height-763),relative=0)
    c.showPage()
    c.save()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("lesson", type=Path)
    parser.add_argument("--url", required=True)
    parser.add_argument("--korean", default="C:/Windows/Fonts/malgun.ttf")
    parser.add_argument("--chinese", default="C:/Windows/Fonts/msyh.ttc")
    parser.add_argument("--latin", default="C:/Windows/Fonts/segoeui.ttf")
    args = parser.parse_args()
    build(args.lesson,args.url,args.korean,args.chinese,args.latin)
