import os, subprocess, torch
os.makedirs("/kaggle/working", exist_ok=True)
subprocess.run("pip uninstall -y torchao", shell=True)
import os, sys, subprocess
for p in ("/content",):
    if not os.path.exists(p):
        os.makedirs("/kaggle/working/content", exist_ok=True)
        r = subprocess.run("ln -s /kaggle/working/content /content", shell=True, capture_output=True, text=True); print("symlink", r.returncode, r.stderr[:200])
os.makedirs("/content/prev/adapter", exist_ok=True)
try:
    from transformers import AutoModelForImageTextToText
    import transformers, peft; print("transformers", transformers.__version__, "peft", peft.__version__)
except Exception as e:
    print("pip needed", repr(e)[:200]); subprocess.run("pip install -q -U transformers peft accelerate", shell=True)
import torch; print("torch", torch.__version__, torch.cuda.is_available(), torch.cuda.device_count())

# ---- c_data.py
import os, urllib.request, tarfile, json
URLS = {"train": [[0, "https://cdn.sanity.io/files/gjyaqzhk/production/afc690d8192f83cbc803103dce4e211c8eff905d.tar"], [1, "https://cdn.sanity.io/files/gjyaqzhk/production/cbf9e6b8edfeeb6dea280dbade02f8c51565aba2.tar"], [2, "https://cdn.sanity.io/files/gjyaqzhk/production/49638c646f6564d8fccc82132a7098ff5de4a491.tar"], [3, "https://cdn.sanity.io/files/gjyaqzhk/production/c27c4b0e665f065e1a338603309a6bc451dd1f23.tar"], [4, "https://cdn.sanity.io/files/gjyaqzhk/production/08e20a8d932599937d501f370ec4a12f03b40f94.tar"], [5, "https://cdn.sanity.io/files/gjyaqzhk/production/584ab0adea9f845d8123dc73fc051e1cb08a55a6.tar"], [6, "https://cdn.sanity.io/files/gjyaqzhk/production/be628edc4432ae6d0a3176d1693b917077693a4f.tar"]], "test": [[0, "https://cdn.sanity.io/files/gjyaqzhk/production/0b8f37a54c99df85d5603543ad6a4516c315e7d9.tar"], [1, "https://cdn.sanity.io/files/gjyaqzhk/production/941d4e281199ed6ea57f43650077736ffaa9e69b.tar"], [2, "https://cdn.sanity.io/files/gjyaqzhk/production/21d46128f527ee5610d6e509fa20c13d2eef7c92.tar"], [3, "https://cdn.sanity.io/files/gjyaqzhk/production/f947de4c25867c5fa582ba83d80fcc3f578d2a68.tar"], [4, "https://cdn.sanity.io/files/gjyaqzhk/production/b8bb4d99b0c59ea7f1d94a88830b4d2a99409da6.tar"], [5, "https://cdn.sanity.io/files/gjyaqzhk/production/a2e5e62a6ec7bab004d85c711c4ae130b934b477.tar"], [6, "https://cdn.sanity.io/files/gjyaqzhk/production/29191f86735375d47585a8e2234f85fbc0675f75.tar"]]}
os.makedirs("/content/r1", exist_ok=True)
for split, lst in URLS.items():
    for g, u in lst:
        d = f"/content/r1/{split}/g{g}"
        if os.path.exists(d + "/manifest.jsonl"): continue
        os.makedirs(d, exist_ok=True); tf = f"/content/r1/{split}_{g}.tar"
        urllib.request.urlretrieve(u, tf)
        with tarfile.open(tf) as t: t.extractall(d)
        os.remove(tf)
n = {s: sum(1 for g in os.listdir(f"/content/r1/{s}") for _ in open(f"/content/r1/{s}/{g}/manifest.jsonl")) for s in ("train", "test")}
print("clips", n)


