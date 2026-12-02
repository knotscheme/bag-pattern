"""Shopifyガイド（docs/shopify-guide/）の各ページに音声読み上げ用の文を埋め込む。
ページの文章を直したら:  python3 tools/shopify_guide_tts.py --voice
  --voice は VOICEVOX（ローカル、http://localhost:50021）でセクションごとの音声を作り直す（変わったセクションだけ）。
  VOICEVOX の起動例: docker run -d -p 50021:50021 voicevox/voicevox_engine:cpu-latest
読み方の直しは RULES に追加し、出力された読み上げ文（--print）を目で確認する。
--kana で VOICEVOX が実際にどう読むか（カナ）を全文出力できる。"""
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
 ('縦9:16','縦、キュウタイジュウロク'),('9:16','キュウタイジュウロク'),('1:1','イチタイイチ'),('4:5','ヨンタイゴ'),('「必ず」「No.1」','必ず、ナンバーワン'),('「#」','ハッシュ記号'),('No.1','ナンバーワン'),
 ('ドラッグ＆ドロップ','ドラッグアンドドロップ'),
 ('「マーケティング」→「オートメーション」','「マーケティング」の中の「オートメーション」'),
 # 英語・略語
 ('Buy X Get Y','バイ・エックス・ゲット・ワイ'),('Amazon.co.jp','アマゾン'),('Amazon','アマゾン'),('Yahoo!ショッピング','ヤフーショッピング'),('ChatGPT','チャットジーピーティー'),
 ('CVR','シーブイアール'),('CPA','シーピーエー'),('ROAS','ロアス'),('LTV','エルティーブイ'),('D2C','ディーツーシー'),('EC','イーシー'),
 ('1〜3％','1から3％'),('〜','から'),(' × ','かける'),('×','かける'),(' ÷ ','わる'),('÷','わる'),(' ＝ ','、イコール、'),('＝','、イコール、'),(' − ','ひく'),('Shopify Messaging','ショッピファイ・メッセージング'),('Shopify Email','ショッピファイ・イーメール'),
 ('Shopify上で','ショッピファイじょうで'),('Shopify','ショッピファイ'),('PageFly','ページフライ'),('Flow','フロー'),('Buffer','バッファー'),('Canva','キャンバ'),
 ('Instagram','インスタグラム'),('Facebook','フェイスブック'),('YouTube','ユーチューブ'),('TikTok','ティックトック'),
 ('Google','グーグル'),('Meta','メタ'),('LINE','ライン'),('Shop','ショップ'),('POINT','ポイント'),
 ('VIP','ブイアイピー'),('CRM','シーアールエム'),('MA','エムエー'),('SEO','エスイーオー'),('SNS','エスエヌエス'),
 ('SKU','エスケーユー'),('UTM','ユーティーエム'),('CTR','シーティーアール'),('CTA','シーティーエー'),('URL','ユーアールエル'),
 ('AI','エーアイ'),('AB','エービー'),('LP','エルピー'),
 # 誤読しやすい漢字
 ('主にやる事','主にやること'),('11の作業','じゅういちの作業'),('そのまま検索','そのまま、検索'),('そのまま投稿','そのまま、投稿'),('物撮り','ぶつどり'),('短尺','たんじゃく'),('一目で','ひとめで'),
 ('推す','おす'),('推して','おして'),('他の','ほかの'),('他との','ほかとの'),('空いた','あいた'),('空のまま','空欄のまま'),
 ('表で正確','ひょうで正確'),('1文で','ひとつの文で'),('補足の一文','補足のひとこと'),('後の ','あとの '),
 ('何の','なんの'),('後で','あとで'),('後から','あとから'),('良い方','よいほう'),('もらう方が','もらうほうが'),('等の','などの'),('1か所','いっかしょ'),('旧','きゅう'),
 # 送り仮名で読みが変わる動詞・位置の言葉はひらがなで書く
 ('お手入れ','おていれ'),('入れ','いれ'),('入っ','はいっ'),('目に入る','目にとまる'),('開く','ひらく'),('開いて','ひらいて'),('開かれ','ひらかれ'),
 ('来る','くる'),('来た','きた'),('行う','おこなう'),('上がって','あがって'),('上から','うえから'),('上の','うえの'),
 ('一番上','いちばんうえ'),('の下に','のしたに'),('1本','いっぽん'),
 ('きた人か','きたひとか'),
 # 区切り記号
 ('→','、'),('｜','、'),('／','、'),('/','、'),('（','、'),('）',''),(' ：','、'),('：','、'),
]
def yomi(t):
    for a,b in RULES: t=t.replace(a,b)
    t=re.sub(r'([一-龥])うえ(の|から)',r'\1上\2',t)  # 「以上の」「売上の」など熟語の「上」は戻す
    t=re.sub(r'^(\d+)(?:。|\.(?!\d))\s*',r'\1、',t)  # 手順番号（「27.6兆円」の小数点は除く）        # 手順番号
    t=re.sub('[「」]','',t)                     # カギ括弧のあとの助詞が浮いて読まれるのを防ぐ
    t=re.sub(r'(?<=[一-龥ァ-ヴーに])し、','して、',t)   # 「設定し、」の「し」だけが浮くのを防ぐ
    t=re.sub(r'\s+','',t)
    t=re.sub(r'、[・、]+','、',t); t=re.sub(r'、([。？！」])',r'\1',t); t=re.sub(r'([「])、',r'\1',t); t=re.sub(r'^、','',t)
    return t
