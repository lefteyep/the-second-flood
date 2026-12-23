cd /root/fw; i=0; for h in HE_Captain HE_StormMage HE_WarPriest HE_Warlord HE_BladeDancer HE_Shaman; do i=$((i+1)); .venv/bin/python tools/fx/sheet.py s$i ${h}_Q ${h}_W ${h}_R; done
