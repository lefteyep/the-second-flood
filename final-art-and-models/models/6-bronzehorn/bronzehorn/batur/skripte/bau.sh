cd ~/w; export V=${V:-2.2} FQ=${FQ:-.6} OPENBLAS_NUM_THREADS=1
for g in ${@:-kragen last arme leib aermel rock unter platten gurte koecher hoerner beine kopf bart links rechts}; do echo $g; done | xargs -P${PP:-4} -I{} sh -c 'python3 batur.py {} > log/{}.txt 2>&1; grep -h "Error" log/{}.txt | sed "s/^/{}: /"'