# ---- c_data2.py
import os, urllib.request, tarfile, json
URLS = {"train": [[0, "https://cdn.sanity.io/files/gjyaqzhk/production/dd81d90798a512f2059e90c4afee279abd5af1bd.tar"], [1, "https://cdn.sanity.io/files/gjyaqzhk/production/77651af75405e47b56e57f4019318ed930f14438.tar"], [2, "https://cdn.sanity.io/files/gjyaqzhk/production/b906cefc26cd3709454ce514d5cb403b5aca489a.tar"], [3, "https://cdn.sanity.io/files/gjyaqzhk/production/3d8b3793550c89e12813a587465af57f9763e81a.tar"], [4, "https://cdn.sanity.io/files/gjyaqzhk/production/76199817df3842588be2b3201a07e0382e2fe593.tar"], [5, "https://cdn.sanity.io/files/gjyaqzhk/production/d0b615bc2137815670871af08f371d1caeb8aebc.tar"], [6, "https://cdn.sanity.io/files/gjyaqzhk/production/713ae5c1b153ff74e57770a5eec94e5451a196fe.tar"], [7, "https://cdn.sanity.io/files/gjyaqzhk/production/f69b920a241cb61d447933dfe6bc042318c15a74.tar"], [8, "https://cdn.sanity.io/files/gjyaqzhk/production/c6c50dd6a4ce7b04f5c1ae0b3952481fb3129f5f.tar"], [9, "https://cdn.sanity.io/files/gjyaqzhk/production/da6849e7efe27fe8e7fa1f448631680e8bd5bed0.tar"]], "test": [[0, "https://cdn.sanity.io/files/gjyaqzhk/production/8967d1502c938af61b97dc6f0c208f7efc6d86eb.tar"], [1, "https://cdn.sanity.io/files/gjyaqzhk/production/061b2ec59e46efea944815630f8b01c19da5a958.tar"], [2, "https://cdn.sanity.io/files/gjyaqzhk/production/58718bbf76daa1744946fd2da9e6f97b0b00b57a.tar"], [3, "https://cdn.sanity.io/files/gjyaqzhk/production/fb006811e99b726625843d64ee4af39f7eb6204e.tar"], [4, "https://cdn.sanity.io/files/gjyaqzhk/production/f0cbbea16328e21aee2fd0ce0c390b64cd1dc1ac.tar"], [5, "https://cdn.sanity.io/files/gjyaqzhk/production/0af236176953277a1540fe6da8f2277482cf6369.tar"], [6, "https://cdn.sanity.io/files/gjyaqzhk/production/d8724d8ba061d2f7510b189219cabacbbe8113d6.tar"], [7, "https://cdn.sanity.io/files/gjyaqzhk/production/1f8de4e24fc7a53b8861966f374346451810fd9b.tar"], [8, "https://cdn.sanity.io/files/gjyaqzhk/production/35b006296ecd6176bec551354fbd782960cbcd0a.tar"], [9, "https://cdn.sanity.io/files/gjyaqzhk/production/76f591a23d583da52aba2f3fdc886a0550e6e9f8.tar"]]}
os.makedirs("/content/r2", exist_ok=True)
for split, lst in URLS.items():
    for g, u in lst:
        d = f"/content/r2/{split}/g{g}"
        if os.path.exists(d + "/manifest.jsonl"): continue
        os.makedirs(d, exist_ok=True); tf = f"/content/r2/{split}_{g}.tar"
        urllib.request.urlretrieve(u, tf)
        with tarfile.open(tf) as t: t.extractall(d)
        os.remove(tf)
n = {s: sum(1 for g in os.listdir(f"/content/r2/{s}") for _ in open(f"/content/r2/{s}/{g}/manifest.jsonl")) for s in ("train", "test")}
print("clips", n)


# ---- c_data3.py
import os, urllib.request, tarfile, json
URLS = {"train": [[0, "https://cdn.sanity.io/files/gjyaqzhk/production/b744657f0333d6c760f255eba8951cf9b4d6706b.tar"], [1, "https://cdn.sanity.io/files/gjyaqzhk/production/fd8b468cfac80927af9b3f6ba0a7ea8605e6259f.tar"], [2, "https://cdn.sanity.io/files/gjyaqzhk/production/11d498f0e0b0333e27ca8182d7cadc1fd9561ec6.tar"], [3, "https://cdn.sanity.io/files/gjyaqzhk/production/6cb6e5d80684e85629eb37029c2e2accab741d11.tar"], [4, "https://cdn.sanity.io/files/gjyaqzhk/production/0af3ae0b478ce86abef11cde34efe29058d2b46a.tar"], [5, "https://cdn.sanity.io/files/gjyaqzhk/production/17b8568ee9bce836263742a02e9f39ecfb9180be.tar"], [6, "https://cdn.sanity.io/files/gjyaqzhk/production/1e06b8d029c8f8591bb87567cdaa0f5a17dfb71e.tar"], [7, "https://cdn.sanity.io/files/gjyaqzhk/production/298e3ed7af1be12ab4e74ed1de66de7a289f139c.tar"], [8, "https://cdn.sanity.io/files/gjyaqzhk/production/6b67f04e010d1ec8c3936042b0fe21f09dec1462.tar"], [9, "https://cdn.sanity.io/files/gjyaqzhk/production/b365852ac811bdb9abb56db79d5705e85706049f.tar"]], "test": [[0, "https://cdn.sanity.io/files/gjyaqzhk/production/2275971715779aaebb74609cd06d3cb77034bc4e.tar"], [1, "https://cdn.sanity.io/files/gjyaqzhk/production/8ce2022c6ef8d7cfae6a59218e80cbe9c8d265db.tar"], [2, "https://cdn.sanity.io/files/gjyaqzhk/production/37f88679d01cb4518f1188eb0d5feacdcd417e66.tar"], [3, "https://cdn.sanity.io/files/gjyaqzhk/production/83482b8362ecb13ac3eda4deea96352959560ea2.tar"], [4, "https://cdn.sanity.io/files/gjyaqzhk/production/7bb1df4d44da492e635c3ef7df33fe1032d6e36e.tar"], [5, "https://cdn.sanity.io/files/gjyaqzhk/production/8c21b5106bc2f2386475c21ad0d557ff12c5a57e.tar"], [6, "https://cdn.sanity.io/files/gjyaqzhk/production/a9629a2351dcbd5c4f9a04ed286b142dccd9d398.tar"], [7, "https://cdn.sanity.io/files/gjyaqzhk/production/a2159c00339896d3fb4d46f3621bc03fd891498b.tar"], [8, "https://cdn.sanity.io/files/gjyaqzhk/production/629fc855497e21afd7a3ef31ba0a9da43cca1cf6.tar"], [9, "https://cdn.sanity.io/files/gjyaqzhk/production/541378a244e3e87d942e548d26827c58baaa8934.tar"]]}
os.makedirs("/content/r3", exist_ok=True)
for split, lst in URLS.items():
    for g, u in lst:
        d = f"/content/r3/{split}/g{g}"
        if os.path.exists(d + "/manifest.jsonl"): continue
        os.makedirs(d, exist_ok=True); tf = f"/content/r3/{split}_{g}.tar"
        urllib.request.urlretrieve(u, tf)
        with tarfile.open(tf) as t: t.extractall(d, filter="data")
        os.remove(tf)
