# los.sh Fig : schnell bauen und beide Bilder gleichzeitig
cd ~/w/s; python3 ${1,,}.py schnell ohneao 2>&1 | grep -E "Error|error|Dichte|Drei|daneben"
