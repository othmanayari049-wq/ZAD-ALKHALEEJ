# ZAD ALKHALEEJ | زاد الخليج

## When does sharing stock protect food distributors?

**A simulation using retail sales, port traffic and customs records**

Mohamed Ayari, Andrea Tancio, Mezna Gawas and Mohammed Ali

[Manuscript, revision 5](real_data_study/paper/Manuscript.pdf) · [Supplement](real_data_study/paper/Supplement.pdf) · [Code and data guide](real_data_study/) · [Revision results](real_data_study/out/revision.csv)

Sharing reduced modeled costs most when one firm faced a supply constraint and its partners could still order. The size of the benefit depended on which products qualified and how much spare capacity the model allowed. The records do not contain actual stock transfers.

### Estimated savings from sharing

Values are relative reductions in the mean cost of holding stock, losing sales and transferring goods. They describe simulations and exclude other operating expenses.

| Product screen and inputs | Groups | One firm affected | All firms affected | No disruption |
|---|---:|---:|---:|---:|
| Full sales history, assumed costs | 53 | 62.9% | 1.4% | 20.7% |
| Early sales only, assumed costs | 127 | 42.2% | 2.5% | 13.3% |
| Early sales only, alternative costs, supplier limit 1.20 | 127 | 23.0% | 2.6% | 10.0% |
| Early sales only, alternative costs, supplier limit 1.18 | 127 | 21.8% | 2.6% | 10.1% |

The original screen used sales from the evaluation period. The broader screen uses only days through 1,085 and retunes the policies. Its one-firm estimate under assumed costs has a 95% bootstrap interval of 33.7% to 49.2%. These exploratory checks reuse the evaluation period and the original scenario weights. See Section 5.8 and Supplement S8.

### What was observed

- Retail sales stand in for demand. The simulation pairs them with separate cargo-call histories. Of 78 archived port episodes, 42 were used for tuning and 35 for evaluation. One was excluded. The original daily extraction remains independently unverified.
- In Argentine customs records, other importers maintained at least 80% of their usual combined import value in 428 of 673 temporary declines. Requiring ten active baseline months and complete two-month windows gave 379 of 581. A decline in value alone cannot establish supplier failure. [Customs checks](real_data_study/out/revision_customs.json)
- The [historical plan](real_data_study/PROTOCOL.md) documents the initial design. Its timestamps and the archived code fingerprints do not establish independent preregistration.

### Check the archived results

```bash
cd real_data_study
python -m pip install -r requirements.txt
python check.py
```

The check uses stored results. The [study guide](real_data_study/README.md) explains how to obtain external inputs and rerun the analyses.

### Research disclosure

During the preparation of this work, the authors used Claude Opus (Anthropic) solely to restructure the LaTeX layout and ChatGPT (OpenAI) to assist with verification and sensitivity analysis. The authors take full responsibility for the accuracy, originality, scientific integrity, interpretation of results and overall content of the published article.

## What else is here
| Folder | Content |
|---|---|
| [`earlier_version/`](earlier_version/) | First version of the paper, with invented inputs. Superseded |
| `data/`, `g2/` to `g5/`, `g9_confirm/` | Data, code and results of that first version |
| [`g6/`](g6/), [`g8_zad/`](g8_zad/) | Hackathon demo application |
| [`docs/`](docs/HACKATHON_ARCHIVE.md) | Hackathon plans and notes |