n = {s: sum(1 for g in os.listdir(f"/content/r3/{s}") for _ in open(f"/content/r3/{s}/{g}/manifest.jsonl")) for s in ("train", "test")}
print("clips", n)
os.system("df -h /content | tail -1")


# ---- c_data4.py
import os, urllib.request, tarfile, json
URLS = {"train": [[0, "https://cdn.sanity.io/files/gjyaqzhk/production/2eeaad68aa6660a1f4f6e6f2393eef71b4b854e6.tar"], [1, "https://cdn.sanity.io/files/gjyaqzhk/production/0a6237c07169240ccaa4a05fba7b5f9784186c61.tar"], [2, "https://cdn.sanity.io/files/gjyaqzhk/production/dafdf6562444c39c711617311b14bb5ba888d440.tar"], [3, "https://cdn.sanity.io/files/gjyaqzhk/production/d9f9dc667eddc73be15c9d867cb358b7161bedf5.tar"], [4, "https://cdn.sanity.io/files/gjyaqzhk/production/baa9205cff0c3d6ea560de4ee763965eaf16c3af.tar"], [5, "https://cdn.sanity.io/files/gjyaqzhk/production/5d1d1fa4cc62c1a84e44935f121eb30baa01e7e6.tar"], [6, "https://cdn.sanity.io/files/gjyaqzhk/production/223fc16e0218347c760506a444a45a2d26d2716c.tar"], [7, "https://cdn.sanity.io/files/gjyaqzhk/production/2e3f1342203d888a99566921443cb617057aae86.tar"], [8, "https://cdn.sanity.io/files/gjyaqzhk/production/f744fe754746dd9190294aeea9558cc4d287ea2a.tar"], [9, "https://cdn.sanity.io/files/gjyaqzhk/production/e0a72bcf437b699826ff83e3e0c271100bb4a1d7.tar"]], "test": [[0, "https://cdn.sanity.io/files/gjyaqzhk/production/326bab28125b168bb4a9e740baee1b49dfc1233b.tar"], [1, "https://cdn.sanity.io/files/gjyaqzhk/production/22aae2a467f04acf75d1b8691652ae0e7a6451a6.tar"], [2, "https://cdn.sanity.io/files/gjyaqzhk/production/293f84229255b7cab51ded21960b6aba46dbdba2.tar"], [3, "https://cdn.sanity.io/files/gjyaqzhk/production/190b26644d28a19a39e6a5346d82cf7f91d41a3f.tar"], [4, "https://cdn.sanity.io/files/gjyaqzhk/production/d9fd99ba88342fb53e33216340cac9b9dec06fe7.tar"], [5, "https://cdn.sanity.io/files/gjyaqzhk/production/e254086a02023776e827b51edcc61a61cd25511d.tar"], [6, "https://cdn.sanity.io/files/gjyaqzhk/production/e1aa1413fbb3d011ee80cfd731b5235a01193f2e.tar"], [7, "https://cdn.sanity.io/files/gjyaqzhk/production/e19130a48df4a831492f6ee20c101bc98f5df6a1.tar"], [8, "https://cdn.sanity.io/files/gjyaqzhk/production/305cbca06a40bd7525a871796ef654bacfecc788.tar"], [9, "https://cdn.sanity.io/files/gjyaqzhk/production/a59355e181ca2d26ef2d22dcb29d998004fcbcb2.tar"]]}
os.makedirs("/content/r4", exist_ok=True)
for split, lst in URLS.items():
    for g, u in lst:
        d = f"/content/r4/{split}/g{g}"
        if os.path.exists(d + "/manifest.jsonl"): continue
        os.makedirs(d, exist_ok=True); tf = f"/content/r4/{split}_{g}.tar"
        urllib.request.urlretrieve(u, tf)
        with tarfile.open(tf) as t: t.extractall(d)
        os.remove(tf)
n = {s: sum(1 for g in os.listdir(f"/content/r4/{s}") for _ in open(f"/content/r4/{s}/{g}/manifest.jsonl")) for s in ("train", "test")}
print("clips", n)


