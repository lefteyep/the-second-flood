# copies everything into the project folder
P=/mnt/project-files/footmen/modelle/duenenfang/tiere; cd /root/w/t; mkdir -p $P/spiel $P/voll $P/skripte/bewegung $P/bilder
for i in DU_GoldWolf DU_Hyena DU_Mastodon; do cp fertig/$i.glb fertig/$i.json $P/spiel/; cp aus/${i}_voll.glb aus/${i}_voll.json $P/voll/; done
cp *.py *.sh $P/skripte/; rm -f $P/skripte/kette*.sh $P/skripte/k[0-9]*.sh $P/skripte/zeig.py $P/skripte/edit*.py $P/skripte/*_alt.py $P/skripte/kette.sh; cp ../anim/*.py ../anim/*.mjs $P/skripte/bewegung/; cp ../spiel/tools/rudel.mjs ../spiel/tools/tierschau.mjs $P/skripte/
for n in wolf hyaene mastodon; do cp p_$n.jpg $P/bilder/vergleich-$n.jpg; done; [ -f /tmp/rudel.jpg ] && cp /tmp/rudel.jpg $P/bilder/im-spiel.jpg
