"""手順1：AIに読ませる童話を用意する（だれがやっても同じ文章になるように）
使い方: python3 prepare_corpus.py <作業フォルダ>
  1. Hugging Face の青空文庫データ（globis-university/aozorabunko-clean）を、版を固定してダウンロード
     版（コミット）：42a9c9c0f1d67e6a5554d9bea4201973dc9b049c
     ファイルの SHA-256：3f41359c59b4bb1bf2d5692131463afc3f34a8208b987a563c1d60f9ab90d278
  2. 作者が「宮沢 賢治」「新美 南吉」「小川 未明」で、文字遣いが「新字新仮名」の作品だけを、データの並び順のまま取り出す
  3. 作品の本文を、改行1つでつないで corpus_douwa.txt に書く
     → 750作品・2,927,204文字（全角スペースを除く）。SHA-256：475f4c9c813392f4d6d101c861f54e295c390f0424e5f23b9c322d83f4811fab
"""
import ast, gzip, hashlib, json, os, sys, urllib.request
REV = '42a9c9c0f1d67e6a5554d9bea4201973dc9b049c'
URL = f'https://huggingface.co/datasets/globis-university/aozorabunko-clean/resolve/{REV}/aozorabunko-dedupe-clean.jsonl.gz'
SHA_GZ = '3f41359c59b4bb1bf2d5692131463afc3f34a8208b987a563c1d60f9ab90d278'
SHA_TXT = '475f4c9c813392f4d6d101c861f54e295c390f0424e5f23b9c322d83f4811fab'
WANT = {'宮沢 賢治', '新美 南吉', '小川 未明'}
d = sys.argv[1]; os.makedirs(d, exist_ok=True); gz = os.path.join(d, 'aozora.jsonl.gz')
if not os.path.exists(gz): urllib.request.urlretrieve(URL, gz)
h = hashlib.sha256(open(gz, 'rb').read()).hexdigest(); assert h == SHA_GZ, f'データの版がちがいます: {h}'
out = []
for line in gzip.open(gz, 'rt', encoding='utf-8'):
    x = json.loads(line); m = x['meta'] if isinstance(x['meta'], dict) else ast.literal_eval(x['meta'])
    if (m.get('姓', '') + ' ' + m.get('名', '')).strip() in WANT and m.get('文字遣い種別', '').startswith('新字新仮名'): out.append(x['text'])
txt = '\n'.join(out); p = os.path.join(d, 'corpus_douwa.txt'); open(p, 'w', encoding='utf-8', newline='\n').write(txt)
h2 = hashlib.sha256(open(p, 'rb').read()).hexdigest()
print(len(out), '作品', len(txt.replace('　', '')), '文字', 'SHA-256 一致' if h2 == SHA_TXT else f'SHA-256 不一致: {h2}')