# ---- c_data5.py
import os, urllib.request, tarfile, json
URLS = {"train": [[0, "https://cdn.sanity.io/files/gjyaqzhk/production/02c9db50f450bd76eb4fb7c66239a0bf4e89ff0b.tar"], [1, "https://cdn.sanity.io/files/gjyaqzhk/production/990876d397ad5e74ca734a6bbea7b15aa9a6eea4.tar"], [2, "https://cdn.sanity.io/files/gjyaqzhk/production/b29d73ff49a88d1e1e689e5538054e9f4fe7dda1.tar"], [3, "https://cdn.sanity.io/files/gjyaqzhk/production/5928cd49826f0a0e7f2415b219284f0d3594de3f.tar"], [4, "https://cdn.sanity.io/files/gjyaqzhk/production/5b2c217e4bb7881611c903f0fae537415104cdd2.tar"], [5, "https://cdn.sanity.io/files/gjyaqzhk/production/6f8d3f2b1a5231b0930482317bef659e15cd6592.tar"], [6, "https://cdn.sanity.io/files/gjyaqzhk/production/0ca54be52cbb482e0b5371ae63b58a65cfaabaa2.tar"], [7, "https://cdn.sanity.io/files/gjyaqzhk/production/22521ca468441def0144e837aa7c705502b8367f.tar"], [8, "https://cdn.sanity.io/files/gjyaqzhk/production/38d1bd2a011e75ffb4926aeb0524f72cfbc91e51.tar"], [9, "https://cdn.sanity.io/files/gjyaqzhk/production/3dc528bc207dfe4bea4adcc24e385656d770df5b.tar"]], "test": [[0, "https://cdn.sanity.io/files/gjyaqzhk/production/b082657472bd5838d791ee153000fc49757ef295.tar"], [1, "https://cdn.sanity.io/files/gjyaqzhk/production/a1cc6ee58fc9fba25683ef80ce4984c704af712e.tar"], [2, "https://cdn.sanity.io/files/gjyaqzhk/production/b4604304b941773f3ca42e9415dcd812c89e3d0b.tar"], [3, "https://cdn.sanity.io/files/gjyaqzhk/production/7a425caf688b576df46f73e4713f6817dedf272e.tar"], [4, "https://cdn.sanity.io/files/gjyaqzhk/production/9ba80103ef9c3247be84fefae0912ec7c75a868d.tar"], [5, "https://cdn.sanity.io/files/gjyaqzhk/production/cc4e5ca2cdc05ef91baab7b58a29c4c479f26d0a.tar"], [6, "https://cdn.sanity.io/files/gjyaqzhk/production/eeb9d3557060c8b8d87c798854b5b83ad9357fa5.tar"], [7, "https://cdn.sanity.io/files/gjyaqzhk/production/03738a69406eac4a5ea888bba746363e795706d8.tar"], [8, "https://cdn.sanity.io/files/gjyaqzhk/production/e7cad2f280715986e305d84e2ddb733a48cae403.tar"], [9, "https://cdn.sanity.io/files/gjyaqzhk/production/b1205752210bc94c2cc230572f0696d53dae5d8a.tar"]]}
os.makedirs("/content/r5", exist_ok=True)
for split, lst in URLS.items():
    for g, u in lst:
        d = f"/content/r5/{split}/g{g}"
        if os.path.exists(d + "/manifest.jsonl"): continue
        os.makedirs(d, exist_ok=True); tf = f"/content/r5/{split}_{g}.tar"
        urllib.request.urlretrieve(u, tf)
        with tarfile.open(tf) as t: t.extractall(d)
        os.remove(tf)
n = {s: sum(1 for g in os.listdir(f"/content/r5/{s}") for _ in open(f"/content/r5/{s}/{g}/manifest.jsonl")) for s in ("train", "test")}
print("clips", n)


# ---- c_data6.py
import os, urllib.request, tarfile, json
URLS = {"train": [[0, "https://cdn.sanity.io/files/gjyaqzhk/production/7f5f9e5bb2725def42081a02c154fdee601c965e.tar"], [1, "https://cdn.sanity.io/files/gjyaqzhk/production/2902eaf6e532ec36ef208aae3c94d1ef4521a48d.tar"], [2, "https://cdn.sanity.io/files/gjyaqzhk/production/93cef01c6b2116b9a80e9befa201df6830808843.tar"], [3, "https://cdn.sanity.io/files/gjyaqzhk/production/5fde5ff877fa6431dc100f35a64876d7ff8ba8e6.tar"], [4, "https://cdn.sanity.io/files/gjyaqzhk/production/14d6a7ff41881b9a2fae1b8ba64541f9e7cf9e03.tar"], [5, "https://cdn.sanity.io/files/gjyaqzhk/production/f773459561d39316d20f5923308c95baa991bbcb.tar"], [6, "https://cdn.sanity.io/files/gjyaqzhk/production/9ae282ffa9761caaaab3669558a8eec1a3be38f8.tar"], [7, "https://cdn.sanity.io/files/gjyaqzhk/production/414f721b4de879fbdb4bcd610c4aec115f5fce66.tar"], [8, "https://cdn.sanity.io/files/gjyaqzhk/production/7ee6ff6415c78f1419ea4f28370c0c9a4c8d3ce9.tar"], [9, "https://cdn.sanity.io/files/gjyaqzhk/production/2645916bb9e11c47e4f0f81a2053ff9155a753d8.tar"]], "test": [[0, "https://cdn.sanity.io/files/gjyaqzhk/production/b07b1cb600f0ec9eefa67d1e37fe8ad21fb0f266.tar"], [1, "https://cdn.sanity.io/files/gjyaqzhk/production/d04f9612e3c54de1d8ddeb956d594f12683e3a6f.tar"], [2, "https://cdn.sanity.io/files/gjyaqzhk/production/59d02740d736b1ebc63357dc1e7ce7f80b8d7280.tar"], [3, "https://cdn.sanity.io/files/gjyaqzhk/production/6eb7548891d51831d985b5ad10acca56934cc876.tar"], [4, "https://cdn.sanity.io/files/gjyaqzhk/production/04563704288f0206b42202197f453886291b3ab4.tar"], [5, "https://cdn.sanity.io/files/gjyaqzhk/production/dc7d97e75508dcefae16d28b319e2e3ad2565f95.tar"], [6, "https://cdn.sanity.io/files/gjyaqzhk/production/8d8d590cc14079ee99fe0a3b4d8f60705d46df07.tar"], [7, "https://cdn.sanity.io/files/gjyaqzhk/production/7bcf4ebf75daf666f2d8f5cc024f338e490b2eac.tar"], [8, "https://cdn.sanity.io/files/gjyaqzhk/production/1ca2f11582f316ed882fa41bc707f1bd2cd8ac45.tar"], [9, "https://cdn.sanity.io/files/gjyaqzhk/production/69b8f841203f21a1a9ff64e1a3ef29ec0d1a8bb1.tar"]]}
os.makedirs("/content/r6", exist_ok=True)
for split, lst in URLS.items():
    for g, u in lst:
        d = f"/content/r6/{split}/g{g}"
        if os.path.exists(d + "/manifest.jsonl"): continue
        os.makedirs(d, exist_ok=True); tf = f"/content/r6/{split}_{g}.tar"
        urllib.request.urlretrieve(u, tf)
        with tarfile.open(tf) as t: t.extractall(d)
        os.remove(tf)
