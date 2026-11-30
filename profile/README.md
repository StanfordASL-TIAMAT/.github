# TIAMAT

Paper projects for **RSS 2027**. Every project starts from the same templates, so each
paper has the same layout, the same RSS compliance checker (`rsscheck`), and the same
review steps with Rosario and Yousef.

**EMBER Center members:** the same process, set up for the EMBER org, is in the
[EMBER guide](https://github.com/ember-center-berkeley/rss-project-template#quick-start-new-project)
(visible to EMBER members).

## Quick start: new project

Paste this to your coding agent (Claude Code, Codex, Cursor, ...):

```text
Set up my RSS 2027 project from the lab's RSS templates (private to the lab's
GitHub org). Check that the GitHub CLI is installed and logged in (gh auth status); if not,
ask me to install it or run gh auth login. Then read the setup instructions with
  gh api repos/StanfordASL-TIAMAT/rss-project-template/contents/SETUP.md -H "Accept: application/vnd.github.raw"
and follow them step by step. Do everything you can yourself; ask me only for what
needs my own logins or clicks.
```

You need to be a member of the org first: the templates and every project repo are
private to students and advisors (only this page is public). Install the GitHub CLI
(https://cli.github.com) and log in with `gh auth login`.

The agent creates your repos and fills in the paper. You do the few clicks it asks for.
The steps by hand are in [rss-project-template](https://github.com/StanfordASL-TIAMAT/rss-project-template).

## The process

<p align="center">
<a href="#0-setup-once-about-15-minutes"><img src="flow/0-setup.svg" alt="Setup: join the org, run the quick start, create and share the Overleaf project, check the build" width="760"></a><br>
<a href="#1-seedling-the-key-ideas-by-hand"><img src="flow/1-seedling.svg" alt="Seedling: write the key ideas by hand" width="760"></a><br>
<a href="#2-sapling-the-sections-fitted-to-the-locked-key-ideas"><img src="flow/2-sapling.svg" alt="Sapling: write the sections to fit the locked key ideas" width="760"></a><br>
<a href="#3-self-review-review-your-paper-like-an-rss-reviewer"><img src="flow/3-self-review.svg" alt="Self-review: score and justify like an RSS reviewer" width="760"></a><br>
<a href="#4-submit-extended-abstract-dec-4-aoe"><img src="flow/4-submit.svg" alt="Submit the extended abstract" width="760"></a>
</p>

Click a box to jump to its steps. Each arrow is a review: work with Rosario and Yousef
until they say **pass**, then go to the next box. Run `rsscheck` at every stage and fix every `FAIL` before you ask for review.
The page images below show what the PDF should look like at the end of each stage. They use
an illustrative example; click an image to enlarge it.

### 0. Setup (once, about 15 minutes)

1. **Join the org.** Accept the invitation to the lab's GitHub org (ask Rosario if you have none).
2. **Run the quick start** above. It uses [rss-project-template](https://github.com/StanfordASL-TIAMAT/rss-project-template) to make
   `rss27-<project>` (paper, ideas, experiments, artifacts) and `rss27-<project>-code`.
3. **Overleaf.** The agent asks you to create a blank Overleaf project and a git token
   (you type the token into git's prompt, never into the chat). Then:
   **Share > `rosario@cs.uw.edu` > Can edit > Share.** The agent prints the direct link.
   Where to find the git URL and token, with screenshots: Overleaf's
   [Git integration guide](https://www.overleaf.com/learn/how-to/Git_integration).
4. **Check it builds:** `cd paper && python3 tools/rsscheck.py` prints `0 FAIL ... OK for seedling`.

### 1. Seedling: the key ideas, by hand

<p align="center"><a href="stages/1-seedling-page1.png"><img src="stages/1-seedling-page1.png" alt="Seedling draft, page 1: only the key-ideas box of each section, filled in" width="400"></a></p>
<p align="center"><sub>Seedling, page 1: only the key ideas. The template starts with a prompt and <code>...</code> on every bullet; you replace each <code>...</code> by hand.</sub></p>


The paper starts in the seedling stage (`\paperstage{seedling}` in `00_main.tex`).
The PDF shows only a key-ideas box per section.

- **Type the key ideas yourself.** One sharp claim per bullet, in every section, plus the
  hypothesis: one testable claim and why it matters to robotics. Agents are told
  not to write these; ask them to critique instead.
- `rsscheck`: `0 FAIL`. Warnings about unfilled key ideas are expected until you're done.
- **Review:** tell Rosario and Yousef it's ready. They comment in Overleaf; answer or fix
  every comment. Repeat until they say **pass**.
- **On pass, the key ideas are LOCKED.** Change `\paperstage{seedling}` to `{sapling}`.
  Changing a key idea after this needs Rosario's or Yousef's OK.

### 2. Sapling: the sections, fitted to the locked key ideas

<p align="center"><a href="stages/2-sapling-page1.png"><img src="stages/2-sapling-page1.png" alt="Sapling draft, page 1: key ideas above the prose, hero figure top right" width="380"></a> <a href="stages/2-sapling-page2.png"><img src="stages/2-sapling-page2.png" alt="Sapling draft, page 2: system overview figure on top, then the algorithm" width="380"></a></p>
<p align="center"><sub>Sapling, pages 1 and 2: the prose under each key-ideas box, the hero figure at the top right of page 1, the system overview across the top of page 2, then the algorithm.</sub></p>


The PDF now shows each section's key ideas above its prose, so you and your reviewers can
check one against the other. Every paragraph serves a locked key idea; if it doesn't, cut it.
The extended abstract is 5 pages of content + 1 page of references.

Three things carry the paper. The template has an example of each:

| | What | Where | Example |
|---|---|---|---|
| **Hero figure** | The real robot doing the hero task: striking, sharp, well lit, nothing distracting in the background | Page 1, top of the right column | `figures/fig_robot.tex` |
| **System overview** | The whole method in one full-width diagram (TikZ) | Top of page 2 | `figures/fig_overview.tex` |
| **The method** | A clear description: an algorithm, or a flow chart | Method section | `algorithms/alg_sgs.tex` |

Plus at least 15 references, each copied from arXiv, a DOI or the publisher, never from
memory. RSS desk-rejects papers with made-up citations.

- `rsscheck`: `0 FAIL for sapling`. It checks the hero and overview figure placement, the
  image resolution, the reference count, anonymity and the page limit.
- The sapling checklist and hero-figure checklist are on the last page of the draft PDF.
  Tick them yourself.
- **Review** until **pass**.

### 3. Self-review: review your paper like an RSS reviewer

<p align="center"><a href="stages/3-self-review.png"><img src="stages/3-self-review.png" alt="Self-review page: score tables with the chosen row highlighted, and written justifications" width="400"></a></p>
<p align="center"><sub>The self-review page at the end of the draft PDF: pick a row in each table, then justify it in your own words.</sub></p>


The draft PDF ends with the RSS 2027 reviewer form (`11_self_review.tex`). Double-click it
in the Overleaf PDF to jump to the line you edit.

1. **Score** Value of Hypothesis and Feasibility of Conclusion, 1 to 4, as a skeptical
   reviewer would. The scores are your judgment: agents don't fill them in.
2. **Justify** each score in a few sentences where the form prompts you.
3. **Tick the reviewer checklist** (anonymity, formatting, references) only after checking.
4. Set `\paperview{submission}` and run `python3 tools/rsscheck.py --submit`:
   `0 FAIL`, every RSS rule enforced, references verified online.
5. **Review** until **pass**.

### 4. Submit (extended abstract: Dec 4, AoE)

<p align="center"><a href="stages/4-submission-page1.png"><img src="stages/4-submission-page1.png" alt="Submission PDF, page 1: key ideas and authors-only pages removed" width="400"></a></p>
<p align="center"><sub><code>\paperview{submission}</code>: exactly what RSS receives. The key ideas, light-red marks and authors-only pages are gone.</sub></p>


Upload the PDF that passed `--submit`, tag the commit (`git tag submitted-abstract`), and
switch back to `\paperview{draft}`. After RSS sends the Extension Charter (Feb 26), the
paper moves to the branching stage, then evergreen for the final paper.

## Templates

| Repo | What it is |
|---|---|
| [rss-project-template](https://github.com/StanfordASL-TIAMAT/rss-project-template) | Start here. The project repo: paper and code as submodules, ideas, experiments, artifacts. |
| [rss-paper-template](https://github.com/StanfordASL-TIAMAT/rss-paper-template) | The RSS 2027 paper with life stages, authors-only review pages and `rsscheck`. Copied into your Overleaf project for you. |
| [rss-code-template](https://github.com/StanfordASL-TIAMAT/rss-code-template) | The code repo. |

Project repos are private and named `rss27-<project>`. Template fixes reach every project
through `tools/update-from-template.sh`; `rsscheck` tells you when one is available.
