# .github

`profile/README.md` is the StanfordASL-TIAMAT organization page.
`profile/flow/*.svg` (the flow chart, one linked image per stage) are generated: edit
`make_flow.py`, then run `python3 make_flow.py`. It embeds `profile/stages/thumbs/*.jpg`.
`profile/stages/*.png` are pages of rss-paper-template built at each stage, with the
illustrative example from `fill.py` (`build.sh` runs in the `texlive/texlive` image).

`mirror.py` copies the three RSS templates to other orgs (ember-center-berkeley, UW-Lab) (now `ember-center-berkeley`),
with that org's name, reviewers and settings. Edit the templates here in
StanfordASL-TIAMAT only, then run `python3 mirror.py` (dry run) and `--apply`.