n = {s: sum(1 for g in os.listdir(f"/content/r6/{s}") for _ in open(f"/content/r6/{s}/{g}/manifest.jsonl")) for s in ("train", "test")}
print("clips", n)


# ---- c_data7.py
import os, urllib.request, tarfile, json
URLS = {"train": [[0, "https://cdn.sanity.io/files/gjyaqzhk/production/bcb9b3fd14d75b0ec67b9372f1d2efe375b8704a.tar"], [1, "https://cdn.sanity.io/files/gjyaqzhk/production/07dad54cafe066d54207423c2e7aa8563ea4ec64.tar"], [2, "https://cdn.sanity.io/files/gjyaqzhk/production/00b7ccde95eed9893f8e9aa89053228dbaaf6c26.tar"], [3, "https://cdn.sanity.io/files/gjyaqzhk/production/bf2d49bd1f02024b468ace0306becbfdc73cffd2.tar"], [4, "https://cdn.sanity.io/files/gjyaqzhk/production/f45f8258aed0828c3a84447c7fd8d46db41931c2.tar"], [5, "https://cdn.sanity.io/files/gjyaqzhk/production/5dce7914ab8589c6c28130cdcfd2f56efaf646c7.tar"], [6, "https://cdn.sanity.io/files/gjyaqzhk/production/93753b081302462032ada63eedca222bef77530b.tar"], [7, "https://cdn.sanity.io/files/gjyaqzhk/production/00bd288e707b82d25daabcf676d1d4fb9bf70c53.tar"], [8, "https://cdn.sanity.io/files/gjyaqzhk/production/8669cda626330c8acd9959567172190b0cf003e2.tar"], [9, "https://cdn.sanity.io/files/gjyaqzhk/production/20bb09d380cb876d6a09cbfc314afe80bfa76e0e.tar"]], "test": [[0, "https://cdn.sanity.io/files/gjyaqzhk/production/8f5ad4bb3cf5b58dab77f6af781c5071dc44724f.tar"], [1, "https://cdn.sanity.io/files/gjyaqzhk/production/4e89e4603451bb4f66dbd7699ccdd5bf67fac2be.tar"], [2, "https://cdn.sanity.io/files/gjyaqzhk/production/ff9d75a2107ed7addda9692ea59cf211dc6c2120.tar"], [3, "https://cdn.sanity.io/files/gjyaqzhk/production/48798210f54ba6b28a2bc0c25cd90041eccf21df.tar"], [4, "https://cdn.sanity.io/files/gjyaqzhk/production/a33595881c2a18ca4c31ca852adf1dc62ffc6468.tar"], [5, "https://cdn.sanity.io/files/gjyaqzhk/production/fbcbce68b98cb6789ac1f442c4463ff2a8653057.tar"], [6, "https://cdn.sanity.io/files/gjyaqzhk/production/925a099ac16f9d6342435059a4fe9fba2875f688.tar"], [7, "https://cdn.sanity.io/files/gjyaqzhk/production/654a8afa88239e51809d30cbb82120688e92fdc2.tar"], [8, "https://cdn.sanity.io/files/gjyaqzhk/production/0cbee37b9c30a9d5f62b6e43c245618903c8dc30.tar"], [9, "https://cdn.sanity.io/files/gjyaqzhk/production/cc228badc9c8c2e0a8522ddf55701de34d429c43.tar"]]}
os.makedirs("/content/r7", exist_ok=True)
for split, lst in URLS.items():
    for g, u in lst:
        d = f"/content/r7/{split}/g{g}"
        if os.path.exists(d + "/manifest.jsonl"): continue
        os.makedirs(d, exist_ok=True); tf = f"/content/r7/{split}_{g}.tar"
        urllib.request.urlretrieve(u, tf)
        with tarfile.open(tf) as t: t.extractall(d)
        os.remove(tf)
n = {s: sum(1 for g in os.listdir(f"/content/r7/{s}") for _ in open(f"/content/r7/{s}/{g}/manifest.jsonl")) for s in ("train", "test")}
print("clips", n)


