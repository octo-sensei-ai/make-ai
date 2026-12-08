# 小さな文章AIを、ゼロから作って育てるプログラム（説明用）
# 中身の計算は train.py と同じ。1行に1つのことだけ書いた
# 使い方: python3 make_ai.py 童話.txt [止める回数]
import sys, math
import numpy as np
import jax, jax.numpy as jnp, optax

# ---- 1. 本を読みこむ ----
text = open(sys.argv[1], encoding='utf-8').read()
text = text.replace('　', '')        # 全角の空白は消す

# ---- 2. 文字を番号に変える ----
chars = sorted(set(text))            # 出てくる文字を、文字コードの順に
stoi = {c: i for i, c in enumerate(chars)}   # 文字 → 番号
V = len(chars)                       # 文字の種類の数
data = np.array([stoi[c] for c in text], dtype=np.int32)

# ---- 3. AIの大きさを決める ----
CTX = 64      # 一度に読む文字数
D = 192       # 1文字を表す数字の数
L = 4         # 層の数
H = 6         # 注目の「頭」の数
B = 48        # 一度に練習する問題の数
STEPS = 6000  # 練習の回数
STOP = int(sys.argv[2]) if len(sys.argv) > 2 else STEPS

# ---- 4. つまみ（数字）を、でたらめに用意する ----
def init(k):
    ks = iter(jax.random.split(k, 64))
    n = lambda *s: jax.random.normal(next(ks), s) * 0.02
    p = {'emb': n(V, D), 'pos': n(CTX, D)}   # 文字の数字・場所の数字
    p['out_ln'] = jnp.ones(D)
    p['layers'] = []
    for _ in range(L):
        p['layers'].append({
            'ln1': jnp.ones(D),
            'qkv': n(D, 3 * D),    # 注目に使うつまみ
            'proj': n(D, D),
            'ln2': jnp.ones(D),
            'fc': n(D, 4 * D),     # 考えるのに使うつまみ
            'fc2': n(4 * D, D)})
    return p

# ---- 5. AIの体（トランスフォーマー）----
def ln(x, g):                        # 数字の大きさをそろえる
    m = x.mean(-1, keepdims=True)
    v = ((x - m) ** 2).mean(-1, keepdims=True)
    return (x - m) / jnp.sqrt(v + 1e-5) * g

def fwd(p, idx):                     # 番号の列 → 次の文字の点数
    T = idx.shape[-1]
    x = p['emb'][idx] + p['pos'][:T]
    mask = jnp.tril(jnp.ones((T, T)))      # 先の文字は見ない
    for l in p['layers']:
        q, k, v = jnp.split(ln(x, l['ln1']) @ l['qkv'], 3, -1)
        sh = lambda t: t.reshape(t.shape[:-1] + (H, D // H)).swapaxes(-2, -3)
        a = sh(q) @ sh(k).swapaxes(-1, -2) / math.sqrt(D // H)
        a = jnp.where(mask == 0, -1e9, a)
        a = jax.nn.softmax(a, -1)          # どこに注目するか
        x = x + (a @ sh(v)).swapaxes(-2, -3).reshape(x.shape) @ l['proj']
        x = x + jax.nn.gelu(ln(x, l['ln2']) @ l['fc']) @ l['fc2']
    return ln(x, p['out_ln']) @ p['emb'].T

# ---- 6. 外れ点（どれくらい外れたか）----
def loss_fn(p, x, y):
    lg = fwd(p, x)
    return optax.softmax_cross_entropy_with_integer_labels(lg, y).mean()

# ---- 7. つまみの回し方 ----
params = init(jax.random.PRNGKey(0))
sched = optax.warmup_cosine_decay_schedule(0, 2e-3, 100, STEPS, 1e-4)
opt = optax.adamw(sched)
st = opt.init(params)

@jax.jit
def step(p, s, x, y):
    l, g = jax.value_and_grad(loss_fn)(p, x, y)   # 外れ点と、下がる向き
    u, s = opt.update(g, s, p)                    # 回す量を決める
    return optax.apply_updates(p, u), s, l        # つまみを回す

# ---- 8. 文を書かせる ----
@jax.jit
def logits_last(p, idx):
    return fwd(p, idx)[-1]

def write(p, prompt='むかし、', n=70, temp=0.8, seed=0):
    r = np.random.default_rng(seed)
    ids = [stoi.get(c, 0) for c in prompt]
    for _ in range(n):
        ctx = np.array(ids[-CTX:], dtype=np.int32)
        pad = CTX - len(ctx)
        lg = np.array(logits_last(p, np.pad(ctx, (pad, 0)) if pad else ctx)) / temp
        pr = np.exp(lg - lg.max())
        pr /= pr.sum()                       # 点数 → 確率
        ids.append(int(r.choice(V, p=pr)))   # 確率どおりに1文字えらぶ
    return ''.join(chars[i] for i in ids)

# ---- 9. 練習（ここをくり返す）----
rng = np.random.default_rng(1)
ema = None
for i in range(STOP + 1):
    if i % 100 == 0 or i == STOP:
        print(i, None if ema is None else round(float(ema), 3), write(params), flush=True)
    if i == STOP:
        break
    ix = rng.integers(0, len(data) - CTX - 1, B)          # でたらめな場所を48か所
    x = np.stack([data[j:j + CTX] for j in ix])           # 問題：64文字
    y = np.stack([data[j + 1:j + CTX + 1] for j in ix])   # 答え：1文字ずらした64文字
    params, st, l = step(params, st, x, y)
    ema = l if ema is None else 0.98 * ema + 0.02 * l     # 外れ点の、なめらかな平均
