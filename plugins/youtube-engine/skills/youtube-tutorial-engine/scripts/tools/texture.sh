#!/bin/zsh
# Camera-texture pass for AI host takes (v2, softened): highlight bloom in RGB, luma micro-detail, light vignette, fine temporal grain.
# usage: texture.sh in.mp4 out.mp4
nice -n 10 ffmpeg -v error -y -i "$1" -filter_complex "[0:v]format=gbrp,split[a][b];[b]curves=all='0/0 0.75/0 1/1',gblur=sigma=26[h];[a][h]blend=all_mode=screen:all_opacity=0.09,format=yuv444p,unsharp=luma_msize_x=3:luma_msize_y=3:luma_amount=0.38:chroma_amount=0,unsharp=luma_msize_x=7:luma_msize_y=7:luma_amount=0.1:chroma_amount=0,vignette=angle=PI/13:mode=forward,noise=c0s=4:c0f=t,format=yuv420p[v]" -map "[v]" -map "0:a?" -c:v libx264 -crf 12 -preset slow -tune grain -c:a copy "$2"
