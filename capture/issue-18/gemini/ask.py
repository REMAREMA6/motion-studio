# usage: ask.py PHASE [NN ...]   PHASE u = upload + 'what do you understand'; go = confirm and ask for the answer
import asyncio, sys, time, re, pathlib
from playwright.async_api import async_playwright
D = pathlib.Path('/data/tmp/refs'); PH = sys.argv[1]
IDS = sys.argv[2:] or ['%02d' % i for i in range(1, 10)]
P_U = """I have uploaded a short vertical video. We want to capture everything in it, so that later we can tell the same story with other footage.
The story means the message and feeling of the video understood in its context, not a description of what is on screen.
I want: (1) context: where each clip, the song or sound and the format come from, what they meant there, and why they are used here; (2) the story; (3) every audio and visual element with timestamps: cuts, transitions, framing, camera movement, speed changes, freezes, effects, colour, on-screen text, watermarks, music, lyrics, speech, sound effects, silence, and how sounds land on the picture; (4) the story moments in order, each with its job.
Mark anything you are not sure of. Do not invent.
Do not answer yet. First tell me what you understand from this request."""
P_GO = 'Yes, we are on the same page. Now answer in full, for the whole video from the first second to the last.'
JS = "() => { const e = document.querySelectorAll('model-response'); return e.length ? e[e.length-1].innerText : ''; }"
BOX = 'div.ql-editor[contenteditable="true"], rich-textarea div[contenteditable="true"]'

async def send(pg, text):
    before = await pg.evaluate(JS)
    await pg.locator(BOX).first.click(timeout=20000)
    await pg.keyboard.insert_text(text); await asyncio.sleep(1.5)
    for _ in range(40):
        b = pg.locator('button[aria-label*="Send"]')
        if await b.count() and await b.last.is_enabled():
            await b.last.click(); break
        await asyncio.sleep(3)
    t0, last, same = time.time(), '', 0
    while time.time() - t0 < 600:
        await asyncio.sleep(5)
        cur = await pg.evaluate(JS)
        busy = await pg.locator('button[aria-label*="Stop"]').count()
        if cur and cur != before and cur == last and not busy:
            same += 1
            if same >= 3: return cur
        else:
            same = 0
        last = cur
    return last

async def main():
    async with async_playwright() as p:
        b = await p.chromium.connect_over_cdp('http://127.0.0.1:9222')
        pg = await b.contexts[0].new_page()
        for n in IDS:
            try:
                if PH == 'u':
                    await pg.goto('https://gemini.google.com/app', wait_until='domcontentloaded'); await asyncio.sleep(6)
                    await pg.locator('button[aria-label*="upload" i], button[aria-label*="Add files" i], button[aria-label*="tools" i]').first.click(timeout=20000)
                    await asyncio.sleep(1.5)
                    async with pg.expect_file_chooser(timeout=20000) as fc:
                        await pg.get_by_text(re.compile(r'upload files|upload file|^files$', re.I)).locator('visible=true').first.click()
                    await (await fc.value).set_files(str(D / f'{n}.mp4'))
                    await asyncio.sleep(30)
                    ans = await send(pg, P_U)
                    (D / f'{n}.url').write_text(pg.url)
                else:
                    await pg.goto((D / f'{n}.url').read_text(), wait_until='domcontentloaded'); await asyncio.sleep(8)
                    ans = await send(pg, P_GO)
                (D / f'{n}.{PH}.txt').write_text(ans or '')
                await pg.screenshot(path=str(D / f'{n}.{PH}.png'))
                print(n, PH, len(ans or ''), pg.url, flush=True)
            except Exception as e:
                print(n, PH, 'ERROR', str(e)[:300], flush=True)
                await pg.screenshot(path=str(D / f'{n}.{PH}.err.png'))
        await pg.close()
asyncio.run(main())
