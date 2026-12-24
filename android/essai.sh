# Lance l'app, crée une partie, la coupe d'internet, la rouvre : la partie doit être là.
P=cat.influencer.life; O=sortie
photo() { adb exec-out screencap -p > $O/$1.png; }
adb install -r android/app/build/outputs/apk/debug/app-debug.apk
adb shell settings put secure immersive_mode_confirmations confirmed
sleep 45 # laisse les services Google finir de démarrer
adb logcat -c
adb shell am start -W -n $P/.JeuActivity; sleep 25; photo 1-accueil
W=$(adb shell wm size | grep -oE '[0-9]+x[0-9]+' | tail -1); L=${W%x*}; H=${W#*x}
adb shell uiautomator dump /sdcard/u.xml >/dev/null 2>&1; adb shell cat /sdcard/u.xml > $O/ecran.xml
B=$(python3 -c "
import re;s=open('$O/ecran.xml').read()
m=re.search(r'text=\"(?:Jouer|Reprendre)\"[^>]*bounds=\"\[(\d+),(\d+)\]\[(\d+),(\d+)\]',s)
print((int(m[1])+int(m[3]))//2,(int(m[2])+int(m[4]))//2) if m else print($L//2,$H*785//1000)")
adb shell input tap $B; sleep 12; photo 2-jeu
adb shell input keyevent 4; sleep 3; adb shell am force-stop $P
adb shell svc wifi disable; adb shell svc data disable; sleep 4
adb shell am start -W -n $P/.JeuActivity; sleep 15; adb shell pidof $P >/dev/null || { echo relance; adb shell am start -W -n $P/.JeuActivity; sleep 15; }; photo 3-sans-internet
adb logcat -d | grep -iE "chromium|AndroidRuntime|$P" | tail -60 > $O/logcat.txt
