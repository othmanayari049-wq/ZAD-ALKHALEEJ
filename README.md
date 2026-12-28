# ZAD ALKHALEEJ | زاد الخليج

When does sharing stock protect food distributors? This repository holds the study, its code and its results, and the hackathon project it grew from.

## The study
**When does sharing stock protect food distributors? Evidence from recorded demand and recorded supply disruptions**

[Paper](real_data_study/paper/Manuscript.pdf) · [Supplement](real_data_study/paper/Supplement.pdf) · [Code and results](real_data_study/) · [Analysis plan](real_data_study/PROTOCOL.md)

Mohamed Ayari, Andrea Tancio, Mezna Gawas, Mohammed Ali

| Who is hit | Saving with assumed costs | Saving with published costs |
|---|---|---|
| One firm loses its supplier | 63% of the group's cost | 38% |
| Every firm is hit | about 1% | about 2% |
| Recorded supply of real competing importers | 39% | 22% |
| Nobody (a normal year) | 21% of a small cost | 20% of a small cost |

- Sharing needs good ordering first. Without safety stock, its benefit in a one-firm disruption falls by about two thirds.
- In a long disruption, the limit is how much more the partners can buy, not how much they hold.
- The data are recorded: daily sales of 32 food items in ten stores, 77 port disruptions, customs records of 171 competing food importers in Argentina, and hourly stock records of 898 shops. Costs are tested with assumed and with published values.
- In 64% of 673 recorded falls in one importer's receipts, its competitors together still received at least 80% of their usual supply.
- Limit: no public record shows real competitors sharing stock, so the sharing is simulated. Stores stand in for distributors' demand.

**Check it in under a minute:**
```
cd real_data_study
pip install -r requirements.txt
python check.py
```

The design, code and first draft were produced with an AI tool, Claude (Anthropic). The paper states this in full.

## What else is here
| Folder | Content |
|---|---|
| [`earlier_version/`](earlier_version/) | First version of the paper, with invented inputs. Superseded |
| `data/`, `g2/` to `g5/`, `g9_confirm/` | Data, code and results of that first version |
| [`g6/`](g6/), [`g8_zad/`](g8_zad/) | Hackathon demo application |
| [`docs/`](docs/HACKATHON_ARCHIVE.md) | Hackathon plans and notes |
