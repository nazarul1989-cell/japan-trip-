#!/bin/bash
# seg.sh idx clip len
S=/tmp/claude-0/s/106372746455/scratchpad
i=$1; c=$2; len=$3
out=$S/seg/s$(printf %02d $i)_$c.mp4
[ -s $out ] && exit 0
d=$(grep "^IMG_$c " $S/durations.txt | awk '{print $2}')
L=$(python3 -c "print($len+0.6)")
in=$(python3 -c "d=$d;L=$L;print(max(0.0,min(d-L-0.05, d/2-L/2)))")
ffmpeg -nostdin -v error -y -ss $in -i $S/dl/IMG_$c.MOV -t $L -map 0:v:0 -an \
 -vf "fps=30,zscale=w=1080:h=1920:tin=arib-std-b67:min=bt2020nc:pin=bt2020:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:param=0.35:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" \
 -c:v libx264 -preset fast -crf 17 -g 15 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart $out.tmp.mp4 && mv $out.tmp.mp4 $out