def sentences(t):
    return [x for x in re.findall(r'[^。？！]+[。？！]?',t) if x.strip('。、 ')]
def T(e): return re.sub(r'\s+',' ',e.get_text(' ' if e else '')).strip() if e else ''
def end(t):
    t=t.strip()
    return t if not t or t[-1] in '。？！?!' else t+'。'
MARK = '\u2063'  # 見出しの印（見出しは本文と別の口調で読む）
def H(t): return MARK + t
def page(path):
    s=BeautifulSoup(open(path,encoding='utf-8'),'html.parser'); m=s.find('main'); segs=[]
    if m.find(class_='hero'):
        h=m.find(class_='hero'); segs.append([H(end(T(h.h1).replace(' ',''))), end(T(h.p))])
        for c in m.find_all(class_='cat'):
            g=[H(end(T(c.h2)))]
            for li in c.find_all('li'): g+= [H(end(T(li.find(class_='t')))), end(T(li.find(class_='s')))]
            segs.append(g)
        return segs
    hd=m.find(class_='head'); segs.append([H(end(T(hd.h1))), end(hd.find(class_='tool').get('data-say','使うツールは、')+T(hd.find(class_='tool'))), end(T(hd.find(class_='lead')))])
    for sec in m.find_all('section',class_='blk'):
        g=[H(end(T(sec.h2)))]
        for c in sec.find_all(recursive=False):
            if c.name=='h2': continue
            cl=c.get('class',[])
            if 'steps' in cl:
                for i,li in enumerate(c.find_all('li',recursive=False),1):
                    g.append(H(f'{i}。'+end(T(li.b)))); sp=li.span
                    if sp: g.append(end(T(sp)))
            elif 'flow' in cl:
                for d in c.find_all('div',recursive=False):
                    if 'arw' in d.get('class',[]): continue
                    for ch in d.children:
                        if getattr(ch, 'name', None) == 'br': continue
                        x = (ch.get_text() if getattr(ch, 'name', None) else str(ch)).strip()
                        if x: g.append(H(end(x)) if getattr(ch, 'name', None) in ('small', 'b') else end(x))
            elif 'calc' in cl:
                continue  # 計算ツールは読まない
            elif 'cmpwrap' in cl:
                tb = c.find('table'); cap = tb.find('caption')
                if cap: g.append(H(end(T(cap))))
                heads = [T(th) for th in tb.select('thead th')][1:]
                for tr in tb.select('tbody tr'):
                    g.append(H(end(T(tr.th))))
                    tds = [T(td) for td in tr.find_all('td')]
                    if heads: g += [end(f'{h}は、{d}') for h, d in zip(heads, tds)]
                    else: g += [end(d) for d in tds]
            elif 'formula' in cl:
                g.append(end(c.get('aria-label') or T(c)))
            elif 'terms' in cl:
                for d in c.find_all('div'):
                    for x in d.dd.select('.from'): x.decompose()  # 用語集の「出てくるページ」は読まない
                    g+=[H(end(T(d.dt))), end(T(d.dd))]
            elif c.name in('ul','ol'):
                g+=[end(T(li)) for li in c.find_all('li')]
            else: g.append(end(T(c)))
        segs.append(g)
    return segs
