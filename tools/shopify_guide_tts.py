"""Shopifyガイド（docs/shopify-guide/）の各ページに音声読み上げ用の文を埋め込む。
ページの文章を直したら:  python3 tools/shopify_guide_tts.py
読み方の直しは RULES に追加し、出力された読み上げ文（--print）を目で確認する。"""
import re, sys
from bs4 import BeautifulSoup  # pip install beautifulsoup4
# 順番に置換（長いもの・文脈つきを先に）
RULES = [
 # 起承転結（1文字だけだと誤読する）
 ('起｜','き、'),('承｜','しょう、'),('転｜','てん、'),('結｜','けつ、'),
 ('起（ヒーロー）で','き、つまりヒーローで'),('承・転で','しょうと、てんで'),('結で迷い','けつで迷い'),
 ('起（始まり）→承（展開）→転（山場）→結（締め）','き、始まり。しょう、展開。てん、山場。けつ、締め'),
 # 記号
 ('〇〇なら△△する','まるまるなら、さんかくさんかくする'),('〇個買うと△が','決まった数を買うと、対象の商品が'),('〇円','まるえん'),
 ('9:16','きゅうたいじゅうろく'),('1:1','いちたいいち'),('4:5','よんたいご'),('No.1','ナンバーワン'),
 ('ドラッグ＆ドロップ','ドラッグアンドドロップ'),
 ('「マーケティング」→「オートメーション」','「マーケティング」の中の「オートメーション」'),
 # 英語・略語
 ('Buy X Get Y','バイ・エックス・ゲット・ワイ'),('Shopify Messaging','ショッピファイ・メッセージング'),('Shopify Email','ショッピファイ・イーメール'),
 ('Shopify上で','ショッピファイじょうで'),('Shopify','ショッピファイ'),('PageFly','ページフライ'),('Flow','フロー'),('Buffer','バッファー'),('Canva','キャンバ'),
 ('Instagram','インスタグラム'),('Facebook','フェイスブック'),('YouTube','ユーチューブ'),('TikTok','ティックトック'),
 ('Google','グーグル'),('Meta','メタ'),('LINE','ライン'),('Shop','ショップ'),('POINT','ポイント'),
 ('VIP','ブイアイピー'),('CRM','シーアールエム'),('MA','エムエー'),('SEO','エスイーオー'),('SNS','エスエヌエス'),
 ('SKU','エスケーユー'),('UTM','ユーティーエム'),('CTR','シーティーアール'),('CTA','シーティーエー'),('URL','ユーアールエル'),
 ('AI','エーアイ'),('AB','エービー'),('LP','エルピー'),
 # 誤読しやすい漢字
 ('主にやる事','おもにやること'),('物撮り','ぶつどり'),('短尺','たんじゃく'),('一目で','ひとめで'),
 ('推す','おす'),('推して','おして'),('他の','ほかの'),('他との','ほかとの'),('空いた','あいた'),('空のまま','からのまま'),
 ('表で正確','ひょうで正確'),('1文で','ひとつの文で'),('補足の一文','補足のひとこと'),('後の ','あとの '),
 ('何の','なんの'),('後で','あとで'),('後から','あとから'),('良い方','よいほう'),('もらう方が','もらうほうが'),('等の','などの'),('1か所','いっかしょ'),('旧','きゅう'),
 # 送り仮名で読みが変わる動詞・位置の言葉はひらがなで書く
 ('お手入れ','おていれ'),('入れ','いれ'),('入っ','はいっ'),('目に入る','めにはいる'),('開く','ひらく'),('開いて','ひらいて'),('開かれ','ひらかれ'),
 ('来る','くる'),('来た','きた'),('行う','おこなう'),('上がって','あがって'),('上から','うえから'),('上の','うえの'),
 ('一番上','いちばんうえ'),('の下に','のしたに'),('1本','いっぽん'),
 # 区切り記号
 ('→','、'),('｜','、'),('／','、'),('/','、'),('（','、'),('）','、'),(' ：','、'),('：','、'),
]
def yomi(t):
    for a,b in RULES: t=t.replace(a,b)
    t=t.replace('以うえ','以上')  # 「上の」の置換から「以上の」を戻す
    t=re.sub(r'^(\d+)[.。]\s*',r'\1、',t)        # 手順番号
    t=re.sub(r'\s+','',t)
    t=re.sub(r'、[・、]+','、',t); t=re.sub(r'、([。？！」])',r'\1',t); t=re.sub(r'([「])、',r'\1',t); t=re.sub(r'^、','',t)
    return t
