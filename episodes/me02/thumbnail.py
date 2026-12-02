"""Draw the me02 placeholder thumbnail (1280x720) with the channel engine: the real Case-Shiller house-price line, 2000 to 2017,
on ledger paper, rising to the 2006 peak and falling 27%, with three words of type. A placeholder: the coordinator replaces it."""
import base64, pathlib, sys
sys.path.insert(0, "youtube/pipeline")
from playwright.sync_api import sync_playwright
import render
ep = pathlib.Path(__file__).resolve().parent
JS = r"""() => {
  const big = document.createElement('canvas'); big.width = W; big.height = H; const keep = ctx; ctx = big.getContext('2d');
  ctx.fillStyle = C.bg; ctx.fillRect(0, 0, W, H); ctx.drawImage(background(), 0, 0);
  chart(99, 1, { series: [{ k: 'hp', col: C.pRed, w: 16 }], xr: [1999.5, 2013], yr: [90, 195], yt: [], xt: [], draw: false, padL: 70, padR: 60 }, [36, 36, W - 72, H - 72]);
  text('2000', 120, H - 120, { px: 54, weight: 700, color: C.pDim });
  text('−27%', W - 130, 330, { px: 230, serif: true, color: C.pRed, align: 'right' });
  ['HOW 2008', 'BROKE'].forEach((s, i) => text(s, W - 130, 800 + i * 180, { px: 170, serif: true, align: 'right', color: i === 1 ? C.pRed : C.pInk }));
  ctx = keep; const c = document.createElement('canvas'); c.width = 1280; c.height = 720; const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(big, 0, 0, 1280, 720);
  return c.toDataURL('image/png').split(',')[1]; }"""
with sync_playwright() as pw:
    b, p = render.open_page(pw, render.write_page(ep))
    (ep / "publish").mkdir(exist_ok=True); out = ep / "publish" / "thumbnail.png"; out.write_bytes(base64.b64decode(p.evaluate(JS))); b.close()
print("wrote", out)