import glob, json, os, hashlib, subprocess, tempfile, urllib.request, urllib.parse, wave
SPEAKER = 30            # VOICEVOX No.7（アナウンス）
CREDIT = 'VOICEVOX:No.7'
ENGINE = 'http://localhost:50021'
PAUSE = 0.45            # 文と文の間（秒）
TONE = {'intonationScale': 0.85, 'speedScale': 0.95, 'volumeScale': 0.9, 'pitchScale': -0.01}  # 本文：少しやわらかく
TONE_TITLE = {'intonationScale': 1.15, 'speedScale': 0.95, 'volumeScale': 1.05, 'pitchScale': 0.0}  # 見出し：はっきり
PAUSE_TITLE = 0.7       # 見出しのあとの間（秒）
USER_DICT = [  # (表記, 読み, アクセント核の位置) 区切りやアクセントが崩れる語を1語として登録
    ('エスエヌエス', 'エスエヌエス', 4), ('エスイーオー', 'エスイーオー', 4), ('エルピー', 'エルピー', 3),
    ('シーアールエム', 'シーアールエム', 5), ('エムエー', 'エムエー', 2), ('ブイアイピー', 'ブイアイピー', 4),
    ('エスケーユー', 'エスケーユー', 4), ('ユーティーエム', 'ユーティーエム', 4), ('シーティーアール', 'シーティーアール', 4),
    ('シーティーエー', 'シーティーエー', 4), ('ユーアールエル', 'ユーアールエル', 5), ('エーアイ', 'エーアイ', 2),
    ('キュウタイジュウロク', 'キュウタイジュウロク', 5), ('イチタイイチ', 'イチタイイチ', 3), ('ヨンタイゴ', 'ヨンタイゴ', 3),
    ('ショッピファイ', 'ショッピファイ', 3), ('チャットジーピーティー', 'チャットジーピーティー', 6), ('日本', 'ニホン', 2, 10), ('イーシー', 'イーシー', 0), ('シーブイアール', 'シーブイアール', 4),
    ('シーピーエー', 'シーピーエー', 4), ('エルティーブイ', 'エルティーブイ', 4), ('ディーツーシー', 'ディーツーシー', 4),
    ('色味', 'イロミ', 1), ('自然光', 'シゼンコウ', 0),
]
def ensure_dict():
    have = {w['surface'] for w in json.loads(urllib.request.urlopen(f'{ENGINE}/user_dict').read()).values()}
    for surf, pron, acc, *prio in USER_DICT:  # 4つ目は優先度（標準の辞書に勝たせたい語は10）
        if surf in have: continue
        u = f'{ENGINE}/user_dict_word?' + urllib.parse.urlencode({'surface': surf, 'pronunciation': pron, 'accent_type': acc, 'word_type': 'PROPER_NOUN', 'priority': (prio or [8])[0]})
        urllib.request.urlopen(urllib.request.Request(u, method='POST')).read()
def vv(path, speaker, text=None, body=None):
    url = f'{ENGINE}/{path}?speaker={speaker}' + (f'&text={urllib.parse.quote(text)}' if text else '')
    req = urllib.request.Request(url, data=body, method='POST', headers={'Content-Type': 'application/json'})
    return urllib.request.urlopen(req, timeout=600).read()
