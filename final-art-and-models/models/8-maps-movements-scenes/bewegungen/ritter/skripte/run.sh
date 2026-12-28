cd /root/anim/knight; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; python3 knight.py > log.txt 2>&1; tail -1 log.txt; python3 ../jumpsall.py out/knight | grep "\[("
