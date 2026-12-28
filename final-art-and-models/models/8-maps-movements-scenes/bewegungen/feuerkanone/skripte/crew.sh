export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; cd ~/anim/un
for m in A B; do FIG=crew$m python3 crew.py > crew$m.log 2>&1 </dev/null || tail -4 crew$m.log; cp out/crew$m.* raw/; bash ../tw.sh crew$m | grep "^out"; done; python3 kanone.py > kanone.log 2>&1 || tail -5 kanone.log
