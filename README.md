<p><a href="https://github.com/GeorgeDharma/options-pricing-and-hedging"><picture>
  <source media="(prefers-reduced-motion: reduce) and (max-width: 930px)" srcset="https://raw.githubusercontent.com/GeorgeDharma/GeorgeDharma/main/widgets/surface-compact-still.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="https://raw.githubusercontent.com/GeorgeDharma/GeorgeDharma/main/widgets/surface-wide-still.svg">
  <source media="(max-width: 930px)" srcset="https://raw.githubusercontent.com/GeorgeDharma/GeorgeDharma/main/widgets/surface-compact.svg">
  <img src="./widgets/surface-wide.svg" width="100%" alt="George Dharma. A wireframe from my European put model shows how the option price changes with the stock price and time to expiry. Open the options project.">
</picture></a></p>

I’m **George Dharma**, an MSc International Finance candidate at IAE Aix-Marseille pursuing investment banking and corporate finance roles in France. I use Excel to work out what a buyer can afford and Python to test how much risk a hedge takes off.

[My personal website](https://georgedharma.github.io/) brings together my deal analyses, valuation models and Python projects.

<p>
  <a href="https://georgedharma.github.io/"><img src="./widgets/portfolio.svg" width="111" alt="Open my finance portfolio"></a>
  <a href="#python-research"><img src="./widgets/research.svg" width="99" alt="Jump to Python research"></a>
  <a href="https://www.linkedin.com/in/georgedharma/"><img src="./widgets/linkedin.svg" width="90" alt="George Dharma on LinkedIn"></a>
</p>

## Python research

Each chart cycles through the settings I tested. Select one to open its code and notebook.

<!-- research:begin -->

<p><a href="https://github.com/GeorgeDharma/interest-rate-curves-and-swap-hedging"><picture>
  <source media="(prefers-reduced-motion: reduce) and (max-width: 930px)" srcset="https://raw.githubusercontent.com/GeorgeDharma/GeorgeDharma/main/widgets/rates-compact-still.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="https://raw.githubusercontent.com/GeorgeDharma/GeorgeDharma/main/widgets/rates-wide-still.svg">
  <source media="(max-width: 930px)" srcset="https://raw.githubusercontent.com/GeorgeDharma/GeorgeDharma/main/widgets/rates-compact.svg">
  <img src="./widgets/rates-wide.svg" width="100%" alt="Swap hedging. At a €20m hedge cap, the worst loss was €179k on six design shocks and €235k on four further shocks. Open the Python project.">
</picture></a></p>

<p><a href="https://github.com/GeorgeDharma/options-pricing-and-hedging"><picture>
  <source media="(prefers-reduced-motion: reduce) and (max-width: 930px)" srcset="https://raw.githubusercontent.com/GeorgeDharma/GeorgeDharma/main/widgets/options-compact-still.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="https://raw.githubusercontent.com/GeorgeDharma/GeorgeDharma/main/widgets/options-wide-still.svg">
  <source media="(max-width: 930px)" srcset="https://raw.githubusercontent.com/GeorgeDharma/GeorgeDharma/main/widgets/options-compact.svg">
  <img src="./widgets/options-wide.svg" width="100%" alt="Delta hedging. Daily hedging averaged 249 trades per path, against 84 for the 2.5-point delta rule. The rule changed average trading cost by −$212 and the mean loss in the worst 5% of paths by +$32. Open the Python project.">
</picture></a></p>

<p><a href="https://github.com/GeorgeDharma/industry-momentum-and-portfolio-selection"><picture>
  <source media="(prefers-reduced-motion: reduce) and (max-width: 930px)" srcset="https://raw.githubusercontent.com/GeorgeDharma/GeorgeDharma/main/widgets/momentum-compact-still.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="https://raw.githubusercontent.com/GeorgeDharma/GeorgeDharma/main/widgets/momentum-wide-still.svg">
  <source media="(max-width: 930px)" srcset="https://raw.githubusercontent.com/GeorgeDharma/GeorgeDharma/main/widgets/momentum-compact.svg">
  <img src="./widgets/momentum-wide.svg" width="100%" alt="Industry momentum. At a 25% allocation to momentum, annual tracking error was 1.73%. The 95% interval for annual active return was −0.28 to +1.15 percentage points. Open the Python project.">
</picture></a></p>

<details>
<summary><strong>Try the swap hedge</strong> · Pick a budget</summary>

Open two budgets to compare the worst losses after trading costs. The hedge was fitted to six shocks and tested on four more. Each readout uses the same scale.

<details>
<summary>€0m hedge cap</summary>

<p><img src="./widgets/budget-0m.svg" width="380" alt="€0m cap. Worst loss across six design shocks: €469k. Worst loss across four further shocks: €377k."></p>

</details>

<details>
<summary>€10m hedge cap</summary>

<p><img src="./widgets/budget-10m.svg" width="380" alt="€10m cap. Worst loss across six design shocks: €240k. Worst loss across four further shocks: €328k."></p>

</details>

<details>
<summary>€20m hedge cap</summary>

<p><img src="./widgets/budget-20m.svg" width="380" alt="€20m cap. Worst loss across six design shocks: €179k. Worst loss across four further shocks: €235k."></p>

</details>

<details>
<summary>€40m hedge cap</summary>

<p><img src="./widgets/budget-40m.svg" width="380" alt="€40m cap. Worst loss across six design shocks: €57k. Worst loss across four further shocks: €317k."></p>

</details>

<details>
<summary>€60m hedge cap</summary>

<p><img src="./widgets/budget-60m.svg" width="380" alt="€60m cap. Worst loss across six design shocks: €29k. Worst loss across four further shocks: €504k."></p>

</details>

[Open the full swap model ↗](https://github.com/GeorgeDharma/interest-rate-curves-and-swap-hedging)

</details>

<details>
<summary>Read the chart figures as text</summary>

| Python project | Result |
| --- | --- |
| [Swap hedging](https://github.com/GeorgeDharma/interest-rate-curves-and-swap-hedging) | At a €20m hedge cap, the worst loss was €179k on six design shocks and €235k on four further shocks. |
| [Delta hedging](https://github.com/GeorgeDharma/options-pricing-and-hedging) | Daily hedging averaged 249 trades per path, against 84 for the 2.5-point delta rule. The rule changed average trading cost by −$212 and the mean loss in the worst 5% of paths by +$32. |
| [Industry momentum](https://github.com/GeorgeDharma/industry-momentum-and-portfolio-selection) | At a 25% allocation to momentum, annual tracking error was 1.73%. The 95% interval for annual active return was −0.28 to +1.15 percentage points. |

</details>

<!-- research:end -->

## Deal decisions

Open a question to see how I would make the call.

<details>
<summary><strong>Legrand</strong> · Would I pay €500m for a hypothetical acquisition?</summary>

I would cap the bid at **€489.1m** on the operating plan. Paying the full asking price would require another **€1.4m in annual savings** at the model’s 10% required return.

| Annual savings at full run rate | Maximum bid |
| --- | ---: |
| €0m | €426.6m |
| €8.0m operating plan | €489.1m |
| €9.4m | €500m |

[Open the Legrand valuation and acquisition model ↗](https://georgedharma.github.io/work/legrand-valuation/)

</details>

<details>
<summary><strong>DSV / Schenker</strong> · Could earnings rise while the deal loses value?</summary>

Yes. In my downside case, adjusted earnings per share rise **13.0%** in year two while the acquisition destroys **€4.42bn** of value for DSV. I would track how much of the savings DSV keeps after customer discounts and replacement costs.

| Signing scenario | Year-two adjusted EPS change | Net present value for DSV |
| --- | ---: | ---: |
| Base | +34.3% | +€0.59bn |
| Downside | +13.0% | −€4.42bn |
| Stress | −4.9% | −€8.41bn |

[Open the DSV / Schenker deal analysis ↗](https://georgedharma.github.io/work/dsv-schenker/)

</details>
