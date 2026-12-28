# neu.sh <script> <Name>: Spielfassung neu bauen, Töne, einlesen
cd ~/w/kr; /tmp/bv/bin/python $1.py grob 2>&1 | grep -v Warn | tail -4; cp $2/T_$2_[CO].png roh/; bash ton_spiel.sh $2
