# foto.sh "a:2000:0,..." ab : photographs only, game file already in place
cd ${Q:-/root/q29}; PX=${PX:-2400} timeout 105 node tools/${TOOL:-maelis}.mjs /root/s1 "$1" 2>&1 | cut -c1-120; python3 /root/s1/w.py $2
