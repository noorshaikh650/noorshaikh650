![NoorAlam Shaikh • Personal projects • Mumbai, India](assets/mumbai.svg)

I’m Noor, a developer in Mumbai. I build small tools for everyday problems and share the code here.

[My repositories](https://github.com/noorshaikh650?tab=repositories) · [Blog](https://www.noorshaikh.in/blog) · [Email me](mailto:contact@noorshaikh.in)

## Personal projects

### Dyeing workshop ERP · In progress

I’m building a web and mobile app to follow a dyeing job from the first order to the final invoice. I want to be able to open a job and see what it cost, which batches went out with each delivery challan, and what’s left to bill.

**Built with** Next.js, React Native and Turso

### Batch cost calculator

If three orders share one dye bath, how much of the cost belongs to each order? My [command-line calculator](batch_cost.py) splits a shared cost by fabric weight and makes sure the amounts add up to the last paisa.

<details>
<summary>Try it with a ₹1,000 batch</summary>

Run this in the repository with Python 3. The first number is the total cost in rupees. The rest are the order weights in kilograms.

```sh
python batch_cost.py 1000 12 8 10
```

| Order | Fabric | Share of cost |
| --- | ---: | ---: |
| 1 | 12 kg | ₹400.00 |
| 2 | 8 kg | ₹266.67 |
| 3 | 10 kg | ₹333.33 |
| **Total** | **30 kg** | **₹1,000.00** |

The calculator rounds each share down to whole paise, then gives the remaining paise to the orders with the largest fractional remainders.

</details>

### My GitHub activity card

The Mumbai skyline above and the chart below are both SVGs. A [Python script](activity.py) redraws the chart daily with [GitHub Actions](https://github.com/noorshaikh650/noorshaikh650/actions/workflows/profile.yml).

[![GitHub contributions, active days, longest streak and public repositories](assets/activity.svg)](https://github.com/noorshaikh650?tab=overview)

Have an idea for a workshop tool or a question about the code? [Drop me a line](mailto:contact@noorshaikh.in).