def synth(sents, titles, out):
    frames, params = [], None
    for k, t in enumerate(sents):
        q = json.loads(vv('audio_query', SPEAKER, t))
        q.update(TONE_TITLE if k in titles else TONE)
        q['outputSamplingRate'] = 24000; q['outputStereo'] = False
        w = wave.open(__import__('io').BytesIO(vv('synthesis', SPEAKER, body=json.dumps(q).encode())))
        params = w.getparams(); frames.append(w.readframes(w.getnframes()))
        frames.append(b'\0' * int(params.framerate * (PAUSE_TITLE if k in titles else PAUSE)) * params.sampwidth)
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f: tmp = f.name
    with wave.open(tmp, 'wb') as w: w.setparams(params); w.writeframes(b''.join(frames))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', tmp, '-ac', '1', '-b:a', '48k', out], check=True)
    os.remove(tmp)
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs', 'shopify-guide')
def build(path, show=False, voice=False, kana=False):
    html = open(path, encoding='utf-8').read()
    html = re.sub(r' data-tts="\d+"', '', html)
    html = re.sub(r'\n?<!-- tts -->.*?<!-- /tts -->', '', html, flags=re.S)
    open(path, 'w', encoding='utf-8').write(html)
    if '<meta name="tts" content="off">' in html:  # コード表など、読み上げないページ
        return
    groups, titles = [], []
    for g in page(path):
        ss, ts = [], []
        for x in g:
            if x == '使うツールは、。': continue
            for s_ in sentences(yomi(x.lstrip(MARK))):
                if x.startswith(MARK): ts.append(len(ss))
                ss.append(s_)
        groups.append(ss); titles.append(ts)
    n = iter(range(len(groups)))
    if '<div class="hero">' in html:
        html = html.replace('<div class="hero">', f'<div class="hero" data-tts="{next(n)}">', 1)
        html = re.sub(r'<div class="cat (c\d)">', lambda m: f'<div class="cat {m.group(1)}" data-tts="{next(n)}">', html)
        src = './tts.js'
    else:
        html = html.replace('<div class="head">', f'<div class="head" data-tts="{next(n)}">', 1)
        html = re.sub(r'<section class="(blk[^"]*)"', lambda m: f'<section class="{m.group(1)}" data-tts="{next(n)}"', html)
        src = '../tts.js'
    assert next(n, None) is None, path
    rel = os.path.relpath(os.path.dirname(path), ROOT)
    slug = 'index' if rel == '.' else rel
    base = './' if rel == '.' else '../'
    audio = [f'audio/{slug}/{gi}-' + hashlib.sha1((str(SPEAKER) + json.dumps([TONE, TONE_TITLE, PAUSE, PAUSE_TITLE, titles[gi]], sort_keys=True) + json.dumps([w for w in USER_DICT if w[0] in ''.join(g)], ensure_ascii=False) + '|'.join(g)).encode()).hexdigest()[:8] + '.mp3' for gi, g in enumerate(groups)]
    if voice or kana:
        ensure_dict()
    if voice:
        for g, ts, a in zip(groups, titles, audio):
            if not os.path.exists(os.path.join(ROOT, a)): synth(g, ts, os.path.join(ROOT, a)); print('作成', a, flush=True)
        for old in glob.glob(os.path.join(ROOT, 'audio', slug, '*.mp3')):
            if os.path.relpath(old, ROOT) not in audio: os.remove(old); print('削除', os.path.relpath(old, ROOT))
    if kana:
        for g in groups:
            for t in g: print(t, '→', json.loads(vv('audio_query', SPEAKER, t))['kana'].replace("'", '').replace('/', ''))
    data = json.dumps({'g': groups, 'a': [base + a for a in audio], 'credit': CREDIT}, ensure_ascii=False).replace('</', '<\\/')
    html = html.replace('</body>', f'<!-- tts -->\n<script type="application/json" id="tts-data">{data}</script>\n<script src="{src}" defer></script>\n<!-- /tts -->\n</body>', 1)
    open(path, 'w', encoding='utf-8').write(html)
    if show:
        print('=====', os.path.relpath(path, ROOT))
        for i, g in enumerate(groups): print(i, ' '.join(g))
if __name__ == '__main__':
    for f in [os.path.join(ROOT, 'index.html')] + sorted(glob.glob(os.path.join(ROOT, '*', 'index.html'))):
        build(f, '--print' in sys.argv, '--voice' in sys.argv, '--kana' in sys.argv)
