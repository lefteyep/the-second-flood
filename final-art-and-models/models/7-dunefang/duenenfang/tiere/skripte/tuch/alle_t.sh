cd /root/w/t; rm -f alle.tdone
for z in "mastodon DU_Mastodon mastodon" "wolf DU_GoldWolf wolf" "hyaene DU_Hyena hyena"; do set -- $z; case "$NUR" in ""|*$1*) python3 neutuch.py $1 > n_$1.log 2>&1; sh fertig_t.sh $1 $2 $3;; esac; done; touch alle.tdone
