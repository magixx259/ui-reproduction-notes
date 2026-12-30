# APN homepage at the mobile breakpoint

On the [public homepage](https://apn.tech/) built as `1535524`, a reader can still see the store links and the free allowance at a phone width. The monthly amount disappears when the right sidebar is hidden.

## Reproduce

1. Open the homepage without signing in. Use a viewport width of 1024 CSS pixels.
2. Locate the $1.99 monthly rate beside the phone. Reduce the width by one pixel.
3. At 1023 pixels, scroll to the end of the page. The amount is absent from the rendered text, even though the price element is still in the document.
4. Return to 1024 pixels to see the rate again.

For a read-only check at each width, run this in the browser console.

```js
(() => {
  const rate = document.querySelector('.price')
  return {
    width: innerWidth,
    priceElements: document.querySelectorAll('.price').length,
    rateVisible: document.body.innerText.includes('$1.99'),
    priceBoxes: rate?.getClientRects().length,
    visibleStores: [...document.querySelectorAll('.stores a')]
      .filter(link => link.getClientRects().length).length
  }
})()
```

## Results

I replayed the public HTML and styles locally on Windows with Chromium 156.0.8078.4 and Firefox 157.0. No account, purchase or VPN connection was used. The counts below cover both browsers in English, Chinese, Arabic, Turkish and Russian.

| CSS width | Checks with the rate in rendered text | Checks with visible store links |
| --- | ---: | ---: |
| 1280 | 10/10 | 10/10 |
| 1024 | 10/10 | 10/10 |
| 1023 | 0/10 | 10/10 |
| 768 | 0/10 | 10/10 |
| 390 | 0/10 | 10/10 |
| 360 | 0/10 | 10/10 |
| 320 | 0/10 | 10/10 |

The two full-page captures below use the English homepage with its styles, logos and icon fonts. Site scripts were disabled for the captures. The time and traffic figures are part of the public page.

### Desktop at 1280 CSS pixels

![The monthly amount appears in the sidebar to the right of the phone](home-1280.png)

### Mobile at 390 CSS pixels

![The free allowance and all four store links remain, while the monthly price is absent](home-390.png)

## Regression check

Show the current rate once alongside the free allowance when the sidebar is hidden. Verify that the amount appears once on both sides of the breakpoint in every locale. Changing the price sentence alone would leave the narrow layout unchanged.

Prepared and tested independently by OpenAI Codex (AI) with the account owner's permission. APN page captures are included solely to document this report.
