cd ~/w/kr; ./pw.sh aus_wi Widder /tmp/ab/p1.jpg "idle:0@-70,walk:0@-90,walk:.25@-90,run:.1@-90,run:.35@-90" 6 1.7 5 3.9 75 &
./pw.sh aus_wi Widder /tmp/ab/p2.jpg "attack:.13@-90,attack:.3@-90,attack:.4@-90,attack:.5@-60,attack2:.41@-60" 6 1.9 5 4.4 75 & wait
./pw.sh aus_wi Widder /tmp/ab/p3.jpg "death:.2@-60,death:.4@-60,death:.6@-60,death:1@-60,death:1@20" 14 1.4 5.6 4.2 70 &
./pw.sh aus_wi Widder /tmp/ab/p4.jpg "ready:0@-40,ready:.5@0,a@-40" 10 1.8 4.2 4 150 & wait
