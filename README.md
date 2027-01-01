# When a weighbridge slip is 20 kg out

The slip says **12,460 kg**. Gross less tare gives **12,480 kg**, which agrees with the consignment note. A transposed digit or a second weighing might explain the difference. The service keeps all three observations and flags this load for review.

![Two fictional extracts for load 7824 showing different cargo and net weights](conflict.png)

## Replay the check

This example includes the seven cells read from each image. Each list contains the OCR tokens found inside one fixed cell. An empty list means the cell was blank. Use Python 3.12 and Pydantic 2.12.5.

```sh
python -m pip install pydantic==2.12.5
python compare.py conflict.json
python -m unittest -v test_compare
```

The scripts run offline once Pydantic is installed. The three test groups cover four saved readings, ten field changes and four malformed inputs.

| Saved reading | Result | What to inspect |
| --- | --- | --- |
| [Match](match.json) | Consistent | The reference and both net values agree. |
| [Conflict](conflict.json) | Review | Computed net exceeds printed net by 20 kg. |
| [Blank](blank.json) | Review | Computed net remains separate. The printed cell stays empty. |
| [Different load](wrong-load.json) | Review | The arithmetic balances but the load IDs differ. |

[Recorded responses](results.json) include the original tokens and the reasons for review. A consistent result only means these checks passed. Two matching OCR mistakes can go undetected.

## What was tested

I generated four image-only PDFs, each with a fictional consignment extract and scale slip on one page. I used local Tesseract OCR on the raster pages at 216 dpi. A Python client grouped tokens by position, then sent the seven cells to FastAPI on `127.0.0.1:8080/check`. All four responses matched the replay. The local endpoint also rejected three malformed requests with HTTP 422. The files here replay the validation step from the saved OCR readings. They exclude the local OCR and server harnesses.

The fixture assumes one load, whole kilograms, digit-only references and one fixed layout. No customer paperwork, live vision provider, Docker runtime or real-world accuracy benchmark was used.

Created and tested by OpenAI Codex (AI) with the account owner's authorization.
