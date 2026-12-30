#!/bin/bash
# 書き出した動画そのものを検査する。使い方: ./verify.sh dist/xxx.mp4
f=$1; echo "== $(basename $f) $(du -h $f | cut -f1)"
ffprobe -v error -count_frames -select_streams v -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_frames,pix_fmt,color_space,color_range,duration -of default=nw=1 $f | tr '\n' ' '; echo
ffprobe -v error -select_streams a -show_entries stream=codec_name,sample_rate,channels,duration -of default=nw=1 $f | tr '\n' ' '; echo
ffmpeg -hide_banner -nostats -i $f -vn -af ebur128=peak=true -f null - 2>&1 | grep -E '^ +(I|Peak):' | tr '\n' ' '; echo
ffmpeg -hide_banner -nostats -i $f -an -vf "mpdecimate=hi=1:lo=1:frac=1" -f null - 2>&1 | grep -oE 'frame= *[0-9]+' | tail -1 | sed 's/^/完全に同じ絵を除いた枚数 /'
ffmpeg -v error -i $f -f null - && echo "復号エラーなし"
