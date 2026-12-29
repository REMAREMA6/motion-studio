# Model backups (Motion Studio training)

Adapters (LoRA on Qwen3-VL-2B-Instruct, r=16), saved in fp16 (49 MB each) on Sanity (project gjyaqzhk, dataset production). SHA-256 checked after copy out of Colab.

| Round | Names trained | Sanity URL | sha256 |
|---|---|---|---|
| r1 | first 50 | https://cdn.sanity.io/files/gjyaqzhk/production/69b3adf9872b98c0bc324eaa0aaf8d1f54333f31.safetensors | 4446a5f11274081ef013d4c2d6a931536dba2c07d62bfc0c1246f9e7fbf4e299 |
| r2 | +50 (100) | https://cdn.sanity.io/files/gjyaqzhk/production/736d098b300a2f2e3e14d58202b5c6881257946f.safetensors | e58e70f16667936d4219a88b4bb3087bea28c09b87b93097bdc5c428aa018956 |
| r3 | +50 (150) | https://cdn.sanity.io/files/gjyaqzhk/production/793525061345251342b5c3e1ea36068802de7279.safetensors | 6028784d675cdf20d9d21ef7cb98f1c730061d408a9505468df7c982acba2703 |
| r4 | +46 (196) | https://cdn.sanity.io/files/gjyaqzhk/production/fc684da7ae9594fdb961eb0faefdc0e4a61e998a.safetensors | e47073fc4772ae93bfcc04a274c3fa22f62ebc522aef9a11e47c22d8b154ec4d |
| final | all 196 names, consolidated | https://cdn.sanity.io/files/gjyaqzhk/production/f58d50f99cef743c2a662cb19ad861bb368999be.safetensors | 30c733eea442d700212d3ec4edb111dc51d471263894c83924830580672a7784 |
| r5 | all 246 names | https://cdn.sanity.io/files/gjyaqzhk/production/44df00ba69e85e63a6079b6f5bf15be869064637.safetensors | 3988f7b44c4abd17501003971d2de9851a888f2849d186c84063d031d923015a |
| r6 | all 274 names | https://cdn.sanity.io/files/gjyaqzhk/production/b4932bad00e3916c4f5d3d8bc2c6c04f6f4917be.safetensors | 1ba50e21b195e68d9ec0d7c05f288a59f3f0130f17849612668ec2f2c5b0e212 |
| r7 | all 305 names | https://cdn.sanity.io/files/gjyaqzhk/production/5d8c34733b271e3c349a6fb95cd6c59ae96b9c90.safetensors | b542fb41e72e013ba0e02d2dd31e4afed5ff1effd3333383bafe251353937239 |
| r8 | all 305 names (time effects retrained) | https://cdn.sanity.io/files/gjyaqzhk/production/ec42c2a8003d4b46a35889b06f57f70d6167669d.safetensors | d272246f389f756c582225507347aee3019349d79fca61f0b80236af34448fa1 |

## How to resume if the Colab session is lost
1. Data: generator code is in `training/` on branches round1..round4; the clip tars are on Sanity (URLs in the workflow result files `result*_N.json`).
2. Download the newest adapter above, load it as `PREV` in `training/colab/trainN.py` style continuation (`CUR=r4 OLD=r1,r2,r3 PREV=<adapter>`).
3. Nothing but compute time is lost: about 55 min training + 10 min eval per round on a free T4.