# ---- c_data8.py
import os, urllib.request, tarfile, json
URLS = {"train": [[0, "https://cdn.sanity.io/files/gjyaqzhk/production/cab4fa50b82706d5a33b9d3bacee947265a11159.tar"], [1, "https://cdn.sanity.io/files/gjyaqzhk/production/7085e09f0e0de9a2871345b482cf9824786dead2.tar"], [2, "https://cdn.sanity.io/files/gjyaqzhk/production/66031d0bcfc18b019a561ef9dd75789d855abf5a.tar"], [3, "https://cdn.sanity.io/files/gjyaqzhk/production/b8844ad653aa4c629f53319815e875f14bc1292c.tar"], [4, "https://cdn.sanity.io/files/gjyaqzhk/production/9d80cfc5764ae44d1a7d32d33811d5fb7424ba45.tar"], [5, "https://cdn.sanity.io/files/gjyaqzhk/production/2229e066c5a2fb8766c8f51877396ff40805af11.tar"], [6, "https://cdn.sanity.io/files/gjyaqzhk/production/ab58306f8127b23e690dfbb05915cd1ecab4ec4f.tar"], [7, "https://cdn.sanity.io/files/gjyaqzhk/production/19ecd0af0a00e81d650bf300d7f81827ecd7158c.tar"], [8, "https://cdn.sanity.io/files/gjyaqzhk/production/2afbd2a693f3dd118584a7feed55bdd6124d2c5e.tar"], [9, "https://cdn.sanity.io/files/gjyaqzhk/production/4581073cb5e6fa2051c5a164d0f2f6e566870734.tar"]], "test": [[0, "https://cdn.sanity.io/files/gjyaqzhk/production/67667cc159df58256b8767425fad39f4cd2c17d5.tar"], [1, "https://cdn.sanity.io/files/gjyaqzhk/production/4b808cf8eab17485d1be2d3442db8714d6325cca.tar"], [2, "https://cdn.sanity.io/files/gjyaqzhk/production/a32fe81cd26081eaffb6f730bc865af4b24b14f6.tar"], [3, "https://cdn.sanity.io/files/gjyaqzhk/production/8e2ecc29e6fdd444cf5b5cb41fdf15f05dc34dd9.tar"], [4, "https://cdn.sanity.io/files/gjyaqzhk/production/5514471110fb5eb0cdfe2967af477cadc1d5e39e.tar"], [5, "https://cdn.sanity.io/files/gjyaqzhk/production/9f45c1c06abdc35b17f2fa472c04be41e4ffd341.tar"], [6, "https://cdn.sanity.io/files/gjyaqzhk/production/1b7c3500755352487341d3d8229ae80bfbdecd74.tar"], [7, "https://cdn.sanity.io/files/gjyaqzhk/production/5e34845a0497ee39131d4aeabe60521cfab30f81.tar"], [8, "https://cdn.sanity.io/files/gjyaqzhk/production/5e596039d3870087a7f0083f584c97876736969b.tar"], [9, "https://cdn.sanity.io/files/gjyaqzhk/production/ec44b7395943a825ff72e2d1def681198e92be42.tar"]]}
os.makedirs("/content/r8", exist_ok=True)
for split, lst in URLS.items():
    for g, u in lst:
        d = f"/content/r8/{split}/g{g}"
        if os.path.exists(d + "/manifest.jsonl"): continue
        os.makedirs(d, exist_ok=True); tf = f"/content/r8/{split}_{g}.tar"
        urllib.request.urlretrieve(u, tf)
        with tarfile.open(tf) as t: t.extractall(d)
        os.remove(tf)
n = {s: sum(1 for g in os.listdir(f"/content/r8/{s}") for _ in open(f"/content/r8/{s}/{g}/manifest.jsonl")) for s in ("train", "test")}
print("clips", n)


# ---- c_data9.py
import os, urllib.request, tarfile, json
URLS = {"train": [[0, "https://cdn.sanity.io/files/gjyaqzhk/production/89a3c27df50c2f56f28fd919b8aa7f80db916df9.tar"], [1, "https://cdn.sanity.io/files/gjyaqzhk/production/a55efe83351f97318405c2705b4f960dc24d3d36.tar"], [2, "https://cdn.sanity.io/files/gjyaqzhk/production/987a05219f7ba096d0a8a0db9332eb8d8525ed8c.tar"], [3, "https://cdn.sanity.io/files/gjyaqzhk/production/311c74c23bbd488381ba1c64d7dd60660895bdbe.tar"], [4, "https://cdn.sanity.io/files/gjyaqzhk/production/0e48f0934a64ecf06524e2b2356e5648c420c7c3.tar"]], "test": [[0, "https://cdn.sanity.io/files/gjyaqzhk/production/8abf039aab52127fc165273accc1657d3c7bd6e3.tar"], [1, "https://cdn.sanity.io/files/gjyaqzhk/production/a7e763d10570402effe9faf000ca69187eafefed.tar"], [2, "https://cdn.sanity.io/files/gjyaqzhk/production/ccd788ce7eba445ad5fbc034008359341f30c25f.tar"], [3, "https://cdn.sanity.io/files/gjyaqzhk/production/4e035c4d0d0e6cf9115ce2c7128759fdf79523eb.tar"], [4, "https://cdn.sanity.io/files/gjyaqzhk/production/128d628724773a0c06b0406ed18dee9f53180ef1.tar"]]}
os.makedirs("/content/r9", exist_ok=True)
for split, lst in URLS.items():
    for g, u in lst:
        d = f"/content/r9/{split}/g{g}"
        if os.path.exists(d + "/manifest.jsonl"): continue
        os.makedirs(d, exist_ok=True); tf = f"/content/r9/{split}_{g}.tar"
        urllib.request.urlretrieve(u, tf)
        with tarfile.open(tf) as t: t.extractall(d, filter="data")
        os.remove(tf)
