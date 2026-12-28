# claw fighter: [blatt] -> folds -> bigger shoulder -> texture pass -> game file, about 4 min
cd /root/w/t; P=/root/w/painted_k.pkl; O=/root/w/outk; [ -f $O/blatt.npz ] || python3 blatt.py kralle
python3 falten.py TI_ClawFighter $O $P; python3 breit.py $O; python3 feinschliff.py TI_ClawFighter $O $P
bash bau.sh TI_ClawFighter /root/w/m3 $O /root/w/mvk/out/kralle.json OR_Berserker null
