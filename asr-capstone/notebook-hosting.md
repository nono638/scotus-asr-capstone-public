# Letting a visitor read or run a notebook: what was looked up (6 Dec 2026)

Noah's idea: a finding page links to the Jupyter notebook that analyses it, and the visitor can
run it in the browser. **Nothing is decided and nothing is built.** Noah will come back to it.

How this was checked: Claude ran web searches, and a sub agent read Anaconda's and PyScript's
pages and quoted them back. Claude did not read those pages directly. None of the services was
tried. "From memory" marks what was not looked up at all.

## What our notebooks need

- 16 notebooks in `notebooks/`, 0.05 to 0.94 MB each.
- Packages: pandas, matplotlib, numpy, scikit-learn, joblib, and the project's own helper files
  in `tools/` (`severity`, `combine_tests`, `combine_model`, `human_value_tests`,
  `judge_compare`). `combine_model` pulls in `combine`, `crowd` and `lineup` as well.
- Data: `findings/combine` 2 MB, `severity` 3 MB, `human-value` 8 MB. The judge notebook reads
  from `findings/judge`, which is 536 MB: a poor fit for a browser.
- Two notebooks load saved scikit-learn models with joblib. Those can fail when the hosted
  scikit-learn is a different version from ours.

## What the site's host allows

The site is on Cloudflare Pages, which serves files and runs no Python. Limits on the free plan:
25 MiB a file, 20,000 files a site [1] [2]. The built site is 3,061 files, largest 22.8 MB.

## The options

| Option | Visitor needs | Cost | Work | Catch |
|---|---|---|---|---|
| A read-only copy on our site (`nbconvert --to html`) | Nothing | Free | Small | Cannot be run |
| JupyterLite: Python runs in the visitor's browser, served as plain files from our site [3] [4] | Nothing | Free | Medium | Slow first load. Not tested with our notebooks; joblib and the saved models are the doubts |
| Binder: starts the notebook from the public GitHub repository [7] | Nothing | Free | Small (one settings file) | A minute or more to start; 1 to 2 GB of memory; the repository must be public |
| Anaconda Notebooks [5] [6] | An Anaconda account, to run | Free plan: $0, 5 GB storage, compute not stated [10] | Small | Running needs a login (nb.anaconda.com). A visitor without an account who clicks the badge "will be prompted to create one". **Whether the preview shows when signed out is not stated** |
| PyScript.com [8] [9] | Not confirmed | Called free on its homepage; the pricing page would not load | Large | Runs Python inside a web page, not notebook files (the docs read never mention them), so each notebook would be rewritten |
| Google Colab | A Google account, to run (from memory) | Free (from memory) | Small | Not looked up |

## Claude's recommendation (not a decision)

1. A read-only copy of each notebook on the site, linked from its finding page.
2. One "run it yourself" link through Binder.
3. JupyterLite only if everything should be on our own address; it needs a trial first.

A first trial would be `error-severity.ipynb`: a read-only copy in the preview, then whether it
runs under Binder and JupyterLite.

**For Noah to settle the Anaconda question:** share any notebook from your Anaconda account and
open the link in a private browser window. If the preview shows, Anaconda works for reading.

Any run-it-yourself option would use only the data already in the public repository.

## Sources

1. https://developers.cloudflare.com/pages/platform/limits
2. https://developers.cloudflare.com/changelog/post/2026-01-23-pages-file-limit-increase/
3. https://jupyterlite.readthedocs.io/en/latest/quickstart/standalone.html
4. https://blog.jupyter.org/jupyterlite-jupyter-%EF%B8%8F-webassembly-%EF%B8%8F-python-f6e2e41ab3fa
5. https://www.anaconda.com/docs/tools/anaconda-notebooks/sharing-notebooks
6. https://www.anaconda.com/docs/tools/anaconda-notebooks/notebook-faq
7. https://mybinder.readthedocs.io/en/latest/about/user-guidelines.html
8. https://docs.pyscript.net/latest/beginning-pyscript/
9. https://pyscript.com/
10. https://www.anaconda.com/pricing
