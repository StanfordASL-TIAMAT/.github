set -e
for v in seedling:draft sapling:draft sapling:submission; do
  st=${v%%:*}; vw=${v##*:}; d=/w/$st-$vw
  mkdir -p $d && cp -r /src/. $d && cd $d && python3 /fill.py
  sed -i "s/\\\\newcommand{\\\\paperstage}{[a-z]*}/\\\\newcommand{\\\\paperstage}{$st}/; s/\\\\newcommand{\\\\paperview}{[a-z]*}/\\\\newcommand{\\\\paperview}{$vw}/" 00_main.tex
  latexmk -pdf -interaction=nonstopmode -quiet 00_main.tex >/dev/null 2>&1 || true
  n=$(gs -q -dNODISPLAY -dNOSAFER -c "(00_main.pdf) (r) file runpdfbegin pdfpagecount = quit")
  gs -q -dNOPAUSE -dBATCH -sDEVICE=png16m -r110 -dTextAlphaBits=4 -dGraphicsAlphaBits=4 -sOutputFile=/out/$st-$vw-p%d.png 00_main.pdf
  gs -q -dNOPAUSE -dBATCH -sDEVICE=jpeg -dJPEGQ=88 -r44 -dTextAlphaBits=4 -dGraphicsAlphaBits=4 -sOutputFile=/out/$st-$vw-t%d.jpg 00_main.pdf
  gs -q -dNOPAUSE -dBATCH -sDEVICE=txtwrite -sOutputFile=/out/$st-$vw-p%d.txt 00_main.pdf
  echo "$st-$vw pages=$n"
done