n = {s: sum(1 for g in os.listdir(f"/content/r9/{s}") for _ in open(f"/content/r9/{s}/{g}/manifest.jsonl")) for s in ("train", "test")}
print("clips", n)


# ---- rebuild r3 adapter dir from fp16 weights
import urllib.request
from safetensors.torch import load_file
urllib.request.urlretrieve("https://cdn.sanity.io/files/gjyaqzhk/production/ec42c2a8003d4b46a35889b06f57f70d6167669d.safetensors", "/content/r3_fp16.safetensors")
from transformers import AutoModelForImageTextToText
from peft import LoraConfig, get_peft_model, set_peft_model_state_dict
m = AutoModelForImageTextToText.from_pretrained("Qwen/Qwen3-VL-2B-Instruct", dtype=torch.float16, device_map={"": 0})
tm = [n for n, mod in m.named_modules() if isinstance(mod, torch.nn.Linear) and any(n.endswith(s) for s in
      ("q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj", "attn.qkv", "attn.proj", "linear_fc1", "linear_fc2"))]
pm = get_peft_model(m, LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, target_modules=tm))
sd = {k: v.float() for k, v in load_file("/content/r3_fp16.safetensors").items()}
res = set_peft_model_state_dict(pm, sd); print("unexpected", len(getattr(res, "unexpected_keys", [])), "keys", len(sd))
pm.save_pretrained("/content/prev/adapter"); print(os.listdir("/content/prev/adapter"))
del pm, m; torch.cuda.empty_cache()

