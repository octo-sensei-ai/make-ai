# 童話を読ませて、小さな文章AIをゼロから育てる

YouTube「オクト先生のAI教室」第12回「AIは自分で作れる？1時間、童話だけを読ませた結果」・第14回（手順編）で使ったプログラムです。

- `prepare_corpus.py`：青空文庫の童話（宮沢賢治・新美南吉・小川未明 750作品）を用意する
- `make_ai.py`：つまみ245万個の小さなAI（トランスフォーマー）を、でたらめな数字から育てる

## 手順

1. このページの緑のボタン「Code」→「Download ZIP」で、ZIP をダウンロードする
2. ダウンロードしたフォルダで、ターミナルに次の行を順に打つ

```
unzip make-ai-main.zip
cd make-ai-main
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 prepare_corpus.py data
python3 make_ai.py data/corpus_douwa.txt 400
```

- 最後の数字は、練習の回数です。400回なら数分、6000回（全部）だと CPU 4つで約1時間かかりました
- 100回ごとに「外れ点」と、AIが書いた文が出ます

## Windows・Mac の人へ

GitHub の試験用の Windows・Mac で、この手順を ZIP のダウンロードから最後まで動かし、動画と同じ外れ点（5.076・3.788・3.39・3.198）になることを確かめました（2026年12月）。ちがうところだけ書きます。

**動かないパソコン：** Intel の Mac、ARM の Windows（使っている計算の道具 JAX が、この種類のパソコン向けに配られていないため）

### Windows
1. ZIP をダウンロードしたフォルダ（ふつうは「ダウンロード」）をエクスプローラーで開く
2. 上のアドレス欄に `cmd` と打って Enter を押すと、そのフォルダで黒い画面（コマンドプロンプト）が開く（PowerShell ではなく、コマンドプロンプトで打ってください）
3. 次の7行を順に打つ

```
tar -xf make-ai-main.zip
cd make-ai-main
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
py prepare_corpus.py data
py make_ai.py data\corpus_douwa.txt 400
```

- Python は、Microsoft Store か python.org の「Python install manager」で入れてください（`py` は、そのとき一緒に入る呼び出し役です）

### Mac
- 「アプリケーション」→「ユーティリティ」の「ターミナル」で、上の7行をそのまま打つ
- 打つ前に `cd ~/Downloads` で、ZIP のあるフォルダに移る
- Safari は ZIP を自動でほどくことがあります。`make-ai-main` フォルダがもうあるときは、1行目（unzip）を飛ばして2行目から打つ

## 確かめた環境

- Linux・Python 3.13・CPU 4つ（GPU なし）・メモリ 15GB
- GitHub の試験用 Windows（Python 3.15）・Mac（M チップ・python.org の Python 3.13）

同じ版の道具を入れると、外れ点は同じになりました。
CPU の種類やパソコンがちがうと、小数の最後のけたがずれて、書く文が少し変わることがあります。

## ダウンロードが途中で切れたら

6行目をもう一度打ってください。こわれたファイルは自動で消して、取り直します。

## 童話のデータ

Hugging Face「globis-university/aozorabunko-clean」（青空文庫の作品をまとめたデータ）を使っています。作品は著作権の切れたものです。