def sentences(t):
    return [x for x in re.findall(r'[^。？！]+[。？！]?',t) if x.strip('。、 ')]
def T(e): return re.sub(r'\s+',' ',e.get_text(' ' if e else '')).strip() if e else ''
def end(t):
    t=t.strip()
    return t if not t or t[-1] in '。？！?!' else t+'。'
def page(path):
    s=BeautifulSoup(open(path,encoding='utf-8'),'html.parser'); m=s.find('main'); segs=[]
    if m.find(class_='hero'):
        h=m.find(class_='hero'); segs.append([end(T(h.h1).replace(' ','')), end(T(h.p))])
        for c in m.find_all(class_='cat'):
            g=[end(T(c.h2))]
            for li in c.find_all('li'): g+= [end(T(li.find(class_='t'))), end(T(li.find(class_='s')))]
            segs.append(g)
        return segs
    hd=m.find(class_='head'); segs.append([end(T(hd.h1)), end('使うツールは、'+T(hd.find(class_='tool'))), end(T(hd.find(class_='lead')))])
    for sec in m.find_all('section',class_='blk'):
        g=[end(T(sec.h2))]
        for c in sec.find_all(recursive=False):
            if c.name=='h2': continue
            cl=c.get('class',[])
            if 'steps' in cl:
                for i,li in enumerate(c.find_all('li',recursive=False),1):
                    g.append(f'{i}。'+end(T(li.b))); sp=li.span
                    if sp: g.append(end(T(sp)))
            elif 'flow' in cl:
                for d in c.find_all('div',recursive=False):
                    if 'arw' in d.get('class',[]): continue
                    parts=[x.strip() for x in d.get_text('\n').split('\n') if x.strip()]
                    g+= [end(x) for x in parts]
            elif 'terms' in cl:
                for d in c.find_all('div'): g+=[end(T(d.dt)), end(T(d.dd))]
            elif c.name in('ul','ol'):
                g+=[end(T(li)) for li in c.find_all('li')]
            else: g.append(end(T(c)))
        segs.append(g)
    return segs
import glob, json, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs', 'shopify-guide')
def build(path, show=False):
    html = open(path, encoding='utf-8').read()
    html = re.sub(r' data-tts="\d+"', '', html)
    html = re.sub(r'\n?<!-- tts -->.*?<!-- /tts -->', '', html, flags=re.S)
    open(path, 'w', encoding='utf-8').write(html)
    groups = [[s for x in g for s in sentences(yomi(x)) if x != '使うツールは、。'] for g in page(path)]
    n = iter(range(len(groups)))
    if '<div class="hero">' in html:
        html = html.replace('<div class="hero">', f'<div class="hero" data-tts="{next(n)}">', 1)
        html = re.sub(r'<div class="cat (c\d)">', lambda m: f'<div class="cat {m.group(1)}" data-tts="{next(n)}">', html)
        src = './tts.js'
    else:
        html = html.replace('<div class="head">', f'<div class="head" data-tts="{next(n)}">', 1)
        html = re.sub(r'<section class="blk">', lambda m: f'<section class="blk" data-tts="{next(n)}">', html)
        src = '../tts.js'
    assert next(n, None) is None, path
    data = json.dumps(groups, ensure_ascii=False).replace('</', '<\\/')
    html = html.replace('</body>', f'<!-- tts -->\n<script type="application/json" id="tts-data">{data}</script>\n<script src="{src}" defer></script>\n<!-- /tts -->\n</body>', 1)
    open(path, 'w', encoding='utf-8').write(html)
    if show:
        print('=====', os.path.relpath(path, ROOT))
        for i, g in enumerate(groups): print(i, ' '.join(g))
if __name__ == '__main__':
    for f in [os.path.join(ROOT, 'index.html')] + sorted(glob.glob(os.path.join(ROOT, '*', 'index.html'))):
        build(f, '--print' in sys.argv)
