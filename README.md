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
python3 prepare_corpus.py 作業
python3 make_ai.py 作業/corpus_douwa.txt 400
```

- 最後の数字は、練習の回数です。400回なら数分、6000回（全部）だと CPU 4つで約1時間かかりました
- 100回ごとに「外れ点」と、AIが書いた文が出ます

## 確かめた環境

Linux・Python 3.13・CPU 4つ（GPU なし）・メモリ 15GB。同じ版の道具を入れると、同じ結果になりました。
CPU の種類やパソコンがちがうと、小数の最後のけたがずれて、書く文が少し変わることがあります。

## 童話のデータ

Hugging Face「globis-university/aozorabunko-clean」（青空文庫の作品をまとめたデータ）を使っています。作品は著作権の切れたものです。