# ---- c_r4.py
import os, subprocess
SRC = '"""Round-1 training: LoRA fine-tune of Qwen3-VL-2B to name the editing effect in a 3 s clip. Runs in Colab (T4) as a background process.\nReads /content/r1/{train,test}/ (manifest.jsonl + mp4), writes /content/r1/log.txt, /content/r1/adapter/, /content/r1/eval.json"""\nimport os, sys, json, time, random, math, glob\nimport cv2, numpy as np, torch\nfrom transformers import AutoProcessor, AutoModelForImageTextToText\nfrom peft import LoraConfig, get_peft_model\n\nEPOCHS = float(os.environ.get("EPOCHS", "2")); ACC = 8; LR = float(os.environ.get("LR", "1e-4")); MID = "Qwen/Qwen3-VL-2B-Instruct"; RW, RH = 160, 96\nROOT0 = "/content/" + os.environ["CUR"]; LOG = open(f"{ROOT0}/log.txt", "a")\ndef log(*a):\n    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\\n"); LOG.flush()\nrandom.seed(0); torch.manual_seed(0)\n\ndef load_split(root, name):\n    rows = []\n    for g in glob.glob(f"{root}/{name}/*/manifest.jsonl"):\n        d = os.path.dirname(g)\n        for l in open(g):\n            r = json.loads(l); rows.append((os.path.join(d, r["file"]), r["name"]))\n    return rows\nCUR = os.environ["CUR"]; ROOT = f"/content/{CUR}"; OLD = os.environ["OLD"].split(","); REPLAY = int(os.environ.get("REPLAY", "300")); PREV = os.environ["PREV"]\nnew_train, new_test = load_split(ROOT, "train"), load_split(ROOT, "test"); old_train = []; old_test = []\nfor o in OLD:\n    ot = load_split(f"/content/{o}", "train"); random.Random(3).shuffle(ot); old_train += ot[:REPLAY]; old_test += load_split(f"/content/{o}", "test")\ntrain = new_train + old_train; test = new_test + old_test\nrandom.Random(1).shuffle(test); test = test[: int(os.environ.get("TEST_N", len(test)))]\nallold = []\nfor o in OLD: allold += load_split(f"/content/{o}", "train")\nLABELS = sorted({n for _, n in new_train + allold}); log("train", len(train), "test", len(test), "labels", len(LABELS))\n\ndef frames(path):\n    cap = cv2.VideoCapture(path); fr = []\n    while True:\n        ok, f = cap.read()\n        if not ok: break\n        fr.append(cv2.cvtColor(cv2.resize(f, (RW, RH), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB))\n    cap.release()\n    fr = fr[:48]\n    while len(fr) < 48: fr.append(fr[-1])\n    return np.stack(fr)\n\nproc = AutoProcessor.from_pretrained(MID); tok = proc.tokenizer\nmodel = AutoModelForImageTextToText.from_pretrained(MID, dtype=torch.float16, device_map={"": 0})\nmodel.config.use_cache = False\ntm = [n for n, m in model.named_modules() if isinstance(m, torch.nn.Linear) and any(n.endswith(s) for s in\n      ("q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj", "attn.qkv", "attn.proj", "linear_fc1", "linear_fc2"))]\nfrom peft import PeftModel\nmodel = PeftModel.from_pretrained(model, PREV, is_trainable=True)\nfor n, p in model.named_parameters():\n    if p.requires_grad: p.data = p.data.float()\nmodel.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False}); model.enable_input_require_grads()\nlog("trainable params", sum(p.numel() for p in model.parameters() if p.requires_grad) / 1e6, "M")\n\nPROMPT = "Which editing effect or technique is applied in this video clip? Answer with its name only."\ndef build(path, label=None):\n    msgs = [{"role": "user", "content": [{"type": "video"}, {"type": "text", "text": PROMPT}]}]\n    text = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)\n    if label is not None: text = text + label + "<|im_end|>"\n    inp = proc(text=[text], videos=[frames(path)], return_tensors="pt", do_sample_frames=False, videos_kwargs={"do_resize": False})\n    if label is not None:\n        ans = tok(label + "<|im_end|>", add_special_tokens=False).input_ids\n        lab = torch.full_like(inp["input_ids"], -100); lab[0, -len(ans):] = torch.tensor(ans)\n        inp["labels"] = lab\n    return {k: v.to("cuda") for k, v in inp.items()}\n\nparams = [p for p in model.parameters() if p.requires_grad]\nopt = torch.optim.AdamW(params, lr=LR, weight_decay=0.0)\ntotal = int(len(train) * EPOCHS); steps = total // ACC\nsched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / 10) * max(0.05, 0.5 * (1 + math.cos(math.pi * s / max(steps, 1)))))\nscaler = torch.amp.GradScaler("cuda")\nmodel.train(); t0 = time.time(); seen = 0; run = 0.0; nrun = 0\norder = []\nwhile len(order) < total:\n    o = list(range(len(train))); random.shuffle(o); order += o\norder = order[:total]\nfor i, idx in enumerate(order):\n    path, label = train[idx]\n    inp = build(path, label)\n    with torch.autocast("cuda", dtype=torch.float16):\n        loss = model(**inp).loss / ACC\n    scaler.scale(loss).backward(); run += loss.item() * ACC; nrun += 1\n    if (i + 1) % ACC == 0:\n        scaler.unscale_(opt); torch.nn.utils.clip_grad_norm_(params, 1.0); scaler.step(opt); scaler.update(); opt.zero_grad(set_to_none=True); sched.step()\n    if (i + 1) % 400 == 0:\n        model.save_pretrained(f"{ROOT}/ckpt"); log("checkpoint saved at step", i + 1)\n    if (i + 1) % 80 == 0:\n        el = time.time() - t0\n        log(f"step {i + 1}/{total} loss {run / nrun:.4f} elapsed {el / 60:.1f} min eta {(total - i - 1) * el / (i + 1) / 60:.1f} min mem {torch.cuda.max_memory_allocated() / 1e9:.1f} GB"); run = 0.0; nrun = 0\nmodel.save_pretrained(f"{ROOT}/adapter"); log("adapter saved", (time.time() - t0) / 60, "min")\n\n# ---- evaluation on test clips (different source footage, different seeds)\nmodel.eval(); model.config.use_cache = True; res = []; t1 = time.time()\nfor j, (path, label) in enumerate(test):\n    inp = build(path)\n    with torch.no_grad(), torch.autocast("cuda", dtype=torch.float16):\n        out = model.generate(**inp, max_new_tokens=12, do_sample=False)\n    pred = tok.decode(out[0, inp["input_ids"].shape[1]:], skip_special_tokens=True).strip()\n    res.append({"file": path, "true": label, "pred": pred})\n    if (j + 1) % 50 == 0: log("eval", j + 1, "/", len(test), "acc so far", round(float(np.mean([r["true"] == r["pred"] for r in res])), 3))\nacc = float(np.mean([r["true"] == r["pred"] for r in res]))\nper = {}\nfor r in res: per.setdefault(r["true"], []).append(r["true"] == r["pred"])\nper = {k: round(float(np.mean(v)), 2) for k, v in per.items()}\nconf = {}\nfor r in res:\n    if r["true"] != r["pred"]: conf[f\'{r["true"]} -> {r["pred"]}\'] = conf.get(f\'{r["true"]} -> {r["pred"]}\', 0) + 1\njson.dump({"accuracy": acc, "n_test": len(res), "per_name": per, "top_confusions": sorted(conf.items(), key=lambda x: -x[1])[:25], "valid_label_rate": float(np.mean([r["pred"] in LABELS for r in res])),\n           "train_minutes": (t1 - t0) / 60, "eval_minutes": (time.time() - t1) / 60, "preds": res}, open(f"{ROOT}/eval.json", "w"))\nlog("DONE accuracy", round(acc, 4), "n", len(res))\n'
CUR, OLD, PREV = "r9", "r1,r2,r3,r4,r5,r6,r7,r8", "/content/prev/adapter"
os.makedirs(f"/content/{CUR}", exist_ok=True)
open(f"/content/{CUR}/trainN.py", "w").write(SRC)
env = dict(os.environ, CUR=CUR, OLD=OLD, PREV=PREV, EPOCHS="1", LR="1e-4", REPLAY="2000", TEST_N="2000")
subprocess.run(f"python /content/{CUR}/trainN.py 2>&1 | tail -n 40", shell=True, env=env)
print("started", CUR)

from safetensors.torch import load_file as _lf, save_file as _sf
_sd = _lf("/content/r9/adapter/adapter_model.safetensors"); _sf({k: v.half().contiguous() for k, v in _sd.items()}, "/content/r9_fp16.safetensors")
import shutil; shutil.copy("/content/r9/eval.json", "/kaggle/working/r9_eval.json"); shutil.copy("/content/r9/log.txt", "/kaggle/working/r9_log.txt"); shutil.copy("/content/r9_fp16.safetensors", "/kaggle/working/r9_fp16.safetensors")
print("OUTPUT READY")
