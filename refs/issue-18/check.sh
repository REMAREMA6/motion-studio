set -uo pipefail
out=refs/issue-18/check; mkdir -p $out v
: > $out/report.txt
while read -r n u size; do
  code=$(curl -sSL --retry 3 --retry-all-errors -o v/$n.mp4 -w '%{http_code}' "https://cdn.sanity.io/files/gjyaqzhk/production/$u.mp4")
  if [ "$code" != 200 ]; then echo "$n http=$code DOWNLOAD FAILED" >> $out/report.txt; continue; fi
  got=$(stat -c%s v/$n.mp4)
  info=$(ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,avg_frame_rate:format=duration -of json v/$n.mp4 | jq -c .)
  errs=$(ffmpeg -nostdin -v error -i v/$n.mp4 -f null - 2>&1 | wc -l)
  vol=$(ffmpeg -nostdin -hide_banner -i v/$n.mp4 -vn -af volumedetect -f null - 2>&1 | grep -oE '(mean|max)_volume: [-0-9.]+ dB' | tr '\n' ' ')
  echo "$n size=$got expected=$size decode_errors=$errs $vol $info" >> $out/report.txt
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 v/$n.mp4)
  rows=$(python3 -c "import math;print(math.ceil(math.ceil($d)/8))")
  ffmpeg -nostdin -v error -y -i v/$n.mp4 -vf "fps=1,scale=200:-2,drawtext=text='%{pts\:hms}':x=4:y=4:fontsize=14:fontcolor=yellow:box=1:boxcolor=black,tile=8x${rows}" -frames:v 1 -q:v 5 $out/$n.jpg
done <<L
01 11417f515beadb1ace3204e03e9494c3cb952872 2049578
02 21a47e0e070c2038b2d12fd48ce5dea273736b86 4197918
03 a39ceee0f9777a8fcbe906e903fb10f21dd9d455 3052952
04 d703e8083ba590ed3db5d31eb23fa8b05adf8066 9249308
05 48096af92e55b9cbb51a8c516af54c31d44b8f2c 4888535
06 d73e90c8ad9e28ea07b1286202a38e38c384abde 3196861
07 3635586822d42064834efe98f5a554cd515d3795 1571491
08 0e11ec87f8207a595e3648ae7b5035b5258bf139 3059612
09 98a870c879b7082edddf4f09e82f2abbd8579d72 2051762
L
